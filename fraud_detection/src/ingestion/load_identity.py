
import hashlib
from pathlib import Path

import pandas as pd
from psycopg2.extras import execute_values, Json

from src.database import get_connection


BASE_DIR = Path(__file__).resolve().parents[2]
CSV_PATH = BASE_DIR / "data" / "raw" / "train_identity.csv"

CHUNK_SIZE = 10_000
SOURCE_SPLIT = "train"
IDENTITY_COLUMNS = [f"id_{i:02d}" for i in range(1, 39)]


def file_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def clean_value(value):
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    return value


def create_pipeline_run(conn):
    source_hash = file_sha256(CSV_PATH)
    file_size = CSV_PATH.stat().st_size

    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO cp.pipeline_runs (
                source_file,
                source_split,
                source_sha256,
                file_size_bytes,
                status
            )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING run_id
            """,
            (
                CSV_PATH.name,
                SOURCE_SPLIT,
                source_hash,
                file_size,
                "running",
            ),
        )

        return cursor.fetchone()[0]


def process_chunk(conn, chunk):
    required_columns = [
        "TransactionID",
        "DeviceType",
        "DeviceInfo",
        *IDENTITY_COLUMNS,
    ]

    missing_columns = set(required_columns) - set(chunk.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if chunk["TransactionID"].isna().any():
        raise ValueError("Null TransactionID found in source data")

    if chunk["TransactionID"].duplicated().any():
        raise ValueError("Duplicate TransactionID found in source chunk")

    records = []

    for row in chunk.to_dict(orient="records"):
        identity_attributes = {}

        for column in IDENTITY_COLUMNS:
            value = clean_value(row[column])

            if value is not None:
                identity_attributes[column] = value

        records.append((
            int(row["TransactionID"]),
            clean_value(row["DeviceType"]),
            clean_value(row["DeviceInfo"]),
            Json(identity_attributes),
            True,
        ))

    inserted = 0

    with conn.cursor() as cursor:
        for start in range(0, len(records), 1000):
            batch = records[start:start + 1000]

            execute_values(
                cursor,
                """
                INSERT INTO cp.transaction_identity (
                    transaction_id,
                    device_type,
                    device_info,
                    identity_attributes,
                    identity_available
                )
                VALUES %s
                ON CONFLICT (transaction_id) DO NOTHING
                RETURNING transaction_id
                """,
                batch,
                page_size=1000,
            )

            inserted += len(cursor.fetchall())

    return inserted


def update_pipeline_run(
    conn,
    run_id,
    total_read,
    total_loaded,
    status,
    error=None,
):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE cp.pipeline_runs
            SET rows_read = %s,
                rows_loaded = %s,
                status = %s,
                finished_at = NOW(),
                error_summary = %s
            WHERE run_id = %s
            """,
            (
                total_read,
                total_loaded,
                status,
                str(error)[:2000] if error else None,
                run_id,
            ),
        )

    conn.commit()


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Source file not found: {CSV_PATH}"
        )

    conn = get_connection()
    run_id = None
    total_read = 0
    total_loaded = 0

    try:
        run_id = create_pipeline_run(conn)
        conn.commit()

        try:
            for chunk in pd.read_csv(
                CSV_PATH,
                chunksize=CHUNK_SIZE,
                low_memory=False,
            ):
                loaded = process_chunk(conn, chunk)
                conn.commit()

                total_read += len(chunk)
                total_loaded += loaded

                print(
                    f"Rows read: {total_read:,} | "
                    f"Rows inserted: {total_loaded:,}",
                    flush=True,
                )

            update_pipeline_run(
                conn,
                run_id,
                total_read,
                total_loaded,
                "success",
            )

            print("\nIdentity ingestion completed successfully.")
            print(f"Total rows read: {total_read:,}")
            print(f"Total rows inserted: {total_loaded:,}")
            print(f"Pipeline run ID: {run_id}")

        except Exception as error:
            conn.rollback()

            update_pipeline_run(
                conn,
                run_id,
                total_read,
                total_loaded,
                "failed",
                error,
            )

            raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()

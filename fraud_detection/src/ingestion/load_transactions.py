
import os
import sys
import json
import hmac
import hashlib
import argparse
from pathlib import Path
from decimal import Decimal

import pandas as pd

from dotenv import load_dotenv
from psycopg2.extras import execute_values, Json

from src.database import get_connection


load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"

CHUNK_SIZE = 10_000

HMAC_KEY = os.environ["INSTRUMENT_HMAC_KEY"].encode()

REQUIRED_COLUMNS = [
    "TransactionID",
    "TransactionDT",
    "TransactionAmt",
    "ProductCD",
    "card1",
    "card2",
    "card3",
    "card4",
    "card5",
    "card6",
    "addr1",
    "addr2",
    "P_emaildomain",
    "R_emaildomain",
]


def file_sha256(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def clean_value(value):
    if pd.isna(value):
        return None

    return value


def generate_instrument_hash(row):
    card_fields = [
        clean_value(row[f"card{i}"])
        for i in range(1, 7)
    ]

    if all(value is None for value in card_fields):
        instrument_data = {
            "unknown_transaction": int(row["TransactionID"])
        }
    else:
        instrument_data = {
            f"card{i}": card_fields[i - 1]
            for i in range(1, 7)
        }

    canonical_data = json.dumps(
        instrument_data,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )

    return hmac.new(
        HMAC_KEY,
        canonical_data.encode(),
        hashlib.sha256,
    ).hexdigest()


def create_pipeline_run(conn, csv_path, source_split):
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
            VALUES (%s, %s, %s, %s, 'running')
            RETURNING run_id;
            """,
            (
                csv_path.name,
                source_split,
                file_sha256(csv_path),
                csv_path.stat().st_size,
            ),
        )

        run_id = cursor.fetchone()[0]

    conn.commit()

    return run_id


def validate_chunk(chunk):
    missing = set(REQUIRED_COLUMNS) - set(chunk.columns)

    if missing:
        raise ValueError("Invalid CSV structure.")

    chunk = chunk.copy()

    chunk["TransactionID"] = pd.to_numeric(
        chunk["TransactionID"],
        errors="raise",
    ).astype("int64")

    chunk["TransactionDT"] = pd.to_numeric(
        chunk["TransactionDT"],
        errors="raise",
    ).astype("int64")

    chunk["TransactionAmt"] = pd.to_numeric(
        chunk["TransactionAmt"],
        errors="raise",
    )

    if chunk["TransactionID"].duplicated().any():
        raise ValueError("Duplicate transaction identifiers.")

    if (chunk["TransactionDT"] < 0).any():
        raise ValueError("Invalid transaction timestamps.")

    if (chunk["TransactionAmt"] < 0).any():
        raise ValueError("Invalid transaction amounts.")

    for column in ("P_emaildomain", "R_emaildomain"):
        chunk[column] = (
            chunk[column]
            .astype("string")
            .str.strip()
            .str.lower()
        )

        chunk[column] = chunk[column].replace(
            {"": pd.NA, "nan": pd.NA}
        )

    return chunk


def process_chunk(conn, chunk, run_id, source_split):
    chunk = validate_chunk(chunk)

    chunk["instrument_hash"] = chunk.apply(
        generate_instrument_hash,
        axis=1,
    )

    instruments = {}

    for _, row in chunk.iterrows():
        instrument_hash = row["instrument_hash"]

        instruments[instrument_hash] = {
            f"card{i}": clean_value(row[f"card{i}"])
            for i in range(1, 7)
        }

    instrument_rows = [
        (instrument_hash, Json(attributes))
        for instrument_hash, attributes in instruments.items()
    ]

    with conn.cursor() as cursor:

        execute_values(
            cursor,
            """
            INSERT INTO cp.payment_instruments (
                instrument_key_hash,
                card_attributes
            )
            VALUES %s
            ON CONFLICT (instrument_key_hash) DO NOTHING;
            """,
            instrument_rows,
        )

        hashes = list(instruments.keys())

        cursor.execute(
            """
            SELECT
                instrument_key_hash,
                payment_instrument_id
            FROM cp.payment_instruments
            WHERE instrument_key_hash = ANY(%s);
            """,
            (hashes,),
        )

        instrument_ids = dict(cursor.fetchall())

        if len(instrument_ids) != len(hashes):
            raise RuntimeError("Instrument registration incomplete.")

        transaction_rows = []

        for _, row in chunk.iterrows():
            transaction_rows.append((
                int(row["TransactionID"]),
                int(row["TransactionDT"]),
                Decimal(str(row["TransactionAmt"])),
                clean_value(row["ProductCD"]),
                instrument_ids[row["instrument_hash"]],
                clean_value(row["addr1"]),
                clean_value(row["addr2"]),
                clean_value(row["P_emaildomain"]),
                clean_value(row["R_emaildomain"]),
                source_split,
                run_id,
            ))

        inserted = execute_values(
            cursor,
            """
            INSERT INTO cp.transactions (
                transaction_id,
                transaction_dt,
                transaction_amount,
                product_cd,
                payment_instrument_id,
                addr1,
                addr2,
                p_emaildomain,
                r_emaildomain,
                source_split,
                ingestion_run_id
            )
            VALUES %s
            ON CONFLICT (transaction_id) DO NOTHING
            RETURNING transaction_id;
            """,
            transaction_rows,
            fetch=True,
        )

    conn.commit()

    return len(inserted)


def update_pipeline_run(
    conn,
    run_id,
    rows_read,
    rows_loaded,
    status,
):
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE cp.pipeline_runs
            SET
                rows_read = %s,
                rows_loaded = %s,
                status = %s,
                finished_at = CURRENT_TIMESTAMP,
                error_summary = NULL
            WHERE run_id = %s;
            """,
            (
                rows_read,
                rows_loaded,
                status,
                run_id,
            ),
        )

    conn.commit()


def mark_pipeline_failed(
    conn,
    run_id,
    rows_read,
    rows_loaded,
):
    conn.rollback()

    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE cp.pipeline_runs
            SET
                rows_read = %s,
                rows_loaded = %s,
                status = 'failed',
                error_summary = 'Ingestion failed. See application execution context.',
                finished_at = CURRENT_TIMESTAMP
            WHERE run_id = %s;
            """,
            (
                rows_read,
                rows_loaded,
                run_id,
            ),
        )

    conn.commit()


def ingest_split(conn, source_split):
    csv_path = DATA_DIR / f"{source_split}_transaction.csv"

    if not csv_path.exists():
        raise FileNotFoundError("Source file unavailable.")

    run_id = create_pipeline_run(
        conn,
        csv_path,
        source_split,
    )

    rows_read = 0
    rows_loaded = 0

    try:
        for chunk in pd.read_csv(
            csv_path,
            chunksize=CHUNK_SIZE,
            low_memory=False,
        ):
            rows_read += len(chunk)

            loaded = process_chunk(
                conn,
                chunk,
                run_id,
                source_split,
            )

            rows_loaded += loaded

            print(
                f"{source_split.upper()} | "
                f"Read: {rows_read:,} | "
                f"Loaded: {rows_loaded:,}"
            )

        update_pipeline_run(
            conn,
            run_id,
            rows_read,
            rows_loaded,
            "success",
        )

        print(
            f"{source_split.upper()} ingestion completed | "
            f"New transactions: {rows_loaded:,}"
        )

    except Exception:
        mark_pipeline_failed(
            conn,
            run_id,
            rows_read,
            rows_loaded,
        )
        raise


def main():
    parser = argparse.ArgumentParser(
        description="Load transaction datasets into PostgreSQL."
    )

    parser.add_argument(
        "--source-split",
        choices=["train", "test", "all"],
        required=True,
    )

    args = parser.parse_args()

    conn = None

    try:
        conn = get_connection()

        splits = (
            ["train", "test"]
            if args.source_split == "all"
            else [args.source_split]
        )

        for split in splits:
            ingest_split(conn, split)

        print("Transaction ingestion completed successfully.")
        return 0

    except Exception:
        if conn is not None:
            conn.rollback()

        print(
            "Ingestion stopped. Check cp.pipeline_runs for execution status."
        )
        return 1

    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    sys.exit(main())

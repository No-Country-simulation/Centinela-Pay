
import os
import json
import hmac
import hashlib
from pathlib import Path
from decimal import Decimal

import pandas as pd
import psycopg2

from dotenv import load_dotenv
from psycopg2.extras import execute_values, Json


load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
CSV_PATH = BASE_DIR / "data" / "raw" / "train_transaction.csv"

CHUNK_SIZE = 10_000
SOURCE_SPLIT = "train"

HMAC_KEY = os.environ["INSTRUMENT_HMAC_KEY"].encode()


def get_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def file_sha256(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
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

    # No agrupar todos los registros sin información de tarjeta
    # bajo un mismo instrumento.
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


def create_pipeline_run(conn):
    cursor = conn.cursor()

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
            CSV_PATH.name,
            SOURCE_SPLIT,
            file_sha256(CSV_PATH),
            CSV_PATH.stat().st_size,
        ),
    )

    run_id = cursor.fetchone()[0]
    conn.commit()

    return run_id


def process_chunk(conn, chunk, run_id):
    cursor = conn.cursor()

    required_columns = [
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

    missing = set(required_columns) - set(chunk.columns)

    if missing:
        raise ValueError(f"Missing CSV columns: {sorted(missing)}")

    chunk = chunk.copy()

    # Validaciones mínimas
    chunk["TransactionID"] = pd.to_numeric(
        chunk["TransactionID"], errors="raise"
    ).astype("int64")

    chunk["TransactionDT"] = pd.to_numeric(
        chunk["TransactionDT"], errors="raise"
    ).astype("int64")

    chunk["TransactionAmt"] = pd.to_numeric(
        chunk["TransactionAmt"], errors="raise"
    )

    if chunk["TransactionID"].duplicated().any():
        raise ValueError("Duplicate TransactionID inside batch")

    if (chunk["TransactionDT"] < 0).any():
        raise ValueError("Negative TransactionDT found")

    if (chunk["TransactionAmt"] < 0).any():
        raise ValueError("Negative TransactionAmt found")

    # Normalizar dominios
    for column in ["P_emaildomain", "R_emaildomain"]:
        chunk[column] = (
            chunk[column]
            .astype("string")
            .str.strip()
            .str.lower()
        )
        chunk[column] = chunk[column].replace(
            {"": pd.NA, "nan": pd.NA}
        )

    # Identificar instrumentos
    chunk["instrument_hash"] = chunk.apply(
        generate_instrument_hash, axis=1
    )

    instruments = {}

    for _, row in chunk.iterrows():
        instrument_hash = row["instrument_hash"]

        instruments[instrument_hash] = {
            f"card{i}": clean_value(row[f"card{i}"])
            for i in range(1, 7)
        }

    instrument_rows = [
        (key, Json(attributes))
        for key, attributes in instruments.items()
    ]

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

    # Obtener IDs, incluyendo instrumentos ya existentes
    hashes = list(instruments.keys())

    cursor.execute(
        """
        SELECT instrument_key_hash, payment_instrument_id
        FROM cp.payment_instruments
        WHERE instrument_key_hash = ANY(%s);
        """,
        (hashes,),
    )

    instrument_ids = dict(cursor.fetchall())

    # Preparar transacciones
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
            SOURCE_SPLIT,
            run_id,
        ))

    execute_values(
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
        ON CONFLICT (transaction_id) DO NOTHING;
        """,
        transaction_rows,
    )

    loaded = cursor.rowcount

    conn.commit()

    return loaded


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(CSV_PATH)

    conn = get_connection()
    run_id = None

    rows_read = 0
    rows_loaded = 0

    try:
        run_id = create_pipeline_run(conn)

        for chunk in pd.read_csv(
            CSV_PATH,
            chunksize=CHUNK_SIZE,
        ):
            rows_read += len(chunk)

            loaded = process_chunk(
                conn,
                chunk,
                run_id,
            )

            rows_loaded += loaded

            print(
                f"Read: {rows_read:,} | "
                f"Loaded: {rows_loaded:,}"
            )

        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE cp.pipeline_runs
            SET
                rows_read = %s,
                rows_loaded = %s,
                status = 'success',
                finished_at = CURRENT_TIMESTAMP
            WHERE run_id = %s;
            """,
            (rows_read, rows_loaded, run_id),
        )

        conn.commit()

        print("Ingestion completed successfully.")

    except Exception as error:
        conn.rollback()

        if run_id is not None:
            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE cp.pipeline_runs
                SET
                    rows_read = %s,
                    rows_loaded = %s,
                    status = 'failed',
                    error_summary = %s,
                    finished_at = CURRENT_TIMESTAMP
                WHERE run_id = %s;
                """,
                (
                    rows_read,
                    rows_loaded,
                    str(error)[:2000],
                    run_id,
                ),
            )

            conn.commit()

        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()

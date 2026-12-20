import os
from pathlib import Path

import pandas as pd
import psycopg2

from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
CSV_PATH = BASE_DIR / "data" / "raw" / "train_identity.csv"

CHUNK_SIZE = 10_000


def get_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(CSV_PATH)

    conn = get_connection()
    cursor = conn.cursor()

    total = 0
    matched = 0
    missing_ids = []

    try:
        for chunk in pd.read_csv(
            CSV_PATH,
            chunksize=CHUNK_SIZE,
        ):
            transaction_ids = (
                chunk["TransactionID"]
                .astype("int64")
                .tolist()
            )

            cursor.execute(
                """
                SELECT transaction_id
                FROM cp.transactions
                WHERE transaction_id = ANY(%s);
                """,
                (transaction_ids,),
            )

            existing_ids = {
                row[0] for row in cursor.fetchall()
            }

            total += len(transaction_ids)
            matched += len(existing_ids)

            missing_ids.extend(
                transaction_id
                for transaction_id in transaction_ids
                if transaction_id not in existing_ids
            )

        print(f"Identity records: {total:,}")
        print(f"Matching transactions: {matched:,}")
        print(f"Missing transactions: {len(missing_ids):,}")

        if missing_ids:
            print("First missing IDs:", missing_ids[:20])

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    main()
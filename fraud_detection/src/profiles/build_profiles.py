
import argparse
import hashlib
import hmac
import json
import os
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from psycopg2 import sql
from psycopg2.extras import Json, execute_values

from src.database import get_connection


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"

CHUNK_SIZE = 10_000
INSERT_BATCH_SIZE = 1_000

CARD_COLUMNS = [f"card{i}" for i in range(1, 7)]

REQUIRED_TRANSACTION_COLUMNS = [
    "TransactionID",
    "TransactionDT",
    "TransactionAmt",
    *CARD_COLUMNS,
]

OPTIONAL_TRANSACTION_COLUMNS = [
    "addr1",
    "addr2",
    "P_emaildomain",
    "R_emaildomain",
]

load_dotenv(BASE_DIR / ".env")

HMAC_KEY = os.getenv("INSTRUMENT_HMAC_KEY")

if not HMAC_KEY:
    raise ValueError("INSTRUMENT_HMAC_KEY is not configured.")

HMAC_KEY = HMAC_KEY.encode("utf-8")


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Build payment instrument profiles from transaction and identity CSV files."
    )

    parser.add_argument(
        "--source-split",
        choices=["train", "test"],
        default="train",
        help="Dataset split used to build profiles.",
    )

    parser.add_argument(
        "--transactions-file",
        type=Path,
        default=None,
        help="Optional transaction CSV path.",
    )

    parser.add_argument(
        "--identity-file",
        type=Path,
        default=None,
        help="Optional identity CSV path.",
    )

    return parser.parse_args()


def clean_value(value):
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    return value


def generate_instrument_hash(row):
    card_attributes = {
        column: clean_value(row.get(column))
        for column in CARD_COLUMNS
    }

    if all(value is None for value in card_attributes.values()):
        hash_payload = {
            "unknown_transaction": int(row["TransactionID"])
        }
    else:
        hash_payload = card_attributes

    canonical_data = json.dumps(
        hash_payload,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )

    instrument_hash = hmac.new(
        HMAC_KEY,
        canonical_data.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return instrument_hash, card_attributes


def migrate_profile_schema(conn):
    """
    Add source_split and migrate the profile primary key.

    Existing profiles are preserved and assigned to train.
    """

    print("Checking payment instrument profile schema...")

    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT EXISTS (
                SELECT 1
                FROM information_schema.columns
                WHERE table_schema = 'cp'
                  AND table_name = 'payment_instrument_profiles'
                  AND column_name = 'source_split'
            )
            """
        )

        source_split_exists = cursor.fetchone()[0]

        if not source_split_exists:
            cursor.execute(
                """
                ALTER TABLE cp.payment_instrument_profiles
                ADD COLUMN source_split VARCHAR(10)
                NOT NULL DEFAULT 'train'
                """
            )

            print("Added source_split column.")

        cursor.execute(
            """
            SELECT conname
            FROM pg_constraint
            WHERE conrelid = 'cp.payment_instrument_profiles'::regclass
              AND contype = 'c'
              AND conname = 'payment_instrument_profiles_source_split_check'
            """
        )

        if cursor.fetchone() is None:
            cursor.execute(
                """
                ALTER TABLE cp.payment_instrument_profiles
                ADD CONSTRAINT payment_instrument_profiles_source_split_check
                CHECK (source_split IN ('train', 'test'))
                """
            )

            print("Added source_split constraint.")

        cursor.execute(
            """
            SELECT
                array_agg(attribute.attname ORDER BY key_column.ordinality)
            FROM pg_constraint constraint_data
            JOIN LATERAL unnest(constraint_data.conkey)
                WITH ORDINALITY AS key_column(attnum, ordinality)
                ON TRUE
            JOIN pg_attribute attribute
                ON attribute.attrelid = constraint_data.conrelid
               AND attribute.attnum = key_column.attnum
            WHERE constraint_data.conrelid =
                'cp.payment_instrument_profiles'::regclass
              AND constraint_data.contype = 'p'
            """
        )

        current_primary_key = cursor.fetchone()[0]

        expected_primary_key = [
            "payment_instrument_id",
            "source_split",
        ]

        if current_primary_key != expected_primary_key:
            cursor.execute(
                """
                SELECT conname
                FROM pg_constraint
                WHERE conrelid =
                    'cp.payment_instrument_profiles'::regclass
                  AND contype = 'p'
                """
            )

            primary_key = cursor.fetchone()

            if primary_key:
                cursor.execute(
                    sql.SQL(
                        "ALTER TABLE cp.payment_instrument_profiles "
                        "DROP CONSTRAINT {}"
                    ).format(sql.Identifier(primary_key[0]))
                )

            cursor.execute(
                """
                ALTER TABLE cp.payment_instrument_profiles
                ADD CONSTRAINT payment_instrument_profiles_pkey
                PRIMARY KEY (payment_instrument_id, source_split)
                """
            )

            print("Updated profile primary key.")

    conn.commit()

    print("Profile schema is ready.")


def validate_transaction_file(csv_path):
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Transaction file not found: {csv_path}"
        )

    columns = set(
        pd.read_csv(csv_path, nrows=0).columns
    )

    missing_columns = (
        set(REQUIRED_TRANSACTION_COLUMNS) - columns
    )

    if missing_columns:
        raise ValueError(
            f"Missing required transaction columns: "
            f"{sorted(missing_columns)}"
        )

    selected_columns = REQUIRED_TRANSACTION_COLUMNS + [
        column
        for column in OPTIONAL_TRANSACTION_COLUMNS
        if column in columns
    ]

    return selected_columns


def load_identity_lookup(identity_path):
    identity_lookup = {}

    if not identity_path.exists():
        print(
            "Identity file not found. Device information will be omitted."
        )
        return identity_lookup

    identity_columns = set(
        pd.read_csv(identity_path, nrows=0).columns
    )

    required_columns = {
        "TransactionID",
        "DeviceType",
        "DeviceInfo",
    }

    missing_columns = required_columns - identity_columns

    if missing_columns:
        raise ValueError(
            f"Missing identity columns: {sorted(missing_columns)}"
        )

    identity_df = pd.read_csv(
        identity_path,
        usecols=[
            "TransactionID",
            "DeviceType",
            "DeviceInfo",
        ],
        low_memory=False,
    )

    if identity_df["TransactionID"].isna().any():
        raise ValueError(
            "Null TransactionID found in identity file."
        )

    if identity_df["TransactionID"].duplicated().any():
        raise ValueError(
            "Duplicate TransactionID found in identity file."
        )

    for row in identity_df.itertuples(index=False):
        identity_lookup[int(row.TransactionID)] = (
            clean_value(row.DeviceType),
            clean_value(row.DeviceInfo),
        )

    print(
        f"Identity records loaded: {len(identity_lookup):,}"
    )

    return identity_lookup


def register_and_resolve_instruments(conn, rows, hashes):
    instrument_records = {}

    for row, instrument_hash in zip(rows, hashes):
        if instrument_hash not in instrument_records:
            card_attributes = {
                column: clean_value(row.get(column))
                for column in CARD_COLUMNS
            }

            instrument_records[instrument_hash] = (
                instrument_hash,
                Json(card_attributes),
            )

    records = list(instrument_records.values())

    with conn.cursor() as cursor:
        for start in range(0, len(records), INSERT_BATCH_SIZE):
            batch = records[
                start:start + INSERT_BATCH_SIZE
            ]

            execute_values(
                cursor,
                """
                INSERT INTO cp.payment_instruments (
                    instrument_key_hash,
                    card_attributes
                )
                VALUES %s
                ON CONFLICT (instrument_key_hash)
                DO NOTHING
                """,
                batch,
                page_size=INSERT_BATCH_SIZE,
            )

        cursor.execute(
            """
            SELECT
                instrument_key_hash,
                payment_instrument_id
            FROM cp.payment_instruments
            WHERE instrument_key_hash = ANY(%s)
            """,
            (list(instrument_records.keys()),),
        )

        instrument_map = dict(cursor.fetchall())

    missing = set(instrument_records) - set(instrument_map)

    if missing:
        raise ValueError(
            f"Could not resolve {len(missing)} payment instruments."
        )

    return instrument_map


def create_aggregate():
    return {
        "amounts": [],
        "transaction_times": [],
        "devices": set(),
        "addresses": set(),
        "email_domains": set(),
        "transaction_count": 0,
        "last_seen": None,
    }


def add_transaction(aggregate, row, identity_lookup):
    transaction_id = int(row["TransactionID"])
    transaction_dt = int(row["TransactionDT"])

    amount = clean_value(row["TransactionAmt"])

    if amount is None:
        raise ValueError(
            f"Null TransactionAmt for transaction {transaction_id}."
        )

    amount = float(amount)

    if amount < 0:
        raise ValueError(
            f"Negative TransactionAmt for transaction {transaction_id}."
        )

    if transaction_dt < 0:
        raise ValueError(
            f"Negative TransactionDT for transaction {transaction_id}."
        )

    aggregate["amounts"].append(amount)
    aggregate["transaction_times"].append(transaction_dt)
    aggregate["transaction_count"] += 1

    if (
        aggregate["last_seen"] is None
        or transaction_dt > aggregate["last_seen"]
    ):
        aggregate["last_seen"] = transaction_dt

    device_type, device_info = identity_lookup.get(
        transaction_id,
        (None, None),
    )

    if device_type is not None or device_info is not None:
        aggregate["devices"].add(
            (device_type, device_info)
        )

    addr1 = clean_value(row.get("addr1"))
    addr2 = clean_value(row.get("addr2"))

    if addr1 is not None or addr2 is not None:
        aggregate["addresses"].add((addr1, addr2))

    for column in ("P_emaildomain", "R_emaildomain"):
        domain = clean_value(row.get(column))

        if domain is not None:
            domain = str(domain).strip().lower()

            if domain:
                aggregate["email_domains"].add(domain)


def calculate_frequency_stats(transaction_times):
    ordered_times = sorted(transaction_times)

    intervals = [
        ordered_times[index] - ordered_times[index - 1]
        for index in range(1, len(ordered_times))
    ]

    if not intervals:
        return {
            "interval_count": 0,
            "mean_interarrival_seconds": None,
            "median_interarrival_seconds": None,
            "max_interarrival_seconds": None,
        }

    return {
        "interval_count": len(intervals),
        "mean_interarrival_seconds": statistics.mean(intervals),
        "median_interarrival_seconds": statistics.median(intervals),
        "max_interarrival_seconds": max(intervals),
    }


def calculate_profile(payment_instrument_id, source_split, aggregate):
    amounts = aggregate["amounts"]

    amount_mean = statistics.mean(amounts)
    amount_median = statistics.median(amounts)

    amount_stddev = (
        statistics.stdev(amounts)
        if len(amounts) > 1
        else None
    )

    amount_mad = statistics.median(
        abs(amount - amount_median)
        for amount in amounts
    )

    devices = [
        {
            "device_type": device_type,
            "device_info": device_info,
        }
        for device_type, device_info in sorted(
            aggregate["devices"],
            key=repr,
        )
    ]

    addresses = [
        {
            "addr1": addr1,
            "addr2": addr2,
        }
        for addr1, addr2 in sorted(
            aggregate["addresses"],
            key=repr,
        )
    ]

    return (
        payment_instrument_id,
        source_split,
        aggregate["transaction_count"],
        amount_mean,
        amount_stddev,
        amount_median,
        amount_mad,
        Json(
            calculate_frequency_stats(
                aggregate["transaction_times"]
            )
        ),
        Json(devices),
        Json(addresses),
        Json(sorted(aggregate["email_domains"])),
        aggregate["last_seen"],
    )


def build_aggregates(
    conn,
    csv_path,
    selected_columns,
    identity_lookup,
):
    aggregates = defaultdict(create_aggregate)

    total_read = 0

    print("\nProcessing transaction CSV...")

    for chunk in pd.read_csv(
        csv_path,
        usecols=selected_columns,
        chunksize=CHUNK_SIZE,
        low_memory=False,
    ):
        if chunk["TransactionID"].isna().any():
            raise ValueError(
                "Null TransactionID found in transaction CSV."
            )

        if chunk["TransactionDT"].isna().any():
            raise ValueError(
                "Null TransactionDT found in transaction CSV."
            )

        rows = chunk.to_dict(orient="records")

        hashes = [
            generate_instrument_hash(row)[0]
            for row in rows
        ]

        instrument_map = register_and_resolve_instruments(
            conn,
            rows,
            hashes,
        )

        for row, instrument_hash in zip(rows, hashes):
            payment_instrument_id = instrument_map[instrument_hash]

            add_transaction(
                aggregates[payment_instrument_id],
                row,
                identity_lookup,
            )

        conn.commit()

        total_read += len(chunk)

        print(
            f"Rows processed: {total_read:,} | "
            f"Unique profiles: {len(aggregates):,}",
            flush=True,
        )

    return aggregates, total_read


def save_profiles(conn, aggregates, source_split):
    records = [
        calculate_profile(
            payment_instrument_id,
            source_split,
            aggregate,
        )
        for payment_instrument_id, aggregate
        in aggregates.items()
    ]

    total_saved = 0

    print("\nSaving profiles...")

    with conn.cursor() as cursor:
        for start in range(0, len(records), INSERT_BATCH_SIZE):
            batch = records[
                start:start + INSERT_BATCH_SIZE
            ]

            execute_values(
                cursor,
                """
                INSERT INTO cp.payment_instrument_profiles (
                    payment_instrument_id,
                    source_split,
                    transaction_count,
                    amount_mean,
                    amount_stddev,
                    amount_median,
                    amount_mad,
                    frequency_stats,
                    known_devices,
                    known_addresses,
                    known_email_domains,
                    last_seen_transaction_dt
                )
                VALUES %s
                ON CONFLICT (payment_instrument_id, source_split)
                DO UPDATE SET
                    transaction_count = EXCLUDED.transaction_count,
                    amount_mean = EXCLUDED.amount_mean,
                    amount_stddev = EXCLUDED.amount_stddev,
                    amount_median = EXCLUDED.amount_median,
                    amount_mad = EXCLUDED.amount_mad,
                    frequency_stats = EXCLUDED.frequency_stats,
                    known_devices = EXCLUDED.known_devices,
                    known_addresses = EXCLUDED.known_addresses,
                    known_email_domains = EXCLUDED.known_email_domains,
                    last_seen_transaction_dt =
                        EXCLUDED.last_seen_transaction_dt,
                    profile_version =
                        cp.payment_instrument_profiles.profile_version + 1,
                    updated_at = NOW()
                """,
                batch,
                page_size=INSERT_BATCH_SIZE,
            )

            total_saved += len(batch)

    conn.commit()

    return total_saved


def main():
    args = parse_arguments()

    transactions_path = (
        args.transactions_file
        or DATA_DIR / f"{args.source_split}_transaction.csv"
    ).resolve()

    identity_path = (
        args.identity_file
        or DATA_DIR / f"{args.source_split}_identity.csv"
    ).resolve()

    conn = None

    try:
        selected_columns = validate_transaction_file(
            transactions_path
        )

        identity_lookup = load_identity_lookup(identity_path)

        conn = get_connection()

        # Schema migration is performed automatically.
        migrate_profile_schema(conn)

        aggregates, total_read = build_aggregates(
            conn,
            transactions_path,
            selected_columns,
            identity_lookup,
        )

        total_saved = save_profiles(
            conn,
            aggregates,
            args.source_split,
        )

        print("\nProfile construction completed successfully.")
        print(f"Source split: {args.source_split}")
        print(f"Transaction rows processed: {total_read:,}")
        print(f"Payment instruments: {len(aggregates):,}")
        print(f"Profiles inserted or updated: {total_saved:,}")

    except Exception as error:
        if conn:
            conn.rollback()

        print(
            f"Profile construction failed: {error}",
            file=sys.stderr,
        )
        raise

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    main()

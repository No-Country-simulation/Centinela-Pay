
import os
import sys
import json
import hmac
import hashlib
import argparse
import heapq
from pathlib import Path
from collections import defaultdict, deque

import pandas as pd
from dotenv import load_dotenv
from psycopg2.extras import execute_values

from src.database import get_connection


load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"

CHUNK_SIZE = 10_000
BATCH_SIZE = 5_000
MIN_HISTORY = 5

WINDOW_1D = 86_400
WINDOW_7D = 604_800
WINDOW_30D = 2_592_000

HMAC_KEY = os.environ["INSTRUMENT_HMAC_KEY"].encode()


def clean_value(value):
    if pd.isna(value):
        return None
    return value


def generate_instrument_hash(row):
    card_fields = [
        clean_value(row.get(f"card{i}"))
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
    ).encode()

    return hmac.new(
        HMAC_KEY,
        canonical_data,
        hashlib.sha256,
    ).hexdigest()


def load_instrument_mapping(conn):
    mapping = {}

    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT
                payment_instrument_id,
                instrument_key_hash
            FROM cp.payment_instruments
        """)

        for instrument_id, instrument_hash in cursor.fetchall():
            mapping[instrument_hash.strip()] = instrument_id

    return mapping


def load_identity_lookup(split):
    identity_path = DATA_DIR / f"{split}_identity.csv"

    if not identity_path.exists():
        raise FileNotFoundError("Identity source file not found.")

    identity = {}

    for chunk in pd.read_csv(
        identity_path,
        chunksize=CHUNK_SIZE,
        usecols=lambda column: column in {
            "TransactionID",
            "DeviceType",
            "DeviceInfo",
        },
    ):
        for row in chunk.itertuples(index=False):
            transaction_id = int(row.TransactionID)

            identity[transaction_id] = (
                clean_value(getattr(row, "DeviceType", None)),
                clean_value(getattr(row, "DeviceInfo", None)),
            )

    return identity


def create_state():
    return {
        "transaction_count": 0,
        "amount_count": 0,
        "amount_sum": 0.0,
        "lower": [],
        "upper": [],
        "events_1d": deque(),
        "events_7d": deque(),
        "events_30d": deque(),
        "last_seen": None,
        "devices": set(),
        "addresses": set(),
        "email_domains": set(),
    }


def add_amount(state, amount):
    if amount is None:
        return

    lower = state["lower"]
    upper = state["upper"]

    if not lower or amount <= -lower[0]:
        heapq.heappush(lower, -amount)
    else:
        heapq.heappush(upper, amount)

    if len(lower) > len(upper) + 1:
        heapq.heappush(upper, -heapq.heappop(lower))
    elif len(upper) > len(lower):
        heapq.heappush(lower, -heapq.heappop(upper))

    state["amount_count"] += 1
    state["amount_sum"] += amount


def get_median(state):
    lower = state["lower"]
    upper = state["upper"]

    if not lower:
        return None

    if len(lower) == len(upper):
        return (-lower[0] + upper[0]) / 2

    return float(-lower[0])


def get_device(row):
    device_type = clean_value(row.get("DeviceType"))
    device_info = clean_value(row.get("DeviceInfo"))

    if device_type is None and device_info is None:
        return None

    return (
        str(device_type) if device_type is not None else None,
        str(device_info) if device_info is not None else None,
    )


def get_address(row):
    addr1 = clean_value(row.get("addr1"))
    addr2 = clean_value(row.get("addr2"))

    if addr1 is None and addr2 is None:
        return None

    return (
        str(addr1) if addr1 is not None else None,
        str(addr2) if addr2 is not None else None,
    )


def get_email_domains(row):
    domains = set()

    for column in ("P_emaildomain", "R_emaildomain"):
        value = clean_value(row.get(column))

        if value is not None:
            domains.add(str(value).strip().lower())

    return domains


def calculate_features(row, state):
    transaction_dt = int(row["TransactionDT"])

    amount = clean_value(row["TransactionAmt"])
    amount = float(amount) if amount is not None else None

    events_1d = state["events_1d"]
    events_7d = state["events_7d"]
    events_30d = state["events_30d"]

    while events_1d and transaction_dt - events_1d[0] > WINDOW_1D:
        events_1d.popleft()

    while events_7d and transaction_dt - events_7d[0] > WINDOW_7D:
        events_7d.popleft()

    while events_30d and transaction_dt - events_30d[0] > WINDOW_30D:
        events_30d.popleft()

    amount_deviation = None
    amount_to_median_ratio = None

    if amount is not None and state["amount_count"] > 0:
        historical_mean = (
            state["amount_sum"] / state["amount_count"]
        )

        amount_deviation = abs(amount - historical_mean)

        historical_median = get_median(state)

        if historical_median is not None and historical_median > 0:
            amount_to_median_ratio = amount / historical_median

    device = get_device(row)
    address = get_address(row)
    domains = get_email_domains(row)

    is_new_device = (
        None if device is None
        else device not in state["devices"]
    )

    is_new_address = (
        None if address is None
        else address not in state["addresses"]
    )

    is_new_email_domain = (
        None if not domains
        else not bool(domains & state["email_domains"])
    )

    feature_quality = {
        "historical_transaction_count": state["transaction_count"],
        "historical_amount_count": state["amount_count"],
        "has_sufficient_history": (
            state["transaction_count"] >= MIN_HISTORY
        ),
        "device_available": device is not None,
        "address_available": address is not None,
        "email_domain_available": bool(domains),
        "amount_available": amount is not None,
    }

    return {
        "transaction_id": int(row["TransactionID"]),
        "profile_version": 1,
        "profile_as_of_dt": state["last_seen"],
        "amount_deviation": amount_deviation,
        "amount_to_median_ratio": amount_to_median_ratio,
        "count_1d": len(events_1d),
        "count_7d": len(events_7d),
        "count_30d": len(events_30d),
        "is_new_device": is_new_device,
        "is_new_address": is_new_address,
        "is_new_email_domain": is_new_email_domain,
        "feature_quality": json.dumps(feature_quality),
    }


def update_state(row, state):
    transaction_dt = int(row["TransactionDT"])

    amount = clean_value(row["TransactionAmt"])

    if amount is not None:
        add_amount(state, float(amount))

    state["events_1d"].append(transaction_dt)
    state["events_7d"].append(transaction_dt)
    state["events_30d"].append(transaction_dt)

    state["last_seen"] = transaction_dt
    state["transaction_count"] += 1

    device = get_device(row)
    address = get_address(row)
    domains = get_email_domains(row)

    if device is not None:
        state["devices"].add(device)

    if address is not None:
        state["addresses"].add(address)

    state["email_domains"].update(domains)


def insert_features(conn, rows):
    if not rows:
        return

    values = [
        (
            row["transaction_id"],
            row["profile_version"],
            row["profile_as_of_dt"],
            row["amount_deviation"],
            row["amount_to_median_ratio"],
            row["count_1d"],
            row["count_7d"],
            row["count_30d"],
            row["is_new_device"],
            row["is_new_address"],
            row["is_new_email_domain"],
            row["feature_quality"],
        )
        for row in rows
    ]

    query = """
        INSERT INTO cp.transaction_features (
            transaction_id,
            profile_version,
            profile_as_of_dt,
            amount_deviation,
            amount_to_median_ratio,
            count_1d,
            count_7d,
            count_30d,
            is_new_device,
            is_new_address,
            is_new_email_domain,
            feature_quality
        )
        VALUES %s
        ON CONFLICT (transaction_id)
        DO UPDATE SET
            profile_version = EXCLUDED.profile_version,
            profile_as_of_dt = EXCLUDED.profile_as_of_dt,
            amount_deviation = EXCLUDED.amount_deviation,
            amount_to_median_ratio = EXCLUDED.amount_to_median_ratio,
            count_1d = EXCLUDED.count_1d,
            count_7d = EXCLUDED.count_7d,
            count_30d = EXCLUDED.count_30d,
            is_new_device = EXCLUDED.is_new_device,
            is_new_address = EXCLUDED.is_new_address,
            is_new_email_domain = EXCLUDED.is_new_email_domain,
            feature_quality = EXCLUDED.feature_quality,
            calculated_at = CURRENT_TIMESTAMP
    """

    template = """(
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb
    )"""

    with conn.cursor() as cursor:
        execute_values(
            cursor,
            query,
            values,
            template=template,
            page_size=BATCH_SIZE,
        )


def prepare_chunk(chunk, identity_lookup):
    required_columns = {
        "TransactionID",
        "TransactionDT",
        "TransactionAmt",
    }

    missing = required_columns - set(chunk.columns)

    if missing:
        raise ValueError("Invalid transaction CSV structure.")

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
        errors="coerce",
    )

    if (chunk["TransactionDT"] < 0).any():
        raise ValueError("Invalid transaction timestamp.")

    chunk["DeviceType"] = chunk["TransactionID"].map(
        lambda transaction_id: identity_lookup.get(
            int(transaction_id), (None, None)
        )[0]
    )

    chunk["DeviceInfo"] = chunk["TransactionID"].map(
        lambda transaction_id: identity_lookup.get(
            int(transaction_id), (None, None)
        )[1]
    )

    chunk["instrument_hash"] = chunk.apply(
        generate_instrument_hash,
        axis=1,
    )

    chunk.sort_values(
        ["TransactionDT", "TransactionID"],
        inplace=True,
        kind="mergesort",
    )

    return chunk


def process_timestamp_group(
    conn,
    group,
    instrument_mapping,
    states,
    pending_features,
):
    prepared = []

    # Calculate every feature before updating any state.
    for _, row in group.iterrows():
        instrument_id = instrument_mapping.get(
            row["instrument_hash"]
        )

        if instrument_id is None:
            raise ValueError("Payment instrument mapping is incomplete.")

        state = states[instrument_id]

        feature = calculate_features(row, state)

        prepared.append((row, instrument_id, feature))

    # Update state after the complete timestamp group is evaluated.
    for row, instrument_id, feature in prepared:
        update_state(row, states[instrument_id])
        pending_features.append(feature)

    if len(pending_features) >= BATCH_SIZE:
        insert_features(conn, pending_features)
        conn.commit()
        pending_features.clear()


def process_chunk(
    conn,
    chunk,
    instrument_mapping,
    states,
    pending_features,
    pending_group,
):
    combined = chunk

    if pending_group is not None and not pending_group.empty:
        combined = pd.concat(
            [pending_group, chunk],
            ignore_index=True,
        )

    combined.sort_values(
        ["TransactionDT", "TransactionID"],
        inplace=True,
        kind="mergesort",
    )

    last_timestamp = combined["TransactionDT"].iloc[-1]

    ready = combined[
        combined["TransactionDT"] < last_timestamp
    ]

    remaining = combined[
        combined["TransactionDT"] == last_timestamp
    ].copy()

    for _, group in ready.groupby(
        "TransactionDT",
        sort=True,
    ):
        process_timestamp_group(
            conn,
            group,
            instrument_mapping,
            states,
            pending_features,
        )

    return remaining


def process_split(
    conn,
    split,
    instrument_mapping,
    states,
):
    transaction_path = DATA_DIR / f"{split}_transaction.csv"

    if not transaction_path.exists():
        raise FileNotFoundError("Transaction source file not found.")

    identity_lookup = load_identity_lookup(split)

    print(f"{split.upper()}: identity records loaded.")

    pending_group = None
    pending_features = []
    rows_read = 0
    previous_timestamp = None

    for chunk in pd.read_csv(
        transaction_path,
        chunksize=CHUNK_SIZE,
        low_memory=False,
    ):
        chunk = prepare_chunk(chunk, identity_lookup)

        if chunk.empty:
            continue

        chunk_min = int(chunk["TransactionDT"].min())

        if (
            previous_timestamp is not None
            and chunk_min < previous_timestamp
        ):
            raise ValueError(
                "Transaction CSV is not globally chronological."
            )

        previous_timestamp = int(chunk["TransactionDT"].max())

        rows_read += len(chunk)

        pending_group = process_chunk(
            conn,
            chunk,
            instrument_mapping,
            states,
            pending_features,
            pending_group,
        )

        if rows_read % 50000 < CHUNK_SIZE:
            print(
                f"{split.upper()}: processed "
                f"{rows_read:,} input rows."
            )

    if pending_group is not None and not pending_group.empty:
        process_timestamp_group(
            conn,
            pending_group,
            instrument_mapping,
            states,
            pending_features,
        )

    if pending_features:
        insert_features(conn, pending_features)
        conn.commit()
        pending_features.clear()

    print(
        f"{split.upper()}: completed {rows_read:,} transactions."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Build chronological transaction features."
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

        instrument_mapping = load_instrument_mapping(conn)

        if not instrument_mapping:
            raise ValueError("No payment instruments are available.")

        states = defaultdict(create_state)

        if args.source_split in ("train", "all"):
            process_split(
                conn,
                "train",
                instrument_mapping,
                states,
            )

        if args.source_split in ("test", "all"):
            # TEST starts with the complete TRAIN history.
            if args.source_split == "test":
                raise ValueError(
                    "TEST requires TRAIN history. Run with --source-split all."
                )

            process_split(
                conn,
                "test",
                instrument_mapping,
                states,
            )

        print("Feature engineering completed successfully.")
        return 0

    except Exception:
        if conn is not None:
            conn.rollback()

        print(
            "Feature engineering stopped. "
            "No detailed error output was written to the console."
        )
        return 1

    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    sys.exit(main())

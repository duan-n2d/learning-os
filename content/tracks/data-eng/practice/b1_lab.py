"""Bậc 1: strict records, immutable-key ingestion, and bounded local HTTP reads.

Python 3.11+, standard library only. Fixtures are authored synthetic data.
"""
from __future__ import annotations

from datetime import datetime, timezone
from contextlib import closing
from decimal import Decimal
from pathlib import Path
import hashlib
import json
import re
import sqlite3
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
FIELDS = {"order_id", "customer_id", "event_time", "amount", "status"}


class ContractError(ValueError):
    pass


def normalize(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ContractError("invalid_record")
    if FIELDS - record.keys():
        raise ContractError("missing_field")
    if record.keys() - FIELDS:
        raise ContractError("unexpected_field")
    for name in ["order_id", "customer_id"]:
        value = record[name]
        if not isinstance(value, str) or not value or value != value.strip():
            raise ContractError("invalid_identifier")
    amount = record["amount"]
    if not isinstance(amount, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", amount) or len(amount) > 15:
        raise ContractError("invalid_amount")
    status = record["status"]
    if not isinstance(status, str) or status not in {"paid", "pending", "refunded"}:
        raise ContractError("invalid_status")
    try:
        stamp = record["event_time"]
        if not isinstance(stamp, str):
            raise ValueError()
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.microsecond:
            raise ValueError()
        utc = parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    except (ValueError, TypeError, OverflowError):
        raise ContractError("invalid_time") from None
    return {"order_id": record["order_id"], "customer_id": record["customer_id"],
            "event_time": utc, "amount_cents": int(Decimal(amount) * 100), "status": status}


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE orders(order_id TEXT PRIMARY KEY NOT NULL, customer_id TEXT NOT NULL,
          event_time TEXT NOT NULL, amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
          status TEXT NOT NULL, content_hash TEXT NOT NULL);
        CREATE TABLE checkpoints(batch_id TEXT PRIMARY KEY, received INTEGER NOT NULL);
        CREATE TABLE touchpoints(customer_id TEXT, channel TEXT);
        INSERT INTO touchpoints VALUES ('C001','email'), ('C001','web'), ('C002','web');
        CREATE TABLE blocked_customers(customer_id TEXT);
        INSERT INTO blocked_customers VALUES ('C002'), (NULL);
    """)
    return db


def load_batch(db: sqlite3.Connection, records: list, batch_id="fixture-v1", fail_after=None) -> dict:
    result = {"received": len(records), "inserted": 0, "duplicates": 0, "rejected": []}
    db.execute("BEGIN")
    try:
        for index, raw in enumerate(records, 1):
            try:
                row = normalize(raw)
                digest = hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                existing = db.execute("SELECT content_hash FROM orders WHERE order_id=?", (row["order_id"],)).fetchone()
                if existing:
                    if existing[0] != digest:
                        raise ContractError("conflicting_id")
                    result["duplicates"] += 1
                else:
                    db.execute("INSERT INTO orders VALUES(?,?,?,?,?,?)", (*row.values(), digest))
                    result["inserted"] += 1
                    if fail_after == result["inserted"]:
                        raise RuntimeError("injected failure before commit")
            except ContractError as error:
                result["rejected"].append({"row": index, "code": str(error)})
        db.execute("INSERT INTO checkpoints VALUES(?,?) ON CONFLICT(batch_id) DO UPDATE SET received=excluded.received", (batch_id, len(records)))
        db.execute("COMMIT")
        return result
    except BaseException:
        db.execute("ROLLBACK")
        raise


def fetch_pages(base_url: str, max_pages=10, attempts=3, max_bytes=65536) -> list:
    """GET-only lab client. Production retry/backoff policy is a separate concern."""
    cursor = None
    seen = set()
    rows = []
    for _ in range(max_pages):
        url = base_url + (("&" if "?" in base_url else "?") + urlencode({"cursor": cursor}) if cursor else "")
        for attempt in range(attempts):
            try:
                with urlopen(url, timeout=2) as response:
                    body = response.read(max_bytes + 1)
                break
            except HTTPError as error:
                error.close()
                # The local fixture uses Retry-After: 0. Never silently ignore a real wait requirement.
                if error.code != 429 or error.headers.get("Retry-After") != "0" or attempt + 1 >= attempts:
                    raise
        else:
            raise RuntimeError("attempt limit")
        if len(body) > max_bytes:
            raise ContractError("response_too_large")
        page = json.loads(body)
        if not isinstance(page, dict) or not isinstance(page.get("items"), list) or "next_cursor" not in page:
            raise ContractError("invalid_page")
        rows.extend(page["items"])
        cursor = page["next_cursor"]
        if cursor is None:
            return rows
        if not isinstance(cursor, str) or not cursor or cursor in seen:
            raise ContractError("invalid_cursor")
        seen.add(cursor)
    raise ContractError("page_limit")


def fixture() -> list:
    return json.loads((HERE / "fixtures/b1-orders.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    with closing(connect()) as connection:
        first = load_batch(connection, fixture())
        second = load_batch(connection, fixture())
        print(json.dumps({"first": first, "second": second,
                          "stored_orders": connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
                          "paid_cents": connection.execute("SELECT SUM(amount_cents) FROM orders WHERE status='paid'").fetchone()[0]}, indent=2))

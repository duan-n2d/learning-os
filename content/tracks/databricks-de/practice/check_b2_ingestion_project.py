"""Local reference fixture for the Professional B2 ingestion project.

This checks file-level replay, raw preservation, provenance and classification
with SQLite. It does not claim Databricks/Auto Loader runtime acceptance.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3


OUT = Path(__file__).resolve().parent / 'runtime-evidence' / 'b2-ingestion-project-local.json'
FIXTURES = Path(__file__).resolve().parent / 'fixtures' / 'b2'


def digest(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def main() -> None:
    # These immutable JSONL files are the handoff artifacts consumed by B3.
    order_paths = sorted((FIXTURES / 'orders').glob('*.jsonl'))
    files = {
        path.relative_to(FIXTURES).as_posix(): load_jsonl(path)
        for path in order_paths
    }
    changes_path = FIXTURES / 'changes' / 'maintenance.jsonl'
    changes = load_jsonl(changes_path)
    assert len(files) == 2 and sum(map(len, files.values())) == 28
    assert len(changes) == 6 and len({event['event_id'] for event in changes}) == 6
    assert all(event['event_version'] > 0 for event in changes)
    assert sum(event['operation'] == 'DELETE' for event in changes) == 1
    maintenance_versions_by_order: dict[str, list[int]] = {}
    for event in changes:
        maintenance_versions_by_order.setdefault(event['order_id'], []).append(event['event_version'])
    has_late_versions = any(values != sorted(values) for values in maintenance_versions_by_order.values())
    assert has_late_versions
    manifest = {
        path: digest({'records': records})
        for path, records in sorted(files.items())
    }
    changes_sha256 = hashlib.sha256(changes_path.read_bytes()).hexdigest()

    db = sqlite3.connect(':memory:')
    db.executescript('''
        CREATE TABLE manifest(path TEXT PRIMARY KEY, checksum TEXT NOT NULL);
        CREATE TABLE raw_orders(path TEXT NOT NULL, record_no INTEGER NOT NULL,
            record_json TEXT NOT NULL, checksum TEXT NOT NULL,
            PRIMARY KEY(path, record_no));
        CREATE TABLE change_events(event_id TEXT PRIMARY KEY, event_json TEXT NOT NULL);
    ''')

    def ingest_once() -> int:
        inserted = 0
        with db:
            for path, records in sorted(files.items()):
                checksum = manifest[path]
                old = db.execute('SELECT checksum FROM manifest WHERE path=?', (path,)).fetchone()
                if old and old[0] != checksum:
                    raise AssertionError(f'Published input changed in place: {path}')
                if old:
                    continue
                db.execute('INSERT INTO manifest VALUES (?, ?)', (path, checksum))
                for record_no, record in enumerate(records, start=1):
                    raw = json.dumps(record, sort_keys=True)
                    db.execute('INSERT INTO raw_orders VALUES (?, ?, ?, ?)',
                               (path, record_no, raw, digest(record)))
                    inserted += 1
        return inserted

    first_inserted = ingest_once()
    second_inserted = ingest_once()
    def ingest_changes_once() -> int:
        inserted = 0
        with db:
            for event in changes:
                cursor = db.execute('INSERT OR IGNORE INTO change_events VALUES (?, ?)',
                                    (event['event_id'], json.dumps(event, sort_keys=True)))
                inserted += cursor.rowcount
        return inserted

    changes_first_inserted = ingest_changes_once()
    changes_replay_inserted = ingest_changes_once()
    raw_rows = db.execute('SELECT path, record_no, record_json FROM raw_orders ORDER BY path, record_no').fetchall()

    business_seen: set[str] = set()
    classes: Counter[str] = Counter()
    provenance_ok = True
    for path, record_no, serialized in raw_rows:
        record = json.loads(serialized)
        provenance_ok &= bool(path) and record_no > 0
        if not isinstance(record.get('customer_id'), str) or not isinstance(record.get('amount_cents'), int):
            classes['invalid'] += 1
        elif record['order_id'] in business_seen:
            classes['duplicate'] += 1
        else:
            business_seen.add(record['order_id'])
            classes['clean'] += 1

    raw_count = len(raw_rows)
    change_count = db.execute('SELECT COUNT(*) FROM change_events').fetchone()[0]
    result = {
        'passed': (first_inserted == 28 and second_inserted == 0 and raw_count == 28
                   and classes == Counter({'clean': 24, 'duplicate': 2, 'invalid': 2})
                   and changes_first_inserted == 6 and changes_replay_inserted == 0
                   and change_count == 6 and provenance_ok
                   and raw_count == sum(classes.values())),
        'scope': 'Synthetic local SQLite reference fixture only; not Databricks, Auto Loader, Delta, cloud storage, permissions or managed runtime acceptance.',
        'source_files': len(files),
        'first_run_inserted': first_inserted,
        'same_manifest_replay_inserted': second_inserted,
        'raw_order_records': raw_count,
        'classification': dict(classes),
        'change_events_preserved': change_count,
        'change_events_first_run_inserted': changes_first_inserted,
        'change_events_replay_inserted': changes_replay_inserted,
        'maintenance_event_ids': [event['event_id'] for event in changes],
        'maintenance_event_has_late_versions': has_late_versions,
        'maintenance_tombstones': sum(event['operation'] == 'DELETE' for event in changes),
        'all_raw_rows_have_file_and_record_position': provenance_ok,
        'reconciliation_passed': raw_count == sum(classes.values()),
        'source_manifest_sha256': manifest,
        'maintenance_file_sha256': changes_sha256,
        'fixture_paths': [path.relative_to(Path(__file__).resolve().parents[1]).as_posix()
                          for path in [*order_paths, changes_path]],
    }
    if not result['passed']:
        raise AssertionError(json.dumps(result, indent=2))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

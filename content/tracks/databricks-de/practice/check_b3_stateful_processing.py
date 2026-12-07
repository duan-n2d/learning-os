"""Replay-safe latest-state projection over the persistent B2 maintenance fixture.

SQLite is only a local reference for event semantics. It does not emulate
Delta MERGE, AUTO CDC, Structured Streaming, or Databricks runtime behavior.
"""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3


HERE = Path(__file__).resolve().parent
FIXTURE = HERE / 'fixtures' / 'b2' / 'changes' / 'maintenance.jsonl'
OUT = HERE / 'runtime-evidence' / 'b3-stateful-processing-local.json'


def main() -> None:
    events = [json.loads(line) for line in FIXTURE.read_text(encoding='utf-8').splitlines() if line]
    assert len(events) == 6
    db = sqlite3.connect(':memory:')
    db.executescript('''
        CREATE TABLE processed_events (
            event_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            event_version INTEGER NOT NULL,
            operation TEXT NOT NULL,
            status TEXT,
            event_time TEXT NOT NULL
        );
        CREATE TABLE current_state (
            order_id TEXT PRIMARY KEY,
            event_version INTEGER NOT NULL,
            status TEXT,
            is_deleted INTEGER NOT NULL CHECK (is_deleted IN (0, 1)),
            last_event_id TEXT NOT NULL
        );
    ''')

    def apply_batch(batch: list[dict]) -> dict[str, int]:
        inserted = applied = stale = 0
        with db:
            for event in batch:
                cursor = db.execute(
                    'INSERT OR IGNORE INTO processed_events VALUES (?, ?, ?, ?, ?, ?)',
                    (event['event_id'], event['order_id'], event['event_version'],
                     event['operation'], event['status'], event['event_time']),
                )
                if cursor.rowcount == 0:
                    stale += 1
                    continue
                inserted += 1
                previous = db.execute(
                    'SELECT event_version FROM current_state WHERE order_id=?',
                    (event['order_id'],),
                ).fetchone()
                if previous and event['event_version'] <= previous[0]:
                    stale += 1
                    continue
                db.execute('''
                    INSERT INTO current_state VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(order_id) DO UPDATE SET
                        event_version=excluded.event_version,
                        status=excluded.status,
                        is_deleted=excluded.is_deleted,
                        last_event_id=excluded.last_event_id
                ''', (event['order_id'], event['event_version'], event['status'],
                      int(event['operation'] == 'DELETE'), event['event_id']))
                applied += 1
        return {'inserted_events': inserted, 'applied_latest_state': applied, 'ignored_or_stale': stale}

    first = apply_batch(events)
    second = apply_batch(events)
    state = {
        row[0]: {'version': row[1], 'status': row[2], 'deleted': bool(row[3]), 'last_event_id': row[4]}
        for row in db.execute('SELECT order_id, event_version, status, is_deleted, last_event_id FROM current_state')
    }
    expected = {
        'O-001': {'version': 2, 'status': 'closed', 'deleted': False, 'last_event_id': 'M-001'},
        'O-002': {'version': 2, 'status': 'closed', 'deleted': False, 'last_event_id': 'M-002'},
        'O-003': {'version': 2, 'status': None, 'deleted': True, 'last_event_id': 'M-004'},
        'O-004': {'version': 1, 'status': 'open', 'deleted': False, 'last_event_id': 'M-005'},
    }
    event_count = db.execute('SELECT COUNT(*) FROM processed_events').fetchone()[0]
    tombstones = db.execute('SELECT COUNT(*) FROM current_state WHERE is_deleted=1').fetchone()[0]
    result = {
        'passed': state == expected and first == {'inserted_events': 6, 'applied_latest_state': 4, 'ignored_or_stale': 2}
                  and second == {'inserted_events': 0, 'applied_latest_state': 0, 'ignored_or_stale': 6}
                  and event_count == 6 and tombstones == 1,
        'scope': 'Synthetic local SQLite event-semantics reference only; not Delta MERGE, AUTO CDC, Structured Streaming, or Databricks runtime acceptance.',
        'input_fixture': 'practice/fixtures/b2/changes/maintenance.jsonl',
        'input_events': len(events),
        'first_batch': first,
        'same_batch_replay': second,
        'stored_event_count': event_count,
        'tombstones_retained': tombstones,
        'expected_latest_state': expected,
        'actual_latest_state': state,
        'late_versions_rejected_by_version_order': all(state[k]['version'] == v for k, v in {'O-001': 2, 'O-002': 2}.items()),
        'replay_did_not_resurrect_deleted_key': state['O-003']['deleted'],
    }
    if not result['passed']:
        raise AssertionError(json.dumps(result, ensure_ascii=False, indent=2))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

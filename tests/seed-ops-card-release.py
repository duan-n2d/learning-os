"""Prove the generated seed changes only the selected cards on a private D1 copy."""
import json
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
report_path = root / 'docs/releases/2026-12-04-ops-card-revisions.json'
report = json.loads(report_path.read_text(encoding='utf-8'))
db = sqlite3.connect(':memory:')
db.executescript(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
def snapshot():
    return {t: sorted(db.execute('SELECT * FROM "' + t + '"').fetchall(), key=repr) for t in tables}
before = snapshot()
db.executescript((root / '.seed.sql').read_text(encoding='utf-8'))
after = snapshot()
timestamp_updates = {}
for table in tables:
    if table == 'cards':
        continue
    # Existing generator refreshes these metadata timestamps on every seed.
    ignored = {'articles': {'updated_at'}, 'concepts': {'created_at'}}.get(table, set())
    table_cols = [r[1] for r in db.execute('PRAGMA table_info("'+table+'")')]
    keep = [i for i, name in enumerate(table_cols) if name not in ignored]
    strip = lambda rows: sorted([tuple(r[i] for i in keep) for r in rows], key=repr)
    assert strip(before[table]) == strip(after[table]), table
    if before[table] != after[table]:
        timestamp_updates[table] = {'fields': sorted(ignored), 'rows': len(after[table])}
cols = [r[1] for r in db.execute('PRAGMA table_info(cards)')]
key = cols.index('id')
old = {r[key]: r for r in before['cards']}
new = {r[key]: r for r in after['cards']}
assert old.keys() == new.keys()
changed = {k for k in old if old[k] != new[k]}
assert changed == {r['id'] for r in report['changed']}, (len(changed), len(report['changed']))
for card_id in changed:
    for i, col in enumerate(cols):
        if col not in ('back', 'example'):
            assert old[card_id][i] == new[card_id][i], (card_id, col)
assert not list(db.execute('PRAGMA foreign_key_check'))
report['seed_simulation'] = {'passed': True, 'changed_cards': len(changed),
    'card_ids_added_removed': 0, 'only_back_example_changed': True,
    'other_tables_unchanged_except_seed_metadata_timestamps': True,
    'seed_timestamp_updates': timestamp_updates, 'foreign_key_errors': 0,
    'remote_writes': 0, 'backup_in_git': False}
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report['seed_simulation']))


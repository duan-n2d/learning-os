"""Exercise actual generated seed SQL against a private production export in memory."""
import json
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
report_path = root / 'docs/releases/2026-12-04-question-revisions.json'
report = json.loads(report_path.read_text(encoding='utf-8'))
db = sqlite3.connect(':memory:')
db.executescript(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
def snapshot():
    return {t: sorted(db.execute('SELECT * FROM "' + t + '"').fetchall(), key=repr) for t in tables}
before = snapshot()
db.executescript((root / '.seed.sql').read_text(encoding='utf-8'))
after = snapshot()
content = {'tracks', 'decks', 'cards', 'questions', 'lessons', 'articles', 'learn_lessons', 'month_plans', 'concepts', 'concept_edges', 'content_concepts'}
untouched = [t for t in tables if t not in content]
for table in untouched:
    assert before[table] == after[table], table
cols = [r[1] for r in db.execute('PRAGMA table_info(questions)')]
key = cols.index('id')
old = {r[key]: r for r in before['questions']}
new = {r[key]: r for r in after['questions']}
assert old.keys() == new.keys(), 'Question identity changes'
changed = {k for k in old if old[k] != new[k]}
assert changed == {r['id'] for r in report['changed']}, (len(changed), len(report['changed']))
for table in ('cards', 'decks', 'lessons'):
    assert before[table] == after[table], table
assert not list(db.execute('PRAGMA foreign_key_check'))
report['seed_simulation'] = {'passed': True, 'changed_questions': len(changed), 'question_ids_added_or_removed': 0, 'unchanged_non_content_tables': untouched, 'cards_decks_lessons_unchanged': True, 'foreign_key_errors': 0, 'remote_writes': 0, 'backup_in_git': False}
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report['seed_simulation']))

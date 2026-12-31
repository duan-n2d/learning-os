"""Verify the additive System Design release on disposable SQLite, never D1."""
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
full, scoped = (Path(p).read_text(encoding='utf-8') for p in sys.argv[1:])
db = sqlite3.connect(':memory:')
db.execute('PRAGMA foreign_keys=ON')
for migration in sorted((root / 'migrations').glob('*.sql')):
    db.executescript(migration.read_text(encoding='utf-8'))

# Additive scope may NOT contain global pruning/retirement statements.
pending = ''
allowed = {'concepts', 'tracks', 'decks', 'cards', 'articles', 'learn_lessons',
           'track_plans', 'chapters', 'lessons', 'questions', 'content_concepts'}
for line in scoped.splitlines(keepends=True):
    pending += line
    if sqlite3.complete_statement(pending):
        words = pending.strip().split()
        assert words[:2] == ['INSERT', 'INTO'] and words[2] in allowed, words[:3]
        pending = ''
assert not pending.strip()

db.executescript(scoped)
assert db.execute('SELECT id FROM tracks').fetchall() == [('sysdesign',)]
assert db.execute("SELECT COUNT(*) FROM learn_lessons WHERE track_id='sysdesign'").fetchone()[0] > 30
assert not db.execute('PRAGMA foreign_key_check').fetchall()
db.execute("INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) VALUES('sysdesign/request-lifecycle',3,1,'[0]',100,42)")
db.execute("INSERT INTO tracks(id,kind,name,created_at,source) VALUES('unrelated','tech','Private track',1,'user')")
other = db.execute("SELECT * FROM tracks WHERE id='unrelated'").fetchone()
before = db.total_changes
db.executescript(scoped)
assert db.total_changes == before, 'Identical scoped replays must make zero row changes'
assert db.execute("SELECT step,done,checked,quiz_score,updated_at FROM learn_progress WHERE lesson_id='sysdesign/request-lifecycle'").fetchone() == (3,1,'[0]',100,42)
assert db.execute("SELECT * FROM tracks WHERE id='unrelated'").fetchone() == other
assert not db.execute('PRAGMA foreign_key_check').fetchall()

# Every seed-managed track row is present and equal to what a full seed would
# publish (timestamps are deliberately excluded).
reference = sqlite3.connect(':memory:')
reference.execute('PRAGMA foreign_keys=ON')
for migration in sorted((root / 'migrations').glob('*.sql')):
    reference.executescript(migration.read_text(encoding='utf-8'))
reference.executescript(full)
for table, condition in [
    ('tracks', "id='sysdesign'"), ('decks', "track_id='sysdesign'"),
    ('cards', "deck_id IN (SELECT id FROM decks WHERE track_id='sysdesign')"),
    ('learn_lessons', "track_id='sysdesign'"), ('articles', "track_id='sysdesign'"),
    ('chapters', "track_id='sysdesign'"), ('lessons', "track_id='sysdesign'"),
    ('questions', "track_id='sysdesign' AND active=1"),
]:
    columns = ','.join(x[1] for x in db.execute(f'PRAGMA table_info({table})')
                       if x[1] not in ('created_at',))
    query = f'SELECT {columns} FROM {table} WHERE {condition} ORDER BY id'
    assert db.execute(query).fetchall() == reference.execute(query).fetchall(), table
print('System Design scoped seed: full parity, zero replay writes, progress and other track preserved.')

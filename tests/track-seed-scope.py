"""Publish one track over existing content and learner rows on disposable SQLite, never D1.

usage: track-seed-scope.py <full seed SQL> <scoped seed SQL> <track>
"""
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
full, scoped = (Path(p).read_text(encoding='utf-8') for p in sys.argv[1:3])
track = sys.argv[3]

pending = ''
for line in scoped.splitlines(keepends=True):
    pending += line
    if sqlite3.complete_statement(pending):
        assert pending.split()[:2] == ['INSERT', 'INTO'], pending[:80]
        pending = ''
assert not pending.strip()

db = sqlite3.connect(':memory:')
db.execute('PRAGMA foreign_keys=ON')
for migration in sorted((root / 'migrations').glob('*.sql')):
    db.executescript(migration.read_text(encoding='utf-8'))
db.executescript(full)

LEARNER = ('card_state', 'lesson_progress', 'learn_progress')
db.execute("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) SELECT id,100,2,'{}',1 FROM cards")
db.execute("INSERT INTO lesson_progress(lesson_id,status,updated_at) SELECT id,'mastered',1 FROM lessons")
db.execute("INSERT INTO learn_progress(lesson_id,step,done,updated_at) SELECT id,1,1,1 FROM learn_lessons")
# An older release of every track: the scoped publish must repair its own track and nothing else.
db.execute("UPDATE cards SET example='old' WHERE source='seed'")
db.execute("UPDATE lessons SET title='old'")
db.execute("UPDATE learn_lessons SET title='old' WHERE source='seed'")
db.commit()

COUNT = {
    'cards': "SELECT count(*) FROM cards c JOIN decks d ON d.id=c.deck_id WHERE c.example='old' AND d.track_id {} ?",
    'lessons': "SELECT count(*) FROM lessons WHERE title='old' AND track_id {} ?",
    'learn_lessons': "SELECT count(*) FROM learn_lessons WHERE title='old' AND track_id {} ?",
}
old = lambda op: {t: db.execute(sql.format(op), (track,)).fetchone()[0] for t, sql in COUNT.items()}
learner = lambda: {t: db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall() for t in LEARNER}
others, history = old('<>'), learner()
assert old('=')['cards'] and others['cards']

db.executescript(scoped)
assert old('=') == {t: 0 for t in COUNT}, old('=')
assert old('<>') == others, 'Another track changed'
assert learner() == history, 'Learner history changed'
assert not db.execute('PRAGMA foreign_key_check').fetchall()
before = db.total_changes
db.executescript(scoped)
assert db.total_changes == before, 'Replay must write nothing'
print(f'{track}: scoped publish updated its own rows only; learner history intact; replay wrote nothing.')

"""Publish the Data & AI Roadmap over existing content and learner rows on disposable SQLite, never D1."""
import sqlite3
import sys
from pathlib import Path

TRACK = 'data-ai-roadmap'
root = Path(__file__).resolve().parent.parent
full, scoped = (Path(p).read_text(encoding='utf-8') for p in sys.argv[1:])


def migrated():
    db = sqlite3.connect(':memory:')
    db.execute('PRAGMA foreign_keys=ON')
    for migration in sorted((root / 'migrations').glob('*.sql')):
        db.executescript(migration.read_text(encoding='utf-8'))
    return db


def rows(db, skip=()):
    tables = [r[0] for r in db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT GLOB '*_fts*' AND name NOT LIKE 'sqlite_%'")]
    out = {}
    for table in tables:
        columns = ','.join(c[1] for c in db.execute(f'PRAGMA table_info({table})') if c[1] not in skip)
        out[table] = set(db.execute(f'SELECT {columns} FROM {table}'))
    return out


pending = ''
for line in scoped.splitlines(keepends=True):
    pending += line
    if sqlite3.complete_statement(pending):
        words = pending.split()
        assert words[:2] == ['INSERT', 'INTO'], words[:3]
        assert words[2] in {'concepts', 'tracks', 'chapters', 'lessons', 'articles', 'content_concepts'}, words[:3]
        pending = ''
assert not pending.strip()

# The live database: everything except this track, plus learner history.
reference = migrated()
reference.executescript(full)
live = migrated()
live.executescript(full)
live.execute("DELETE FROM content_concepts WHERE content_id GLOB ? OR content_id GLOB ?", (TRACK + '--*', TRACK + '/*'))
live.execute('DELETE FROM tracks WHERE id=?', (TRACK,))
live.execute("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) SELECT id,100,2,'{}',1 FROM cards LIMIT 200")
live.execute("INSERT INTO lesson_progress(lesson_id,status,updated_at) SELECT id,'mastered',1 FROM lessons LIMIT 200")
live.execute("INSERT INTO practice_attempts(lesson_id,response,created_at) SELECT id,'answer',1 FROM learn_lessons LIMIT 50")
live.commit()
before = rows(live)

live.executescript(scoped)
after = rows(live)
added = {t: len(after[t] - before[t]) for t in after if after[t] != before[t]}
assert all(before[t] <= after[t] for t in before), 'Publishing must not change or remove an existing row'
assert set(added) == {'tracks', 'chapters', 'lessons', 'articles', 'content_concepts'}, added
assert added['tracks'] == 1
assert not live.execute('PRAGMA foreign_key_check').fetchall()

# The result matches a full seed, apart from timestamps and the learner rows above.
times = ('created_at', 'updated_at')
published, expected = rows(live, times), rows(reference, times)
for table in added:
    assert published[table] == expected[table], table

changes = live.total_changes
live.executescript(scoped)
assert live.total_changes == changes, 'An identical replay must write nothing'
print('Data & AI Roadmap scoped seed:', added, 'added; existing rows unchanged; replay wrote nothing.')

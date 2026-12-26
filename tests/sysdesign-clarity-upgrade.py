"""Check the three sysdesign lesson clarifications against an actual populated baseline seed.
Usage: python tests/sysdesign-clarity-upgrade.py baseline.sql candidate.sql
Only uses in-memory SQLite; SQL files must be generated offline from the two revisions.
"""
import sqlite3
import sys
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys=ON")
for migration in sorted((root / "migrations").glob("*.sql")):
    db.executescript(migration.read_text(encoding="utf-8"))
base, candidate = [Path(p).read_text(encoding="utf-8") for p in sys.argv[1:]]
db.executescript(base)
# Populate all existing path and interactive-lesson progress; exercise relevant
# history, including the portfolio-review path and non-sysdesign tracks.
db.execute("INSERT INTO lesson_progress(lesson_id,status,started_at,mastered_at,updated_at) SELECT id,'mastered',1,2,3 FROM lessons")
db.execute("INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) SELECT id,max(steps-1,0),1,'[0]',100,3 FROM learn_lessons")
db.execute("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) SELECT id,123,2,'{}',1 FROM cards")
q, t = db.execute("SELECT id,track_id FROM questions WHERE active=1 LIMIT 1").fetchone()
db.execute("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES('fixture',?,'short','Historical exam',?,0)", (t,json.dumps([q])))
db.execute("INSERT INTO exam_answers(exam_id,question_id,response,score) VALUES('fixture',?,'0',1)",(q,))
tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
def snapshot():
    return {t: sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(),key=repr) for t in tables}
before=snapshot()
cols = [r[1] for r in db.execute("PRAGMA table_info(learn_lessons)")]
id_idx, data_idx = cols.index('id'),cols.index('data')
allowed = {"sysdesign/indexes","sysdesign/sharding","sysdesign/storage-engines"}
assert db.execute("SELECT count(*) FROM chapters WHERE track_id='sysdesign'").fetchone()[0]==9
assert db.execute("SELECT count(*) FROM lessons WHERE track_id='sysdesign' AND id LIKE '%portfolio-review%'").fetchone()[0]==1
db.executescript(candidate)
after=snapshot()
assert {t for t in tables if before[t]!=after[t]}=={'learn_lessons'}
old = {r[id_idx]:r for r in before['learn_lessons']}
new = {r[id_idx]:r for r in after['learn_lessons']}
assert old.keys()==new.keys()
assert {k for k in old if old[k]!=new[k]}==allowed
for key in allowed:
    a,b=old[key],new[key]
    assert a[:data_idx]+a[data_idx+1:]==b[:data_idx]+b[data_idx+1:]
    x,y=json.loads(a[data_idx]),json.loads(b[data_idx])
    for obj in (x,y):
        for step in obj['steps']:
            step.pop('body',None)
            step.pop('key',None)
        for check in obj['check']:
            check.pop('why',None)
    assert x==y,key
assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
n=db.total_changes
db.executescript(candidate)
assert db.total_changes==n
assert snapshot()==after
print(json.dumps({"changed_lessons":sorted(allowed),"path_chapters":9,"preserved_path_progress":len(before['lesson_progress']),"preserved_step_progress":len(before['learn_progress']),"preserved_card_state":len(before['card_state']),"preserved_exam_answers":len(before['exam_answers']),"replay_writes":0,"foreign_key_errors":0}))

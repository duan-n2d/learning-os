"""Diagnostic only: reconstruct current lesson overwrite and test isolated revision IDs.
Generate a baseline seed offline using node scripts/seed.mjs --emit-sql baseline.sql.
Usage: python tests/lesson-version-design.py baseline.sql
Never invoke against production D1. Not a passing release gate for a fixed runtime.
"""
import sqlite3,json,re,pathlib,sys
root=pathlib.Path(__file__).resolve().parent.parent
db=sqlite3.connect(':memory:')
db.execute('PRAGMA foreign_keys=ON')
for p in sorted((root/'migrations').glob('*.sql')):
    db.executescript(p.read_text(encoding='utf-8'))
db.executescript(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
old=db.execute("SELECT * FROM learn_lessons WHERE steps=8 AND json_array_length(data,'$.learn')>=2 AND json_array_length(data,'$.check')>0 ORDER BY id LIMIT 1").fetchone()
cols=[x[1] for x in db.execute('PRAGMA table_info(learn_lessons)')]
r=dict(zip(cols,old)); id=r['id']; original=json.loads(r['data'])
db.execute("INSERT INTO learn_progress(lesson_id,step,done,checked,quiz_score,updated_at) VALUES (?,7,0,'[0]',80,3)",(id,))
db.execute("INSERT INTO practice_attempts(lesson_id,response,reflection,created_at) VALUES (?,'fixture answer','fixture reflection',4)",(id,))
before=db.execute('SELECT * FROM learn_progress WHERE lesson_id=?',(id,)).fetchone()
practice=db.execute('SELECT * FROM practice_attempts WHERE lesson_id=?',(id,)).fetchall()
seed=(root/'scripts/seed.mjs').read_text(encoding='utf-8')
upsert=re.search(r'INSERT INTO learn_lessons \(([^)]+)\) VALUES .*?\n\s+(ON CONFLICT\(id\).*?;)',seed).groups()
sql='INSERT INTO learn_lessons ('+upsert[0]+') VALUES ('+','.join('?' for _ in upsert[0].split(','))+') '+upsert[1]
worker=(root/'worker/learn.ts').read_text(encoding='utf-8')
put=re.search(r'`(INSERT INTO learn_progress .*?WHERE learn_progress\.step.*?quiz_score\))`',worker,re.S).group(1)
def get(lesson_id):
    data, count, step, checked, quiz = db.execute('SELECT l.data,l.steps,p.step,p.checked,p.quiz_score FROM learn_lessons l LEFT JOIN learn_progress p ON p.lesson_id=l.id WHERE l.id=?',(lesson_id,)).fetchone()
    d=json.loads(data)
    return dict(steps=count,step=step,checked=json.loads(checked or '[]'),quiz=quiz,title=d['steps'][min(step or 0,count-1)]['title'],learn=d['learn'],answer=d['check'][0]['answer'])
def upsert_row(row):
    db.execute(sql,[row[k.strip()] for k in upsert[0].split(',')])
base=get(id)
new_data=json.loads(r['data'])
new_data['steps']=list(reversed(new_data['steps'][:5]))
new_data['learn']=list(reversed(new_data['learn']))
new_data['check'][0]['answer']=(new_data['check'][0]['answer']+1)%len(new_data['check'][0]['options'])
changed=dict(r,steps=5,data=json.dumps(new_data,ensure_ascii=False,separators=(',',':')))
db.execute('SAVEPOINT baseline')
upsert_row(changed)
actual=get(id)
db.execute(put,(id,4,None,None,None,5))
assert get(id)['step']==7
assert actual['checked']==base['checked'] and actual['learn'][0]!=base['learn'][0] and actual['quiz']==base['quiz'] and actual['answer']!=base['answer']
assert actual['title']!=base['title']
assert db.execute('SELECT * FROM learn_progress WHERE lesson_id=?',(id,)).fetchone()==before
print('KNOWN same-slug overwrite (actual upsert and PUT SQL)',json.dumps({'id':id,'old':base,'new':actual,'after_put':get(id)},ensure_ascii=True))
db.execute('ROLLBACK TO baseline');db.execute('RELEASE baseline')
newid=id+'-revision-2'
candidate=dict(changed,id=newid,slug=r['slug']+'-revision-2')
upsert_row(candidate)
assert get(id)==base and get(newid)['step'] is None and get(newid)['quiz'] is None and get(newid)['checked']==[]
db.execute(put,(newid,4,None,'[0]',100,5))
assert get(newid)['step']==4 and get(newid)['quiz']==100
assert db.execute('SELECT * FROM learn_progress WHERE lesson_id=?',(id,)).fetchone()==before
assert db.execute('SELECT * FROM practice_attempts WHERE lesson_id=?',(id,)).fetchall()==practice
n=db.total_changes
upsert_row(candidate)
assert db.total_changes==n
assert not db.execute('PRAGMA foreign_key_check').fetchall()
print('PASS independent revision id, old bookmark payload and progress, new progress, no-op replay and FK')
db.execute('SAVEPOINT rollback_seed')
db.execute("DELETE FROM learn_lessons WHERE track_id=? AND source='seed' AND id=?",(r['track_id'],newid))
assert db.execute('SELECT * FROM learn_progress WHERE lesson_id=?',(newid,)).fetchone() is None
db.execute('ROLLBACK TO rollback_seed');db.execute('RELEASE rollback_seed')
print('KNOWN old full seed pruning cascades new progress: block older full seeds or protect immutable revision IDs in DB before publishing')

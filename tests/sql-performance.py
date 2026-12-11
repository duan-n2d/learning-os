"""Synthetic SQLite regression/benchmark; no D1 connection or persistent database."""
from pathlib import Path
import sqlite3,random,time,statistics,json
ROOT=Path(__file__).resolve().parents[1]
old=(ROOT/'tests/fixtures/track-summary-before.sql').read_text(encoding='utf-8')
new=(ROOT/'tests/fixtures/track-summary-candidate.sql').read_text(encoding='utf-8')
s=(ROOT/'worker/index.ts').read_text(encoding='utf-8-sig');start=s.index('`SELECT t.*,',s.index('async function trackSummaries'));final=s[start+1:s.index('`,',start)]
assert final==old.rstrip('\n'), 'Rebenchmark before replacing the production query'
retired=json.loads((ROOT/'content/identities/cards.json').read_text(encoding='utf-8'))['retirements']
predicate="NOT (c.source='seed' AND c.id IN ("+','.join("'"+row['id']+"'" for row in retired)+"))"
old=old.replace('${retiredSeedCardPredicate}',predicate)

def run(n):
 db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
 for p in sorted((ROOT/'migrations').glob('*.sql')): db.executescript(p.read_text(encoding='utf-8-sig'))
 rng=random.Random(42);now=100000
 for t in range(10):
  tid=f't{t}';db.execute('INSERT INTO tracks(id,kind,name,created_at) VALUES(?,?,?,?)',(tid,'tech',tid,t))
  if t==9: continue # empty track must retain zero counters
  db.execute('INSERT INTO decks(id,track_id,name,created_at) VALUES(?,?,?,0)',(tid,tid,tid))
  if t%2==0: db.execute('INSERT INTO track_plans(track_id,data) VALUES(?,?)',(tid,'{}'))
  for i in range(n):
   cid=f'{tid}-{i}';db.execute('INSERT INTO cards(id,deck_id,front,back,suspended,created_at) VALUES(?,?,?,?,?,0)',(cid,tid,'q','a',int(i%11==0)))
   if i%3: db.execute('INSERT INTO card_state VALUES(?,?,?,?,?,?,?)',(cid,rng.choice([now-1,now,now+1]),2,1,0,'{}',0))
  for i in range(60):
   lid=f'{tid}-l{i}';db.execute('INSERT INTO lessons(id,track_id,chapter_id,title,position) VALUES(?,?,?,?,?)',(lid,tid,'chapter','lesson',i))
   db.execute('INSERT INTO lesson_progress(lesson_id,status,updated_at) VALUES(?,?,0)',(lid,['learning','mastered','todo'][i%3]))
   db.execute('INSERT INTO learn_lessons(id,track_id,slug,chapter,position,title,minutes,summary,steps,data,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,0)',(lid,tid,lid,'chapter',i,'lesson',5,'s',2,'{}'))
   if i%3: db.execute('INSERT INTO learn_progress(lesson_id,step,done,updated_at) VALUES(?,?,?,0)',(lid,1,i%2))
   db.execute('INSERT INTO questions(id,track_id,domain,type,stem,answer,difficulty,active,created_at) VALUES(?,?,?,?,?,?,?,?,0)',(lid,tid,'d','single','q','0',2,int(i%5!=0)))
 a=[dict(r) for r in db.execute(old,(now,))];b=[dict(r) for r in db.execute(new,(now,))];assert a==b,'Counter mismatch'
 timings={}
 for label,query in [('before',old),('candidate_not_applied',new)]:
  samples=[]
  for _ in range(35):
   start=time.perf_counter();list(db.execute(query,(now,)));samples.append((time.perf_counter()-start)*1000)
  timings[label]={'p50_ms':round(statistics.median(samples[5:]),3),'p95_ms':round(sorted(samples[5:])[28],3)}
 plan=[row[3] for row in db.execute('EXPLAIN QUERY PLAN SELECT id FROM learn_lessons WHERE track_id=? ORDER BY position',('t0',))]
 assert any('SEARCH' in line and 'idx_learn_track' in line for line in plan),plan
 timings['filtered_learn_uses_index']=True
 timings['rows_equal']=True;timings['cards']=n*9
 return timings

def pagination():
 db=sqlite3.connect(':memory:');db.executescript('CREATE TABLE chat_messages(id INTEGER PRIMARY KEY,thread_id TEXT,content TEXT); CREATE INDEX msg_thread ON chat_messages(thread_id,id);')
 db.executemany('INSERT INTO chat_messages VALUES(?,?,?)',[(i,'a' if i%2 else 'b',str(i)) for i in range(1,506)])
 ids=[];before=None
 while True:
  sql='SELECT id FROM chat_messages WHERE thread_id=? '+('AND id < ? ' if before else '')+'ORDER BY id DESC LIMIT 101'
  rows=[r[0] for r in db.execute(sql,('a',before) if before else ('a',))]
  page=rows[:100][::-1];ids=page+ids
  if len(rows)<=100:break
  before=page[0]
 assert ids==list(range(1,506,2));assert len(ids)==len(set(ids))
 return {'messages':len(ids),'pages':3,'duplicates':0,'missing':0,'cross_thread_leaks':0}

if __name__=='__main__':
 result={'environment':'Python stdlib SQLite, in-memory synthetic data, 5 warmups + 30 samples; not production D1 latency','small':run(420),'large':run(5000),'pagination':pagination()}
 print(json.dumps(result,indent=2))


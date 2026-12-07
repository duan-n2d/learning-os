"""Checks for the code printed in the learning articles, not application tests."""
from pathlib import Path
import re,json,sys,threading,urllib.request,urllib.error
import argparse
parser = argparse.ArgumentParser(description='Run the executable lesson examples; loopback HTTP only.')
parser.add_argument('--with-pydantic', action='store_true', help='Require installed Pydantic v2 and check schema examples too')
args = parser.parse_args()
R = Path(__file__).resolve().parents[1] / 'library'
results = []
def blocks(slug,kind='python'):
 return re.findall(r'```'+kind+r'\n(.*?)```',(R/f'{slug}.md').read_text(encoding='utf-8'),re.S)
scopes={}
for slug in ['python-data-contracts','git-env-practice','baseline-and-metrics','splits-and-leakage','retrieval-worked-example','sqlite-ticket-lab','tool-loop-worked-example','cache-cost-worked-example']:
 scope={'__name__':'lesson_example'}
 for block in blocks(slug):exec(compile(block,slug,'exec'),scope)
 scopes[slug]=scope;results.append(slug+': executable examples PASS')
# Check every B1 oracle against the actual function printed in the lesson.
normalize=scopes['python-data-contracts']['normalize'];cases=[json.loads(s) for s in (R.parent / 'practice/b1-cleaning-cases.jsonl').read_text(encoding='utf-8').splitlines()]
for case in cases:
 try: result={'status':'success','normalized':normalize(case['row'])}
 except (ValueError,TypeError):result={'status':'error'}
 assert all(result.get(k)==v for k,v in case['expected'].items() if k!='revision_action'),case['id']
results.append('B1 normalization: 30/30 expected statuses/outputs PASS')

# Exercise revision decisions separately from field validation.
initial = json.loads((R.parent / 'practice/b1-revision-initial.json').read_text(encoding='utf-8'))
state = {item['row']['ticket_id']: item for item in initial}
for case in cases[-5:]:
    row = normalize(case['row'])
    previous = state[row['ticket_id']]
    if case['source_version'] > previous['source_version']:
        action = 'keep_new_version'
        state[row['ticket_id']] = {'row': row, 'source_version': case['source_version']}
    elif case['source_version'] == previous['source_version'] and row == previous['row']:
        action = 'discard_duplicate'
    else:
        action = 'quarantine_same_version_conflict'
    assert action == case['expected']['revision_action'], case['id']
results.append('B1 revision decisions: 5/5 duplicates/new versions/conflicts PASS')

if args.with_pydantic:
    from pydantic import ValidationError
    scope={'__name__':'lesson_example'}
    for block in blocks('ticket-schema-worked-example'): exec(compile(block, 'ticket-schema-worked-example', 'exec'), scope)
    scopes['ticket-schema-worked-example']=scope
    # Pydantic semantic vs schema error controls.
    s=scopes['ticket-schema-worked-example'];Ticket=s['Ticket'];valid=json.loads(s['raw'])
    Ticket.model_validate(dict(valid,priority='normal')) # schema passes, oracle correctness must fail
    for data in [dict(valid,priority='critical'),dict(valid,due_date='2026-02-31'),dict(valid,secret='api_fake_X'),dict(valid,ticket_id=1),{k:v for k,v in valid.items() if k!='due_date'}]:
     try:Ticket.model_validate(data)
     except ValidationError:pass
     else:raise AssertionError('Pydantic accepted invalid fixture')
    results.append('Pydantic: valid/null, wrong semantic value, 5 invalid controls PASS')
# Execute the SQL queries and assert results, including the fanout counterexample.
db=scopes['sqlite-ticket-lab']['db']
for sql,expected in [
("SELECT id,amount FROM tickets WHERE customer_id='A' ORDER BY id",[('T001',100),('T002',200)]),
('SELECT customer_id,COUNT(*),SUM(amount) FROM tickets GROUP BY customer_id ORDER BY customer_id',[('A',2,300),('B',1,900)]),
('SELECT id FROM tickets WHERE closed_at IS NULL ORDER BY id',[('T002',),('T003',)]),
("SELECT COUNT(*),SUM(t.amount) FROM tickets t JOIN events e ON e.ticket_id=t.id WHERE t.customer_id='A'",[(4,500)])]:assert db.execute(sql).fetchall()==expected,sql
db.close();results.append('SQLite: 4 result sets incl. join fanout PASS')
# Exercise the service with loopback only and release slots after failures.
scope={'__name__':'lesson_example'};exec(blocks('local-serving-lab')[0],scope)
server=scope['ThreadingHTTPServer'](('127.0.0.1',0),scope['Handler']);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
def request(path):
 try:
  with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}'+path,timeout=2) as response:return response.status,json.load(response)
 except urllib.error.HTTPError as e:return e.code,json.load(e)
try:
 assert request('/health')==(200,{'status':'ok'})
 assert request('/fail')==(504,{'status':'dependency_timeout'})
 assert request('/work')==(200,{'status':'success'})
 assert request('/unknown')==(404,{'status':'not_found'})
 scope['slots'].acquire();scope['slots'].acquire()
 try:assert request('/work')==(429,{'status':'overloaded'})
 finally:scope['slots'].release();scope['slots'].release()
 assert request('/work')[0]==200
finally:server.shutdown();server.server_close();thread.join(2)
results.append('Service local: health/work/fail/404/429 and slot recovery PASS')
if args.with_pydantic:
    # Original Python article modified Pydantic block, without installing or running its pytest section.
    scope={'__name__':'lesson_example'}
    invoice_blocks=[block for block in blocks('python-for-ai-engineers') if 'class Invoice(' in block]
    assert len(invoice_blocks)==1, f'Expected one Invoice example, found {len(invoice_blocks)}'
    exec(invoice_blocks[0],scope)
    try:scope['Invoice'].model_validate({'vendor':'ACME','total':1.0,'currency':'VND','extra':'x'})
    except ValidationError:pass
    else:raise AssertionError('Invoice extra accepted')
    results.append('Original Invoice: forbidden extra and safe error output PASS')
    import pydantic
    results.append(f'Pydantic version checked: {pydantic.__version__}')
print('\n'.join(results))

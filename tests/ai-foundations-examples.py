"""Execute all seven displayed Python blocks and selected recovery/split probes.

Standard library only. HTTP uses a loopback fixture; SQLite is in memory.
Historical evidence records the separate 47-boundary review run.
"""
from collections import Counter
from contextlib import redirect_stdout
import hashlib
import io
import itertools
import json
from pathlib import Path
import re
import socket

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'docs/releases/2026-12-05-ai-foundations-evidence'
native=json.loads((E/'kernel-foundations-prerequisite-review-01-native.json').read_text(encoding='utf-8-sig'))
expected=Counter(r['code_sha256'] for r in native['python_blocks']+native['preserved_blocks_reexecuted'])
rows=[];namespaces=[];checks=[]
def check(name,condition):assert condition,name;checks.append(name)

for slug in ['http-api-failures','baseline-and-metrics']:
    text=(ROOT/f'content/tracks/ai-eng/library/{slug}.md').read_text(encoding='utf-8')
    for code in re.findall(r'^```python\n(.*?)^```',text,re.M|re.S):
        digest=hashlib.sha256(code.encode()).hexdigest();assert digest in expected
        ns={'__name__':'published_course_fixture'};output=io.StringIO()
        with redirect_stdout(output):exec(compile(code,slug,'exec'),ns)
        if 'thread' in ns:
            check('loopback_fixture_thread_stopped',not ns['thread'].is_alive())
            with socket.socket() as probe:
                probe.settimeout(.2);check('loopback_fixture_port_closed',probe.connect_ex(ns['server'].server_address)!=0)
        rows.append(dict(slug=slug,code_sha256=digest));namespaces.append(ns)
assert Counter(r['code_sha256'] for r in rows)==expected and len(rows)==7

ledger=next(ns for ns in namespaces if 'open_ledger' in ns)
db,handle=ledger['open_ledger']()
try:
    check('pending_replayed_executed_branches',[handle('A','p1'),handle('B','p2'),handle('C','p3')]==[('pending',None),('replayed','R7'),('executed','R-C')])
    check('retry_replays_without_extra_effect',handle('C','p3')==('replayed','R-C') and db.execute("SELECT count(*) FROM effect WHERE key='C'").fetchone()[0]==1)
    try:handle('B','different')
    except ValueError as error:check('payload_conflict',str(error)=='payload_conflict')
    else:raise AssertionError('payload_conflict_not_rejected')
    try:handle('D','p4',True)
    except ValueError as error:check('injected_failure',str(error)=='injected_failure')
    else:raise AssertionError('injected_failure_not_observed')
    check('rollback_removes_operation_and_effect',db.execute("SELECT count(*) FROM operation WHERE key='D'").fetchone()[0]==db.execute("SELECT count(*) FROM effect WHERE key='D'").fetchone()[0]==0)
    check('after_rollback_retry_succeeds_once',handle('D','p4')==('executed','R-D') and handle('D','p4')==('replayed','R-D'))
finally:db.close()

group=next(ns for ns in namespaces if 'duplicate_components' in ns)
components,split=group['duplicate_components'],group['split_is_group_disjoint']
records=['e1','e2','e3','e4'];links=[('e1','e2'),('e2','e3')]
check('transitive_component',[['e1','e2','e3'],['e4']]==components(records,links))
check('cycle_and_duplicate_edge_terminate',components(records,links+[('e3','e1'),links[0]])==components(records,links))
check('cross_component_split_leaks',not split(records,links,['e1','e2'],['e3','e4']))
check('whole_component_split_valid',split(records,links,['e1','e2','e3'],['e4']))
check('missing_manifest_record_rejected',not split(records,links,['e1','e2','e3'],[]))
try:components(records,[('e1','unknown')])
except ValueError as error:check('unknown_link_rejected',str(error)=='unknown_endpoint')
else:raise AssertionError('unknown_endpoint_not_rejected')

fold=next(ns for ns in namespaces if 'folds_have_both_classes' in ns)
valid,counts=fold['folds_have_both_classes'],fold['counts']
check('two_fold_witness',valid(counts,[['G1','G3'],['G2','G4','G5']]))
number=0
for assignment in itertools.product(range(3),repeat=len(counts)):
    candidate=[[g for g,f in zip(counts,assignment) if f==i] for i in range(3)]
    assert not valid(counts,candidate);number+=1
check('all_243_three_fold_assignments_fail',number==243)
check('mixed_label_groups_can_pass',valid({'A':(1,1),'B':(1,1)},[['A'],['B']]))
check('duplicate_group_rejected',not valid(counts,[['G1','G3'],['G1','G2','G4','G5']]))
try:fold['checked_counts']({'A':(True,1)})
except ValueError:check('boolean_count_rejected',True)
else:raise AssertionError('boolean_count_not_rejected')

print(json.dumps(dict(passed=True,displayed_python_blocks=7,selected_checks=len(checks),three_fold_assignments=number,
    local_SQLite_fixture_writes=True,production_or_app_database_writes=0,real_model_calls=0)))

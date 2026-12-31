"""Exercise three foundation proposal oracles; preserve all live and prior drafts."""
from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import sqlite3
import unicodedata
import yaml

ROOT=Path(__file__).resolve().parents[1];E=ROOT/'practice/runtime-evidence'
OUT=E/'question-kernel-replacement-drafts-01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).lower().split())

def components(records,links):
    if len(records)!=len(set(records)):raise ValueError('duplicate_record')
    adjacency={r:set() for r in records}
    for a,b in links:
        if a not in adjacency or b not in adjacency:raise ValueError('unknown_record')
        adjacency[a].add(b);adjacency[b].add(a)
    pending=set(records);result=[]
    while pending:
        start=min(pending);seen={start};queue=deque([start])
        while queue:
            for other in adjacency[queue.popleft()]-seen:seen.add(other);queue.append(other)
        pending-=seen;result.append(sorted(seen))
    return sorted(result)

def split_valid(records,groups,train,validation):
    train,validation=set(train),set(validation)
    return not train&validation and train|validation==set(records) and all(not(set(g)&train and set(g)&validation) for g in groups)

def fold_valid(groups,folds):
    flat=[g for fold in folds for g in fold]
    if len(flat)!=len(set(flat)) or set(flat)!=set(groups) or len(folds)<2:return False
    return all(sum(groups[g][0] for g in fold)>0 and sum(groups[g][1] for g in fold)>0 for fold in folds)

def ledger_probe():
    db=sqlite3.connect(':memory:',isolation_level=None)
    db.executescript("CREATE TABLE operation(key TEXT PRIMARY KEY,payload TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('pending','committed')),result TEXT);CREATE TABLE effect(key TEXT PRIMARY KEY);INSERT INTO operation VALUES('A','p1','pending',NULL),('B','p2','committed','R7');INSERT INTO effect VALUES('B');")
    def request(key,payload,fail=False):
        db.execute('BEGIN IMMEDIATE')
        try:
            row=db.execute('SELECT payload,state,result FROM operation WHERE key=?',(key,)).fetchone()
            if row:
                if row[0]!=payload:raise ValueError('payload_conflict')
                answer=('pending',None) if row[1]=='pending' else ('replayed',row[2])
            else:
                db.execute("INSERT INTO operation VALUES(?,?,'pending',NULL)",(key,payload))
                db.execute('INSERT INTO effect VALUES(?)',(key,))
                if fail:raise ValueError('injected_local_failure')
                result='R-'+key
                db.execute("UPDATE operation SET state='committed',result=? WHERE key=?",(result,key))
                answer=('executed',result)
            db.execute('COMMIT');return answer
        except BaseException:db.execute('ROLLBACK');raise
    results=[request('A','p1'),request('B','p2'),request('C','p3')]
    effect_keys=[r[0] for r in db.execute('SELECT key FROM effect ORDER BY key')]
    replay=request('C','p3');conflict=False;rollback=False
    try:request('B','different')
    except ValueError as e:conflict=str(e)=='payload_conflict'
    try:request('D','p4',fail=True)
    except ValueError:rollback=db.execute("SELECT count(*) FROM operation WHERE key='D'").fetchone()[0]==db.execute("SELECT count(*) FROM effect WHERE key='D'").fetchone()[0]==0
    after=[r[0] for r in db.execute('SELECT key FROM effect ORDER BY key')]
    db.close()
    return dict(results=results,effect_keys=effect_keys,replay=replay,payload_conflict_rejected=conflict,local_transaction_rollback=rollback,effects_unchanged_after_replay_and_rejections=after==effect_keys)

def main():
    assert not OUT.exists(),'Keep original receipts'
    decision=E/'question-projected-scope-review-01/review.json';scope=read(decision)
    assert scope['passed'] and scope['cumulative_new_target_count']==38
    allowed={(x['bank'],x['number']) for x in scope['cumulative_new_targets']}
    original={(x['bank'],x['number']):x for x in read(E/'question-semantic-review/ledger-01.json')['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8')) for p in (ROOT/'questions').glob('*.yaml')}
    source={f'questions/{k}.yaml':sha(ROOT/'questions'/(k+'.yaml')) for k in banks}
    live=set();stems=set()
    for bank,doc in banks.items():
        for i,q in enumerate(doc['questions'],1):
            old=original[bank,i];assert q==old['question'] and qid(doc['domain'],q['stem'])==old['id']
            live.add(old['id']);stems.add(norm(q['stem']))
    assert len(live)==350
    previous={};previous_ids=set();previous_targets=set()
    for pattern in ['question-replacement-drafts-*.json','question-cross-bank-drafts-*.json']:
        for p in ROOT.glob(pattern):
            previous[p.name]=sha(p)
            for draft in read(p)['drafts']:
                key=(draft['bank'],draft['number']);assert key not in previous_targets;previous_targets.add(key)
                previous_ids.add(qid(banks[key[0]]['domain'],draft['question']['stem']));stems.add(norm(draft['question']['stem']))
    assert len(previous_ids)==len(previous_targets)==71
    draftpath=ROOT/'question-kernel-replacement-drafts-01.json';drafts=read(draftpath)
    assert drafts['applied'] is False and len(drafts['drafts'])==3
    boundaries=[];observations=[];mappings=[];new_ids=set()
    def check(name,value):assert value,name;boundaries.append(dict(name=name,passed=True))
    for d in drafts['drafts']:
        key=(d['bank'],d['number']);q=d['question'];o=d['oracle']
        assert key in allowed-previous_targets and len(q['options'])==len(set(q['options']))==4
        new=qid(banks[key[0]]['domain'],q['stem'])
        assert new not in live|previous_ids|new_ids and norm(q['stem']) not in stems;new_ids.add(new)
        if o['kind']=='authoritative-operation-ledger':
            result=ledger_probe();check('three_server_states_have_distinct_actions',[x[0] for x in result['results']]==o['expected_statuses'])
            check('committed_prior_result_preserved',result['results'][1][1]==o['B_result'])
            check('pending_not_executed_and_absent_reserved_once',result['effect_keys']==o['effect_keys_after'])
            check('retry_of_C_replays_result',result['replay']==('replayed','R-C'))
            for name in ['payload_conflict_rejected','local_transaction_rollback','effects_unchanged_after_replay_and_rejections']:check(name,result[name])
            assert q['answer']==1
        elif o['kind']=='duplicate-link-components':
            groups=components(o['records'],o['links']);check('transitive_components',groups==o['expected_components'])
            valid=[i for i,t in enumerate(o['candidate_train_sets']) if split_valid(o['records'],groups,t,set(o['records'])-set(t))]
            check('only_component_preserving_split_passes',valid==o['valid_option_indices'])
            check('link_order_invariant',components(o['records'],o['links'][::-1])==groups)
            check('duplicate_and_self_links_do_not_split',components(o['records'],o['links']+[o['links'][0],['e4','e4']])==groups)
            check('no_links_yields_singletons',components(o['records'],[])==[[r] for r in o['records']])
            check('overlap_rejected',not split_valid(o['records'],groups,o['records'],['e4']))
            check('missing_record_rejected',not split_valid(o['records'],groups,['e1','e2','e3'],[]))
            rejected=False
            try:components(o['records'],[['e1','unknown']])
            except ValueError:rejected=True
            check('unknown_link_endpoint_rejected',rejected);assert q['answer']==valid[0]
            result=dict(components=groups,valid_options=valid)
        elif o['kind']=='group-fold-label-feasibility':
            groups=o['groups'];check('witness_covers_all_groups_with_both_classes',fold_valid(groups,o['witness']))
            positive_groups=sum(p>0 for p,n in groups.values());negative_groups=sum(n>0 for p,n in groups.values())
            check('group_label_bound_is_two',min(positive_groups,negative_groups)==o['max_k'])
            witnesses={}
            for k in [2,3]:
                accepted=[]
                for assignment in itertools.product(range(k),repeat=len(groups)):
                    folds=[[g for g,f in zip(groups,assignment) if f==index] for index in range(k)]
                    if fold_valid(groups,folds):accepted.append(folds)
                witnesses[str(k)]=len(accepted)
            check('exhaustive_two_fold_assignment_exists',witnesses['2']>0)
            check('all_243_three_fold_assignments_fail',witnesses['3']==0)
            check('one_group_cannot_appear_in_two_folds',not fold_valid(groups,[['G1','G3'],['G1','G2','G4','G5']]))
            check('all_negative_fixture_cannot_pass',not fold_valid({'A':[0,1],'B':[0,2]},[['A'],['B']]))
            check('mixed_label_groups_can_support_two_folds',fold_valid({'A':[1,1],'B':[1,1]},[['A'],['B']]))
            result=dict(positive_groups=positive_groups,negative_groups=negative_groups,valid_assignment_counts=witnesses,max_k=2);assert q['answer']==3
        else:raise AssertionError(o['kind'])
        observations.append(dict(bank=key[0],number=key[1],kind=o['kind'],result=result,passed=True))
        mappings.append(dict(bank=key[0],number=key[1],old_id=original[key]['id'],proposed_new_id=new,old_difficulty=original[key]['question']['difficulty'],proposed_difficulty=q['difficulty'],applied=False))
    assert all(sha(ROOT/n)==h for n,h in source.items()) and all(sha(ROOT/n)==h for n,h in previous.items())
    path_doc=yaml.safe_load((ROOT/'path.yaml').read_text(encoding='utf-8'))
    lessons={lesson['id'] for chapter in path_doc['chapters'] for lesson in chapter['lessons']}
    for draft in drafts['drafts']:
        assert draft['proposed_earliest_checkpoint'] in lessons
        assert all((ROOT/name).is_file() for name in draft['prerequisite_targets'])
    OUT.mkdir()
    result=dict(passed=True,drafts_checked=3,mappings=mappings,oracles=observations,boundary_cases=boundaries,
        source_sha256=source,previous_draft_sha256=previous,draft_sha256=sha(draftpath),scope_review_sha256=sha(decision),helper_sha256=sha(Path(__file__)),
        current_questions_compared=350,previous_proposed_IDs_compared=71,live_question_ID_changes=0,prerequisite_teaching_complete=False,
        native_scope='Local SQLite transaction and pure Python graph/fold fixtures; not external effects, HTTP/MCP, ML training or learner proficiency.',
        production_or_app_database_writes=0,real_ai_requests=0,approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=3,boundary_cases=len(boundaries),live_ID_changes=0)))

if __name__=='__main__':main()

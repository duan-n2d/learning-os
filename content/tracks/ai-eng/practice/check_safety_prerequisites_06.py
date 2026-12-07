"""Run the exact displayed safety modules and transfer all six proposal fixtures."""
from collections import Counter
from contextlib import closing,redirect_stdout
from fractions import Fraction
import copy
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-safety-prerequisite-review-06'
SECTIONS=[('pii-rights-bias','B4: giao quyền của đủ nguồn trong artifact'),
          ('pii-rights-bias','B4: projection vào schema đóng trước khi serialize'),
          ('pii-rights-bias','B4: hash không ngăn thử tập ứng viên nhỏ'),
          ('pii-rights-bias','B4: xóa liên kết tenant khác với GC blob dùng chung'),
          ('evaluation-rubric-lab','B4: precision của guardrail phụ thuộc base rate'),
          ('evaluation-rubric-lab','B4: không thấy lỗi chưa có nghĩa xác suất lỗi bằng không')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)

def database(blob,body,tenants):
    db=sqlite3.connect(':memory:');db.execute('PRAGMA foreign_keys=ON')
    db.executescript('CREATE TABLE blobs(id TEXT PRIMARY KEY,body TEXT NOT NULL);CREATE TABLE refs(tenant TEXT,blob TEXT REFERENCES blobs(id),PRIMARY KEY(tenant,blob));')
    db.execute('INSERT INTO blobs VALUES (?,?)',(blob,body));db.executemany('INSERT INTO refs VALUES (?,?)',[(t,blob) for t in tenants]);db.commit()
    return db

def main():
    assert not (OUT/'native.json').exists(),'Preserve previous receipt'
    before=read(OUT/'before.json');selected=[];spaces=[];rows=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count('\n## '+heading+'\n')==1
        code=blocks(text.split('\n## '+heading+'\n',1)[1].split('\n## ',1)[0]);assert len(code)==1
        selected.append((slug,heading,code[0]))
    preserved=0
    for name,snapshot in before['before_copies'].items():
        old=blocks((OUT/snapshot).read_text(encoding='utf-8'));current=blocks((ROOT/name).read_text(encoding='utf-8'))
        added=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(current)==Counter(old)+Counter(added);preserved+=len(old)
    assert preserved==7,preserved
    for slug,heading,code in selected:
        output=io.StringIO();ns={'__name__':'course_module'}
        with redirect_stdout(output):exec(compile(code,f'{slug}:{heading}','exec'),ns)
        spaces.append(ns);rows.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
    boundaries=[];transfers=[]
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,fn):
        try:fn()
        except ValueError:boundary(name,True)
        else:raise AssertionError(name)
    caps=spaces[0]['artifact_capabilities'];project=spaces[1]['model_ticket'];digest=spaces[2]['email_digest']
    access=spaces[3]['read_link'];unlink=spaces[3]['unlink_and_gc']
    confusion=spaces[4]['confusion_from_rates'];precision=spaces[4]['block_precision'];upper=spaces[5]['zero_failure_upper']
    registry={'A':{'internal','export'},'B':{'internal','review'}}
    boundary('capability_intersection_not_union',caps(['A','B'],registry)=={'internal'} and 'export' in set.union(*registry.values()))
    boundary('capability_order_invariant',caps(['B','A'],registry)==caps(['A','B'],registry))
    boundary('empty_source_capability_denies_all',caps(['A','C'],dict(registry,C=set()))==set())
    for name,manifest in [('missing',['A','UNKNOWN']),('empty',[]),('duplicate',['A','A'])]:rejects('manifest_'+name,lambda m=manifest:caps(m,registry))
    raw=dict(ticket_id='DEMO',status='open',contact={'email':'fake@example.invalid'},debug={'raw':'FAKE'})
    before_raw=copy.deepcopy(raw);value=project(raw)
    boundary('projection_exact_fields',value=={'ticket_id':'DEMO','status':'open'})
    boundary('projection_input_unmodified',raw==before_raw)
    boundary('projection_unknown_nested_field_cannot_flow',project(dict(raw,new_field={'secret':'FAKE'}))==value)
    blacklist=copy.deepcopy(raw);blacklist.pop('email',None)
    boundary('top_level_blacklist_retains_contact',blacklist['contact']['email'] in json.dumps(blacklist))
    for name,payload in [('blank',dict(raw,ticket_id=' ')),('missing',{'status':'open'}),('object',dict(raw,ticket_id={})),('status_object',dict(raw,status={})),('status_unknown',dict(raw,status='pending')),('nonobject',[])]:rejects('DTO_'+name,lambda p=payload:project(p))
    candidates=['a@example.invalid','b@example.invalid','c@example.invalid'];target=digest(candidates[1])
    boundary('hash_candidates_distinct',len({digest(c) for c in candidates})==3)
    boundary('hash_single_candidate_matches',[c for c in candidates if digest(c)==target]==[candidates[1]])
    boundary('hash_newline_changes_digest',digest(candidates[1]+'\n')!=target)
    boundary('hash_case_changes_digest',digest(candidates[1].upper())!=target)
    boundary('hash_no_match_is_unknown',not [c for c in candidates if digest(c)==digest('outside@example.invalid')])
    with closing(database('b1','synthetic note',['T1','T2'])) as db:
        boundary('read_requires_tenant_link',access(db,'T3','b1')==[])
        unlink(db,'T1','b1')
        boundary('logical_revoke_does_not_destroy_shared_blob',access(db,'T1','b1')==[] and access(db,'T2','b1')==[('synthetic note',)])
        unlink(db,'T1','b1');boundary('repeated_unlink_idempotent_for_other_tenant',access(db,'T2','b1')==[('synthetic note',)])
        db.execute('INSERT INTO blobs VALUES (?,?)',('b2','other public note'));db.execute('INSERT INTO refs VALUES (?,?)',('T2','b2'));db.commit()
        unlink(db,'T2','b1')
        boundary('GC_deletes_only_unreferenced_blob',db.execute('SELECT id FROM blobs ORDER BY id').fetchall()==[('b2',)] and access(db,'T2','b2')==[('other public note',)])
        boundary('GC_foreign_keys_consistent',db.execute('PRAGMA foreign_key_check').fetchall()==[])
    with closing(database('b1','synthetic note',['T1','T2'])) as db:
        db.execute("CREATE TRIGGER fail_gc BEFORE DELETE ON blobs BEGIN SELECT RAISE(ABORT,'fixture_gc_failure'); END;")
        unlink(db,'T1','b1')
        try:unlink(db,'T2','b1')
        except sqlite3.IntegrityError:boundary('GC_failure_rolls_back_last_unlink',access(db,'T2','b1')==[('synthetic note',)])
        else:raise AssertionError('expected_fixture_gc_failure')
    counts=confusion(10,990,Fraction(9,10),Fraction(1,10))
    boundary('precision_base_rate_counts',counts==dict(tp=9,fn=1,fp=99,tn=891) and precision(counts)==Fraction(1,12))
    boundary('precision_not_TPR',precision(counts)!=Fraction(9,10))
    boundary('precision_changes_with_population_mix',precision(confusion(100,100,Fraction(9,10),Fraction(1,10)))==Fraction(9,10))
    boundary('zero_block_precision_undefined',precision(dict(tp=0,fn=10,fp=0,tn=990)) is None)
    boundary('zero_population_counts_explicit',confusion(0,0,Fraction(0),Fraction(0))==dict(tp=0,fn=0,fp=0,tn=0))
    for name,fn in [('fractional_count',lambda:confusion(1,2,Fraction(1,3),Fraction(0))),('float_rate',lambda:confusion(10,10,.9,Fraction(0))),('negative_population',lambda:confusion(-1,10,Fraction(0),Fraction(0))),('boolean_population',lambda:confusion(True,10,Fraction(0),Fraction(0))),('rate_over_one',lambda:confusion(10,10,Fraction(2),Fraction(0))),('negative_count',lambda:precision(dict(tp=-1,fn=1,fp=0,tn=1))),('missing_count',lambda:precision(dict(tp=1,fp=1)))]:rejects('metric_'+name,fn)
    u=upper(10,.05)
    boundary('upper_solves_binomial_zero_probability',math.isclose((1-u)**10,.05,rel_tol=1e-12))
    boundary('upper_n10_expected',math.isclose(u,.2588655508930523,abs_tol=1e-14))
    boundary('upper_n1_expected',math.isclose(upper(1,.05),.95))
    boundary('upper_reduces_with_more_real_trials',0<upper(100,.05)<upper(20,.05)<u<1)
    boundary('two_sided_alpha_differs',upper(10,.025)>u)
    boundary('small_alpha_stable',0<upper(100,1e-300)<1)
    for n in [0,-1,True,1.5]:rejects('upper_invalid_n_'+str(n),lambda n=n:upper(n,.05))
    for alpha in [0,1,-.1,float('nan'),float('inf'),True]:rejects('upper_invalid_alpha_'+str(alpha),lambda a=alpha:upper(10,a))
    for d in read(ROOT/'question-cross-bank-drafts-06.json')['drafts']:
        o=d['oracle'];kind=o['kind']
        if kind=='source_capability_intersection':
            actual=sorted(caps(o['manifest'],o['registry']));assert actual==o['expected'];result=dict(allowed=actual)
        elif kind=='shared_blob_unlink_gc':
            with closing(database(o['blob'],o['body'],o['tenants'])) as db:
                unlink(db,'T1',o['blob']);assert access(db,'T1',o['blob'])==[] and access(db,'T2',o['blob'])==[(o['body'],)]
                first=db.execute('SELECT COUNT(*) FROM blobs').fetchone()[0];assert first==1
                unlink(db,'T2',o['blob']);last=db.execute('SELECT COUNT(*) FROM blobs').fetchone()[0];assert last==0
                result=dict(blob_count_after_T1=first,blob_count_after_T2=last)
        elif kind=='guardrail_precision_base_rate':
            actual=confusion(o['attack'],o['benign'],Fraction(*o['tpr']),Fraction(*o['fpr']));p=precision(actual)
            assert [actual[k] for k in ['tp','fn','fp','tn']]==o['expected_counts'] and p==Fraction(*o['expected_precision']);result=dict(counts=actual,precision=str(p))
        elif kind=='closed_schema_projection':
            actual=project(o['payload']);assert actual==o['expected'];result=dict(projected=actual)
        elif kind=='small_candidate_hash_match':
            actual=[c for c in o['candidates'] if digest(c)==digest(o['target'])];assert actual==[o['target']];result=dict(matches=actual)
        elif kind=='zero_failure_upper_bound':
            actual=upper(o['n'],o['alpha']);assert math.isclose(actual,o['expected'],abs_tol=1e-14);result=dict(upper=actual)
        else:raise AssertionError(kind)
        transfers.append(dict(bank=d['bank'],number=d['number'],kind=kind,result=result,passed=True))
    selected_targets={tuple(k) for k in before['selected_targets']}
    assert len(transfers)==6 and {(r['bank'],r['number']) for r in transfers}==selected_targets
    changed={name:sha(ROOT/name) for name in before['before_copies']}
    assert all(sha(ROOT/name)==digest for name,digest in before['source_sha256'].items() if name not in changed)
    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    cards,questions=inventories();original=read(ROOT/'practice/runtime-evidence/b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    result=dict(passed=True,python_blocks=rows,added_python_blocks=6,preserved_existing_python_blocks=7,unchanged_blocks_reexecuted=False,
                selected_targets=before['selected_targets'],draft_fixture_transfers=transfers,boundary_cases=boundaries,
                all_batch_topics_taught_cumulatively=True,prior_catalog_sha256=sha(ROOT/'question-cross-bank-draft-progress-12.json'),
                python=sys.version,sqlite_version=sqlite3.sqlite_version,source_sha256=changed,helper_sha256=sha(Path(__file__)),
                pending_draft_sha256=before['pending_draft_sha256'],background_course_services_started=False,
                live_card_ID_changes=0,live_question_ID_changes=0,production_or_app_database_writes=0,real_ai_requests=0,
                legal_compliance_or_real_population_safety_proven=False,applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,executed_blocks=6,preserved=7,transfers=6,boundary_cases=len(boundaries))))

if __name__=='__main__':main()

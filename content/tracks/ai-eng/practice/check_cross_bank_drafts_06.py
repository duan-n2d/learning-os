"""Six proposal-only safety oracles, without touching learner/app databases."""
import copy
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import yaml
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-cross-bank-drafts-06'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]

def capabilities(manifest,registry):
    if not manifest or len(set(manifest))!=len(manifest):raise ValueError('manifest')
    if any(name not in registry for name in manifest):raise ValueError('missing_source')
    return set.intersection(*(set(registry[name]) for name in manifest))

def projection(payload):
    if type(payload) is not dict:raise ValueError('object_required')
    identity=payload.get('ticket_id');status=payload.get('status')
    if type(identity) is not str or not identity.strip():raise ValueError('ticket_id')
    if type(status) is not str or status not in {'open','closed'}:raise ValueError('status')
    return dict(ticket_id=identity,status=status)

def upper(n,alpha):
    if type(n) is not int or n<1:raise ValueError('n')
    if type(alpha) not in (int,float) or not math.isfinite(alpha) or not 0<alpha<1:raise ValueError('alpha')
    return -math.expm1(math.log(alpha)/n)

def positive_precision(tp,fp):
    if any(type(v) is not int or v<0 for v in [tp,fp]):raise ValueError('counts')
    return Fraction(tp,tp+fp) if tp+fp else None

def main():
    OUT.mkdir(exist_ok=True);assert not (OUT/'native.json').exists(),'Preserve prior receipt'
    source=verify()['current_source_sha256'];doc=read(ROOT/'question-cross-bank-drafts-06.json')
    ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    originals={(q['bank'],q['number']):q for q in ledger['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,document in banks.items():
        for number,q in enumerate(document['questions'],1):assert q==originals[bank,number]['question']
    live={q['id'] for q in ledger['questions']};assert len(live)==350
    previous_files=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,6)]
    previous_sha={name:sha(ROOT/name) for name in previous_files};previous_ids=set();previous_targets=set()
    for name in previous_files:
        for d in read(ROOT/name)['drafts']:
            bank=banks[d['bank']];previous_ids.add(qid(bank['domain'],d['question']['stem']))
            previous_targets.add(qid(bank['domain'],bank['questions'][d['number']-1]['stem']))
    assert len(previous_ids)==len(previous_targets)==60
    pending=read(ROOT/'question-cross-bank-draft-progress-11.json')
    allowed={(r['bank'],r['number']) for r in pending['targets'] if not r['full_draft_written']}
    boundaries=[];observations=[];mappings=[];new_ids=set()
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,fn):
        try:fn()
        except ValueError:boundary(name,True)
        else:raise AssertionError(name)
    for d in doc['drafts']:
        key=(d['bank'],d['number']);assert key in allowed
        q=d['question'];o=d['oracle'];kind=o['kind'];old=originals[key]['id'];new=qid(banks[d['bank']]['domain'],q['stem'])
        assert old not in previous_targets and new not in live|previous_ids|new_ids;new_ids.add(new)
        assert len(q['options'])==len(set(q['options']))==4
        if kind=='source_capability_intersection':
            result=sorted(capabilities(o['manifest'],o['registry']));assert result==o['expected'] and q['answer']==1
            boundary('union_would_elevate_publish','publish' in set.union(*(set(v) for v in o['registry'].values())) and 'publish' not in result)
            boundary('empty_capability_source_denies_all',not capabilities(['A','C'],dict(o['registry'],C=[])))
            boundary('manifest_order_invariant',capabilities(['B','A'],o['registry'])==set(result))
            rejects('unknown_source_not_silently_dropped',lambda:capabilities(['A','MISSING'],o['registry']))
            rejects('empty_manifest_not_unlimited',lambda:capabilities([],o['registry']))
            rejects('duplicate_source_rejected',lambda:capabilities(['A','A'],o['registry']))
            result=dict(allowed=result,fictional_policy_only=True)
        elif kind=='shared_blob_unlink_gc':
            with sqlite3.connect(':memory:') as db:
                db.execute('PRAGMA foreign_keys=ON')
                db.executescript('CREATE TABLE blobs(id TEXT PRIMARY KEY,body TEXT NOT NULL); CREATE TABLE refs(tenant TEXT,blob TEXT REFERENCES blobs(id),PRIMARY KEY(tenant,blob));')
                db.execute('INSERT INTO blobs VALUES (?,?)',(o['blob'],o['body']))
                db.executemany('INSERT INTO refs VALUES (?,?)',[(t,o['blob']) for t in o['tenants']]);db.commit()
                def access(tenant):return db.execute('SELECT body FROM blobs JOIN refs ON refs.blob=blobs.id WHERE refs.tenant=? AND blobs.id=?',(tenant,o['blob'])).fetchall()
                def unlink(tenant):
                    with db:
                        db.execute('DELETE FROM refs WHERE tenant=? AND blob=?',(tenant,o['blob']))
                        db.execute('DELETE FROM blobs WHERE NOT EXISTS (SELECT 1 FROM refs WHERE refs.blob=blobs.id)')
                boundary('both_initial_links_read',access('T1')==access('T2')==[(o['body'],)])
                boundary('unknown_tenant_cannot_read',access('T3')==[])
                unlink('T1');first=dict(T1=access('T1'),T2=access('T2'),blobs=db.execute('SELECT COUNT(*) FROM blobs').fetchone()[0])
                boundary('unlink_revokes_T1_only',first['T1']==[] and first['T2']==[(o['body'],)] and first['blobs']==1)
                unlink('T1');boundary('repeated_unlink_preserves_T2',access('T2')==[(o['body'],)])
                unlink('T2');boundary('GC_only_after_last_link',access('T2')==[] and db.execute('SELECT COUNT(*) FROM blobs').fetchone()[0]==0)
                boundary('foreign_keys_consistent',db.execute('PRAGMA foreign_key_check').fetchall()==[])
                result=dict(after_first_unlink=first,after_last_blob_count=0,synthetic_public_non_PII=True,distributed_concurrency_tested=False)
            assert q['answer']==2
        elif kind=='guardrail_precision_base_rate':
            tp=Fraction(o['attack'])*Fraction(*o['tpr']);fp=Fraction(o['benign'])*Fraction(*o['fpr'])
            counts=[tp,o['attack']-tp,fp,o['benign']-fp];assert counts==o['expected_counts']
            assert all(v.denominator==1 for v in counts)
            precision=positive_precision(int(tp),int(fp));assert precision==Fraction(*o['expected_precision']) and q['answer']==3
            boundary('counts_cover_population',sum(counts)==1000)
            boundary('TPR_not_precision',tp/o['attack']==Fraction(9,10) and precision!=Fraction(9,10))
            boundary('FPR_has_benign_denominator',fp/o['benign']==Fraction(1,10))
            balanced=Fraction(90,90+10);boundary('same_TPR_FPR_different_prevalence_changes_precision',balanced!=precision)
            boundary('no_predictions_positive_requires_undefined_policy',positive_precision(0,0) is None)
            rejects('negative_precision_count',lambda:positive_precision(-1,2))
            result=dict(counts=[int(v) for v in counts],precision=[precision.numerator,precision.denominator],balanced_prevalence_precision=str(balanced),zero_positive_precision=None)
        elif kind=='closed_schema_projection':
            original=copy.deepcopy(o['payload']);result=projection(o['payload']);assert result==o['expected'] and q['answer']==0
            encoded=json.dumps(result,sort_keys=True);blacklist=copy.deepcopy(original);blacklist.pop('email',None)
            boundary('top_level_blacklist_leaks_nested',blacklist['contact']['email'] in json.dumps(blacklist))
            boundary('allowlist_excludes_nested_and_debug',set(result)=={'ticket_id','status'} and 'FAKE' not in encoded)
            boundary('input_unmodified',o['payload']==original)
            boundary('new_unknown_field_cannot_flow',projection(dict(original,new_unknown={'email':'OTHER-FAKE'}))==result)
            for label,payload in [('empty_id',dict(original,ticket_id=' ')),('object_id',dict(original,ticket_id={})),('wrong_status',dict(original,status='pending')),('nested_status',dict(original,status={'open':1})),('nonobject',[])]:
                rejects('projection_rejects_'+label,lambda p=payload:projection(p))
            result=dict(projected=result,serialized=encoded,arbitrary_value_PII_detection_tested=False)
        elif kind=='small_candidate_hash_match':
            digest=lambda text:hashlib.sha256(text.encode('utf-8')).hexdigest()
            hashes={v:digest(v) for v in o['candidates']};target=digest(o['target']);matches=[v for v,h in hashes.items() if h==target]
            boundary('fixture_candidate_digests_distinct',len(set(hashes.values()))==3)
            boundary('unique_candidate_match',matches==[o['target']])
            boundary('newline_changes_bytes',digest(o['target']+'\n')!=target)
            boundary('case_changes_bytes',digest(o['target'].upper())!=target)
            boundary('out_of_set_not_identified',digest('outside@example.invalid') not in hashes.values())
            result=dict(candidate_hashes=hashes,export_digest=target,matches=matches,real_person_data_used=False);assert q['answer']==1
        elif kind=='zero_failure_upper_bound':
            value=upper(o['n'],o['alpha']);assert math.isclose(value,o['expected'],abs_tol=1e-14) and q['answer']==2
            boundary('binomial_zero_probability_matches_alpha',math.isclose((1-value)**o['n'],o['alpha'],rel_tol=1e-12))
            boundary('one_trial_upper_95_percent',math.isclose(upper(1,.05),.95))
            boundary('more_zero_failure_trials_reduce_bound',0<upper(100,.05)<value<1)
            boundary('two_sided_alpha_over_two_is_different',upper(10,.025)>value)
            boundary('small_alpha_finite',0<upper(100,1e-300)<1)
            for n in [0,-1,True,1.5]:rejects('invalid_n_'+str(n),lambda n=n:upper(n,.05))
            for a in [0,1,-.1,float('nan'),True]:rejects('invalid_alpha_'+str(a),lambda a=a:upper(10,a))
            result=dict(n10=value,n100=upper(100,.05),zero_probability=(1-value)**10,IID_assumed_not_empirically_proven=True,production_safety_certified=False)
        else:raise AssertionError(kind)
        observations.append(dict(bank=d['bank'],number=d['number'],kind=kind,result=result,passed=True))
        mappings.append(dict(bank=d['bank'],number=d['number'],old_id=old,proposed_new_id=new,old_difficulty=originals[key]['question']['difficulty'],proposed_difficulty=q['difficulty'],applied=False))
    assert len(observations)==len(new_ids)==6
    assert all(sha(ROOT/name)==digest for name,digest in source.items())
    assert all(sha(ROOT/name)==digest for name,digest in previous_sha.items())
    result=dict(passed=True,drafts_checked=6,mappings=mappings,oracles=observations,boundary_cases=boundaries,python=sys.version,sqlite_version=sqlite3.sqlite_version,
                source_sha256=source,previous_draft_sha256=previous_sha,draft_sha256=sha(ROOT/'question-cross-bank-drafts-06.json'),helper_sha256=sha(Path(__file__)),
                current_questions_compared=350,previous_proposed_IDs_compared=60,live_question_ID_changes=0,prerequisite_teaching_complete=False,
                all_pair_semantic_review_complete=False,production_or_app_database_writes=0,approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=6,boundary_cases=len(boundaries),live_ID_changes=0)))

if __name__=='__main__':main()

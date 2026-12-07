"""Execute four remaining ops course blocks, actual SDK/SQLite and draft transfers."""
from collections import Counter
from contextlib import closing,redirect_stdout
import hashlib
from importlib.metadata import version
import io
import json
from pathlib import Path
import re
import sqlite3
import sys

from apply_card_stage_review import inventories

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/cross-bank-ops-remaining-prerequisite-review-05'
SECTIONS=[('ingestion-acl-freshness','## Complete-through theo manifest partition, không theo event lớn nhất'),
          ('tracing-redaction','## Không recording vẫn có thể giữ trace context'),
          ('offline-quality-gates','## RNG fixture cần gắn với case ID khi thứ tự chạy đổi'),
          ('pii-rights-bias','## Quyền dữ liệu chưa phải approval cho mọi payload gửi ra')]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blocks(text):return re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)


def main():
    assert not (OUT/'native.json').exists(),'Preserve previous receipt before rerunning'
    before=read(OUT/'before.json');selected=[]
    for slug,heading in SECTIONS:
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        assert text.count(heading+'\n')==1
        code=blocks(text.split(heading+'\n',1)[1].split('\n## ',1)[0]);assert len(code)==1
        selected.append((slug,heading,code[0]))
    preserved=0
    for name,copy in before['before_copies'].items():
        old=blocks((OUT/copy).read_text(encoding='utf-8'));current=blocks((ROOT/name).read_text(encoding='utf-8'))
        additions=[code for slug,heading,code in selected if name==f'library/{slug}.md']
        assert Counter(current)==Counter(old)+Counter(additions),name
        preserved+=len(old)
    assert preserved==6,preserved
    rows=[];spaces={}
    for slug,heading,code in selected:
        output=io.StringIO();namespace={'__name__':'course_block'}
        with redirect_stdout(output):exec(compile(code,f'{slug}:{heading}','exec'),namespace)
        rows.append(dict(slug=slug,heading=heading,code_sha256=hashlib.sha256(code.encode()).hexdigest(),stdout=output.getvalue(),passed=True))
        spaces[heading]=namespace
    boundaries=[];transfers=[]
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,function,reason=None):
        try:function()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    complete=spaces[SECTIONS[0][1]]['complete_through']
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE marks(partition_id TEXT PRIMARY KEY,complete INTEGER)')
        db.executemany('INSERT INTO marks VALUES(?,?)',[('A',100),('B',None)])
        boundary('MIN_ignores_NULL_but_contract_is_unknown',db.execute('SELECT MIN(complete) FROM marks').fetchone()[0]==100 and complete(db,['A','B']) is None)
        db.execute("DELETE FROM marks WHERE partition_id='B'");db.execute("INSERT INTO marks VALUES('C',120)")
        boundary('same_row_count_wrong_partition_not_complete',complete(db,['A','B']) is None)
        db.execute("DELETE FROM marks WHERE partition_id='C'");db.execute("INSERT INTO marks VALUES('B',0)")
        boundary('confirmed_zero_not_missing',complete(db,['A','B'])==0)
        db.execute("UPDATE marks SET complete=100 WHERE partition_id='B'")
        boundary('equal_confirmed_markers',complete(db,['A','B'])==100)
        db.execute("UPDATE marks SET complete=-1 WHERE partition_id='B'");rejects('negative_marker_rejected',lambda:complete(db,['A','B']))
        db.execute("UPDATE marks SET complete=1.5 WHERE partition_id='B'");rejects('noninteger_marker_rejected',lambda:complete(db,['A','B']))
        rejects('duplicate_manifest_rejected',lambda:complete(db,['A','A']))
        rejects('empty_manifest_rejected',lambda:complete(db,[]))
    demo=spaces[SECTIONS[1][1]]['sampling_demo']
    unsampled=demo();sampled=demo(parent_sampled=True);root=demo(has_parent=False);override=demo(force_on=True);invalid=demo(trace_id=0)
    boundary('unsampled_context_valid_not_recording',unsampled['valid'] and not unsampled['sampled'] and not unsampled['recording'] and unsampled['exports']==0)
    boundary('unsampled_W3C_context_injected',unsampled['carrier']['traceparent']=='00-'+'a'*32+'-'+'c'*16+'-00')
    boundary('sampled_parent_records_exports',sampled['sampled'] and sampled['recording'] and sampled['exports']==1 and sampled['trace_id']=='a'*32)
    boundary('root_sampler_used_without_parent',root['sampled'] and root['exports']==1 and root['trace_id']=='d'*32)
    boundary('ALWAYS_ON_override_changes_decision',override['sampled'] and override['exports']==1 and override['trace_id']=='a'*32)
    boundary('invalid_parent_falls_back_to_root',invalid['sampled'] and invalid['trace_id']=='d'*32)
    boundary('local_provider_context_restored_between_runs',demo()['exports']==0)
    rng=spaces[SECTIONS[2][1]];per_case=rng['per_case_stream'];shared=rng['shared_stream'];seed=rng['case_seed']
    boundary('shared_seed_stream_order_not_identity',shared(['A','B'],7,0.25)['A']!=shared(['B','A'],7,0.25)['A'])
    boundary('per_case_seed_order_invariant',per_case(['A','B'],'fixture-v1',0.25)==per_case(['B','A'],'fixture-v1',0.25))
    boundary('per_case_seed_identity_bound',seed('A','fixture-v1')!=seed('B','fixture-v1'))
    boundary('per_case_seed_version_bound',seed('A','fixture-v1')!=seed('A','fixture-v2'))
    for name,order in [('duplicate',['A','A']),('empty_id',['']),('nonstring',[3])]:rejects('RNG_rejects_'+name,lambda order=order:per_case(order,'fixture-v1',0.25))
    boundary('no_cases_explicit_empty_output',per_case([],'fixture-v1',0.25)=={})
    approval_space=spaces[SECTIONS[3][1]];send=approval_space['send_if_approved'];encode=approval_space['request_bytes']
    payload=dict(ticket_id='T1',status='open');principal='P1';recipient='partner@example.test';purpose='refund_update'
    approved=encode(principal,recipient,purpose,payload)
    approval=dict(principal=principal,digest=hashlib.sha256(approved).hexdigest())
    policy=dict(recipient=recipient,purpose=purpose,fields=['ticket_id','status'])
    for name,p,r,u,body,record in [
        ('wrong_principal','P2',recipient,purpose,payload,approval),
        ('wrong_recipient',principal,'other@example.test',purpose,payload,approval),
        ('wrong_purpose',principal,recipient,'other',payload,approval),
        ('extra_fields',principal,recipient,purpose,dict(payload,email='fake@example.test'),approval),
        ('changed_value',principal,recipient,purpose,dict(payload,status='closed'),approval),
        ('approval_not_same_digest',principal,recipient,purpose,payload,dict(approval,digest='0'*64)),
        ('payload_wrong_shape',principal,recipient,purpose,['T1','open'],approval)]:
        calls=[];outcome=send(p,r,u,body,record,policy,calls.append)
        boundary('outbound_blocks_'+name,not outcome['sent'] and not calls)
    calls=[];reordered=dict(reversed(list(payload.items())))
    accepted=send(principal,recipient,purpose,reordered,approval,policy,calls.append)
    boundary('approved_dispatch_exact_frozen_bytes',accepted['sent'] and calls==[approved])
    reordered['status']='changed_after_call'
    boundary('mutable_caller_not_bytes_sent',json.loads(calls[0])['payload']['status']=='open')
    rejects('nonfinite_JSON_not_dispatched',lambda:send(principal,recipient,purpose,dict(payload,status=float('nan')),approval,policy,[].append))
    selected_targets={tuple(key) for key in before['selected_targets']}
    for draft in read(ROOT/'question-cross-bank-drafts-05.json')['drafts']:
        if (draft['bank'],draft['number']) not in selected_targets:continue
        oracle=draft['oracle'];kind=oracle['kind']
        if kind=='partition_complete_through':
            with closing(sqlite3.connect(':memory:')) as db:
                db.execute('CREATE TABLE marks(partition_id TEXT PRIMARY KEY,complete INTEGER)');db.executemany('INSERT INTO marks VALUES(?,?)',oracle['rows'])
                result=complete(db,oracle['manifest']);assert result==oracle['expected_complete']
                db.execute("UPDATE marks SET complete=NULL WHERE partition_id='B'")
                missing=complete(db,oracle['manifest']);assert missing==oracle['expected_missing']
                result=dict(complete=result,missing=missing)
        elif kind=='otel_unsampled_parent_context':
            result=demo(trace_id=int(oracle['trace_id_hex'],16),parent_span_id=int(oracle['parent_span_id_hex'],16),child_span_id=int(oracle['child_span_id_hex'],16))
            assert result['trace_id']==oracle['trace_id_hex'] and result['span_id']==oracle['child_span_id_hex']
            assert result['sampled']==oracle['expected_sampled'] and result['recording']==oracle['expected_recording'] and result['exports']==oracle['expected_exports']
            assert result['carrier']['traceparent'].split('-')==['00',oracle['trace_id_hex'],oracle['child_span_id_hex'],oracle['expected_traceparent_flags']]
        elif kind=='case_scoped_fixture_RNG':
            streams=[shared(order,oracle['seed'],oracle['threshold']) for order in oracle['orders']];assert streams==oracle['expected_shared']
            scoped=[per_case(order,oracle['case_seed_prefix'],oracle['threshold']) for order in oracle['orders']]
            assert scoped[0]==scoped[1];result=dict(shared=streams,per_case=scoped)
        elif kind=='outbound_payload_approval_binding':
            p=oracle['principal'];r=oracle['recipient'];u=oracle['purpose']
            expected_bytes=encode(p,r,u,oracle['approved_payload']);record=dict(principal=p,digest=hashlib.sha256(expected_bytes).hexdigest())
            configured=dict(recipient=r,purpose=u,fields=oracle['allowed_fields'])
            attempts=[];blocked=send(p,r,u,oracle['changed_payload'],record,configured,attempts.append)
            assert blocked['sent']==oracle['expected_sent'] and len(attempts)==oracle['expected_send_calls']
            result=dict(blocked=blocked,send_calls=len(attempts),payload_changed_digest=hashlib.sha256(encode(p,r,u,oracle['changed_payload'])).hexdigest()!=record['digest'])
            assert result['payload_changed_digest']
        else:raise AssertionError(kind)
        transfers.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,result=result,passed=True))
    assert {(row['bank'],row['number']) for row in transfers}==selected_targets and len(transfers)==4
    changed={name:sha(ROOT/name) for name in before['before_copies']}
    assert all(sha(ROOT/name)==digest for name,digest in before['source_sha256'].items() if name not in changed)
    assert all(sha(ROOT/name)==digest for name,digest in before['pending_draft_sha256'].items())
    catalog=read(ROOT/'question-cross-bank-draft-progress-10.json')
    batch_keys={(d['bank'],d['number']) for d in read(ROOT/'question-cross-bank-drafts-05.json')['drafts']}
    prior_taught={(row['bank'],row['number']) for row in catalog['targets'] if row.get('prerequisite_teaching_complete')}
    assert batch_keys<=prior_taught|selected_targets
    cards,questions=inventories();original=read(ROOT/'practice/runtime-evidence/b1-card-review/before.json')
    assert cards==original['card_inventory'] and questions==original['question_ids'] and len(cards)==324 and len(questions)==350
    shared_reference=ROOT.parents[2]/'content/tracks/data-eng/library/b4-spark-watermark-lab.md'
    result=dict(passed=True,python_blocks=rows,added_python_blocks=4,preserved_existing_python_blocks=6,unchanged_blocks_reexecuted=False,
                selected_targets=before['selected_targets'],draft_fixture_transfers=transfers,boundary_cases=boundaries,
                all_eight_batch_topics_taught_cumulatively=True,prior_catalog_sha256=sha(ROOT/'question-cross-bank-draft-progress-10.json'),
                python=sys.version,sqlite_version=sqlite3.sqlite_version,opentelemetry_SDK=version('opentelemetry-sdk'),
                source_sha256=changed,helper_sha256=sha(Path(__file__)),pending_draft_sha256=before['pending_draft_sha256'],
                shared_read_only_reference_sha256={'content/tracks/data-eng/library/b4-spark-watermark-lab.md':sha(shared_reference)},
                background_course_services_started=False,real_pipeline_guarantee_HTTP_Collector_email_or_model_quality_tested=False,
                live_card_ID_changes=0,live_question_ID_changes=0,production_or_app_database_writes=0,real_ai_requests=0,
                applied_question_replacements=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,executed_blocks=4,preserved=6,transfers=4,boundary_cases=len(boundaries),OTel=version('opentelemetry-sdk'))))


if __name__=='__main__':main()

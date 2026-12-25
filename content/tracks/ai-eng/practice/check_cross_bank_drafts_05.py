"""Eight unapplied ops proposals: exact arithmetic, SQLite and actual OTel SDK."""
from contextlib import closing
from decimal import Decimal
from fractions import Fraction
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import random
import sqlite3
import sys
import time

import yaml
from opentelemetry.trace import NonRecordingSpan,SpanContext,TraceFlags,set_span_in_context
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.id_generator import IdGenerator
from opentelemetry.sdk.trace.sampling import ALWAYS_ON,ParentBased
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from check_teaching_review_chain import verify

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/question-cross-bank-drafts-05'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def qid(domain,stem):return 's_'+hashlib.sha1(('ai-eng\0'+domain+'\0'+stem.strip()).encode()).hexdigest()[:16]


def ttl_valid(created,ttl,now):
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in [created,ttl,now]):raise ValueError('finite_clocks_required')
    if ttl<0 or now<created:raise ValueError('invalid_elapsed_input')
    deadline=created+ttl
    if not math.isfinite(deadline):raise ValueError('deadline_overflow')
    return now<deadline


def standardize(counts,weights):
    if not counts or set(counts)!=set(weights):raise ValueError('slice_mismatch')
    if any(w<0 for w in weights.values()) or sum(weights.values())!=1:raise ValueError('invalid_weights')
    for correct,total in counts.values():
        if type(correct) is not int or type(total) is not int or total<=0 or not 0<=correct<=total:raise ValueError('invalid_counts')
    return sum((weights[name]*Fraction(*counts[name]) for name in counts),Fraction(0))


def complete_through(db,manifest):
    if not manifest or len(manifest)!=len(set(manifest)):raise ValueError('invalid_partition_manifest')
    rows=dict(db.execute('SELECT partition_id,complete FROM marks').fetchall())
    if set(rows)!=set(manifest) or any(v is None for v in rows.values()):return None
    if any(type(v) is not int or v<0 for v in rows.values()):raise ValueError('invalid_complete_marker')
    return db.execute('SELECT MIN(complete) FROM marks').fetchone()[0]


def kappa(counts):
    names=['both_positive','A_positive_B_negative','A_negative_B_positive','both_negative']
    if set(counts)!=set(names) or any(type(v) is not int or v<0 for v in counts.values()):raise ValueError('invalid_contingency_counts')
    pp,pn,np,nn=[counts[name] for name in names];n=pp+pn+np+nn
    if not n:raise ValueError('empty_rater_sample')
    observed=Fraction(pp+nn,n)
    chance=Fraction((pp+pn)*(pp+np)+(np+nn)*(pn+nn),n*n)
    return dict(observed=observed,chance=chance,kappa=(observed-chance)/(1-chance) if chance!=1 else None)


class FixtureIDs(IdGenerator):
    def generate_span_id(self):return int('3'*16,16)
    def generate_trace_id(self):return int('4'*32,16)


def otel_probe(parent_sampled=False,has_parent=True,override=False):
    exporter=InMemorySpanExporter()
    provider=TracerProvider(sampler=ALWAYS_ON if override else ParentBased(ALWAYS_ON),id_generator=FixtureIDs())
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    try:
        parent=SpanContext(trace_id=int('1'*32,16),span_id=int('2'*16,16),is_remote=True,trace_flags=TraceFlags(1 if parent_sampled else 0))
        context=set_span_in_context(NonRecordingSpan(parent)) if has_parent else None
        carrier={}
        with provider.get_tracer('fixture-only').start_as_current_span('child',context=context) as span:
            current=span.get_span_context();TraceContextTextMapPropagator().inject(carrier)
            result=dict(trace_id=f'{current.trace_id:032x}',span_id=f'{current.span_id:016x}',valid=current.is_valid,
                        sampled=current.trace_flags.sampled,recording=span.is_recording(),carrier=carrier)
        result['exports']=len(exporter.get_finished_spans())
        return result
    finally:provider.shutdown()


def shared_rng(order,seed,threshold):
    generator=random.Random(seed)
    return {case:generator.random()>=threshold for case in order}


def case_seed(case,prefix):return int.from_bytes(hashlib.sha256((prefix+'\0'+case).encode('utf-8')).digest(),'big')
def case_rng(order,prefix,threshold):
    if len(order)!=len(set(order)) or any(not isinstance(case,str) or not case for case in order):raise ValueError('unique_case_ids_required')
    return {case:random.Random(case_seed(case,prefix)).random()>=threshold for case in order}


def billing(attempts,successful):
    if type(successful) is not int or successful<0:raise ValueError('invalid_success_count')
    if len({row['id'] for row in attempts})!=len(attempts):raise ValueError('duplicate_attempt_id')
    known=Decimal(0);unresolved=[]
    for row in attempts:
        charged=row['charged']
        if charged is not None and type(charged) is not bool:raise ValueError('invalid_chargeability')
        if charged is None or charged is True and row['units'] is None:unresolved.append(row['id']);continue
        if charged is False:continue
        if not isinstance(row['units'],str):raise ValueError('decimal_string_required')
        value=Decimal(row['units'])
        if not value.is_finite() or value<0:raise ValueError('invalid_fee')
        known+=value
    return dict(known_units=known,known_ratio=known/successful if successful else None,unresolved=unresolved,total_complete=not unresolved)


def outbound_bytes(principal,recipient,purpose,payload):
    return json.dumps(dict(principal=principal,recipient=recipient,purpose=purpose,payload=payload),sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')


def dispatch(principal,recipient,purpose,payload,approval,policy,send):
    if recipient!=policy['recipient'] or purpose!=policy['purpose']:return dict(sent=False,reason='route_denied')
    if not isinstance(payload,dict) or not set(payload)<=set(policy['fields']):return dict(sent=False,reason='payload_fields_denied')
    if principal!=approval['principal']:return dict(sent=False,reason='approval_principal_mismatch')
    encoded=outbound_bytes(principal,recipient,purpose,payload)
    if hashlib.sha256(encoded).hexdigest()!=approval['digest']:return dict(sent=False,reason='approval_request_mismatch')
    send(encoded);return dict(sent=True,reason='approved_exact_request')


def main():
    OUT.mkdir(exist_ok=True);assert not (OUT/'native.json').exists(),'Preserve previous receipt first'
    source=verify()['current_source_sha256'];doc=read(ROOT/'question-cross-bank-drafts-05.json')
    ledger=read(ROOT/'practice/runtime-evidence/question-semantic-review/ledger-01.json')
    originals={(q['bank'],q['number']):q for q in ledger['questions']}
    banks={p.stem:yaml.safe_load(p.read_text(encoding='utf-8-sig')) for p in (ROOT/'questions').glob('*.yaml')}
    for bank,document in banks.items():
        for number,q in enumerate(document['questions'],1):assert q==originals[bank,number]['question']
    live={q['id'] for q in ledger['questions']};assert len(live)==350
    previous_files=[f'question-replacement-drafts-{i:02}.json' for i in range(1,5)]+[f'question-cross-bank-drafts-{i:02}.json' for i in range(1,5)]
    previous_sha={name:sha(ROOT/name) for name in previous_files};previous_ids=set();previous_targets=set()
    for name in previous_files:
        for draft in read(ROOT/name)['drafts']:
            bank=banks[draft['bank']];previous_ids.add(qid(bank['domain'],draft['question']['stem']))
            previous_targets.add(qid(bank['domain'],bank['questions'][draft['number']-1]['stem']))
    assert len(previous_ids)==len(previous_targets)==52
    pending=read(ROOT/'question-cross-bank-draft-progress-08.json')
    allowed={(row['bank'],row['number']):row for row in pending['targets'] if not row['full_draft_written']}
    mappings=[];observations=[];boundaries=[];new_ids=set()
    def boundary(name,condition):
        assert condition,name
        boundaries.append(dict(name=name,passed=True))
    def rejects(name,function,reason=None):
        try:function()
        except ValueError as error:boundary(name,reason is None or str(error)==reason)
        else:raise AssertionError(name)
    for draft in doc['drafts']:
        key=(draft['bank'],draft['number']);assert key in allowed
        old=originals[key]['id'];q=draft['question'];oracle=draft['oracle'];kind=oracle['kind']
        new=qid(banks[draft['bank']]['domain'],q['stem'])
        assert old not in previous_targets and new not in live|previous_ids|new_ids;new_ids.add(new)
        assert len(q['options'])==len(set(q['options']))==4
        if kind=='local_monotonic_TTL':
            valid=ttl_valid(oracle['created_mono'],oracle['ttl'],oracle['now_mono']);age=oracle['now_mono']-oracle['created_mono']
            assert valid==oracle['expected_valid'] and age==oracle['expected_age']
            boundary('wall_clock_would_falsely_accept',oracle['now_wall']<oracle['created_wall']+oracle['ttl'] and not valid)
            boundary('expiry_boundary_is_miss',not ttl_valid(20,10,30))
            boundary('before_expiry_is_hit',ttl_valid(20,10,29))
            boundary('zero_TTL_expires_immediately',not ttl_valid(20,0,20))
            info=time.get_clock_info('monotonic');boundary('actual_runtime_monotonic_clock',info.monotonic and not info.adjustable)
            for name,c,t,n in [('negative_ttl',20,-1,20),('mixed_invalid_elapsed',20,1,19),('nan',20,10,float('nan')),('bool',True,10,20)]:rejects('TTL_rejects_'+name,lambda c=c,t=t,n=n:ttl_valid(c,t,n))
            result=dict(valid=valid,age_seconds=age,deadline=oracle['created_mono']+oracle['ttl'],clock_info=dict(monotonic=info.monotonic,adjustable=info.adjustable),synthetic_readings=True,system_clock_changed=False);assert q['answer']==0
        elif kind=='slice_mix_standardization':
            weights={name:Fraction(*w) for name,w in oracle['weights'].items()};scores={};pooled={}
            for label in ['A','B']:
                scores[label]=standardize(oracle[label],weights)
                pooled[label]=Fraction(sum(c for c,n in oracle[label].values()),sum(n for c,n in oracle[label].values()))
                assert scores[label]==Fraction(*oracle['expected_standardized'][label]) and pooled[label]==Fraction(*oracle['expected_pooled'][label])
            boundary('pooled_reversal',scores['B']>scores['A'] and pooled['B']<pooled['A'])
            boundary('both_slice_scores_higher',all(Fraction(*oracle['B'][slice_])>Fraction(*oracle['A'][slice_]) for slice_ in weights))
            boundary('reweighting_order_independent',standardize(dict(reversed(list(oracle['A'].items()))),weights)==scores['A'])
            rejects('weights_must_sum_one',lambda:standardize(oracle['A'],dict(easy=Fraction(1,3),hard=Fraction(1,3))))
            rejects('missing_slice_not_silently_renormalized',lambda:standardize(dict(easy=[1,2]),weights))
            rejects('empty_slice_denominator_rejected',lambda:standardize(dict(easy=[0,0],hard=[1,2]),weights))
            rejects('success_exceeds_total_rejected',lambda:standardize(dict(easy=[3,2],hard=[1,2]),weights))
            result=dict(standardized={k:str(v) for k,v in scores.items()},pooled={k:str(v) for k,v in pooled.items()},causal_or_significance_tested=False);assert q['answer']==1
        elif kind=='partition_complete_through':
            with closing(sqlite3.connect(':memory:')) as db:
                db.execute('CREATE TABLE marks(partition_id TEXT PRIMARY KEY,complete INTEGER)');db.executemany('INSERT INTO marks VALUES(?,?)',oracle['rows'])
                complete=complete_through(db,oracle['manifest']);assert complete==oracle['expected_complete']
                db.execute("UPDATE marks SET complete=NULL WHERE partition_id='B'")
                naive=db.execute('SELECT MIN(complete) FROM marks').fetchone()[0]
                missing=complete_through(db,oracle['manifest']);assert missing==oracle['expected_missing']
                boundary('SQL_MIN_ignores_NULL_not_completeness',naive==100 and missing is None)
                db.execute("DELETE FROM marks WHERE partition_id='B'");boundary('missing_partition_not_complete',complete_through(db,oracle['manifest']) is None)
                db.execute("INSERT INTO marks VALUES('C',120)");boundary('same_count_wrong_partition_ids_not_complete',complete_through(db,oracle['manifest']) is None)
                db.execute("DELETE FROM marks WHERE partition_id='C'");db.execute("INSERT INTO marks VALUES('B',100)");boundary('equal_markers_complete',complete_through(db,oracle['manifest'])==100)
                rejects('duplicate_manifest_rejected',lambda:complete_through(db,['A','A']))
                rejects('empty_manifest_rejected',lambda:complete_through(db,[]))
                result=dict(complete=complete,missing=missing,naive_MIN_with_NULL=naive,real_pipeline_guarantees_verified=False)
            assert q['answer']==2
        elif kind=='binary_rater_kappa':
            scores=kappa(oracle['counts'])
            assert scores['observed']==Fraction(*oracle['expected_observed']) and scores['chance']==Fraction(*oracle['expected_chance']) and scores['kappa']==Fraction(*oracle['expected_kappa'])
            names=list(oracle['counts']);zero={name:0 for name in names}
            boundary('degenerate_agreement_kappa_undefined',kappa(dict(zero,both_negative=20))['kappa'] is None)
            boundary('opposite_balanced_labels_kappa_minus_one',kappa(dict(zero,A_positive_B_negative=10,A_negative_B_positive=10))['kappa']==-1)
            boundary('perfect_nonconstant_raters_kappa_one',kappa(dict(zero,both_positive=10,both_negative=10))['kappa']==1)
            rejects('empty_rater_sample_rejected',lambda:kappa(zero))
            rejects('negative_rater_count_rejected',lambda:kappa(dict(oracle['counts'],both_positive=-1)))
            rejects('bool_rater_count_rejected',lambda:kappa(dict(oracle['counts'],both_positive=True)))
            result={name:str(value) for name,value in scores.items()};assert q['answer']==2
        elif kind=='otel_unsampled_parent_context':
            result=otel_probe()
            assert result['trace_id']==oracle['trace_id_hex'] and result['span_id']==oracle['child_span_id_hex'] and result['valid']
            assert result['sampled']==oracle['expected_sampled'] and result['recording']==oracle['expected_recording'] and result['exports']==oracle['expected_exports']
            assert result['carrier']['traceparent'].split('-')==['00',oracle['trace_id_hex'],oracle['child_span_id_hex'],oracle['expected_traceparent_flags']]
            sampled=otel_probe(parent_sampled=True);root=otel_probe(has_parent=False);override=otel_probe(override=True)
            boundary('sampled_remote_parent_records_child',sampled['recording'] and sampled['sampled'] and sampled['exports']==1 and sampled['trace_id']==oracle['trace_id_hex'])
            boundary('root_sampler_only_without_parent',root['exports']==1 and root['trace_id']=='4'*32)
            boundary('explicit_ALWAYS_ON_can_override_parent',override['exports']==1 and override['sampled'] and override['trace_id']==oracle['trace_id_hex'])
            boundary('unsampled_context_still_propagated',result['carrier']['traceparent'].endswith('-00') and result['exports']==0)
            result.update(comparisons=dict(sampled_parent=sampled,no_parent=root,explicit_override=override),fixed_fixture_ids=True,collector_or_HTTP_tested=False);assert q['answer']==0
        elif kind=='case_scoped_fixture_RNG':
            observed=[shared_rng(order,oracle['seed'],oracle['threshold']) for order in oracle['orders']];assert observed==oracle['expected_shared']
            scoped=[case_rng(order,oracle['case_seed_prefix'],oracle['threshold']) for order in oracle['orders']]
            boundary('shared_seed_not_case_invariant',observed[0]['A']!=observed[1]['A'])
            boundary('case_seed_order_invariant',scoped[0]==scoped[1])
            boundary('case_seed_version_bound',case_seed('A','fixture-v1')!=case_seed('A','fixture-v2'))
            boundary('case_seed_identity_bound',case_seed('A','fixture-v1')!=case_seed('B','fixture-v1'))
            rejects('duplicate_case_ids_rejected',lambda:case_rng(['A','A'],'fixture-v1',0.25))
            rejects('empty_case_id_rejected',lambda:case_rng([''],'fixture-v1',0.25))
            result=dict(shared=observed,case_scoped=scoped,draws=[random.Random(7).random()],live_model_reproducibility_tested=False);assert q['answer']==1
        elif kind=='billing_chargeability_unknown':
            actual=billing(oracle['attempts'],oracle['successful_tasks'])
            assert actual['known_units']==Decimal(oracle['expected_known_units']) and actual['known_ratio']==Decimal(oracle['expected_known_ratio']) and actual['unresolved']==oracle['expected_unresolved'] and not actual['total_complete']
            boundary('zero_success_has_no_ratio',billing(oracle['attempts'],0)['known_ratio'] is None)
            fractional=billing([dict(id='p',charged=True,units='0.1'),dict(id='q',charged=True,units='0.2')],1)
            boundary('decimal_sum_exact',fractional['known_units']==Decimal('0.3'))
            boundary('known_noncharged_quote_not_fee',billing([dict(id='q',charged=False,units='5')],1)['known_units']==0)
            boundary('known_charged_missing_price_unresolved',billing([dict(id='q',charged=True,units=None)],1)['unresolved']==['q'])
            rejects('duplicate_attempt_not_double_counted',lambda:billing([oracle['attempts'][0]]*2,1))
            rejects('negative_fee_rejected',lambda:billing([dict(id='q',charged=True,units='-1')],1))
            rejects('nonfinite_fee_rejected',lambda:billing([dict(id='q',charged=True,units='NaN')],1))
            rejects('integer_not_chargeability_bool',lambda:billing([dict(id='q',charged=1,units='1')],1))
            result={**actual,'known_units':str(actual['known_units']),'known_ratio':str(actual['known_ratio'])};assert q['answer']==3
        elif kind=='outbound_payload_approval_binding':
            calls=[];principal=oracle['principal'];recipient=oracle['recipient'];purpose=oracle['purpose']
            approved=outbound_bytes(principal,recipient,purpose,oracle['approved_payload'])
            approval=dict(principal=principal,digest=hashlib.sha256(approved).hexdigest())
            policy=dict(recipient=recipient,purpose=purpose,fields=oracle['allowed_fields'])
            blocked=dispatch(principal,recipient,purpose,oracle['changed_payload'],approval,policy,calls.append)
            assert blocked['sent']==oracle['expected_sent'] and len(calls)==oracle['expected_send_calls']
            changed_status=dict(oracle['approved_payload'],status='closed')
            status=dispatch(principal,recipient,purpose,changed_status,approval,policy,calls.append)
            boundary('same_allowed_fields_changed_values_need_approval',not status['sent'] and status['reason']=='approval_request_mismatch' and not calls)
            other_principal=dispatch('P2',recipient,purpose,oracle['approved_payload'],approval,policy,calls.append)
            boundary('other_principal_not_same_approval',not other_principal['sent'] and not calls)
            wrong_purpose=dispatch(principal,recipient,'other',oracle['approved_payload'],approval,policy,calls.append)
            boundary('wrong_purpose_not_same_route',not wrong_purpose['sent'] and not calls)
            accepted=dispatch(principal,recipient,purpose,dict(reversed(list(oracle['approved_payload'].items()))),approval,policy,calls.append)
            boundary('approved_request_dispatches_exact_frozen_bytes',accepted['sent'] and calls==[approved])
            result=dict(blocked=blocked,changed_status=status,approved=accepted,blocked_attempt_send_calls=0,final_spy_calls=len(calls),actual_email_or_authentication_tested=False);assert q['answer']==2
        else:raise AssertionError(kind)
        observations.append(dict(bank=draft['bank'],number=draft['number'],kind=kind,result=result,passed=True))
        mappings.append(dict(bank=draft['bank'],number=draft['number'],old_id=old,proposed_new_id=new,old_difficulty=originals[key]['question']['difficulty'],proposed_difficulty=q['difficulty'],applied=False))
    assert len(observations)==len(new_ids)==8
    assert all(sha(ROOT/name)==digest for name,digest in source.items())
    assert all(sha(ROOT/name)==digest for name,digest in previous_sha.items())
    result=dict(passed=True,drafts_checked=8,mappings=mappings,oracles=observations,boundary_cases=boundaries,
                python=sys.version,sqlite_version=sqlite3.sqlite_version,opentelemetry_SDK=version('opentelemetry-sdk'),
                source_sha256=source,previous_draft_sha256=previous_sha,draft_sha256=sha(ROOT/'question-cross-bank-drafts-05.json'),helper_sha256=sha(Path(__file__)),
                current_questions_compared=350,previous_proposed_IDs_compared=52,live_question_ID_changes=0,
                actual_OTel_SDK_and_SQLite_executed=True,prerequisite_teaching_complete=False,all_pair_semantic_review_complete=False,
                live_model_provider_bill_or_actual_email_tested=False,production_or_app_database_writes=0,
                approval_received=False,applied=False,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,drafts=8,boundary_cases=len(boundaries),OTel=version('opentelemetry-sdk'),live_ID_changes=0)))


if __name__=='__main__':main()

"""B6 arithmetic, actual OpenTelemetry SDK export, versioned local serving and offline replay."""
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import importlib.metadata
import json
import math
import os
import site
import sqlite3
import statistics
from run_offline import run_suite

# Private test dependency, never an application dependency or remote collector.
site.addsitedir(str(Path(os.environ['TEMP'])/'ai-b6-otel'))
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/b6-card-review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def nearest(values,p):return sorted(values)[math.ceil(len(values)*p)-1]

def main():
    review=read(OUT/'review.json');cards={r['front']:r['after'] for r in review['rows']}
    assert len(cards)==44 and all(sha(ROOT/n)==h for n,h in review['source_sha256'].items())
    observations={}
    suite=run_suite(stage='b6')
    assert suite['passed'] and len(suite['checks'])==145
    assert {'detect-regression','rollback','trace-no-raw-payload'} <= {c['id'] for c in suite['checks'] if c['passed']}
    (OUT/'bound-regression-suite.json').write_text(json.dumps(suite,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    observations['actual_reference_regression']=dict(checks=145,mutation_detected=True,rollback_passed=True,
        provider_calls=0,model_quality_measured=False)
    relevant={'d1','d2'};ranking=['d1','d1','x'];unique=set(ranking)
    recall=len(unique&relevant)/len(relevant);hit=int(bool(unique&relevant))
    assert recall==.5 and hit==1
    reciprocal=[1/1,1/2,0];assert sum(reciprocal)/len(reciprocal)==.5
    observations['retrieval_metric_units']=dict(recall=.5,hit=1,mrr=.5,duplicate_id_not_double_counted=True,
        zero_relevant_policy='Undefined per-query recall here; report separately, do not divide by zero.',
        corpus='Manual relevance labels, not an embedding/model quality measurement.')
    # A semantically true claim may be absent from context; a supported one may copy a stale fact.
    claims=[dict(true=True,supported=False,relevant=True),dict(true=False,supported=True,relevant=True),
            dict(true=True,supported=True,relevant=False)]
    assert all(len({tuple(c.values()) for c in claims})==3 for _ in [0])
    observations['independent_answer_dimensions']=dict(authored_claim_cases=claims,
        limits='Manual oracle labels illustrate different dimensions, not a trained claim classifier or judge.')
    first_order={'winner':'A'};reversed_order={'winner':'B'}
    # Both pick first displayed position; after mapping to answer identity they disagree.
    retained=int(first_order['winner']==reversed_order['winner']);assert retained==0
    observations['judge_position_selection']=dict(pair_count=1,consistent=0,retained_fraction=0,
        retained_accuracy=None,rule='Empty retained subset is not perfect reliability.',real_judge_called=False)
    short={'quality':1,'words':10};long={'quality':1,'words':100}
    length_picker=max([short,long],key=lambda x:x['words']);assert length_picker==long
    observations['judge_length_negative_control']=dict(equal_authored_quality=True,length_only_selector_picks_long=True,
        evidence_of_real_model_bias=False,self_preference_measured=False)
    legitimate=10;blocked_good=2;attacks=5;missed_bad=1
    assert blocked_good/legitimate==.2 and missed_bad/attacks==.2
    assert blocked_good/(blocked_good+attacks-missed_bad)!=blocked_good/legitimate
    observations['guardrail_denominators']=dict(false_positive_rate=.2,false_negative_rate=.2,
        blocked_total=6,blocked_fraction_all_requests=6/15,false_share_of_blocks=2/6,
        labels='Synthetic oracle; positive means harmful and block is the positive decision.')

    costs=[('A','1',False),('A','1',True),('B','2',True),('C','2',True),('D','1',True),('E','5',False)]
    total=sum(Decimal(c) for _,c,_ in costs);successes={task for task,_,ok in costs if ok}
    assert total==12 and len(successes)==4 and total/len(successes)==3
    omitted=sum(Decimal(c) for task,c,_ in costs if task in successes)/len(successes)
    assert omitted==Decimal('1.75')
    observations['cost_per_distinct_successful_task']=dict(all_attempts_cost=str(total),distinct_success_tasks=4,
        cost_per_success='3',wrongly_excluding_failed_task_cost=str(omitted),zero_success=None,
        unit='Synthetic cost units, not current provider prices; scope excludes unmeasured infrastructure explicitly.')
    write=100*Decimal('.015')+20*Decimal('.02')
    read_cost=100*Decimal('.002')+20*Decimal('.02')
    plain=100*Decimal('.01')+20*Decimal('.02')
    assert write>plain and write+read_cost<2*plain
    usage={'cache_read_input_tokens':80,'cache_creation_input_tokens':10,'input_tokens':10}
    assert sum(usage.values())==100
    observations['provider_cache_accounting_reference']=dict(cache_write=str(write),cache_read=str(read_cost),
        uncached=str(plain),first_write_more_expensive=True,two_requests_total_cheaper=True,
        synthetic_usage=usage,total_input_tokens=100,provider_api_called=False,
        limits='Invented prices and eligible-prefix assumptions; no provider cache hit or latency measured.')
    route_first=Decimal('.1');fallback=Decimal('.4')
    assert route_first+fallback>fallback
    observations['routing_fallback_cost']=dict(failed_first_plus_fallback=str(route_first+fallback),
        direct_fallback_cost=str(fallback),model_quality_or_router_accuracy_measured=False)
    events=[('headers',10),('metadata',20),('answer_token',80),('done',200)]
    assert next(t for k,t in events if k=='answer_token')==80
    observations['ttft_clock_reference']=dict(authored_events_ms=events,ttft_ms=80,completion_ms=200,
        real_provider_ttft_measured=False)
    old=[100]*19+[10000];new=[50]*18+[3000]*2
    assert statistics.mean(old)==595 and statistics.mean(new)==345
    assert nearest(old,.95)==100 and nearest(new,.95)==3000
    assert nearest([10,20,100],.95)==100
    assert statistics.quantiles([10,20,100],n=100,method='inclusive')[94]==92
    observations['latency_quantile_methods']=dict(old_mean=595,new_mean=345,old_p95=100,new_p95=3000,
        three_point_nearest_p95=100,three_point_inclusive_p95=92,simulated_durations=True,
        real_production_tail_or_sla_measured=False)
    old_easy=90/100;old_hard=60/100;new_easy=95/100;new_hard=5/10
    old_rate=(90+60)/200;observed=(95+5)/110;balanced=(new_easy+new_hard)/2
    assert observed>old_rate and balanced<old_rate and new_hard<old_hard
    observations['canary_workload_selection']=dict(old_balanced_rate=old_rate,new_skewed_rate=observed,
        new_equal_mix_rate=balanced,new_hard_rate=new_hard,causal_or_significance_claim=False)

    exporter=InMemorySpanExporter();provider=TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter));tracer=provider.get_tracer('ai-b6-card-reference')
    base=1_000_000_000
    root=tracer.start_span('task-A',start_time=base,attributes={'prompt.version':'v1','index.version':'v3'})
    ctx=trace.set_span_in_context(root)
    retrieval=tracer.start_span('retrieval',context=ctx,start_time=base,attributes={'source.id':'d1','source.version':'v3'})
    rerank=tracer.start_span('rerank',context=ctx,start_time=base+40_000_000)
    retrieval.end(end_time=base+60_000_000);rerank.end(end_time=base+100_000_000)
    root.end(end_time=base+100_000_000)
    # This second task did execute a synthetic retrieval, but intentionally omitted its span.
    retrieved_b=['d2'];assert retrieved_b
    root_b=tracer.start_span('task-B',start_time=base+200_000_000)
    root_b.end(end_time=base+250_000_000)
    provider.force_flush();spans=list(exporter.get_finished_spans())
    assert len(spans)==4
    roots=[s for s in spans if s.parent is None];assert len(roots)==2
    children=[s for s in spans if s.parent is not None];assert len(children)==2
    assert all(s.parent.span_id==root.get_span_context().span_id for s in children)
    assert all(s.context.trace_id==root.get_span_context().trace_id for s in children)
    assert root_b.get_span_context().trace_id!=root.get_span_context().trace_id
    assert sum(s.end_time-s.start_time for s in children)==120_000_000
    expected_retrieval_tasks=2;observed_retrieval_tasks=sum(s.name=='retrieval' for s in spans)
    assert observed_retrieval_tasks/expected_retrieval_tasks==.5
    serialized=[dict(name=s.name,trace_id=f'{s.context.trace_id:032x}',span_id=f'{s.context.span_id:016x}',
        parent_span_id=None if s.parent is None else f'{s.parent.span_id:016x}',
        start_time=s.start_time,end_time=s.end_time,attributes=dict(s.attributes)) for s in spans]
    assert '@' not in json.dumps(serialized) and 'api_fake_' not in json.dumps(serialized)
    (OUT/'otel-spans.json').write_text(json.dumps(serialized,indent=2)+'\n',encoding='utf-8')
    observations['actual_otel_sdk_export']=dict(sdk_version=importlib.metadata.version('opentelemetry-sdk'),
        exported_spans=4,roots=2,children=2,parents_and_trace_ids_verified=True,
        root_ms=100,sum_overlapping_child_ms=120,required_retrieval_coverage=.5,
        export='Real SDK SimpleSpanProcessor/InMemorySpanExporter, no collector or network',
        timings='Explicit synthetic start/end timestamps; not a runtime speed benchmark.',
        privacy='Only allowlisted fake IDs/versions manually attached; does not prove SDK auto-redacts payloads.')
    provider.shutdown()

    db=sqlite3.connect(':memory:')
    db.executescript("CREATE TABLE doc(id TEXT PRIMARY KEY,version INTEGER,active INTEGER,tenant TEXT); INSERT INTO doc VALUES('d1',1,1,'A'); CREATE TABLE cache(doc TEXT,version INTEGER,answer TEXT); INSERT INTO cache VALUES('d1',1,'old-answer');")
    db.execute("UPDATE doc SET version=2,active=0 WHERE id='d1'")
    stale=db.execute('SELECT answer FROM cache').fetchone()[0];assert stale=='old-answer'
    safe=db.execute('SELECT c.answer FROM cache c JOIN doc d ON d.id=c.doc AND d.version=c.version WHERE d.active=1 AND d.tenant=?',('A',)).fetchall()
    assert safe==[]
    # Late event must not resurrect an older version.
    updated=db.execute("UPDATE doc SET version=1,active=1 WHERE id='d1' AND version<1").rowcount
    assert updated==0
    record=db.execute('SELECT version,active FROM doc').fetchone();assert record==(2,0)
    observations['actual_sqlite_stale_cache_and_tombstone']=dict(naive_cache_serves_old=True,
        version_active_scope_join_denies=True,late_old_upsert_denied=True,
        physical_delete_all_replicas_proved=False)
    text='same synthetic text';h=hashlib.sha256(text.encode()).hexdigest()
    first={'content':h,'encoder':'v1','parser':'p1','tenant':'A','policy':'g1'}
    second={**first,'encoder':'v2'};third={**first,'policy':'g2'}
    key=lambda obj:hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
    assert key(first)!=key(second) and key(first)!=key(third)
    observations['content_hash_not_full_contract']=dict(content_hash_equal=True,encoder_change_misses=True,
        policy_change_misses=True,fixture_key_not_production_code=True,
        privacy_or_embedding_compatibility_proved=False)
    # Link rather than rewrite historical artifacts from the earlier question review.
    prior_path=ROOT/'practice/runtime-evidence/llmops-question-review/native-references.json'
    prior=read(prior_path)
    assert prior['passed'] and prior['reference_sha256']==sha(ROOT/'practice/reference.py')
    observations['prior_question_phase_receipt']=dict(sha256=sha(prior_path),unchanged_reference=True,
        reused_coverage=prior['observations']['required_span_coverage']['coverage'],
        scope='Earlier synthetic span fixture 75%, separate from the new actual SDK fixture 50%; not rerun or conflated.')
    for name,anchor in [('MRR (Mean Reciprocal Rank)','0.5'),('Cost per successful task','12'),
                        ('Latency p95','92'),('Time to first token (TTFT)','80'),
                        ('False positive của guardrail','20%')]:assert anchor in cards[name]['example']
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),groups=len(observations),
        source_sha256=review['source_sha256'],helper_sha256=sha(Path(__file__)),
        reference_sha256=sha(ROOT/'practice/reference.py'),runner_sha256=sha(ROOT/'practice/run_offline.py'),
        receipts={name:sha(OUT/name) for name in ['bound-regression-suite.json','otel-spans.json']},
        observations=observations,external_model_calls=0,project_database_writes=0,
        limits=['Real local OpenTelemetry SDK/SQLite and unchanged teaching reference; no production collector, D1 or provider.',
          'Prices, latency, relevance and judge labels are synthetic references, not measured product quality or current prices.',
          'No real encoder, PII reconstruction/deletion or live prompt-cache experiment.',
          'Role/portfolio guidance is scoped educational practice, not hiring or career outcome evidence.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,groups=len(observations),reference_checks=145,actual_otel_spans=4)))

if __name__=='__main__':main()

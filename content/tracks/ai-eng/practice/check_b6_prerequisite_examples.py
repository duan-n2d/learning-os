"""Execute B6 teaching code and real OTel SDK exports with declared synthetic data."""
from pathlib import Path
from contextlib import redirect_stdout
from fractions import Fraction
import hashlib
import importlib.metadata
import io
import json
import os
import re
import site

site.addsitedir(str(Path(os.environ['TEMP'])/'ai-b6-otel'))
from opentelemetry.trace import set_span_in_context, Status, StatusCode
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.id_generator import IdGenerator
from opentelemetry.sdk.trace.sampling import ALWAYS_ON
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'practice/runtime-evidence/b6-prerequisite-review'
NAMES = ['tracing-redaction','cache-cost-worked-example','evaluation-rubric-lab','llmops-evaluation-guardrails']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class FixedIds(IdGenerator):
    """Deterministic test IDs, never a production ID-generation recommendation."""
    def __init__(self):
        self.span = self.trace = 0
    def generate_span_id(self):
        self.span += 1
        return self.span
    def generate_trace_id(self):
        self.trace += 1
        return self.trace


def critical_path_export(namespace):
    exporter = InMemorySpanExporter()
    provider = TracerProvider(id_generator=FixedIds(),sampler=ALWAYS_ON,shutdown_on_exit=False)
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer('b6-article-critical-path')
    base = 1_700_000_000_000_000_000
    try:
        root = tracer.start_span('task',start_time=base)
        context = set_span_in_context(root)
        for name,(start,end) in namespace['intervals'].items():
            span = tracer.start_span(name,context=context,start_time=base+start*1_000_000)
            span.end(end_time=base+end*1_000_000)
        root.end(end_time=base+namespace['root_ms']*1_000_000)
        assert provider.force_flush()
        spans = exporter.get_finished_spans()
        assert len(spans)==5 and len({span.context.trace_id for span in spans})==1
        parent_id = root.get_span_context().span_id
        children = [span for span in spans if span.name!='task']
        assert len(children)==4 and all(span.parent.span_id==parent_id for span in children)
        root_ms = next((span.end_time-span.start_time)//1_000_000 for span in spans if span.name=='task')
        total_ms = sum((span.end_time-span.start_time)//1_000_000 for span in children)
        assert root_ms==130 and total_ms==180
        return dict(exported_spans=[dict(name=s.name,start_ms=(s.start_time-base)//1_000_000,end_ms=(s.end_time-base)//1_000_000,
                    span_id=s.context.span_id,parent_span_id=None if s.parent is None else s.parent.span_id)
                    for s in sorted(spans,key=lambda s:s.name)],
                    root_ms=root_ms,sum_child_ms=total_ms,synthetic_timestamps=True,
                    actual_parallel_io_or_latency_benchmark=False)
    finally:
        provider.shutdown()


class SuccessOnlyExporter(SpanExporter):
    def __init__(self):
        self.received,self.kept = [],[]
    def export(self,spans):
        for span in spans:
            item = dict(task_id=span.attributes['task_id'],outcome=span.attributes['outcome'])
            self.received.append(item)
            if item['outcome']=='success':self.kept.append(item)
        return SpanExportResult.SUCCESS
    def shutdown(self):
        pass


def sampled_exports(namespace):
    groups = []
    for name in ['small_workload','large_workload']:
        exporter = SuccessOnlyExporter()
        provider = TracerProvider(id_generator=FixedIds(),sampler=ALWAYS_ON,shutdown_on_exit=False)
        provider.add_span_processor(SimpleSpanProcessor(exporter))
        tracer = provider.get_tracer('b6-article-outcome-filter')
        try:
            for task in namespace[name]:
                with tracer.start_as_current_span('task',attributes={'task_id':task['task_id']}) as span:
                    span.set_attribute('outcome',task['outcome'])
                    span.set_status(Status(StatusCode.OK if task['outcome']=='success' else StatusCode.ERROR))
            assert provider.force_flush()
            assert exporter.received==namespace[name]
            assert exporter.kept==namespace['export_success_only'](namespace[name])
            groups.append(dict(name=name,instrumented_root_spans=len(exporter.received),kept=exporter.kept,
                               workload_success_rate=str(Fraction(len(exporter.kept),len(exporter.received)))))
        finally:
            provider.shutdown()
    assert groups[0]['kept']==groups[1]['kept']
    assert [g['instrumented_root_spans'] for g in groups]==[4,16]
    assert [g['workload_success_rate'] for g in groups]==['1','1/4']
    return dict(groups=groups,real_sdk_and_custom_exporter=True,collector_tail_sampler_tested=False,
                upstream_sampler='ALWAYS_ON',head_sampling_dropped_spans=False,
                upstream_instrumentation_deliberately_dropped_spans=False)


def main():
    assert not (OUT/'native.json').exists(), 'Preserve runtime receipt'
    rows,spaces,cases = [],{},[]
    for slug,count in zip(NAMES,[2,2,1,0]):
        text=(ROOT/f'library/{slug}.md').read_text(encoding='utf-8')
        blocks=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)
        assert len(blocks)==count
        for number,block in enumerate(blocks,1):
            namespace,output={'__name__':'__main__'},io.StringIO()
            with redirect_stdout(output):exec(compile(block,slug+f':block-{number}','exec'),namespace)
            spaces[slug,number]=namespace
            rows.append(dict(slug=slug,block=number,passed=True,stdout=output.getvalue(),code_sha256=hashlib.sha256(block.encode()).hexdigest()))
    totals=spaces['cache-cost-worked-example',2]['totals']
    for value in [0,-1,True,2.5]:
        try:totals(value)
        except ValueError as exc:assert str(exc)=='positive_request_count_required'
        else:raise AssertionError('Invalid request count accepted')
        cases.append(dict(name='cache_invalid_n',input=value,passed=True))
    assert totals(3)==(7,6)
    cases.append(dict(name='cache_three_requests_still_more_expensive',passed=True))
    paired=spaces['evaluation-rubric-lab',1]['paired_report']
    assert paired([(False,False)]*3)['half_credit_score']==Fraction(1,2)
    assert paired([(False,False)]*3)['accuracy_B']==0
    assert paired([(True,True)]*3)['half_credit_score']==Fraction(1,2)
    assert paired([(True,True)]*3)['accuracy_B']==1
    cases.extend([dict(name='all_wrong_ties_are_not_accuracy_half',passed=True),dict(name='all_correct_ties_are_not_accuracy_half',passed=True)])
    pairs=spaces['evaluation-rubric-lab',1]['pairs']
    assert paired([(b,a) for a,b in pairs])['half_credit_score']==Fraction(3,8)
    cases.append(dict(name='swapping_A_B_complements_half_credit_score',passed=True))
    for value,error in [([], 'empty_pairs'), ([(1,True)],'binary_outcomes_required'), ([(True,False,True)],'binary_outcomes_required')]:
        try:paired(value)
        except ValueError as exc:assert str(exc)==error
        else:raise AssertionError(error)
        cases.append(dict(name=error,passed=True))
    durations=spaces['tracing-redaction',1]['durations']
    assert durations['prepare']+max(40,durations['retrieve_policy'])+durations['answer']==110
    assert durations['prepare']+max(durations['read_ticket'],40)+durations['answer']==130
    cases.extend([dict(name='shorter_bottleneck_switches_critical_branch',passed=True),dict(name='speeding_noncritical_branch_does_not_change_root',passed=True)])
    critical=critical_path_export(spaces['tracing-redaction',1])
    sampling=sampled_exports(spaces['tracing-redaction',2])
    result=dict(passed=True,python_blocks=rows,boundary_cases=cases,
                opentelemetry_sdk=importlib.metadata.version('opentelemetry-sdk'),critical_path_export=critical,outcome_conditioned_export=sampling,
                source_sha256={f'library/{n}.md':sha(ROOT/f'library/{n}.md') for n in NAMES},helper_sha256=sha(Path(__file__)),
                actual_provider_prices_or_usage_or_latency_benchmark=False,live_judge_or_statistical_significance_tested=False,
                external_collector_or_network_export=False,production_database_writes=0,real_model_calls=0,seeded=False,deployed=False)
    (OUT/'native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,python_blocks=len(rows),boundary_cases=len(cases),otel_spans=5+4+16,sdk=result['opentelemetry_sdk'])))


if __name__=='__main__':
    main()

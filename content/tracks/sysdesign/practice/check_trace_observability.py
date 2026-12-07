"""Actual OpenTelemetry/W3C propagation over HTTP,plus explicit synthetic SLI arithmetic."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from urllib.request import Request,urlopen
from math import ceil
from importlib.metadata import version
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    paths=['learn/observability.yaml','questions/reliability.yaml','decks/sd-comm-reliability.yaml']
    hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old={p['path']:p['sha256'] for p in initial['source_files']};assert all(sha==old[p] for p,sha in hashes.items())
    provider=TracerProvider();exporter=InMemorySpanExporter();provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer=provider.get_tracer('sysdesign.review');propagator=TraceContextTextMapPropagator();received=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            assert self.path in ['/valid','/invalid']
            incoming={k.lower():v for k,v in self.headers.items()}
            parent=propagator.extract(incoming)
            with tracer.start_as_current_span('server'+self.path,context=parent,kind=SpanKind.SERVER):
                with tracer.start_as_current_span('sqlite'+self.path):
                    db=sqlite3.connect(':memory:')
                    try:assert db.execute('SELECT 1').fetchone()==(1,)
                    finally:db.close()
            received.append(incoming.get('traceparent'))
            body=b'{"ok":true}';self.send_response(200);self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with tracer.start_as_current_span('client.operation',kind=SpanKind.CLIENT):
            carrier={};propagator.inject(carrier)
            with urlopen(Request(f'http://127.0.0.1:{server.server_port}/valid',headers=carrier),timeout=5) as response:
                assert response.status==200 and json.loads(response.read())['ok']
        invalid='00-'+'0'*32+'-'+'1'*16+'-01'
        with urlopen(Request(f'http://127.0.0.1:{server.server_port}/invalid',headers={'traceparent':invalid}),timeout=5) as response:
            assert response.status==200
        assert provider.force_flush()
        spans={s.name:s for s in exporter.get_finished_spans()}
        assert len(spans)==5
        client=spans['client.operation'];valid=spans['server/valid'];child=spans['sqlite/valid'];other=spans['server/invalid']
        assert valid.context.trace_id==client.context.trace_id==child.context.trace_id
        assert valid.parent.span_id==client.context.span_id and child.parent.span_id==valid.context.span_id
        assert other.context.trace_id!=client.context.trace_id and other.parent is None
        assert received==[carrier['traceparent'],invalid]
        def nearest_rank(data,p):return sorted(data)[ceil(len(data)*p)-1]
        group_a=[1]*10000;group_b=[1000]*100
        global_p99=nearest_rank(group_a+group_b,.99);average_p99=(nearest_rank(group_a,.99)+nearest_rank(group_b,.99))/2
        assert global_p99==1 and average_p99==500.5
        minutes=30*24*60;time_budget_minutes=minutes*.001
        total_requests,bad_requests=100000,5000;request_budget=total_requests*.001
        assert abs(time_budget_minutes-43.2)<1e-9 and request_budget==100
        result=dict(passed=True,scope='Actual OTel SDK and two HTTP requests;math uses constructed latency/traffic samples,not production measurements',
            opentelemetry_sdk_version=version('opentelemetry-sdk'),source_sha256=hashes,
            trace=dict(valid_header_propagated=True,client_server_child_parent_links_verified=True,invalid_zero_trace_id_starts_new_trace=True,
                spans=[dict(name=s.name,trace_id=f'{s.context.trace_id:032x}',span_id=f'{s.context.span_id:016x}',
                    parent_span_id=f'{s.parent.span_id:016x}' if s.parent else None,kind=s.kind.name) for s in spans.values()],
                http_requests=2,collector_or_remote_export_tested=False,sampling_completeness_tested=False),
            percentile_math=dict(convention='nearest rank',group_sizes=[10000,100],group_p99=[1,1000],
                unweighted_average_of_group_p99=average_p99,combined_p99=global_p99,synthetic_milliseconds=True),
            error_budget_math=dict(window_minutes=minutes,time_slo=.999,time_budget_minutes=time_budget_minutes,
                hypothetical_bad_minutes=1,time_slo_met=(minutes-1)/minutes>=.999,total_requests=total_requests,bad_requests=bad_requests,
                request_budget=request_budget,request_sli=(total_requests-bad_requests)/total_requests,
                request_slo_met=(total_requests-bad_requests)/total_requests>=.999,
                conversion_between_request_budget_and_downtime_minutes_not_general=True),
            fixture_sqlite_queries=2,project_database_writes=0,external_network_calls=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
    finally:
        server.shutdown();server.server_close();thread.join(5);provider.shutdown()
    assert not thread.is_alive();result['http_server_stopped']=True;result['tracer_provider_shutdown']=True
    (E/'trace-observability-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,otel_sdk=version('opentelemetry-sdk'),spans=5,http_requests=2,
        parent_links_verified=True,invalid_context_rejected=True,global_p99=global_p99,average_of_group_p99=average_p99,
        time_budget_minutes=time_budget_minutes,request_budget=request_budget)))

if __name__=='__main__':main()

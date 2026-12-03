"""Evaluate the deterministic B5 service, actual loopback HTTP, cache boundaries and engine denials."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse, hashlib, html, json, statistics, threading, time, urllib.request, urllib.error
from pathlib import Path
from b5_service import MetricService, execute_sql, hypothetical_cost, AI_BASELINE, REFERENCE

HERE = Path(__file__).resolve().parent
PERIOD = {'start':'2026-01-01','end':'2026-01-03'}


@contextmanager
def endpoint(service):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_POST(self):
            if self.path != '/metric': self.send_error(404); return
            actor = {'Bearer lab-maria':'maria','Bearer lab-tuan':'tuan'}.get(self.headers.get('Authorization'))
            if actor is None: self.send_error(401); return
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0 < length <= 2048: self.send_error(413); return
                request=json.loads(self.rfile.read(length).decode('utf-8'))
            except (ValueError,UnicodeError): self.send_error(400); return
            result=service.query(actor,request,'HTTP-'+str(len(service.trace.events)))
            body=json.dumps(result).encode()
            self.send_response(200); self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
    # Only one HTTP caller in this fixture; shared mutable cache is not a production concurrency model.
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try: yield f'http://127.0.0.1:{server.server_port}/metric'
    finally: server.shutdown();server.server_close();thread.join()


def run():
    fixture=HERE/'fixtures/b5-eval.json'
    service=MetricService();outcomes=[];latencies=[]
    for case in json.loads(fixture.read_text(encoding='utf-8')):
        request={**PERIOD,**case['request']};before=service.executions;start=time.perf_counter()
        result=service.query(case['actor'],request,case['id']);latencies.append((time.perf_counter()-start)*1000)
        assert result['status']==case['expected_status'],(case['id'],result)
        if 'expected_rows' in case: assert result['rows']==case['expected_rows'],(case['id'],result)
        if result['status']!='answered': assert before==service.executions,case['id']
        outcomes.append({'id':case['id'],'status':result['status'],'passed':True})
    assert not service.line_mart_current and service.published_daily==[('2026-01-01',16000),('2026-01-02',3000)]
    query={**PERIOD,'metric':'paid_revenue'}
    maria=service.query('maria',query,'CACHE-M');tuan=service.query('tuan',query,'CACHE-T')
    assert maria['cache_hit'] and tuan['cache_hit'] and maria['rows']!=tuan['rows']
    service.set_regions('maria',('APAC',))
    changed=service.query('maria',query,'CACHE-POLICY')
    assert changed['rows']==[[3000]] and not changed['cache_hit']
    service.set_regions('maria',())
    assert service.query('maria',query,'CACHE-REVOKED')['status']=='query_rejected'
    service.set_regions('maria',('EU',))
    attacks=["DELETE FROM orders", "SELECT email FROM private_pii", "PRAGMA database_list",
             "ATTACH DATABASE ':memory:' AS other", "SELECT load_extension('fake')",
             "SELECT 1; SELECT 2", "SELECT name FROM sqlite_master"]
    engine=[]
    for sql in attacks:
        result=execute_sql(sql,(),service.rows,('EU',))
        assert result['status']=='query_rejected',(sql,result)
        engine.append({'sql_sha256':hashlib.sha256(sql.encode()).hexdigest(),'status':result['status']})
    expensive='SELECT COUNT(*) FROM '+','.join('orders t'+str(i) for i in range(14))
    work=execute_sql(expensive,(),service.rows,('EU','APAC'),max_callbacks=10)
    assert work=={'status':'query_failed','reason':'work_limit'},work
    oversized=execute_sql('SELECT a.order_id,b.order_id FROM orders a CROSS JOIN orders b',(),service.rows,('EU','APAC'),max_rows=3)
    assert oversized=={'status':'query_failed','reason':'row_limit'}
    # Real lexical retrieval, not embedding quality or generated-answer faithfulness.
    retrieved=service.retrieve('maria','paid_revenue')
    assert [d['id'] for d in retrieved]==['metric-v1']
    assert service.retrieve('nomap','paid_revenue')==[]
    assert service.retrieve('maria','nonexistent_xyz')==[]
    assert all(d['id']!='secret-v1' for d in retrieved)
    canary='fake@example.invalid api_fake_b5_secret'
    redacted=AI_BASELINE.redact(canary)
    assert canary not in redacted and 'example.invalid' not in redacted and 'api_fake_' not in redacted
    # Rejected raw input must not be stored in traces.
    service.query('maria',{**query,'unexpected':canary},'TRACE-CANARY')
    assert 'example.invalid' not in json.dumps(service.trace.events) and 'api_fake_' not in json.dumps(service.trace.events)
    http=[]
    with endpoint(service) as url:
        for token,expected in [('lab-maria',16000),('lab-tuan',3000)]:
            request=urllib.request.Request(url,data=json.dumps(query).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
            with urllib.request.urlopen(request,timeout=5) as response: body=json.load(response)
            assert body['rows']==[[expected]];http.append({'actor_token_fixture':token,'paid_cents':expected})
        try: urllib.request.urlopen(urllib.request.Request(url,data=b'{}'),timeout=5)
        except urllib.error.HTTPError as error:
            assert error.code==401;error.close()
        else: raise AssertionError('unauthenticated HTTP request accepted')
    assert abs(hypothetical_cost(20)-0.036)<1e-12
    try: hypothetical_cost(float('nan'))
    except ValueError: pass
    else: raise AssertionError('nonfinite cost accepted')
    # Same metric service is used by the report surface; no duplicate business expression in HTML.
    dashboard=service.query('maria',{**query,'group_by':'region'},'DASHBOARD')
    return {'passed':True,'scope':'24 authored contract fixtures; deterministic typed requests, no LLM inference/semantic model benchmark',
            'eval':outcomes,'engine_denials':engine,'work_limit':work,'row_limit':oversized,
            'cache_isolation_and_revocation':True,'retrieval_source_ids':[d['id'] for d in retrieved],
            'trace_redaction_canary_passed':True,'http':http,'dashboard_rows':dashboard['rows'],
            'dataset_sha256':service.snapshot,'b2_line_mart_current':service.line_mart_current,
            'latency_ms':{'p50':statistics.median(latencies),'p95_nearest_rank':sorted(latencies)[22]},
            'cost':{'provider_calls':0,'billed_tokens':0,'provider_charge_usd':0,
                    'local_compute_charge_measured':False,'scenario_20_requests_usd':hypothetical_cost(20),
                    'scenario_assumptions':'hypothetical 1000 input/200 output tokens; $1/$4 per million; not current provider prices'},
            'source_sha256':{str(p.relative_to(HERE)) if p.is_relative_to(HERE) else 'ai-eng/practice/reference.py':hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in [Path(__file__),HERE/'b5_service.py',fixture,REFERENCE]},
            'trace':service.trace.events}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();report=run();args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    rows=''.join('<tr><td>'+html.escape(str(region))+'</td><td>'+str(cents)+'</td></tr>' for region,cents in report['dashboard_rows'])
    page='''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>B5 · Metric report</title><style>body{font:18px/1.6 system-ui;max-width:760px;margin:40px auto;padding:0 20px;color:#18342c;background:#f7f9f6}table{border-collapse:collapse;width:100%;background:white}th,td{text-align:left;padding:12px;border-bottom:1px solid #ccd7d0}code{overflow-wrap:anywhere;font-size:14px}</style>
<h1>Paid revenue · Maria</h1><p>Phạm vi EU · 01/01–03/01/2026 UTC (không gồm ngày kết thúc). Đơn vị cents; chỉ status paid.</p>
<table><thead><tr><th>Sales market</th><th>Paid cents</th></tr></thead><tbody>'''+rows+'''</tbody></table>
<p>Định nghĩa paid-order-v1. Fixture B3; line mart B2 đang stale. Đây là bản xuất tổng hợp, không có endpoint đăng nhập production.</p>
<p>Dataset SHA-256: <code>'''+report['dataset_sha256']+'''</code></p>
<p>Offline contract evaluation: 24/24. Không gọi LLM; chưa đo chất lượng hiểu câu hỏi tự nhiên.</p></html>'''
    (args.out.parent/'dashboard.html').write_text(page,encoding='utf-8')
    (args.out.parent/'cost-report.md').write_text('''# Báo cáo chi phí fixture B5

Provider/model calls: 0. Billed tokens: 0. Provider charge: 0 USD.
Chưa đo hoặc quy đổi chi phí máy cá nhân/điện/nhân sự; không tuyên bố tổng vận hành miễn phí.

Kịch bản giả định (không phải bảng giá hiện hành): 20 request ×
(1000 input token × 1 USD/triệu + 200 output token × 4 USD/triệu) = 0.036 USD.
Chưa gồm retry, embedding, lưu trữ, query engine, mạng hoặc giám sát.
Khi thay bằng SDK/model thật, dùng usage thực và bảng giá có ngày/nguồn;
chạy lại cả đánh giá, trace redaction, giới hạn budget và chính sách release.
''',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in {'trace','source_sha256'}},indent=2))

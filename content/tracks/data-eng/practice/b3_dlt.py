"""Actual dlt: loopback API -> DuckDB, replay, schema freeze and local Iceberg."""
from contextlib import closing
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from importlib.metadata import version
import argparse,hashlib,json,os,tempfile,threading
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import dlt
from dlt.sources.helpers import requests
import duckdb
from pyiceberg.table import StaticTable

from b3_cdc import prepare,source_changes


def payload():
    with closing(prepare()) as db:
        names=['order_id','customer_id','event_time','amount_cents','status']
        rows=[{**dict(zip(names,r)),'source_seq':0,'is_deleted':False} for r in db.execute('SELECT '+','.join(names)+' FROM orders ORDER BY order_id')]
        for e in source_changes(db):
            row={k:e[k] for k in names};row.update(source_seq=e['seq'],is_deleted=e['op']=='d')
            if row['is_deleted']:
                for k in names[1:]:row[k]=None
            rows.append(row)
        return rows


def run():
    report={'versions':{n:version(n) for n in ['dlt','duckdb','pyiceberg']},'api_requests':0}
    current=payload()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def do_GET(self):
            report['api_requests']+=1
            start=int(parse_qs(urlparse(self.path).query).get('cursor',['0'])[0]);end=start+4
            body=json.dumps({'data':current[start:end],'next_cursor':str(end) if end<len(current) else None}).encode()
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}/orders'
    @dlt.resource(name='current_orders',primary_key='order_id',write_disposition='merge',columns={'source_seq':{'dedup_sort':'desc'},'event_time':{'data_type':'text'}})
    def orders(cursor=dlt.sources.incremental('source_seq',initial_value=0)):
        page=None;seen=set()
        for _ in range(10):
            response=requests.get(base,params={'cursor':page} if page else {},timeout=3)
            try:
                response.raise_for_status();body=response.json()
            finally:response.close()
            yield body['data']
            page=body['next_cursor']
            if page is None:return
            if page in seen:raise ValueError('repeated cursor')
            seen.add(page)
        raise ValueError('page limit')
    original=os.getcwd()
    try:
        with tempfile.TemporaryDirectory(prefix='data-b3-dlt-') as temporary:
            root=Path(temporary);os.chdir(root)
            pipeline=dlt.pipeline(pipeline_name='orders_lab',pipelines_dir=str(root/'pipelines'),
                                  destination=dlt.destinations.duckdb(credentials=str(root/'orders.duckdb')),dataset_name='raw_shop')
            pipeline.run(orders(),schema_contract={'columns':'freeze'})
            def state():
                with duckdb.connect(str(root/'orders.duckdb'),read_only=True) as db:
                    return db.execute("SELECT COUNT(*),COUNT(*) FILTER(WHERE NOT is_deleted),SUM(amount_cents) FILTER(WHERE NOT is_deleted AND status='paid') FROM raw_shop.current_orders").fetchone()
            def business_values():
                with duckdb.connect(str(root/'orders.duckdb'),read_only=True) as db:
                    return db.execute('SELECT order_id,customer_id,event_time,amount_cents,status,source_seq,is_deleted FROM raw_shop.current_orders ORDER BY order_id').fetchall()
            first=state();assert first==(5,4,19000),first
            first_values=business_values()
            pipeline.run(orders(),schema_contract={'columns':'freeze'});assert state()==first and business_values()==first_values
            current.append({'order_id':'O099','customer_id':'C001','event_time':'2026-01-01T08:00:00Z','amount_cents':700,'status':'paid','source_seq':4,'is_deleted':False,'surprise':'new column'})
            try:pipeline.run(orders(),schema_contract={'columns':'freeze'})
            except Exception as error:
                assert 'freeze' in str(error).lower() or 'contract' in str(error).lower(),str(error)
                report['schema_freeze_error']=type(error).__name__
            else:raise AssertionError('schema freeze accepted surprise column')
            assert state()==first and business_values()==first_values
            current.pop()
            filesystem=dlt.pipeline(pipeline_name='orders_files',pipelines_dir=str(root/'file-pipelines'),
                                    destination=dlt.destinations.filesystem(bucket_url=(root/'warehouse').as_uri()),dataset_name='raw_shop')
            # Unlike the SQL destination, this Iceberg upsert requires unique source keys.
            latest={}
            for row in current:
                previous=latest.get(row['order_id'])
                if previous is None or row['source_seq']>previous['source_seq']:
                    latest[row['order_id']]=row
            def file_resource():
                return dlt.resource(list(latest.values()),name='current_orders',primary_key='order_id',write_disposition='merge',columns={'event_time':{'data_type':'text'}})
            filesystem.run(file_resource(),table_format='iceberg')
            filesystem.run(file_resource(),table_format='iceberg')
            metadata=list((root/'warehouse').rglob('*.metadata.json'))
            candidates=[p for p in metadata if 'current_orders' in str(p)]
            assert candidates,metadata
            table=StaticTable.from_metadata(str(max(candidates,key=lambda p:p.stat().st_mtime_ns)))
            rows=table.scan().to_arrow().to_pylist()
            names=['order_id','customer_id','event_time','amount_cents','status','source_seq','is_deleted']
            assert sorted(tuple(r[k] for k in names) for r in rows)==sorted(tuple(r[k] for k in names) for r in latest.values())
            assert len(rows)==5 and sum(r['amount_cents'] for r in rows if not r['is_deleted'] and r['status']=='paid')==19000
            report.update(rows=first[0],live_orders=first[1],paid_cents=first[2],replay_unchanged=True,
                          business_values_sha256=hashlib.sha256(json.dumps(first_values,separators=(',',':')).encode()).hexdigest(),schema_failure_kept_destination=True,iceberg_source_keys_deduplicated_explicitly=True,iceberg_replay_rows_unchanged=True,iceberg_rows=len(rows),iceberg_paid_cents=19000,passed=True)
    finally:
        os.chdir(original);server.shutdown();server.server_close();thread.join(timeout=2)
    return report


if __name__=='__main__':
    os.environ['DLT_TELEMETRY']='false'
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args();out=args.out.resolve()
    result=run();out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))

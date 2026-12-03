"""Build, incremental replay, full refresh, tests and snapshots using actual dbt CLI."""
from contextlib import closing
import argparse,csv,json,os,shutil,subprocess,sys,tempfile
from importlib.metadata import version
from pathlib import Path
import duckdb

from b3_cdc import prepare,source_changes

HERE=Path(__file__).resolve().parent


def write_csv(path,headers,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream);writer.writerow(headers);writer.writerows(rows)


def run():
    report={'versions':{n:version(n) for n in ['dbt-core','dbt-duckdb','duckdb']},'commands':[]}
    with tempfile.TemporaryDirectory(prefix='data-b3-dbt-') as temporary:
        root=Path(temporary);project=root/'project';shutil.copytree(HERE/'dbt_b3',project)
        with closing(prepare()) as source:
            baseline=source.execute('SELECT order_id,customer_id,event_time,amount_cents,status FROM orders ORDER BY order_id').fetchall()
            events=source_changes(source)
        headers=['order_id','customer_id','event_time','amount_cents','status','source_seq','op']
        rows=[(*r,0,'r') for r in baseline]+[(e['order_id'],e['customer_id'],e['event_time'],e['amount_cents'],e['status'],e['seq'],e['op']) for e in events]
        write_csv(project/'seeds/raw_changes.csv',headers,rows)
        customer_path=project/'seeds/raw_customers.csv'
        write_csv(customer_path,['customer_id','region'],[['C001','Ha Noi'],['C002','Ha Noi'],['C003','Da Nang']])
        dbpath=root/'orders.duckdb';env=os.environ.copy()
        env.update(DBT_LAB_PATH=str(dbpath),DBT_SEND_ANONYMOUS_USAGE_STATS='false')
        executable=str(Path(sys.executable).parent/('dbt.exe' if os.name=='nt' else 'dbt'))
        def cli(*args):
            command=[executable,*args,'--project-dir',str(project),'--profiles-dir',str(project)]
            result=subprocess.run(command,env=env,capture_output=True,text=True)
            if result.returncode:raise RuntimeError(result.stdout+'\n'+result.stderr)
            report['commands'].append({'args':list(args),'exit':result.returncode})
        def values():
            with duckdb.connect(str(dbpath),read_only=True) as db:
                return db.execute('SELECT * FROM lab.current_orders ORDER BY order_id').fetchall(),db.execute('SELECT * FROM lab.paid_daily ORDER BY day').fetchall()
        cli('seed');cli('run');first=values();cli('test')
        assert len(first[0])==5 and first[1]==[('2026-01-01',16000),('2026-01-02',3000)]
        cli('run');assert values()==first
        cli('run','--full-refresh');assert values()==first
        cli('snapshot')
        write_csv(customer_path,['customer_id','region'],[['C001','TP.HCM'],['C002','Ha Noi'],['C003','Da Nang']])
        cli('seed','--select','raw_customers','--full-refresh');cli('snapshot')
        with duckdb.connect(str(dbpath),read_only=True) as db:
            history=db.execute('SELECT customer_id,region,dbt_valid_to IS NULL FROM snapshots.customer_history ORDER BY customer_id,region').fetchall()
            assert len(history)==4 and sum(r[2] for r in history)==3
            assert ('C001','Ha Noi',False) in history and ('C001','TP.HCM',True) in history
        report.update(current_rows=5,live_orders=4,tombstones=1,paid_cents=19000,daily=[list(r) for r in first[1]],
                      incremental_equals_full_refresh=True,snapshot_versions=4,snapshot_current=3,
                      snapshot_clock='dbt observation/system time; not B2 business-valid-time',passed=True)
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    result=run();args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

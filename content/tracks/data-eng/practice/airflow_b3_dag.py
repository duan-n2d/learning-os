"""Local Airflow 3 DAG test on POSIX/WSL; four actual tasks, small path-only XComs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))

from airflow.sdk import dag,task,get_current_context
from datetime import timedelta
import pendulum


@dag(schedule=None,start_date=pendulum.datetime(2026,1,1,tz='UTC'),catchup=False,tags=['authored-lab'],params={'force_bad_quality':False})
def data_b3_checked_pipeline():
    @task(retries=1,retry_delay=timedelta(seconds=0))
    def capture():
        if get_current_context()['ti'].try_number == 1:
            raise ConnectionError('injected transient capture failure')
        from contextlib import closing
        import tempfile
        from b3_cdc import prepare,source_changes
        path=str(Path(tempfile.mkdtemp(prefix='data-b3-airflow-'))/'orders.db')
        with closing(prepare(path)) as db:source_changes(db)
        return path

    @task(retries=0)
    def apply(path:str):
        from contextlib import closing
        import sqlite3
        from b3_cdc import apply_events
        with closing(sqlite3.connect(path,isolation_level=None)) as db:
            names=['seq','op','order_id','customer_id','event_time','amount_cents','status']
            events=[dict(zip(names,r)) for r in db.execute('SELECT * FROM change_log ORDER BY seq')]
            apply_events(db,events);apply_events(db,events)
        return path

    @task(retries=0)
    def validate(path:str):
        if get_current_context()['params']['force_bad_quality']:
            raise ValueError('injected deterministic quality failure')
        from contextlib import closing
        import sqlite3
        from b3_cdc import state
        with closing(sqlite3.connect(path,isolation_level=None)) as db:
            assert state(db)==dict(live_orders=4,tombstones=1,paid_cents=19000,committed_prefix=3)
        return path

    @task(retries=0)
    def publish(path:str):
        from contextlib import closing
        import sqlite3
        from b3_cdc import publish_range
        with closing(sqlite3.connect(path,isolation_level=None)) as db:
            assert publish_range(db,'2026-01-01','2026-01-03')==[('2026-01-01',16000),('2026-01-02',3000)]
        return {'paid_cents':19000,'partitions':2}

    publish(validate(apply(capture())))


workflow=data_b3_checked_pipeline()

if __name__=='__main__':
    import argparse,json,hashlib
    from importlib.metadata import version
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);parser.add_argument('--quality-failure',action='store_true');args=parser.parse_args()
    result=workflow.test(run_conf={'force_bad_quality':args.quality_failure})
    assert result.state==('failed' if args.quality_failure else 'success'),result.state
    instances=result.get_task_instances()
    states={task.task_id:task.state for task in instances}
    assert len(states)==4,states
    if args.quality_failure:
        assert states['validate']=='failed' and states['publish']=='upstream_failed',states
    else: assert all(s=='success' for s in states.values()),states
    tries={task.task_id:task.try_number for task in instances}
    assert tries['capture']>=2,tries
    report={'engine':'Apache Airflow','version':version('apache-airflow'),'mode':'dag.test on WSL Linux; actual four task executions, not scheduler/load test',
            'dag_id':result.dag_id,'state':result.state,'expected_quality_failure':args.quality_failure,'task_states':states,'try_numbers':tries,'source_sha256':{name:hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest() for name in ['airflow_b3_dag.py','b3_cdc.py','b2_model.py','b1_lab.py']},'passed':True}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))

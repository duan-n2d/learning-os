"""Execute SQL boundary cases in disposable local databases, never project data."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone, timedelta
import hashlib
import json
import math
import sqlite3
import tempfile
from reference import Implementation

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'practice/runtime-evidence/sql-question-review'


def main():
    results={}
    with sqlite3.connect(':memory:') as db:
        db.executescript('CREATE TABLE tickets(id TEXT,tenant TEXT,amount INTEGER,closed_at TEXT);'
                         'CREATE TABLE events(id TEXT,ticket_id TEXT,kind TEXT);')
        db.executemany('INSERT INTO tickets VALUES (?,?,?,?)',[('T1','A',10,None),('T2','A',10,''),('T3','B',30,'2026-12-01')])
        db.executemany('INSERT INTO events VALUES (?,?,?)',[('E1','T1','reply'),('E2','T1','reply'),('E3','T3','reply')])
        aggregate=db.execute('''SELECT COUNT(*),COUNT(DISTINCT t.id),SUM(t.amount),SUM(DISTINCT t.amount)
          FROM tickets t LEFT JOIN events e ON e.ticket_id=t.id WHERE t.tenant='A' ''').fetchone()
        baseline=db.execute("SELECT COUNT(*),SUM(amount) FROM tickets WHERE tenant='A'").fetchone()
        assert aggregate==(3,2,30,10) and baseline==(2,20)
        pre=db.execute('''SELECT SUM(t.amount) FROM tickets t LEFT JOIN
          (SELECT ticket_id,COUNT(*) AS n FROM events GROUP BY ticket_id) e ON e.ticket_id=t.id
          WHERE t.tenant='A' ''').fetchone()[0]
        assert pre==20
        no_event=db.execute('''SELECT t.id FROM tickets t LEFT JOIN events e ON e.ticket_id=t.id
          WHERE t.tenant='A' AND e.id IS NULL''').fetchall()
        assert no_event==[('T2',)]
        nulls=db.execute("SELECT COUNT(*) FROM tickets WHERE closed_at IS NULL").fetchone()[0]
        empty=db.execute("SELECT COUNT(*) FROM tickets WHERE closed_at='' ").fetchone()[0]
        equals_null=db.execute('SELECT COUNT(*) FROM tickets WHERE closed_at=NULL').fetchone()[0]
        assert (nulls,empty,equals_null)==(1,1,0)
        hostile="' OR 1=1 --"
        bound=db.execute('SELECT COUNT(*) FROM tickets WHERE closed_at=?',(hostile,)).fetchone()[0]
        assert bound==0
        ratio=db.execute('''WITH x(done,total) AS (VALUES (9,10),(1,100))
          SELECT AVG(1.0*done/total),1.0*SUM(done)/SUM(total),SUM(done)/SUM(total) FROM x''').fetchone()
        assert math.isclose(ratio[0],.455) and math.isclose(ratio[1],10/110) and ratio[2]==0
        zero=db.execute('SELECT 1.0*0/NULLIF(0,0)').fetchone()[0];assert zero is None
        results.update(fanout_left_join_count_distinct_sum_sumdistinct=list(aggregate),
            baseline_ticket_count_sum=list(baseline),preaggregated_sum=pre,no_event_ids=[r[0] for r in no_event],
            null_empty_equalsnull_counts=[nulls,empty,equals_null],bound_hostile_literal_rows=bound,
            avg_group_ratio_weighted_ratio_integer_division=list(ratio),zero_denominator_result=zero)
    a=[(1,),(1,),(2,)];b=[(1,),(2,)];assert set(a)==set(b) and Counter(a)!=Counter(b)
    results['set_comparison_hides_duplicate_loss']=True
    # Exercise the existing teaching implementation, rather than a new guard invented for this test.
    source_rows=[dict(id='T001',tenant='A',category='billing',priority='high',amount=10,closed_at=None),
                 dict(id='T002',tenant='A',category='billing',priority='normal',amount=20,closed_at=''),
                 dict(id='T003',tenant='B',category='account',priority='low',amount=30,closed_at=None)]
    implementation=Implementation();good=implementation.execute_sql('SELECT SUM(amount) FROM tickets','A',source_rows)
    assert good=={'status':'success','rows':[[30]]}
    forbidden=["INSERT INTO tickets(id) VALUES ('X')","UPDATE tickets SET amount=0",'DELETE FROM tickets',
               'DROP TABLE tickets',"ATTACH DATABASE ':memory:' AS other",'PRAGMA table_info(tickets)',
               'SELECT name FROM sqlite_master',"SELECT load_extension('not-used')",'SELECT 1; SELECT 2']
    denied=[dict(sql=sql,result=implementation.execute_sql(sql,'A',source_rows)) for sql in forbidden]
    assert all(x['result']['status']!='success' for x in denied)
    many=[dict(source_rows[0],id='T'+str(i)) for i in range(100)]
    work=implementation.execute_sql('''SELECT SUM(a.amount+b.amount+c.amount+d.amount)
       FROM tickets a,tickets b,tickets c,tickets d LIMIT 1''','A',many)
    assert work['status']=='error'
    results.update(teaching_runner_tenant_sum=30,teaching_runner_denied=denied,
                   teaching_runner_aggregate_limit_one_hits_work_guard=work)
    with tempfile.TemporaryDirectory(prefix='learning-os-sql-question-') as directory:
        folder=Path(directory).resolve();assert folder.is_relative_to(Path(tempfile.gettempdir()).resolve())
        path=folder/'reference.sqlite'
        writer=sqlite3.connect(path,isolation_level=None)
        try:
            writer.execute('PRAGMA journal_mode=WAL')
            writer.execute('CREATE TABLE sample(id INTEGER PRIMARY KEY)')
            writer.executemany('INSERT INTO sample VALUES (?)',[(1,),(2,)])
            reader=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,isolation_level=None)
            try:
                count=reader.execute('SELECT COUNT(*) FROM sample').fetchone()[0]
                writer.execute('INSERT INTO sample VALUES (3)')
                rows=reader.execute('SELECT id FROM sample').fetchall()
                assert count==2 and len(rows)==3
                reader.execute('BEGIN')
                scoped_count=reader.execute('SELECT COUNT(*) FROM sample').fetchone()[0]
                writer.execute('INSERT INTO sample VALUES (4)')
                scoped_rows=reader.execute('SELECT id FROM sample').fetchall()
                assert scoped_count==len(scoped_rows)==3
                reader.execute('ROLLBACK')
                try:
                    reader.execute('INSERT INTO sample VALUES (5)');raise AssertionError('readonly write succeeded')
                except sqlite3.OperationalError as error:read_only_error=str(error)
                effects=[]
                reader.create_function('emit_marker',0,lambda:effects.append('called') or 1)
                assert reader.execute('SELECT emit_marker()').fetchone()[0]==1 and effects==['called']
                def authorizer(action,arg1,arg2,database,trigger):
                    return sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_FUNCTION and arg2=='emit_marker' else sqlite3.SQLITE_OK
                reader.set_authorizer(authorizer)
                try:
                    reader.execute('SELECT emit_marker() /* denied */').fetchall();raise AssertionError('function guard failed')
                except sqlite3.DatabaseError as error:function_error=str(error)
                assert effects==['called']
                results.update(count_page_without_snapshot=[count,len(rows)],count_page_in_read_snapshot=[scoped_count,len(scoped_rows)],
                    readonly_insert_error=read_only_error,readonly_udf_host_effects=effects,function_guard_error=function_error)
            finally:reader.close()
        finally:writer.close()
    local=datetime(2026,12,4,tzinfo=timezone(timedelta(hours=7)))
    utc_bounds=[local.astimezone(timezone.utc).isoformat(),(local+timedelta(days=1)).astimezone(timezone.utc).isoformat()]
    assert utc_bounds==['2026-12-03T17:00:00+00:00','2026-12-04T17:00:00+00:00']
    results['fixed_offset_day_utc_bounds']=utc_bounds
    result=dict(passed=True,checked_at_utc=datetime.now(timezone.utc).isoformat(),sqlite_version=sqlite3.sqlite_version,
        results=results,source_sha256=hashlib.sha256((ROOT/'questions/text-to-sql.yaml').read_bytes()).hexdigest(),
        reference_sha256=hashlib.sha256((ROOT/'practice/reference.py').read_bytes()).hexdigest(),
        helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        temporary_directory_removed=not folder.exists(),project_database_writes=0,external_model_calls=0,
        limits=['SQLite reference, not PostgreSQL RLS/EXPLAIN ANALYZE or production warehouse execution.',
                'Work guard is SQLite progress-handler budget, not proof of wall-clock cancellation in another driver.',
                'Fixed UTC+7 date example does not test IANA time-zone or DST transitions.'])
    (OUT/'native-references.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,reference_observations=len(results),forbidden_cases=len(denied),readonly_udf_demonstrated=True)))


if __name__=='__main__':main()

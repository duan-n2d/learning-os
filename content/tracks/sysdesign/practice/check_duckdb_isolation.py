"""Run actual DuckDB transactions: stable snapshot, write skew and write conflicts."""
from pathlib import Path
import hashlib,json
import duckdb

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    names=['learn/transactions-isolation.yaml','questions/data.yaml','decks/sd-data-storage.yaml']
    hashes={name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in names}
    initial=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'))
    old={f['path']:f['sha256'] for f in initial['source_files']}
    allowed={r['path']:r['after_sha256'] for r in json.loads((E/'diagram-geometry-amendments.json').read_text(encoding='utf-8'))['rows']}
    assert all(sha==allowed.get(name,old[name]) for name,sha in hashes.items())
    root=duckdb.connect(':memory:');a=root.cursor();b=root.cursor()
    try:
        root.execute('CREATE TABLE counter(id INTEGER PRIMARY KEY,value INTEGER)')
        root.execute('INSERT INTO counter VALUES(1,10)')
        a.execute('BEGIN');a.execute('UPDATE counter SET value=20 WHERE id=1')
        b.execute('BEGIN');before=b.execute('SELECT value FROM counter').fetchone()[0]
        assert before==10
        a.execute('COMMIT');after=b.execute('SELECT value FROM counter').fetchone()[0]
        assert after==10
        b.execute('COMMIT');fresh=root.execute('SELECT value FROM counter').fetchone()[0]
        assert fresh==20
        root.execute('CREATE TABLE doctors(id INTEGER PRIMARY KEY CHECK(id>0),on_call BOOLEAN NOT NULL)')
        root.execute('INSERT INTO doctors VALUES(1,true),(2,true)')
        a.execute('BEGIN');b.execute('BEGIN')
        seen_a=a.execute('SELECT count(*) FROM doctors WHERE on_call').fetchone()[0]
        seen_b=b.execute('SELECT count(*) FROM doctors WHERE on_call').fetchone()[0]
        assert seen_a==seen_b==2
        a.execute('UPDATE doctors SET on_call=false WHERE id=1')
        b.execute('UPDATE doctors SET on_call=false WHERE id=2')
        a.execute('COMMIT');b.execute('COMMIT')
        skew_rows=root.execute('SELECT id,on_call FROM doctors ORDER BY id').fetchall()
        assert skew_rows==[(1,False),(2,False)]
        root.execute('UPDATE doctors SET on_call=true')
        a.execute('BEGIN');b.execute('BEGIN')
        a.execute('SELECT * FROM doctors').fetchall();b.execute('SELECT * FROM doctors').fetchall()
        a.execute('UPDATE doctors SET on_call=false WHERE id=1')
        conflict=None
        try:b.execute('UPDATE doctors SET on_call=false WHERE id=1')
        except duckdb.TransactionException as exc:conflict=dict(type=type(exc).__name__,message=str(exc))
        assert conflict is not None
        b.execute('ROLLBACK');a.execute('COMMIT')
        assert root.execute('SELECT count(*) FROM doctors WHERE on_call').fetchone()[0]==1
        # A manually serialized application schedule, not a SERIALIZABLE mode test.
        root.execute('UPDATE doctors SET on_call=true');serial_seen=[]
        for conn,person in [(a,1),(b,2)]:
            conn.execute('BEGIN');count=conn.execute('SELECT count(*) FROM doctors WHERE on_call').fetchone()[0]
            serial_seen.append(count)
            if count>1:conn.execute('UPDATE doctors SET on_call=false WHERE id=?',[person])
            conn.execute('COMMIT')
        assert serial_seen==[2,1]
        assert root.execute('SELECT count(*) FROM doctors WHERE on_call').fetchone()[0]==1
        result=dict(passed=True,scope='Actual DuckDB in-memory default isolation and two overlapping SQL transactions;not PostgreSQL or a SERIALIZABLE implementation test',
            duckdb_version=duckdb.__version__,source_sha256=hashes,
            snapshot=dict(before_other_commit=before,after_other_commit_in_same_transaction=after,after_new_transaction=fresh,dirty_read_observed=False),
            write_skew=dict(both_transactions_read_on_call=[seen_a,seen_b],both_transactions_committed=True,final_rows=skew_rows,
                            business_invariant_at_least_one_on_call_violated=True),
            same_row_write_conflict=conflict,
            manually_serialized_schedule=dict(counts_seen=serial_seen,final_on_call=1,serializable_mode_tested=False),
            fixture_database_writes=True,project_database_writes=0,postgresql_runtime_tested=False,
            durability_or_power_failure_tested=False,external_api_calls=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
    finally:a.close();b.close();root.close()
    result['connections_closed']=3
    (E/'duckdb-isolation-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,duckdb_version=duckdb.__version__,snapshot=[before,after,fresh],
        both_transactions_committed=True,write_skew_final_rows=skew_rows,same_row_conflict=conflict,connections_closed=3)))

if __name__=='__main__':main()

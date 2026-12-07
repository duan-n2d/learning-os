"""Run real SQLite query plans and transaction/JSON examples;no project DB is used."""
from pathlib import Path
import hashlib,json,sqlite3

R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'

def main():
    baseline=json.loads((E/'initial-inventory.json').read_text(encoding='utf-8'));hashes={}
    for name in ['learn/sql-nosql.yaml','learn/indexes.yaml','learn/storage-engines.yaml','questions/data.yaml']:
        hashes[name]=hashlib.sha256((R/name).read_bytes()).hexdigest()
        original=next(f for f in baseline['source_files'] if f['path']==name)
        assert hashes[name]==original['sha256']
    db=sqlite3.connect(':memory:')
    try:
        db.execute('PRAGMA automatic_index=OFF');db.execute('PRAGMA foreign_keys=ON')
        def plan(sql,args=()):return [row[3] for row in db.execute('EXPLAIN QUERY PLAN '+sql,args)]
        db.execute('CREATE TABLE place(id INTEGER PRIMARY KEY,country TEXT,city TEXT,age INTEGER,payload TEXT)')
        db.executemany('INSERT INTO place VALUES(?,?,?,?,?)',
                       [(i,'C'+str(i%4),'city'+str(i//4).zfill(4),i%90,'payload-'+str(i)) for i in range(8000)])
        insert='INSERT INTO place(country,city,age,payload) VALUES(?,?,?,?)';args=('C0','test',30,'x')
        before_opcodes=[r[1] for r in db.execute('EXPLAIN '+insert,args)]
        db.execute('CREATE INDEX idx_country_city_age ON place(country,city,age)');db.execute('ANALYZE place')
        after_opcodes=[r[1] for r in db.execute('EXPLAIN '+insert,args)]
        assert before_opcodes.count('IdxInsert')==0 and after_opcodes.count('IdxInsert')==1
        skip_sql='SELECT payload FROM place WHERE city=?';skip_args=('city0005',)
        skip_plan=plan(skip_sql,skip_args);skip_rows=db.execute(skip_sql,skip_args).fetchall()
        assert len(skip_rows)==4 and any('ANY(country)' in p and 'city=?' in p for p in skip_plan)
        cover_sql='SELECT country,city,age FROM place WHERE country=? AND city=?';cover_args=('C0','city0005')
        cover_plan=plan(cover_sql,cover_args);lookup_plan=plan('SELECT payload FROM place WHERE country=? AND city=?',cover_args)
        assert any('COVERING INDEX idx_country_city_age' in p for p in cover_plan)
        assert all('COVERING' not in p for p in lookup_plan)
        db.execute('CREATE TABLE flags(id INTEGER PRIMARY KEY,active INTEGER NOT NULL,payload TEXT)')
        db.executemany('INSERT INTO flags VALUES(?,?,?)',[(i,int(i<25),'row-'+str(i)) for i in range(5000)])
        db.execute('CREATE INDEX idx_rare_active ON flags(id) WHERE active=1');db.execute('ANALYZE flags')
        rare_plan=plan('SELECT payload FROM flags WHERE active=1 ORDER BY id')
        assert any('idx_rare_active' in p for p in rare_plan)
        assert len(db.execute('SELECT payload FROM flags WHERE active=1').fetchall())==25
        db.execute('CREATE TABLE orders(id INTEGER PRIMARY KEY,customer_id INTEGER,status TEXT,created_at INTEGER)')
        db.executemany('INSERT INTO orders VALUES(?,?,?,?)',[(i,i%300,'open' if (i//300)%3==0 else 'closed',i) for i in range(30000)])
        query="SELECT id,customer_id,status,created_at FROM orders WHERE customer_id=? AND status='open' ORDER BY created_at DESC LIMIT 20"
        equality=[]
        for name,columns in [('idx_customer_status_time','customer_id,status,created_at DESC'),
                             ('idx_status_customer_time','status,customer_id,created_at DESC')]:
            db.execute('CREATE INDEX '+name+' ON orders('+columns+')');db.execute('ANALYZE orders')
            details=plan(query,(42,));rows=db.execute(query,(42,)).fetchall()
            assert len(rows)==20 and any('SEARCH' in p and name in p and 'customer_id=?' in p and 'status=?' in p for p in details)
            assert all('TEMP B-TREE' not in p for p in details)
            equality.append(dict(index=name,columns=columns,plan=details,rows=rows));db.execute('DROP INDEX '+name)
        assert equality[0]['rows']==equality[1]['rows']
        db.execute('CREATE TABLE docs(id INTEGER PRIMARY KEY,payload TEXT CHECK(json_valid(payload)))')
        db.executemany('INSERT INTO docs VALUES(?,?)',[(1,json.dumps({'country':'VN','items':[1,2]})),
                                                    (2,json.dumps({'country':'DE','nickname':'An'}))])
        json_rows=db.execute("SELECT id,json_extract(payload,'$.country'),json_type(payload,'$.items') FROM docs ORDER BY id").fetchall()
        assert json_rows==[(1,'VN','array'),(2,'DE',None)]
        db.execute('CREATE TABLE inventory(id INTEGER PRIMARY KEY,stock INTEGER CHECK(stock>=0))')
        db.execute('CREATE TABLE purchase(id INTEGER PRIMARY KEY,item_id INTEGER REFERENCES inventory(id))')
        db.execute('INSERT INTO inventory VALUES(1,1)');db.commit()
        class PlannedFailure(Exception):pass
        try:
            db.execute('BEGIN');db.execute('UPDATE inventory SET stock=stock-1 WHERE id=1 AND stock>0')
            db.execute('INSERT INTO purchase VALUES(1,1)');raise PlannedFailure('fixture failure before commit')
        except PlannedFailure:db.rollback()
        rollback_state=dict(stock=db.execute('SELECT stock FROM inventory').fetchone()[0],orders=db.execute('SELECT count(*) FROM purchase').fetchone()[0])
        assert rollback_state==dict(stock=1,orders=0)
        db.execute('BEGIN');assert db.execute('UPDATE inventory SET stock=stock-1 WHERE id=1 AND stock>0').rowcount==1
        db.execute('INSERT INTO purchase VALUES(1,1)');db.commit()
        commit_state=dict(stock=db.execute('SELECT stock FROM inventory').fetchone()[0],orders=db.execute('SELECT count(*) FROM purchase').fetchone()[0])
        assert commit_state==dict(stock=0,orders=1)
        db.execute('BEGIN');assert db.execute('UPDATE inventory SET stock=stock-1 WHERE id=1 AND stock>0').rowcount==0;db.rollback()
        result=dict(passed=True,scope='SQLite-specific plans on synthetic rows;actual SQL transactions/JSON;not PostgreSQL,DynamoDB or a200-million-row performance benchmark',
            sqlite_version=sqlite3.sqlite_version,source_sha256=hashes,automatic_index_disabled=True,
            skip_scan=dict(rows=8000,distinct_leading_values=4,analyze_run=True,plan=skip_plan,matched_rows=4),
            covering=dict(plan=cover_plan,noncovering_plan=lookup_plan),
            boolean_partial_index=dict(total_rows=5000,active_rows=25,plan=rare_plan),
            insert_index_opcodes=dict(before=0,after=1,latency_measured=False),
            equality_prefix_indexes=equality,equivalent_results_and_no_sort_observed=True,
            json_rows=json_rows,transaction=dict(after_rollback=rollback_state,after_commit=commit_state,reject_when_stock_empty=True),
            fixture_database_only=True,project_database_writes=0,external_api_calls=0,source_edits=0,ids_changed=0,
            full_track_complete=False,seeded=False,deployed=False)
        (E/'sql-index-assumption-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(dict(passed=True,sqlite_version=sqlite3.sqlite_version,skip_scan=skip_plan,both_equality_prefixes_usable=True,
                             boolean_partial_index=rare_plan,transaction_rollback_commit_verified=True,project_database_writes=0)))
    finally:db.close()

if __name__=='__main__':main()

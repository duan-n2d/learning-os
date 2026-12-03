"""Execute the synced article's MERGE with actual DuckDB, including stale deletes."""
from contextlib import closing
from pathlib import Path
import re,unittest
import duckdb
from b3_cdc import prepare,source_changes

ARTICLE=Path(__file__).resolve().parents[1]/'library/cdc-with-debezium.md'
SQL=next(code for code in re.findall(r'```sql\n(.*?)```',ARTICLE.read_text(encoding='utf-8'),re.S) if 'MERGE INTO lake.silver.orders' in code)


class Merge(unittest.TestCase):
    def setUp(self):
        self.db=duckdb.connect();self.db.execute("ATTACH ':memory:' AS lake")
        self.db.execute('CREATE SCHEMA lake.silver');self.db.execute('CREATE SCHEMA lake.raw')
        self.db.execute('CREATE TABLE lake.silver.orders(order_id VARCHAR PRIMARY KEY,amount_cents BIGINT,status VARCHAR,is_deleted BOOLEAN,source_lsn BIGINT,source_order BIGINT)')
        self.db.execute('CREATE TABLE lake.raw.orders_cdc(order_id VARCHAR,amount_cents BIGINT,status VARCHAR,op VARCHAR,source_lsn BIGINT,source_order BIGINT,ingest_date DATE)')
        with closing(prepare()) as source:
            rows=source.execute('SELECT order_id,amount_cents,status FROM orders').fetchall();self.events=source_changes(source)
        self.db.executemany('INSERT INTO lake.silver.orders VALUES(?,?,?,false,0,0)',rows)
    def tearDown(self):self.db.close()
    def apply(self,events):
        self.db.execute('DELETE FROM lake.raw.orders_cdc')
        self.db.executemany("INSERT INTO lake.raw.orders_cdc VALUES(?,?,?,?,?,?,DATE '2026-11-17')",
                            [(e['order_id'],e['amount_cents'],e['status'],e['op'],e['seq'],e.get('source_order',0)) for e in events])
        self.db.execute(SQL)
    def test_replay_preserves_values_and_deleted_version(self):
        self.apply(self.events)
        a=self.db.execute('SELECT * FROM lake.silver.orders ORDER BY order_id').fetchall()
        self.apply(self.events);self.assertEqual(a,self.db.execute('SELECT * FROM lake.silver.orders ORDER BY order_id').fetchall())
        self.assertEqual(self.db.execute("SELECT SUM(amount_cents) FROM lake.silver.orders WHERE NOT is_deleted AND status='paid'").fetchone()[0],19000)
    def test_stale_delete_does_not_remove_newer_update_and_old_create_cannot_resurrect(self):
        self.apply(self.events)
        self.apply([{**self.events[1],'seq':1,'op':'d'}])
        self.assertEqual(self.db.execute("SELECT amount_cents,is_deleted FROM lake.silver.orders WHERE order_id='O001'").fetchone(),(11000,False))
        self.apply([{**self.events[2],'seq':1,'op':'c'}])
        self.assertEqual(self.db.execute("SELECT is_deleted,source_lsn FROM lake.silver.orders WHERE order_id='O003'").fetchone(),(True,3))
    def test_source_order_breaks_tie_within_one_log_position(self):
        self.apply([{**self.events[1],'seq':10,'source_order':1},
                    {**self.events[1],'seq':10,'source_order':2,'op':'d'}])
        self.assertEqual(self.db.execute("SELECT is_deleted,source_order FROM lake.silver.orders WHERE order_id='O001'").fetchone(),(True,2))


if __name__=='__main__':unittest.main(verbosity=2)

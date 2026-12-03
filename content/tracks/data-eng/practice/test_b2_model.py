from contextlib import closing
import copy
import re
import unittest

from b1_lab import connect, fixture, load_batch
from b2_model import HERE, build_mart, model_fixture, resolve, validate_history


class Modeling(unittest.TestCase):
    def test_reuses_b1_and_rebuilds_without_duplicates(self):
        with closing(connect()) as db:
            load_batch(db, fixture())
            a = build_mart(db); b = build_mart(db)
            self.assertEqual(a, b)
            self.assertEqual(a, dict(orders=5,fact_lines=6,dimension_versions=4,paid_cents=17000,paid_shipping_cents=1000))
            rows = db.execute('SELECT * FROM fct_order_lines ORDER BY order_id,line_id').fetchall()
            with self.assertRaises(RuntimeError): build_mart(db, fail_after=1)
            self.assertEqual(rows,db.execute('SELECT * FROM fct_order_lines ORDER BY order_id,line_id').fetchall())

    def test_boundary_and_bad_history(self):
        h = model_fixture()['customers']
        self.assertEqual(resolve(h,'C001','2026-01-01T07:59:59Z'),101)
        self.assertEqual(resolve(h,'C001','2026-01-01T08:00:00Z'),102)
        for end in ['2026-01-01T07:59:59Z','2026-01-01T08:00:01Z',None]:
            bad = copy.deepcopy(h); bad[0]['valid_to'] = end
            with self.subTest(end=end):
                with self.assertRaises(ValueError): validate_history(bad)
        with self.assertRaises(ValueError): resolve(h,'missing','2026-01-01T08:00:00Z')
        with self.assertRaises(ValueError): resolve(h,'C001','2024-01-01T08:00:00Z')

    def test_line_reconciliation_rejects_changes(self):
        with closing(connect()) as db:
            load_batch(db,fixture()); model = model_fixture(); model['lines'][0]['amount_cents'] += 1
            with self.assertRaisesRegex(ValueError,'reconciliation'): build_mart(db,model)

    def test_current_filter_drops_an_actual_historical_fact(self):
        with closing(connect()) as db:
            load_batch(db,fixture())
            load_batch(db,[{'order_id':'O000','customer_id':'C001','event_time':'2026-01-01T07:59:59Z','amount':'1.00','status':'paid'}])
            model=model_fixture()
            model['lines'].append({'order_id':'O000','line_id':'1','product_id':'P01','amount_cents':100})
            model['shipping_cents']['O000']=0
            build_mart(db,model)
            query="SELECT SUM(f.amount_cents) FROM fct_order_lines f JOIN dim_customer_history d USING(customer_key) WHERE f.status='paid'"
            self.assertEqual(db.execute(query).fetchone()[0],17100)
            self.assertEqual(db.execute(query+' AND d.valid_to IS NULL').fetchone()[0],17000)

    def test_synced_article_temporal_join_handles_null_end(self):
        with closing(connect()) as db:
            load_batch(db,fixture());build_mart(db)
            db.execute('CREATE VIEW fct_orders AS SELECT order_id,customer_id,event_time AS order_time FROM orders')
            text=(HERE.parent/'library/specialized-technologies.md').read_text(encoding='utf-8')
            code=next(c for c in re.findall(r'```sql\n(.*?)```',text,re.S) if 'from fct_orders f' in c)
            actual=sorted(db.execute(code).fetchall())
            self.assertEqual(actual,[('O001','TP.HCM'),('O002','TP.HCM'),('O003','Ha Noi'),('O004','Da Nang'),('O005','Ha Noi')])

    def test_article_sql_on_actual_mart(self):
        expected={'b2-line-total':[(6,21500)],'b2-paid-region':[('Ha Noi',2000),('TP.HCM',15000)],
                  'b2-shipping-correct':[(1000,)],'b2-shipping-wrong':[(1500,)]}
        with closing(connect()) as db:
            load_batch(db,fixture());build_mart(db)
            text=(HERE.parent/'library/b2-modeling-and-scd2-lab.md').read_text(encoding='utf-8')
            seen=set()
            for code in re.findall(r'```sql\n(.*?)```',text,re.S):
                label=re.search(r'-- lab: ([\w-]+)',code).group(1)
                self.assertEqual(db.execute(code).fetchall(),expected[label],label);seen.add(label)
            self.assertEqual(seen,set(expected))


if __name__ == '__main__': unittest.main(verbosity=2)

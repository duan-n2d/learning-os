"""Relational reference data for review;this does not evaluate DAX or Power BI relationships."""
from contextlib import closing
from pathlib import Path
import hashlib
import json
import sqlite3

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def main():
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript("""
          CREATE TABLE product(product_id TEXT PRIMARY KEY,color TEXT);
          INSERT INTO product VALUES('P1','Red'),('P2','Blue'),('P3','Red');
          CREATE TABLE sales(sale_id TEXT PRIMARY KEY,product_id TEXT,amount INTEGER);
          INSERT INTO sales VALUES('S1','P1',12),('S2','P2',7),('S3','P3',8);
          CREATE TABLE account(account_id TEXT PRIMARY KEY,balance INTEGER);
          INSERT INTO account VALUES('A1',100),('A2',200);
          CREATE TABLE customer_account(customer_id TEXT,account_id TEXT,PRIMARY KEY(customer_id,account_id));
          INSERT INTO customer_account VALUES('C1','A1'),('C2','A1'),('C2','A2');
          CREATE TABLE lines(order_id TEXT,line_id TEXT,shipping INTEGER,PRIMARY KEY(order_id,line_id));
          INSERT INTO lines VALUES('O1','L1',5),('O1','L2',5),('O2','L1',2);
        """)
        def value(sql):
            return db.execute(sql).fetchone()[0]
        visible_blue = value("SELECT SUM(amount) FROM sales JOIN product USING(product_id) WHERE color='Blue'")
        intersect = value("SELECT SUM(amount) FROM sales JOIN product USING(product_id) WHERE color='Blue' AND color='Red'")
        replacement = value("SELECT SUM(amount) FROM sales JOIN product USING(product_id) WHERE color='Red'")
        assert visible_blue == 7 and intersect is None and replacement == 20
        expected_account = value("SELECT SUM(balance) FROM account WHERE account_id IN (SELECT account_id FROM customer_account WHERE customer_id='C1')")
        unfiltered_account = value('SELECT SUM(balance) FROM account')
        per_customer = dict(db.execute('SELECT customer_id,SUM(balance) FROM customer_account JOIN account USING(account_id) GROUP BY customer_id'))
        assert expected_account == 100 and unfiltered_account == 300 and per_customer == {'C1':100,'C2':300}
        assert sum(per_customer.values()) == 400
        naive_shipping = value('SELECT SUM(shipping) FROM lines')
        shipping = value('SELECT SUM(shipping) FROM (SELECT order_id,MAX(shipping) AS shipping FROM lines GROUP BY order_id)')
        assert naive_shipping == 12 and shipping == 7
    paths = ['learn/star-schema-semantic-model.yaml', 'library/star-schema-design.md',
        'library/dax-filter-context-calculate.md', 'questions/semantic-1.yaml']
    proof = dict(passed=True, scope='SQLite relational set/aggregation reference;not DAX evaluation or relationship propagation engine',
        sqlite_version=sqlite3.sqlite_version,
        filter_sets=dict(existing_blue_total=visible_blue,blue_intersect_red_sum=intersect,replace_with_red_sum=replacement,
            dax_blank_or_context_transition_tested=False),
        bridge=dict(selected_C1_expected_account_total=expected_account,all_accounts_total=unfiltered_account,
            per_customer_inclusive_totals=per_customer,sum_of_customer_totals=400,
            inferred_relationship_requirement='Customer->Bridge and Account->Bridge alone do not provide Bridge->Account filter path',
            actual_powerbi_relationships_tested=False,allocation_rule_defined=False),
        grain=dict(shipping_repeated_per_line=naive_shipping,one_shipping_per_order=shipping,
            assumes_consistent_shipping_within_order=True),
        source_sha256={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},
        fixture_sqlite_closed=True,project_database_writes=0,source_edits=0,ids_changed=0,
        full_track_complete=False,seeded=False,deployed=False)
    (E/'modeling-reference-check.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,sqlite=sqlite3.sqlite_version,filter_intersection=intersect,
        filter_replacement=replacement,bridge_totals=[100,300,400],shipping=[12,7],dax_engine_tested=False)))


if __name__=='__main__':
    main()

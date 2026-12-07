"""Run the article aggregation and temporal-pricing counterexample on local DuckDB."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import re

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = ROOT / 'library/cost-and-cluster-choices.md'
    original_sql = re.findall(r'```sql\s*\n(.*?)```', source.read_text(encoding='utf-8'), re.S)[0]
    con = duckdb.connect(':memory:')
    try:
        # DuckDB reserves the catalog name system; explicitly substitute only that catalog.
        con.execute("ATTACH ':memory:' AS billing_fixture")
        con.execute('CREATE SCHEMA billing_fixture.billing')
        con.execute('CREATE TABLE billing_fixture.billing.usage(account_id VARCHAR,cloud VARCHAR,usage_date DATE,'
                    'usage_start_time TIMESTAMP,sku_name VARCHAR,usage_unit VARCHAR,usage_quantity DECIMAL(18,4),record_type VARCHAR)')
        con.execute("INSERT INTO billing_fixture.billing.usage SELECT 'fixture','AWS',current_date()-1,"
                    "CAST(current_date()-1 AS TIMESTAMP)+INTERVAL '10 hours','JOBS','DBU',q,t "
                    "FROM (VALUES (100,'ORIGINAL'),(-100,'RETRACTION'),(80,'RESTATEMENT')) AS v(q,t)")
        con.execute("INSERT INTO billing_fixture.billing.usage VALUES ('fixture','AWS',current_date()-1,"
                    "CAST(current_date()-1 AS TIMESTAMP)+INTERVAL '14 hours','JOBS','DBU',20,'ORIGINAL'),"
                    "('fixture','AWS',current_date()-1,CAST(current_date()-1 AS TIMESTAMP),'STORAGE','GiB_MONTH',300,'ORIGINAL')")
        executed_sql = original_sql.replace('system.billing.usage', 'billing_fixture.billing.usage')
        assert original_sql.count('system.billing.usage') == 1
        raw = con.execute(executed_sql).fetchall()
        original_output = [{'usage_date': str(d), 'sku_name': sku, 'column_named_dbus': str(quantity)} for d, sku, quantity in raw]
        assert {r['sku_name']: Decimal(r['column_named_dbus']) for r in original_output} == {'JOBS': Decimal(100), 'STORAGE': Decimal(300)}
        con.execute('CREATE TABLE billing_fixture.billing.list_prices(account_id VARCHAR,cloud VARCHAR,sku_name VARCHAR,'
                    'usage_unit VARCHAR,currency_code VARCHAR,price_start_time TIMESTAMP,price_end_time TIMESTAMP,rate DECIMAL(18,4))')
        con.execute("INSERT INTO billing_fixture.billing.list_prices VALUES "
                    "('fixture','AWS','JOBS','DBU','USD',CAST(current_date()-1 AS TIMESTAMP),"
                    "CAST(current_date()-1 AS TIMESTAMP)+INTERVAL '12 hours',0.5),"
                    "('fixture','AWS','JOBS','DBU','USD',CAST(current_date()-1 AS TIMESTAMP)+INTERVAL '12 hours',NULL,0.8),"
                    "('fixture','AWS','STORAGE','GiB_MONTH','USD',CAST(current_date()-1 AS TIMESTAMP),NULL,0.02)")
        bad = con.execute("SELECT SUM(u.usage_quantity*p.rate) FROM billing_fixture.billing.usage u "
                          "JOIN billing_fixture.billing.list_prices p ON u.sku_name=p.sku_name WHERE u.usage_unit='DBU'").fetchone()[0]
        correct = con.execute("SELECT u.usage_unit,SUM(u.usage_quantity*p.rate) AS usd FROM billing_fixture.billing.usage u "
                              'JOIN billing_fixture.billing.list_prices p ON u.account_id=p.account_id AND u.cloud=p.cloud '
                              'AND u.sku_name=p.sku_name AND u.usage_unit=p.usage_unit '
                              "AND p.currency_code='USD' AND u.usage_start_time>=p.price_start_time "
                              'AND (p.price_end_time IS NULL OR u.usage_start_time<p.price_end_time) '
                              'GROUP BY u.usage_unit').fetchall()
        by_unit = dict(correct)
        assert bad == Decimal(130) and by_unit == {'DBU': Decimal(56), 'GiB_MONTH': Decimal(6)}
        original_only = con.execute("SELECT SUM(usage_quantity) FROM billing_fixture.billing.usage WHERE usage_unit='DBU' AND record_type='ORIGINAL'").fetchone()[0]
        assert original_only == Decimal(120)
        report = dict(passed=True, checked_at_utc=datetime.now(timezone.utc).isoformat(),
                      engine='DuckDB', version=duckdb.__version__, fixture_only=True,
                      source_sql=original_sql, executed_sql=executed_sql,
                      namespace_substitutions={'system': 'billing_fixture'}, original_aggregation=original_output,
                      net_dbu='100', incorrect_original_only_dbu=str(original_only),
                      incorrect_sku_only_price_join_usd=str(bad), correct_fake_dbu_list_cost_usd=str(by_unit['DBU']),
                      fake_storage_list_cost_usd=str(by_unit['GiB_MONTH']),
                      prices_are_invented=True, databricks_system_tables_accessed=False,
                      actual_account_cost_measured=False, source_edits=0, ids_changed=0,
                      source_sha256={'library/cost-and-cluster-choices.md': hashlib.sha256(source.read_bytes()).hexdigest()},
                      limits=['Flattened price rate is a fixture field, not the Databricks pricing struct schema.',
                              'No record crosses a price boundary; interval splitting needs a separate policy if it does.',
                              'List price estimates exclude contract discounts, credits and separate cloud charges.',
                              'Original SQL correctly nets signed corrections; its alias is unsafe for non-DBU units.'])
    finally:
        con.close()
    report['in_memory_fixture_closed'] = True
    target = ROOT / 'practice/runtime-evidence/billing-reference.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ['passed', 'version', 'net_dbu', 'incorrect_sku_only_price_join_usd',
                      'correct_fake_dbu_list_cost_usd', 'databricks_system_tables_accessed']}))


if __name__ == '__main__':
    main()

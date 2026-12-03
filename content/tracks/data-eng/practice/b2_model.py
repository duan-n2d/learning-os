"""Extend the real B1 SQLite orders into an order-line mart with SCD2 history."""
from collections import defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path

from b1_lab import connect, fixture, load_batch

HERE = Path(__file__).resolve().parent


def model_fixture():
    return json.loads((HERE/'fixtures/b2-model.json').read_text(encoding='utf-8'))


def validate_history(history):
    keys = set(); groups = defaultdict(list)
    for row in history:
        if type(row['customer_key']) is not int or row['customer_key'] in keys:
            raise ValueError('invalid_or_duplicate_customer_key')
        keys.add(row['customer_key'])
        for field in ['valid_from', 'valid_to']:
            value = row[field]
            if value is None and field == 'valid_to': continue
            if not isinstance(value, str) or datetime.strptime(value, '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%dT%H:%M:%SZ') != value:
                raise ValueError('noncanonical_history_time')
        if row['valid_to'] is not None and row['valid_from'] >= row['valid_to']:
            raise ValueError('invalid_interval')
        groups[row['customer_id']].append(row)
    for rows in groups.values():
        rows.sort(key=lambda r: r['valid_from'])
        if sum(r['valid_to'] is None for r in rows) != 1 or rows[-1]['valid_to'] is not None:
            raise ValueError('invalid_current_count')
        for before, after in zip(rows, rows[1:]):
            if before['valid_to'] != after['valid_from']:
                raise ValueError('history_gap_or_overlap')


def resolve(history, customer_id, event_time):
    matches = [r for r in history if r['customer_id'] == customer_id
               and r['valid_from'] <= event_time
               and (r['valid_to'] is None or event_time < r['valid_to'])]
    if len(matches) != 1: raise ValueError('dimension_match_count')
    return matches[0]['customer_key']


def build_mart(db, model=None, fail_after=None):
    model = model_fixture() if model is None else model
    history = model['customers']; validate_history(history)
    orders = {row[0]: row for row in db.execute('SELECT order_id, customer_id, event_time, amount_cents, status FROM orders')}
    totals = defaultdict(int); seen = set()
    for row in model['lines']:
        key = (row['order_id'], row['line_id'])
        if key in seen or row['order_id'] not in orders: raise ValueError('invalid_line_key')
        if type(row['amount_cents']) is not int or row['amount_cents'] < 0: raise ValueError('invalid_line_amount')
        seen.add(key); totals[row['order_id']] += row['amount_cents']
    if set(totals) != set(orders) or any(totals[k] != row[3] for k, row in orders.items()):
        raise ValueError('line_order_reconciliation')
    if set(model['shipping_cents']) != set(orders): raise ValueError('shipping_key_mismatch')
    db.executescript('''
      CREATE TABLE IF NOT EXISTS dim_customer_history(customer_key INTEGER PRIMARY KEY,
        customer_id TEXT NOT NULL, region TEXT NOT NULL, valid_from TEXT NOT NULL, valid_to TEXT);
      CREATE TABLE IF NOT EXISTS fct_order_lines(order_id TEXT NOT NULL, line_id TEXT NOT NULL,
        product_id TEXT NOT NULL, customer_key INTEGER NOT NULL REFERENCES dim_customer_history(customer_key),
        amount_cents INTEGER NOT NULL, status TEXT NOT NULL, PRIMARY KEY(order_id,line_id));
      CREATE TABLE IF NOT EXISTS fct_order_fees(order_id TEXT PRIMARY KEY NOT NULL,
        shipping_cents INTEGER NOT NULL, status TEXT NOT NULL);
    ''')
    db.execute('BEGIN')
    try:
        db.execute('DELETE FROM fct_order_lines'); db.execute('DELETE FROM fct_order_fees'); db.execute('DELETE FROM dim_customer_history')
        db.executemany('INSERT INTO dim_customer_history VALUES(?,?,?,?,?)',
                       [(r['customer_key'],r['customer_id'],r['region'],r['valid_from'],r['valid_to']) for r in history])
        for index, line in enumerate(model['lines'], 1):
            order = orders[line['order_id']]
            key = resolve(history, order[1], order[2])
            db.execute('INSERT INTO fct_order_lines VALUES(?,?,?,?,?,?)',
                       (line['order_id'],line['line_id'],line['product_id'],key,line['amount_cents'],order[4]))
            if index == fail_after: raise RuntimeError('injected mart failure')
        db.executemany('INSERT INTO fct_order_fees VALUES(?,?,?)',
                       [(oid, model['shipping_cents'][oid], order[4]) for oid, order in orders.items()])
        db.execute('COMMIT')
    except BaseException:
        db.execute('ROLLBACK'); raise
    return {'orders':len(orders),'fact_lines':len(model['lines']),'dimension_versions':len(history),
            'paid_cents':db.execute("SELECT SUM(amount_cents) FROM fct_order_lines WHERE status='paid'").fetchone()[0],
            'paid_shipping_cents':db.execute("SELECT SUM(shipping_cents) FROM fct_order_fees WHERE status='paid'").fetchone()[0]}


if __name__ == '__main__':
    with closing(connect()) as db:
        load_batch(db, fixture()); print(json.dumps(build_mart(db), indent=2))

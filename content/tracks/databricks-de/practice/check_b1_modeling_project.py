"""Run a small local SQL acceptance fixture for B1 data-modeling decisions."""
from __future__ import annotations

from datetime import date, timedelta
import json
from pathlib import Path
import sqlite3


OUT = Path(__file__).resolve().parent / 'runtime-evidence' / 'b1-modeling-project-sqlite.json'


def main() -> None:
    db = sqlite3.connect(':memory:')
    db.executescript('''
        CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, order_date TEXT NOT NULL);
        CREATE TABLE order_line(order_id INTEGER NOT NULL, line_id INTEGER NOT NULL, net_cents INTEGER NOT NULL,
                               PRIMARY KEY(order_id, line_id));
        CREATE TABLE payment_event(event_id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL,
                                  status TEXT NOT NULL, amount_cents INTEGER NOT NULL);
        CREATE TABLE customer_history(customer_id INTEGER NOT NULL, valid_from TEXT NOT NULL,
                                      valid_to TEXT NOT NULL, region TEXT NOT NULL,
                                      PRIMARY KEY(customer_id, valid_from));
    ''')

    for customer_id in range(1, 26):
        db.execute('INSERT INTO customer_history VALUES (?, ?, ?, ?)',
                   (customer_id, '2024-01-01', '2024-07-01', 'north'))
        db.execute('INSERT INTO customer_history VALUES (?, ?, ?, ?)',
                   (customer_id, '2024-07-01', '2026-01-01', 'south'))

    for order_id in range(1, 51):
        customer_id = (order_id - 1) % 25 + 1
        order_date = date(2024, 1, 1) + timedelta(days=(order_id - 1) * 7)
        db.execute('INSERT INTO orders VALUES (?, ?, ?)', (order_id, customer_id, order_date.isoformat()))
        db.executemany('INSERT INTO order_line VALUES (?, ?, ?)',
                       [(order_id, 1, 100), (order_id, 2, 200)])
        # One failed attempt followed by one successful payment for the order total.
        db.executemany('INSERT INTO payment_event VALUES (?, ?, ?, ?)',
                       [(order_id * 2 - 1, order_id, 'failed', 300),
                        (order_id * 2, order_id, 'succeeded', 300)])

    source = db.execute('SELECT COUNT(*), SUM(net_cents) FROM order_line').fetchone()
    payment = db.execute("SELECT COUNT(*), SUM(amount_cents) FROM payment_event WHERE status='succeeded'").fetchone()
    raw_join = db.execute('''
        SELECT COUNT(*), SUM(l.net_cents), SUM(p.amount_cents)
        FROM order_line l JOIN payment_event p USING(order_id)
    ''').fetchone()
    resolved = db.execute('''
        SELECT o.order_id, COUNT(h.customer_id), h.region
        FROM orders o JOIN customer_history h
          ON h.customer_id=o.customer_id AND o.order_date >= h.valid_from AND o.order_date < h.valid_to
        GROUP BY o.order_id
    ''').fetchall()
    aov = db.execute('SELECT SUM(net_cents) * 1.0 / COUNT(DISTINCT order_id) FROM order_line').fetchone()[0]

    assert source == (100, 15000), source
    assert payment == (50, 15000), payment
    assert raw_join == (200, 30000, 60000), raw_join  # Deliberate 2x2 fan-out; attempts are not settled cash.
    assert len(resolved) == 50 and all(matches == 1 for _, matches, _ in resolved)
    assert len({region for _, _, region in resolved}) == 2
    assert aov == 300.0, aov

    result = {
        'passed': True,
        'scope': 'SQLite fixture for grain, fact-to-fact fan-out, type-2 point-in-time join, and AOV; not Databricks runtime acceptance',
        'inputs': {'orders': 50, 'order_lines': source[0], 'payment_events': 100,
                   'customers': 25, 'history_rows': 50},
        'expected': {'line_revenue_cents': 15000, 'successful_payment_cents': 15000,
                     'resolved_orders': 50, 'max_dimension_matches_per_order': 1, 'aov_cents': 300.0},
        'observed': {'line_revenue_cents': source[1], 'successful_payment_cents': payment[1],
                     'resolved_orders': len(resolved), 'max_dimension_matches_per_order': max(x[1] for x in resolved),
                     'regions': sorted({x[2] for x in resolved}), 'aov_cents': aov,
                     'unsafe_raw_join_rows': raw_join[0], 'unsafe_raw_join_line_revenue_cents': raw_join[1],
                     'unsafe_raw_join_payment_cents': raw_join[2]},
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()

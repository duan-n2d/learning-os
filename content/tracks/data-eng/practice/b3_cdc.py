"""Actual SQLite trigger capture and version-aware mirror; not PostgreSQL/Debezium."""
from contextlib import closing
import hashlib
import json
import sqlite3
from pathlib import Path

from b1_lab import connect, fixture, load_batch
from b2_model import build_mart


def prepare(path=None):
    db=connect();load_batch(db,fixture());build_mart(db)
    db.executescript('''
      CREATE TABLE source_orders AS SELECT order_id,customer_id,event_time,amount_cents,status FROM orders;
      CREATE UNIQUE INDEX source_key ON source_orders(order_id);
      CREATE TABLE change_log(seq INTEGER PRIMARY KEY AUTOINCREMENT,op TEXT,order_id TEXT,
        customer_id TEXT,event_time TEXT,amount_cents INTEGER,status TEXT);
      CREATE TRIGGER source_insert AFTER INSERT ON source_orders BEGIN
        INSERT INTO change_log(op,order_id,customer_id,event_time,amount_cents,status)
        VALUES('c',NEW.order_id,NEW.customer_id,NEW.event_time,NEW.amount_cents,NEW.status); END;
      CREATE TRIGGER source_update AFTER UPDATE ON source_orders BEGIN
        INSERT INTO change_log(op,order_id,customer_id,event_time,amount_cents,status)
        VALUES('u',NEW.order_id,NEW.customer_id,NEW.event_time,NEW.amount_cents,NEW.status); END;
      CREATE TRIGGER source_delete AFTER DELETE ON source_orders BEGIN
        INSERT INTO change_log(op,order_id,customer_id,event_time,amount_cents,status)
        VALUES('d',OLD.order_id,OLD.customer_id,OLD.event_time,OLD.amount_cents,OLD.status); END;
      CREATE TABLE mirror_orders(order_id TEXT PRIMARY KEY NOT NULL,customer_id TEXT,event_time TEXT,
        amount_cents INTEGER,status TEXT,source_seq INTEGER NOT NULL,is_deleted INTEGER NOT NULL);
      INSERT INTO mirror_orders SELECT order_id,customer_id,event_time,amount_cents,status,0,0 FROM source_orders;
      CREATE TABLE received_positions(seq INTEGER PRIMARY KEY,content_hash TEXT NOT NULL);
      CREATE TABLE consumer_progress(id INTEGER PRIMARY KEY CHECK(id=1),committed_prefix INTEGER NOT NULL);
      INSERT INTO consumer_progress VALUES(1,0);
      CREATE TABLE published_daily(day TEXT PRIMARY KEY,paid_cents INTEGER NOT NULL);
    ''')
    if path is not None:
        path=Path(path)
        if path.exists():
            db.close();raise FileExistsError('Refusing to replace existing lab database')
        saved=sqlite3.connect(path,isolation_level=None);db.backup(saved);db.close();db=saved
        db.execute('PRAGMA foreign_keys = ON')
    return db


def source_changes(db):
    db.execute('BEGIN')
    try:
        db.execute("UPDATE source_orders SET status='paid' WHERE order_id='O004'")
        db.execute("UPDATE source_orders SET amount_cents=11000 WHERE order_id='O001'")
        db.execute("DELETE FROM source_orders WHERE order_id='O003'")
        db.execute('COMMIT')
    except BaseException:
        db.execute('ROLLBACK');raise
    names=['seq','op','order_id','customer_id','event_time','amount_cents','status']
    return [dict(zip(names,r)) for r in db.execute('SELECT * FROM change_log ORDER BY seq')]


def apply_events(db,events,fail_after=None):
    db.execute('BEGIN')
    try:
        for i,event in enumerate(events,1):
            if type(event['seq']) is not int or event['seq']<=0 or event['op'] not in {'c','u','d'}:
                raise ValueError('invalid_source_event')
            digest=hashlib.sha256(json.dumps(event,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            previous=db.execute('SELECT content_hash FROM received_positions WHERE seq=?',(event['seq'],)).fetchone()
            if previous:
                if previous[0]!=digest:raise ValueError('conflicting_source_position')
                continue
            old=db.execute('SELECT source_seq FROM mirror_orders WHERE order_id=?',(event['order_id'],)).fetchone()
            if old is None or event['seq']>old[0]:
                deleted=int(event['op']=='d')
                values=[None]*4 if deleted else [event[k] for k in ['customer_id','event_time','amount_cents','status']]
                db.execute('''INSERT INTO mirror_orders VALUES(?,?,?,?,?,?,?) ON CONFLICT(order_id) DO UPDATE SET
                  customer_id=excluded.customer_id,event_time=excluded.event_time,amount_cents=excluded.amount_cents,
                  status=excluded.status,source_seq=excluded.source_seq,is_deleted=excluded.is_deleted''',
                  (event['order_id'],*values,event['seq'],deleted))
            db.execute('INSERT INTO received_positions VALUES(?,?)',(event['seq'],digest))
            if i==fail_after:raise RuntimeError('injected sink failure')
        prefix=db.execute('SELECT committed_prefix FROM consumer_progress WHERE id=1').fetchone()[0]
        # This lab owns a contiguous integer stream. Kafka offsets/LSNs need their own scope/gap rules.
        while db.execute('SELECT 1 FROM received_positions WHERE seq=?',(prefix+1,)).fetchone():prefix+=1
        db.execute('UPDATE consumer_progress SET committed_prefix=? WHERE id=1',(prefix,))
        db.execute('COMMIT')
    except BaseException:
        db.execute('ROLLBACK');raise


def state(db):
    return {'live_orders':db.execute('SELECT COUNT(*) FROM mirror_orders WHERE is_deleted=0').fetchone()[0],
            'tombstones':db.execute('SELECT COUNT(*) FROM mirror_orders WHERE is_deleted=1').fetchone()[0],
            'paid_cents':db.execute("SELECT COALESCE(SUM(amount_cents),0) FROM mirror_orders WHERE is_deleted=0 AND status='paid'").fetchone()[0],
            'committed_prefix':db.execute('SELECT committed_prefix FROM consumer_progress WHERE id=1').fetchone()[0]}


def line_mart_is_current(db):
    # Keep the previous project's mart as evidence. Order-level CDC cannot invent corrected line amounts.
    actual=db.execute("SELECT order_id,SUM(amount_cents),MIN(status),MAX(status) FROM fct_order_lines GROUP BY order_id ORDER BY order_id").fetchall()
    expected=[(r[0],r[1],r[2],r[2]) for r in db.execute('SELECT order_id,amount_cents,status FROM source_orders ORDER BY order_id')]
    return actual==expected


def publish_range(db,start,end,force_bad=False):
    """Replace only [start,end) UTC day partitions, after source/mirror reconciliation."""
    db.execute('BEGIN IMMEDIATE')
    try:
        source_rows=db.execute('SELECT order_id,customer_id,event_time,amount_cents,status FROM source_orders ORDER BY order_id').fetchall()
        target_rows=db.execute('SELECT order_id,customer_id,event_time,amount_cents,status FROM mirror_orders WHERE is_deleted=0 ORDER BY order_id').fetchall()
        if source_rows!=target_rows or force_bad:raise ValueError('quality_gate_failed')
        rows=db.execute("""SELECT substr(event_time,1,10),SUM(amount_cents) FROM mirror_orders
          WHERE is_deleted=0 AND status='paid' AND event_time>=? AND event_time<?
          GROUP BY substr(event_time,1,10) ORDER BY 1""",(start+'T00:00:00Z',end+'T00:00:00Z')).fetchall()
        db.execute('DELETE FROM published_daily WHERE day>=? AND day<?',(start,end))
        db.executemany('INSERT INTO published_daily VALUES(?,?)',rows);db.execute('COMMIT')
        return rows
    except BaseException:
        db.execute('ROLLBACK');raise


if __name__=='__main__':
    with closing(prepare()) as db:
        events=source_changes(db)
        apply_events(db,[events[2]]);prefix_before=state(db)['committed_prefix']
        apply_events(db,events[:2]);apply_events(db,events)
        output=state(db);output['prefix_after_receiving_only_seq3']=prefix_before
        output['b2_line_mart_is_current']=line_mart_is_current(db)
        output['daily']=publish_range(db,'2026-01-01','2026-01-03')
        print(json.dumps(output,indent=2))

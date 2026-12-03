"""Run real local Parquet/Avro/ORC/Delta/Iceberg checks on the B1 orders."""
from contextlib import closing
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import tempfile

import duckdb
import fastavro
import pyarrow as pa
import pyarrow.orc as orc
import pyarrow.parquet as pq
from deltalake import DeltaTable, write_deltalake
from pyiceberg.catalog import load_catalog
from pyiceberg.types import StringType

from b1_lab import connect, fixture, load_batch


def records():
    with closing(connect()) as db:
        load_batch(db, fixture())
        names = ['order_id','customer_id','event_time','amount_cents','status']
        return [dict(zip(names,row)) for row in db.execute('SELECT '+','.join(names)+' FROM orders ORDER BY order_id')]


def canonical(rows):
    names = ['order_id','customer_id','event_time','amount_cents','status']
    return sorted(tuple(row[k] for k in names) for row in rows)


def paid(rows):
    return sum(r['amount_cents'] for r in rows if r['status'] == 'paid')


def run():
    evidence = {'versions':{name:version(name) for name in ['duckdb','pyarrow','fastavro','deltalake','pyiceberg','fsspec','sqlalchemy']},
                'source':'Authored B1 fixture; real local engines; no production or cloud data', 'checks':{}}
    original = records(); data = pa.Table.from_pylist(original)
    extra = {**original[0], 'order_id':'O099', 'amount_cents':700}
    addition = pa.Table.from_pylist([extra], schema=data.schema)
    with tempfile.TemporaryDirectory(prefix='data-eng-b2-') as temporary:
        root = Path(temporary)
        parquet = root/'orders.parquet'; pq.write_table(data,parquet,row_group_size=2)
        assert canonical(pq.read_table(parquet).to_pylist()) == canonical(original)
        assert pq.ParquetFile(parquet).metadata.num_row_groups == 3
        with duckdb.connect() as engine:
            total = engine.execute("SELECT SUM(amount_cents) FROM read_parquet(?) WHERE status='paid'",[str(parquet)]).fetchone()[0]
            plan = engine.execute("EXPLAIN SELECT SUM(amount_cents) FROM read_parquet(?) WHERE status='paid'",[str(parquet)]).fetchall()
            assert total == 17000
        evidence['checks']['parquet']={'rows':5,'row_groups':3,'paid_cents':total,'values_roundtrip':True,'duckdb_plan':[list(r) for r in plan]}
        avro = root/'orders.avro'
        schema = {'type':'record','name':'Order','fields':[{'name':n,'type':'long' if n=='amount_cents' else 'string'} for n in data.column_names]}
        with avro.open('wb') as stream: fastavro.writer(stream,schema,original)
        with avro.open('rb') as stream: roundtrip = list(fastavro.reader(stream))
        assert canonical(roundtrip) == canonical(original)
        evidence['checks']['avro']={'rows':len(roundtrip),'values_roundtrip':True}
        orc_path=root/'orders.orc';orc.write_table(data,orc_path)
        assert canonical(orc.ORCFile(orc_path).read().to_pylist()) == canonical(original)
        evidence['checks']['orc']={'rows':5,'values_roundtrip':True}

        delta = root/'delta';write_deltalake(delta,data)
        assert DeltaTable(delta).version() == 0
        write_deltalake(delta,addition,mode='append')
        current = DeltaTable(delta);previous = DeltaTable(delta,version=0)
        current_rows=current.to_pyarrow_table(engine="datafusion").to_pylist();previous_rows=previous.to_pyarrow_table(engine="datafusion").to_pylist()
        assert current.version() == 1 and len(current_rows)==6 and paid(current_rows)==17700
        assert canonical(previous_rows)==canonical(original) and paid(previous_rows)==17000
        bad=addition.set_column(addition.schema.get_field_index('amount_cents'),'amount_cents',pa.array(['not-money']))
        try:
            write_deltalake(delta,bad,mode='append')
        except Exception as error:
            assert 'Cast error' in str(error), str(error)
            rejected={'type':type(error).__name__, 'message':str(error)}
        else: raise AssertionError('Delta accepted incompatible amount type')
        assert DeltaTable(delta).version()==1
        assert canonical(DeltaTable(delta).to_pyarrow_table(engine="datafusion").to_pylist())==canonical(original+[extra])
        cast_probe=root/'delta-cast-probe';write_deltalake(cast_probe,data)
        castable=addition.set_column(addition.schema.get_field_index('amount_cents'),'amount_cents',pa.array(['700']))
        write_deltalake(cast_probe,castable,mode='append')
        cast_rows=DeltaTable(cast_probe).to_pyarrow_table(engine='datafusion').to_pylist()
        assert len(cast_rows)==6 and paid(cast_rows)==17700
        evidence['checks']['delta']={'current_version':1,'current_rows':6,'current_paid_cents':17700,
                                     'previous_version':0,'previous_rows':5,'previous_paid_cents':17000,'invalid_cast_error':rejected,'numeric_string_coerced_in_separate_probe':True}

        with load_catalog('local',**{'type':'sql','uri':f'sqlite:///{(root/"catalog.db").as_posix()}',
                                      'warehouse':(root/'warehouse').as_uri(),
                                      'py-io-impl':'pyiceberg.io.fsspec.FsspecFileIO'}) as catalog:

            catalog.create_namespace('lab')
            table=catalog.create_table('lab.orders',schema=data.schema)
            table.append(data);first=table.current_snapshot().snapshot_id
            table.append(addition);second=table.current_snapshot().snapshot_id
            old=table.scan(snapshot_id=first).to_arrow().to_pylist();now=table.scan().to_arrow().to_pylist()
            assert first!=second and canonical(old)==canonical(original)
            assert len(now)==6 and paid(now)==17700
            with table.update_schema() as change: change.add_column('source_file',StringType())
            table.refresh();evolved=table.scan().to_arrow()
            assert evolved.num_rows==6 and evolved.column('source_file').null_count==6
            evidence['checks']['iceberg']={'first_snapshot_id':first,'second_snapshot_id':second,
                                          'previous_rows':len(old),'current_rows':len(now),'current_paid_cents':paid(now),
                                          'optional_column_null_count':6,'catalog':'SQLite + local file warehouse'}

    evidence['passed']=True
    return evidence


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path)
    args=parser.parse_args();result=run();text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(text,encoding='utf-8')
    print(json.dumps(result,ensure_ascii=True,indent=2))

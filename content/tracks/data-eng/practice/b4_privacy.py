"""Run article SQL and demonstrate logical deletion versus retained Iceberg snapshots."""
from contextlib import closing
import argparse, hashlib, json, re, sqlite3, tempfile
from pathlib import Path
from b3_cdc import prepare, source_changes

HERE = Path(__file__).resolve().parent


def run():
    import pyarrow as pa
    from pyiceberg.catalog import load_catalog
    from pyiceberg.expressions import EqualTo
    from importlib.metadata import version
    article = HERE.parent / 'library/privacy-and-pii-protection.md'
    sql = re.search(r'```sql\n-- lab: preference-export\n(.*?)```', article.read_text(encoding='utf-8'), re.S).group(1)
    with closing(sqlite3.connect(':memory:')) as db:
        db.executescript('''CREATE TABLE dim_customer(customer_id TEXT,hashed_email TEXT,segment TEXT);
CREATE TABLE consumer_preferences(customer_id TEXT PRIMARY KEY,opt_out_sale_share INTEGER,export_approved INTEGER);
INSERT INTO dim_customer VALUES('C001','synthetic_hash_1','retail'),('C002','synthetic_hash_2','retail'),('C003','synthetic_hash_3','retail'),('C004','synthetic_hash_4','retail'),('C005','synthetic_hash_5','retail');
INSERT INTO consumer_preferences VALUES('C001',0,1),('C002',1,1),('C003',NULL,1),('C005',0,0);''')
        db.executescript(sql)
        assert db.execute('SELECT hashed_email FROM ad_partner_audience').fetchall() == [('synthetic_hash_1',)]
        db.execute("UPDATE consumer_preferences SET opt_out_sale_share=1 WHERE customer_id='C001'")
        assert db.execute('SELECT COUNT(*) FROM ad_partner_audience').fetchone()[0] == 0
        db.execute('CREATE TABLE amounts(source_amount INTEGER, model_amount INTEGER)')
        empty = db.execute('SELECT SUM(source_amount)-SUM(model_amount) FROM amounts').fetchone()[0]
        db.execute('INSERT INTO amounts VALUES (100,NULL)')
        null = db.execute('SELECT SUM(source_amount)-SUM(model_amount) FROM amounts').fetchone()[0]
        assert empty is None and null is None
        assert db.execute('SELECT COUNT(*) FROM amounts WHERE source_amount IS NULL OR model_amount IS NULL').fetchone()[0] == 1
        db.execute('DELETE FROM amounts'); db.executemany('INSERT INTO amounts VALUES(?,?)',[(100,150),(200,150)])
        assert db.execute('SELECT SUM(source_amount)-SUM(model_amount) FROM amounts').fetchone()[0] == 0
        assert db.execute('SELECT COUNT(*) FROM amounts WHERE source_amount<>model_amount').fetchone()[0] == 2
    with closing(prepare()) as source:
        source_changes(source)
        keys = ['order_id','customer_id','amount_cents','status']
        records = [dict(zip(keys,r)) for r in source.execute('SELECT order_id,customer_id,amount_cents,status FROM source_orders ORDER BY order_id')]
    with tempfile.TemporaryDirectory(prefix='data-b4-privacy-') as directory:
        root = Path(directory)
        with load_catalog('local', **{'type':'sql','uri':f'sqlite:///{(root/"catalog.db").as_posix()}',
                                      'warehouse':(root/'warehouse').as_uri(),
                                      'py-io-impl':'pyiceberg.io.fsspec.FsspecFileIO'}) as catalog:
            catalog.create_namespace('lab')
            table = catalog.create_table('lab.orders',schema=pa.Table.from_pylist(records).schema)
            table.append(pa.Table.from_pylist(records)); previous = table.current_snapshot().snapshot_id
            old_files = {f.file.file_path for f in table.scan().plan_files()}
            table.delete(EqualTo('customer_id','C001'))
            current = table.scan().to_arrow().to_pylist()
            historical = table.scan(snapshot_id=previous).to_arrow().to_pylist()
            assert sorted(current,key=lambda r:r['order_id']) == sorted([r for r in records if r['customer_id']!='C001'],key=lambda r:r['order_id'])
            assert sorted(historical,key=lambda r:r['order_id']) == sorted(records,key=lambda r:r['order_id'])
            # Open via the same FileIO as the table (file:// exists probes differ on Windows).
            readable = []
            for path in old_files:
                with table.io.new_input(path).open() as stream:
                    readable.append(stream.read(4) == b'PAR1')
            old_still_exists = bool(readable) and all(readable)
            assert old_still_exists and len(historical)==4 and len(current)==2, (old_still_exists,len(historical),len(current),sorted(old_files))
    return {'passed':True,'pyiceberg_version':version('pyiceberg'),'export_before_opt_out':1,'export_after_opt_out':0,
            'missing_unknown_unapproved_excluded':True,'sum_empty_and_null_are_null':True,
            'equal_total_wrong_rows':2,'iceberg_current_rows':2,'iceberg_retained_snapshot_rows':4,
            'retained_files_exist':old_still_exists,'physical_erasure_verified':False,
            'scope':'synthetic fixture; no cloud backups, GDPR compliance or physical purge claim',
            'article_sha256':hashlib.sha256(article.read_bytes()).hexdigest()}


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();report=run();args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))

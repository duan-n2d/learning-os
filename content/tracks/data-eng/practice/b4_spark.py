"""Execute batch plans and a file-backed Structured Streaming watermark fixture."""
from contextlib import closing
from pathlib import Path
import argparse, hashlib, json, platform, tempfile
from b3_cdc import prepare, source_changes


def run():
    from pyspark.sql import SparkSession, functions as F, types as T
    spark = (SparkSession.builder.master('local[2]').appName('data-b4-lab')
             .config('spark.ui.enabled', 'false').config('spark.driver.host', '127.0.0.1')
             .config('spark.sql.session.timeZone', 'UTC').config('spark.sql.shuffle.partitions', '2')
             .config('spark.sql.adaptive.enabled', 'false').getOrCreate())
    spark.sparkContext.setLogLevel('ERROR')
    query = None
    try:
        with tempfile.TemporaryDirectory(prefix='data-b4-spark-') as temporary:
            root = Path(temporary)
            with closing(prepare()) as source:
                source_changes(source)
                rows = source.execute('SELECT order_id,customer_id,amount_cents,status FROM source_orders ORDER BY order_id').fetchall()
            orders = root / 'orders.json'
            orders.write_text('\n'.join(json.dumps(dict(zip(['order_id','customer_id','amount_cents','status'], r))) for r in rows), encoding='utf-8')
            schema = 'order_id STRING, customer_id STRING, amount_cents LONG, status STRING'
            frame = spark.read.schema(schema).json(orders.as_uri())
            # SQL values avoid Python-worker dependencies; all arithmetic is Spark/JVM native.
            customers = spark.sql("SELECT * FROM VALUES ('C001','EU'),('C002','APAC'),('C003','APAC') AS d(customer_id,region)")
            paid = frame.where(F.col('status') == 'paid')
            totals = {r['region']: r['paid_cents'] for r in paid.join(F.broadcast(customers), 'customer_id')
                      .groupBy('region').agg(F.sum('amount_cents').alias('paid_cents')).collect()}
            assert totals == {'EU':16000, 'APAC':3000}, totals
            broadcast_plan = paid.join(F.broadcast(customers), 'customer_id')._jdf.queryExecution().executedPlan().toString()
            shuffle_plan = paid.repartition(2, 'customer_id').groupBy('customer_id').count()._jdf.queryExecution().executedPlan().toString()
            assert 'BroadcastHashJoin' in broadcast_plan and 'Exchange' in shuffle_plan
            incoming = root / 'incoming'; incoming.mkdir()
            stream_schema = T.StructType([T.StructField('id', T.StringType()), T.StructField('event_time', T.TimestampType()), T.StructField('amount', T.LongType())])
            stream = spark.readStream.schema(stream_schema).json(incoming.as_uri())
            windows = stream.withWatermark('event_time','2 minutes').groupBy(F.window('event_time','1 minute')).agg(F.sum('amount').alias('total'))
            query = (windows.writeStream.format('memory').queryName('b4_windows').outputMode('append')
                     .option('checkpointLocation', (root/'checkpoint').as_uri()).start())
            progress = []
            def batch(number, events):
                destination = incoming / f'{number}.json'
                staged = root / f'staged-{number}.json'
                staged.write_text('\n'.join(json.dumps(e) for e in events), encoding='utf-8')
                staged.replace(destination)  # A streaming reader must never discover a partial file.
                query.processAllAvailable()
                progress.extend(query.recentProgress)
            batch(1,[{'id':'a','event_time':'2026-01-01T00:00:10Z','amount':100},
                     {'id':'b','event_time':'2026-01-01T00:01:10Z','amount':200},
                     {'id':'c','event_time':'2026-01-01T00:10:10Z','amount':300}])
            batch(2,[{'id':'late','event_time':'2026-01-01T00:00:20Z','amount':999},
                     {'id':'d','event_time':'2026-01-01T00:20:10Z','amount':400}])
            result = [(str(r['window']['start']),r['total']) for r in spark.table('b4_windows').orderBy('window').collect()]
            assert result == [('2026-01-01 00:00:00',100),('2026-01-01 00:01:00',200),('2026-01-01 00:10:00',300)], result
            unique = {p['batchId']:p for p in progress}
            dropped = sum(op.get('numRowsDroppedByWatermark',0) for p in unique.values() for op in p.get('stateOperators',[]))
            assert dropped == 1, dropped
            query.stop()
            query = None
            return {'passed':True, 'spark_version':spark.version, 'batch_paid_cents':totals,
                    'broadcast_hash_join':True,'shuffle_exchange':True,
                    'closed_windows':result,'rows_dropped_by_watermark':dropped,
                    'still_open_window':'2026-01-01 00:20:00',
                    'scope':'local[2], native Spark SQL; memory sink, no broker/restart guarantee',
                    'platform':platform.system(),'java_version':spark._jvm.java.lang.System.getProperty('java.version'),
                    'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    'broadcast_plan':broadcast_plan,'shuffle_plan':shuffle_plan}
    finally:
        if query is not None:
            query.stop()
        spark.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args(); report = run()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if not k.endswith('_plan')},indent=2))

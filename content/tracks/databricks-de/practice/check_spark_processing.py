"""Native local Spark SQL and actual foreachBatch failure/restart, no Databricks/Delta plugin."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import sqlite3
import tempfile

from pyspark.sql import SparkSession

ROOT = Path(__file__).resolve().parents[1]


def json_value(value):
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f'Unsupported evidence value: {type(value).__name__}')


def main():
    spark = (SparkSession.builder.master('local[2]').appName('databricks-review-local-reference')
             .config('spark.ui.enabled', 'false').config('spark.driver.host', '127.0.0.1')
             .config('spark.sql.shuffle.partitions', '2').config('spark.sql.session.timeZone', 'UTC')
             .config('spark.sql.ansi.enabled', 'true').getOrCreate())
    spark.sparkContext.setLogLevel('ERROR')
    query = None
    result = {}
    try:
        with tempfile.TemporaryDirectory(prefix='learning-os-dbx-spark-') as directory:
            temporary = Path(directory)
            spark.sql('CREATE OR REPLACE TEMP VIEW orders AS SELECT * FROM VALUES '
                      '(1,1,100L),(1,1,100L),(2,9,50L),(3,CAST(NULL AS INT),25L) AS t(id,cid,amount)')
            spark.sql("CREATE OR REPLACE TEMP VIEW customers AS SELECT * FROM VALUES (1,'A'),(1,'B') AS t(id,name)")
            article = (ROOT / 'library/spark-sql-cheat-sheet.md').read_text(encoding='utf-8')
            blocks = re.findall(r'```sql\s*\n(.*?)```', article, re.S)
            joins = [re.sub(r'--[^\n]*', '', s).strip() for s in blocks[0].split(';')]
            join_counts = [spark.sql(s).count() for s in joins if s]
            assert join_counts == [4, 6, 2, 2], join_counts
            result['article_join_row_counts_inner_left_semi_anti'] = join_counts
            result['semi_preserves_duplicate_left_rows'] = True
            nulls = spark.sql('SELECT NULL = NULL AS eq, NULL <=> NULL AS safe_eq, '
                              "CASE WHEN CAST(NULL AS INT)>=1000 THEN 'high' "
                              "WHEN CAST(NULL AS INT)>=100 THEN 'mid' ELSE 'low' END AS tier").first().asDict()
            assert nulls == dict(eq=None, safe_eq=True, tier='low')
            result['null_and_case'] = nulls
            spark.sql('CREATE OR REPLACE TEMP VIEW scores AS SELECT * FROM VALUES (100),(100),(90) AS t(score)')
            ranks = [r.asDict() for r in spark.sql('SELECT score, ROW_NUMBER() OVER(ORDER BY score DESC) AS rn, '
                     'RANK() OVER(ORDER BY score DESC) AS r, DENSE_RANK() OVER(ORDER BY score DESC) AS d '
                     'FROM scores ORDER BY score DESC,rn').collect()]
            assert [r['d'] for r in ranks] == [1, 1, 2] and [r['r'] for r in ranks] == [1, 1, 3]
            result['ranks'] = ranks
            spark.sql("CREATE OR REPLACE TEMP VIEW events AS SELECT * FROM VALUES "
                      "(1,TIMESTAMP'2026-01-01 00:00:00',1,100),(1,TIMESTAMP'2026-01-01 00:00:00',2,200) "
                      'AS t(id,updated_at,source_seq,amount)')
            qualify = next(b.strip() for b in blocks if 'QUALIFY ROW_NUMBER' in b)
            try:
                native = [r.asDict() for r in spark.sql(qualify).collect()]
                result['article_qualify'] = dict(supported_in_tested_engine=True, rows=native)
            except Exception as exc:
                result['article_qualify'] = dict(supported_in_tested_engine=False, error_type=type(exc).__name__,
                                                  error=str(exc)[:1500])
            chosen = spark.sql('SELECT id,amount FROM (SELECT *,ROW_NUMBER() OVER('
                               'PARTITION BY id ORDER BY updated_at DESC,source_seq DESC) AS rn '
                               'FROM events) WHERE rn=1').first().asDict()
            assert chosen == dict(id=1, amount=200)
            result['tie_candidates'] = 2
            result['explicit_sequence_winner'] = chosen
            spark.sql("CREATE OR REPLACE TEMP VIEW arrays AS SELECT * FROM VALUES "
                      "(1,array('a','b')),(2,CAST(array() AS ARRAY<STRING>)),"
                      '(3,CAST(NULL AS ARRAY<STRING>)) AS t(id,tags)')
            exploded = spark.sql('SELECT id,explode(tags) AS tag FROM arrays').collect()
            outer = spark.sql('SELECT id,explode_outer(tags) AS tag FROM arrays ORDER BY id,tag').collect()
            assert len(exploded) == 2 and len(outer) == 4
            result['explode_counts'] = dict(explode=2, explode_outer=4)
            try:
                spark.sql('SELECT tags[0] AS first FROM arrays').collect()
            except Exception as exc:
                result['ansi_empty_array_index_error'] = dict(type=type(exc).__name__, message=str(exc)[:1200])
            else:
                raise AssertionError('Expected empty array indexing to fail with ANSI enabled')
            safe_first = [r['first'] for r in spark.sql('SELECT get(tags,0) AS first FROM arrays ORDER BY id').collect()]
            assert safe_first == ['a', None, None]
            result['safe_zero_based_get'] = safe_first
            higher = spark.sql('SELECT transform(array(10D,CAST(NULL AS DOUBLE),200D),p->p*1.1) AS gross, '
                               'aggregate(array(10D,CAST(NULL AS DOUBLE),200D),0D,(acc,p)->acc+p) AS total, '
                               'exists(array(CAST(NULL AS DOUBLE)),p->p>100) AS unknown_exists').first().asDict()
            assert abs(higher['gross'][0] - 11) < 1e-9 and higher['gross'][1] is None
            assert abs(higher['gross'][2] - 220) < 1e-9 and higher['total'] is None and higher['unknown_exists'] is None
            result['higher_order_null_policy'] = higher

            incoming = temporary / 'incoming'
            incoming.mkdir()
            (incoming / '1.json').write_text('{"id":"A","amount":100}\n{"id":"B","amount":200}\n', encoding='utf-8')
            sink = temporary / 'sink.sqlite'
            with sqlite3.connect(sink) as con:
                con.execute('CREATE TABLE naive(id TEXT,amount INTEGER,batch INTEGER)')
                con.execute('CREATE TABLE guarded(stream TEXT,batch INTEGER,id TEXT,amount INTEGER,PRIMARY KEY(stream,batch,id))')
            attempts = []
            failed_once = False

            def callback(batch, batch_id):
                nonlocal failed_once
                records = [(r['id'], r['amount']) for r in batch.orderBy('id').collect()]
                attempts.append(dict(batch_id=batch_id, rows=records))
                with sqlite3.connect(sink) as con:
                    con.executemany('INSERT INTO naive VALUES (?,?,?)', [(key, amount, batch_id) for key, amount in records])
                    con.executemany('INSERT OR IGNORE INTO guarded VALUES (?,?,?,?)',
                                    [('fixture-stream', batch_id, key, amount) for key, amount in records])
                if not failed_once:
                    failed_once = True
                    raise RuntimeError('INJECTED_FAILURE_AFTER_SINK_COMMIT')

            stream = spark.readStream.schema('id STRING,amount LONG').json(incoming.as_uri())

            def start():
                return (stream.writeStream.foreachBatch(callback).trigger(availableNow=True)
                        .option('checkpointLocation', (temporary / 'checkpoint').as_uri()).start())

            query = start()
            try:
                query.awaitTermination(60)
            except Exception as exc:
                assert 'INJECTED_FAILURE_AFTER_SINK_COMMIT' in str(exc)
                result['first_callback_failure'] = dict(type=type(exc).__name__, expected=True)
            else:
                raise AssertionError('Expected actual query failure after sink commit')
            assert not query.isActive
            query = start()
            assert query.awaitTermination(60) and query.exception() is None
            with sqlite3.connect(sink) as con:
                naive = con.execute('SELECT COUNT(*),SUM(amount) FROM naive').fetchone()
                guarded = con.execute('SELECT COUNT(*),SUM(amount) FROM guarded').fetchone()
            assert len(attempts) == 2 and attempts[0]['batch_id'] == attempts[1]['batch_id'] == 0
            assert naive == (4, 600) and guarded == (2, 300), (naive, guarded)
            result['foreach_batch_native_restart'] = dict(attempts=attempts, naive_rows_total=naive,
                    guarded_rows_total=guarded, same_checkpoint=True, same_batch_id_replayed=True,
                    sink='SQLite custom callback effect;not native Delta streaming sink')
            result.update(passed=True, spark_version=spark.version,
                          java_version=spark._jvm.java.lang.System.getProperty('java.version'),
                          checked_at_utc=datetime.now(timezone.utc).isoformat(), source_edits=0, ids_changed=0,
                          databricks_runtime_tested=False, delta_streaming_sink_tested=False,
                          auto_loader_tested=False, photon_tested=False)
    finally:
        if query is not None and query.isActive:
            query.stop()
        spark.stop()
    result['fixture_directory_removed'] = not temporary.exists()
    assert result['fixture_directory_removed']
    sources = ['library/spark-sql-cheat-sheet.md', 'library/structured-streaming-basics.md',
               'decks/dbx-spark-processing.yaml', 'questions/processing.yaml']
    result['source_sha256'] = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources}
    out = ROOT / 'practice/runtime-evidence/spark-processing-reference.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=json_value) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'spark_version', 'java_version',
                      'fixture_directory_removed', 'databricks_runtime_tested']}))


if __name__ == '__main__':
    main()

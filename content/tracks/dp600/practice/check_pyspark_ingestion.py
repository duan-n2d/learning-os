"""Execute the Spark DataFrame portion of lesson examples on private local fixtures.

No Fabric session, Delta writer, OneLake, Warehouse or notebookutils is emulated.
Use an existing local PySpark installation; the receipt records the actual version.
"""
from pathlib import Path
from decimal import Decimal
import csv
import hashlib
import json
import tempfile

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def main():
    from pyspark.sql import SparkSession, Window, functions as F
    result = None
    with tempfile.TemporaryDirectory(prefix='learning-os-dp600-spark-') as temporary:
        root = Path(temporary)
        spark = (SparkSession.builder.master('local[2]').appName('dp600-ingestion-review')
            .config('spark.ui.enabled', 'false').config('spark.driver.host', '127.0.0.1')
            .config('spark.sql.session.timeZone', 'UTC').config('spark.sql.shuffle.partitions', '2')
            .config('spark.sql.warehouse.dir', str(root / 'warehouse'))
            .config('spark.sql.ansi.enabled', 'true').getOrCreate())
        spark.sparkContext.setLogLevel('ERROR')
        try:
            headers = ['OrderId', 'CustomerId', 'OrderDate', 'Amount', 'UpdatedAt', 'IngestSeq']
            rows = [
                ['O1', 'C1', '2026-11-01', '10.00', '2026-11-01 10:00:00', 1],
                ['O1', 'C1', '2026-11-01', '12.00', '2026-11-01 11:00:00', 2],
                ['O2', 'C2', '2026-11-01', 'bad', '2026-11-01 11:00:00', 3],
                ['O3', 'C3', '2026-11-01', '5.00', '2026-11-01 11:00:00', 4],
                ['O4', 'C4', '2026-11-01', '-1.00', '2026-11-01 11:00:00', 5],
                ['O5', 'missing', '2026-11-01', '2.00', '2026-11-01 11:00:00', 6],
                ['O6', 'C6', 'bad-date', '3.00', '2026-11-01 11:00:00', 7],
                ['O7', 'C7', '2026-11-01', '', '2026-11-01 11:00:00', 8]]
            csv_path = root / 'orders.csv'
            with csv_path.open('w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(headers)
                writer.writerows(rows)
            raw = spark.read.option('header', True).csv(str(csv_path))
            assert all(field.dataType.simpleString() == 'string' for field in raw.schema.fields)
            # Exactly the cast + not-null filter shape from the dataflows article.
            cast_error = None
            try:
                raw.withColumn('Amount', F.col('Amount').cast('decimal(18,2)')).filter(F.col('Amount').isNotNull()).collect()
            except Exception as error:
                cast_error = dict(type=type(error).__name__, message=str(error)[:700])
            assert cast_error is not None and 'CAST_INVALID_INPUT' in cast_error['message']
            print('ANSI cast failure reproduced;checking dedup and join', flush=True)
            # Isolate dedup selection from malformed values to make the failure boundary clear.
            same_order = raw.filter(F.col('OrderId') == 'O1')
            selections = []
            for descending in [False, True]:
                ordered = same_order.orderBy(F.col('IngestSeq').desc() if descending else F.col('IngestSeq').asc()).coalesce(1)
                selected = ordered.dropDuplicates(['OrderId']).select('Amount').collect()[0][0]
                selections.append(selected)
            assert set(selections) == {'10.00', '12.00'}, selections
            parsed = (raw.withColumn('AmountNum', F.expr('try_cast(Amount as decimal(18,2))'))
                .withColumn('OrderDateParsed', F.expr('try_cast(OrderDate as date)'))
                .withColumn('UpdatedAtParsed', F.expr('try_cast(UpdatedAt as timestamp)'))
                .withColumn('IngestSeqNum', F.col('IngestSeq').cast('long')))
            valid = (F.col('AmountNum').isNotNull() & (F.col('AmountNum') > 0)
                & F.col('OrderDateParsed').isNotNull() & F.col('UpdatedAtParsed').isNotNull()
                & F.col('OrderId').isNotNull() & F.col('CustomerId').isNotNull())
            rejected = sorted(row.OrderId for row in parsed.filter(~valid).select('OrderId').collect())
            assert rejected == ['O2', 'O4', 'O6', 'O7']
            sequence = Window.partitionBy('OrderId').orderBy(F.col('UpdatedAtParsed').desc(), F.col('IngestSeqNum').desc())
            clean = parsed.filter(valid).withColumn('rn', F.row_number().over(sequence)).filter('rn=1')
            selected = {row.OrderId: str(row.AmountNum) for row in clean.select('OrderId', 'AmountNum').collect()}
            assert selected == {'O1': '12.00', 'O3': '5.00', 'O5': '2.00'}
            expected_total = clean.agg(F.sum('AmountNum')).first()[0]
            assert expected_total == Decimal('19.00')
            # Dimension cardinality is deliberately invalid,not an example of a safe production join.
            bad_dim = spark.createDataFrame([('C1', 'VN'), ('C1', 'DE'), ('C3', 'VN')], ['CustomerId', 'Country'])
            duplicate_keys = sorted(row.CustomerId for row in bad_dim.groupBy('CustomerId').count().filter('count>1').collect())
            inflated = clean.join(bad_dim, 'CustomerId', 'left').agg(F.sum('AmountNum')).first()[0]
            assert duplicate_keys == ['C1'] and inflated == Decimal('31.00')
            good_dim = spark.createDataFrame([('C1', 'VN'), ('C3', 'VN')], ['CustomerId', 'Country'])
            joined = clean.join(good_dim, 'CustomerId', 'left')
            unmatched = sorted(row.OrderId for row in joined.filter('Country IS NULL').select('OrderId').collect())
            assert unmatched == ['O5']
            totals = {row.Country: str(row.Revenue) for row in joined.withColumn('Country', F.coalesce('Country', F.lit('Unknown')))
                .groupBy('Country').agg(F.sum('AmountNum').alias('Revenue')).collect()}
            assert totals == {'VN': '17.00', 'Unknown': '2.00'}
            # A separate clean numeric CSV proves header and schema inference are separate options.
            numeric = root / 'numeric.csv'
            numeric.write_text('id,amount\n1,12.5\n2,5.0\n', encoding='utf-8')
            text_schema = spark.read.option('header', True).csv(str(numeric)).schema.simpleString()
            inferred_schema = spark.read.option('header', True).option('inferSchema', True).csv(str(numeric)).schema.simpleString()
            assert text_schema == 'struct<id:string,amount:string>'
            assert inferred_schema == 'struct<id:int,amount:double>'
            names_without_header = spark.read.option('header', False).csv(str(numeric)).columns
            assert names_without_header == ['_c0', '_c1']
            paths = ['learn/dataflow-pipeline-notebook.yaml', 'library/dataflows-pipelines-notebooks.md',
                'library/pyspark-essentials.md', 'library/tsql-warehouse.md']
            result = dict(passed=True, scope='Actual local Spark CSV/DataFrame operations;not Fabric or Delta write compatibility',
                spark_version=spark.version, java_version=spark.sparkContext._jvm.java.lang.System.getProperty('java.version'),
                ansi_enabled=spark.conf.get('spark.sql.ansi.enabled'), rows=rows, headers=headers,
                cast_then_filter_error=cast_error, drop_duplicates_two_input_orders=selections,
                deterministic_latest_values=selected, quarantine_order_ids=rejected, expected_total=str(expected_total),
                invalid_dimension_duplicate_keys=duplicate_keys, invalid_join_total=str(inflated),
                unmatched_order_ids=unmatched, validated_dimension_totals=totals,
                csv=dict(header_true_no_inference=text_schema, header_true_with_inference=inferred_schema,
                    header_false_column_names=names_without_header),
                tie_break_contract='IngestSeq is unique for equal UpdatedAt in this fixture;production must define authoritative version/tie policy',
                source_sha256={p: hashlib.sha256((R / p).read_bytes()).hexdigest() for p in paths},
                delta_writer_or_merge_tested=False, fabric_tsql_tested=False, onelake_or_pipeline_service_tested=False,
                source_edits=0, ids_changed=0, project_database_writes=0, full_track_complete=False, seeded=False, deployed=False)
        finally:
            spark.stop()
    result.update(spark_stopped=True, fixture_directory_removed=True)
    E.mkdir(exist_ok=True)
    (E / 'pyspark-ingestion-check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, spark=result['spark_version'], latest_total=result['expected_total'],
        bad_join_total=result['invalid_join_total'], rejected=rejected, spark_stopped=True)), flush=True)


if __name__ == '__main__':
    main()

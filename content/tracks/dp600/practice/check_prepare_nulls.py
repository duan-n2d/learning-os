"""Actual local Spark null-count/rate cases from prepare-4;not Fabric or a Delta write."""
from pathlib import Path
import hashlib,json,tempfile

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def main():
    from pyspark.sql import SparkSession,functions as F
    with tempfile.TemporaryDirectory(prefix='learning-os-dp600-nulls-') as temporary:
        spark=(SparkSession.builder.master('local[2]').appName('dp600-null-rate-review')
            .config('spark.ui.enabled','false').config('spark.driver.host','127.0.0.1')
            .config('spark.sql.warehouse.dir',str(Path(temporary)/'warehouse')).getOrCreate())
        spark.sparkContext.setLogLevel('ERROR')
        try:
            df=spark.createDataFrame([(None,),(1.0,),(float('nan'),),(2.0,)],'Quantity double')
            source_count=df.agg(F.count(F.when(F.col('Quantity').isNull(),'Quantity')).alias('null_count')).first()[0]
            rate=df.agg(F.avg(F.col('Quantity').isNull().cast('double')).alias('null_rate')).first()[0]
            kept=df.filter(F.col('Quantity').isNotNull()).count()
            nan_count=df.filter(F.isnan('Quantity')).count()
            empty=df.limit(0).agg(F.avg(F.col('Quantity').isNull().cast('double'))).first()[0]
            assert (source_count,rate,kept,nan_count,empty)==(1,0.25,3,1,None)
            result=dict(passed=True,spark_version=spark.version,scope='Local Spark DataFrame operations;not Fabric/Delta/Kusto/DAX',
                rows=4,source_expression_counts_nulls=source_count,proposed_expression_null_rate=rate,
                non_null_filter_retains=kept,nan_is_not_null=True,nan_count=nan_count,empty_rate=empty,
                source_sha256={'questions/prepare-4.yaml':hashlib.sha256((R/'questions/prepare-4.yaml').read_bytes()).hexdigest()},
                source_edits=0,ids_changed=0,project_database_writes=0,seeded=False,deployed=False)
        finally:spark.stop()
    result.update(spark_stopped=True,fixture_directory_removed=True)
    (E/'prepare-nulls-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()

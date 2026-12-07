"""Actual local delta-rs MERGE/log/checkpoint counterexamples;not Databricks Runtime or Auto Loader."""
from pathlib import Path
import gc,hashlib,json,tempfile
import deltalake
from deltalake import DeltaTable,write_deltalake
import pyarrow as pa
import pyarrow.parquet as pq

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def rows(table):return sorted(table.to_pyarrow_table().to_pylist(),key=lambda r:r['id'])


def events(key,amount,version,op):
    return pa.table({'id':[key],'amount':pa.array([amount],type=pa.int64()),
        'version':pa.array([version],type=pa.int64()),'op':[op]})


def main():
    with tempfile.TemporaryDirectory(prefix='learning-os-dbx-merge-') as temporary:
        root=Path(temporary)
        bad=root/'unguarded';good=root/'versioned-tombstones'
        seed=pa.table({'id':['A'],'amount':pa.array([100],type=pa.int64()),'version':pa.array([10],type=pa.int64())})
        write_deltalake(str(bad),seed)
        pinned=DeltaTable(str(bad))
        # Write a valid Parquet file with no Delta add action: native reader must ignore it.
        pq.write_table(pa.table({'id':['ORPHAN'],'amount':pa.array([999],type=pa.int64()),'version':pa.array([1],type=pa.int64())}),bad/'uncommitted-orphan.parquet')
        assert rows(DeltaTable(str(bad)))==[{'id':'A','amount':100,'version':10}]
        def unsafe(source):
            dt=DeltaTable(str(bad))
            return (dt.merge(source,predicate='t.id = s.id',source_alias='s',target_alias='t')
                .when_matched_delete(predicate="s.op = 'DELETE'")
                .when_matched_update_all().when_not_matched_insert_all().execute())
        unsafe(events('D',0,11,'DELETE'))
        inserted_delete=next(r for r in rows(DeltaTable(str(bad))) if r['id']=='D')
        assert inserted_delete=={'id':'D','amount':0,'version':11}
        unsafe(events('A',90,9,'UPDATE'))
        stale=next(r for r in rows(DeltaTable(str(bad))) if r['id']=='A')
        assert stale['amount']==90 and stale['version']==9
        assert rows(pinned)==[{'id':'A','amount':100,'version':10}]
        unsafe(events('A',0,12,'DELETE'))
        assert all(r['id']!='A' for r in rows(DeltaTable(str(bad))))
        unsafe(events('A',110,11,'UPDATE'))
        resurrected=next(r for r in rows(DeltaTable(str(bad))) if r['id']=='A')
        assert resurrected['amount']==110 and resurrected['version']==11
        dt=DeltaTable(str(bad));version=dt.version()
        actions=[json.loads(line) for line in (bad/'_delta_log'/f'{version:020d}.json').read_text(encoding='utf-8').splitlines()]
        assert any('add' in row for row in actions)
        dt.create_checkpoint();cp=json.loads((bad/'_delta_log/_last_checkpoint').read_text(encoding='utf-8'))
        assert cp['version']==version and list((bad/'_delta_log').glob('*.checkpoint*.parquet'))
        assert rows(DeltaTable(str(bad)))==rows(dt)

        write_deltalake(str(good),seed.append_column('is_deleted',pa.array([False])))
        def guarded(source):
            table=DeltaTable(str(good))
            return (table.merge(source,predicate='t.id = s.id',source_alias='s',target_alias='t')
                .when_matched_update(predicate='s.version > t.version',updates={
                    'amount':'s.amount','version':'s.version','is_deleted':"s.op = 'DELETE'"})
                .when_not_matched_insert(updates={'id':'s.id','amount':'s.amount','version':'s.version','is_deleted':"s.op = 'DELETE'"}).execute())
        guarded(events('D',0,11,'DELETE'))
        guarded(events('A',90,9,'UPDATE'))
        assert next(r for r in rows(DeltaTable(str(good))) if r['id']=='A')['amount']==100
        guarded(events('A',0,12,'DELETE'))
        guarded(events('A',110,11,'UPDATE'))
        a=next(r for r in rows(DeltaTable(str(good))) if r['id']=='A')
        assert a['is_deleted'] and a['version']==12
        assert all(r['is_deleted'] for r in rows(DeltaTable(str(good))))
        guarded(events('A',130,13,'UPDATE'))
        before=rows(DeltaTable(str(good)));metrics=guarded(events('A',130,13,'UPDATE'));after=rows(DeltaTable(str(good)))
        assert before==after and metrics['num_target_rows_updated']==0
        visible=[r for r in after if not r['is_deleted']]
        assert visible==[{'id':'A','amount':130,'version':13,'is_deleted':False}]
        sources=['learn/delta-transaction-log.yaml','learn/auto-loader-ingestion.yaml','library/delta-lake-essentials.md',
            'library/auto-loader-and-copy-into.md','library/medallion-architecture.md','library/pyspark-dataframe-essentials.md',
            'decks/dbx-delta-lake.yaml','questions/ingestion.yaml','questions/processing.yaml']
        result=dict(passed=True,scope='Native delta-rs generated tables;not Databricks MERGE dialect,Auto Loader,UC or concurrency validation',
            deltalake_version=deltalake.__version__,pyarrow_version=pa.__version__,uncommitted_parquet_ignored=True,
            old_snapshot_rows=[{'id':'A','amount':100,'version':10}],unguarded=dict(unmatched_delete_inserted=inserted_delete,stale_update=stale,resurrected=resurrected),
            guarded=dict(latest_visible=visible,tombstones_retained=True,equal_version_replay_updated_rows=metrics['num_target_rows_updated']),
            log=dict(version=version,action_kinds=sorted({key for row in actions for key in row}),explicit_checkpoint_version=cp['version'],
                protocol_variants_tested=False,concurrent_writers_tested=False),
            source_sha256={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in sources},
            databricks_runtime_tested=False,auto_loader_tested=False,unity_catalog_tested=False,
            source_edits=0,ids_changed=0,project_database_writes=0,seeded=False,deployed=False)
        del pinned,dt
        gc.collect()
    result['fixture_directory_removed']=True
    (E/'delta-merge-reference.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,unmatched_delete_was_inserted=True,stale_update_was_applied=True,
        tombstone_version_guard_verified=True,databricks_runtime_tested=False,fixture_removed=True)))


if __name__=='__main__':main()

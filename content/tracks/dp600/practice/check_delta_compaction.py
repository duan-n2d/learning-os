"""Actual delta-rs compaction/snapshot/VACUUM on generated private tables only.

Does not emulate Fabric Direct Lake, V-Order, fallback, security or capacity limits.
"""
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname
import hashlib
import json
import tempfile
import deltalake
from deltalake import DeltaTable, write_deltalake
import pyarrow as pa

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def file_path(value, table):
    if value.startswith('file:'):
        path = Path(url2pathname(urlsplit(value).path))
    else:
        path = Path(value)
        if not path.is_absolute():
            path = table / path
    return path.resolve()


def total(table):
    arrow = table.to_pyarrow_table()
    rows = arrow.to_pylist()
    return len(rows), sum(row['amount'] for row in rows)


def write_total(path, amount, mode='error'):
    write_deltalake(str(path), pa.table({'amount': pa.array([amount], type=pa.int64())}), mode=mode)


def main():
    result = None
    with tempfile.TemporaryDirectory(prefix='learning-os-dp600-delta-') as temporary:
        root = Path(temporary).resolve()
        path = root / 'small-files'
        for index in range(1, 13):
            write_deltalake(str(path), pa.table({'id':[index], 'amount':[index]}), mode='error' if index == 1 else 'append')
        table = DeltaTable(str(path))
        old_version = table.version()
        old_files = {file_path(value, path) for value in table.file_uris()}
        assert len(old_files) == 12 and total(table) == (12, 78)
        metrics = table.optimize.compact(target_size=16 * 1024 * 1024)
        optimized_version = table.version()
        compact_files = {file_path(value, path) for value in table.file_uris()}
        assert len(compact_files) == 1 and total(table) == (12, 78)
        assert not compact_files & old_files and all(file.exists() for file in old_files)
        historical = DeltaTable(str(path), version=old_version)
        assert total(historical) == (12, 78)

        cached = DeltaTable(str(path))
        write_deltalake(str(path), pa.table({'id':[13], 'amount':[13]}), mode='append')
        pinned_rows = total(cached)
        latest_rows = total(DeltaTable(str(path)))
        assert pinned_rows == (12, 78) and latest_rows == (13, 91)
        cached.update_incremental()
        assert total(cached) == (13, 91)
        print('Compaction 12->1 and pinned snapshot verified;checking private retention boundary', flush=True)

        retention_guard = None
        try:
            cached.vacuum(retention_hours=0, dry_run=True)
        except Exception as error:
            retention_guard = dict(type=type(error).__name__, message=str(error)[:700])
        assert retention_guard is not None
        assert path.resolve().is_relative_to(root)
        candidates = cached.vacuum(retention_hours=0, dry_run=True, enforce_retention_duration=False)
        candidate_paths = {file_path(value, path) for value in candidates}
        assert len(candidate_paths) == 12 and candidate_paths == old_files
        assert all(file.is_relative_to(path.resolve()) and file.suffix == '.parquet' for file in candidate_paths)
        assert all(file.exists() for file in candidate_paths)
        active_files = {file_path(value, path) for value in cached.file_uris()}
        assert not active_files & candidate_paths
        # Intentionally disable the guard ONLY for the generated,asserted private fixture.
        removed = cached.vacuum(retention_hours=0, dry_run=False, enforce_retention_duration=False)
        assert {file_path(value, path) for value in removed} == candidate_paths
        assert all(not file.exists() for file in candidate_paths) and all(file.exists() for file in active_files)
        historical_read_error = None
        try:
            total(DeltaTable(str(path), version=old_version))
        except Exception as error:
            historical_read_error = dict(type=type(error).__name__, message=str(error)[:900])
        assert historical_read_error is not None and total(DeltaTable(str(path))) == (13, 91)

        orders, lines = root / 'orders', root / 'lines'
        write_total(orders, 100)
        write_total(lines, 100)
        assert total(DeltaTable(str(orders)))[1] == total(DeltaTable(str(lines)))[1] == 100
        write_total(orders, 150, mode='overwrite')
        mixed = dict(orders=total(DeltaTable(str(orders)))[1], lines=total(DeltaTable(str(lines)))[1])
        assert mixed == {'orders':150,'lines':100}
        write_total(lines, 150, mode='overwrite')
        aligned = dict(orders=total(DeltaTable(str(orders)))[1], lines=total(DeltaTable(str(lines)))[1])
        assert aligned == {'orders':150,'lines':150}
        paths = ['learn/direct-lake-fallback.yaml', 'library/semantic-storage-modes-direct-lake.md',
            'library/incremental-refresh-aggregations.md', 'library/performance-tuning.md',
            'decks/dp600-lakehouse-delta.yaml', 'decks/dp600-performance-monitoring.yaml']
        result = dict(passed=True, scope='Actual local delta-rs table operations;not Fabric or Direct Lake validation',
            deltalake_version=deltalake.__version__, pyarrow_version=pa.__version__,
            compaction=dict(active_files_before=12,active_files_after=1,rows_before=12,rows_after=12,
                amount_before=78,amount_after=78,old_version=old_version,optimized_version=optimized_version,metrics=metrics),
            snapshot=dict(pinned_before_refresh=list(pinned_rows),latest=list(latest_rows),after_update_incremental=[13,91],
                direct_lake_framing_tested=False),
            vacuum=dict(default_guard_rejected_zero_retention=retention_guard,dry_run_candidates=12,files_removed=12,
                old_version_referenced_removed_files=True,historical_read_error=historical_read_error,
                current_snapshot_readable=True,private_generated_fixture_only=True,production_recommendation=False),
            cross_table=dict(initial=[100,100],controlled_separate_table_writes=True,mixed=mixed,aligned=aligned,
                multi_table_atomicity_proved=False,semantic_model_framing_tested=False),
            source_sha256={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},
            vorder_tested=False,fabric_fallback_tested=False,source_security_tested=False,
            project_database_writes=0,source_edits=0,ids_changed=0,full_track_complete=False,seeded=False,deployed=False)
        del table, cached, historical
    result['fixture_directory_removed'] = True
    (E/'delta-compaction-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,deltalake=deltalake.__version__,compaction_files=[12,1],totals_preserved=True,
        history_removed_only_in_private_fixture=True,cross_table_mixed=mixed,fabric_tested=False,fixture_removed=True)),flush=True)


if __name__=='__main__':
    main()

"""Native Delta constraint checks on disposable local tables; not UC authorization."""
from pathlib import Path
from datetime import datetime, timezone
import gc
import hashlib
import json
import tempfile

import deltalake
from deltalake import DeltaTable, write_deltalake
import pyarrow as pa

ROOT = Path(__file__).resolve().parents[1]


def data(values, required=False):
    schema = pa.schema([pa.field('quantity', pa.int64(), nullable=not required)])
    return pa.Table.from_pylist([dict(quantity=x) for x in values], schema=schema)


def rows(path):
    return DeltaTable(str(path)).to_pyarrow_table(engine='datafusion').to_pylist()


def rejected_write(path, values, marker):
    before = dict(version=DeltaTable(str(path)).version(), rows=rows(path))
    try:
        write_deltalake(str(path), data(values), mode='append')
    except Exception as exc:
        error = dict(type=type(exc).__name__, message=str(exc))
    else:
        raise AssertionError('Expected native Delta constraint rejection')
    assert marker in error['message'], error
    after = dict(version=DeltaTable(str(path)).version(), rows=rows(path))
    assert before == after
    return dict(input=values, before=before, after=after, error=error,
                committed_version_unchanged=True, committed_rows_unchanged=True)


def main():
    with tempfile.TemporaryDirectory(prefix='learning-os-dbx-constraints-') as directory:
        root = Path(directory)
        strict, nullable, required, existing = [root / n for n in
                                              ['strict-check', 'nullable-policy', 'not-null', 'existing-invalid']]
        write_deltalake(str(strict), data([1]))
        table = DeltaTable(str(strict))
        table.alter.add_constraint({'non_negative_qty': 'quantity >= 0'})
        assert table.metadata().configuration['delta.constraints.non_negative_qty'] == 'quantity >= 0'
        negative_batch = rejected_write(strict, [2, -1], 'non_negative_qty')
        null_check = rejected_write(strict, [None], 'non_negative_qty')
        write_deltalake(str(strict), data([0, 3]), mode='append')
        assert sorted(r['quantity'] for r in rows(strict)) == [0, 1, 3]

        write_deltalake(str(nullable), data([1]))
        DeltaTable(str(nullable)).alter.add_constraint(
            {'optional_non_negative': 'quantity IS NULL OR quantity >= 0'})
        write_deltalake(str(nullable), data([None]), mode='append')
        assert len(rows(nullable)) == 2 and any(r['quantity'] is None for r in rows(nullable))
        nullable_negative = rejected_write(nullable, [-1], 'optional_non_negative')

        write_deltalake(str(required), data([1], required=True))
        required_null = rejected_write(required, [None], 'non-nullable column')
        assert not DeltaTable(str(required)).schema().fields[0].nullable

        write_deltalake(str(existing), data([-1, 1]))
        version = DeltaTable(str(existing)).version()
        try:
            DeltaTable(str(existing)).alter.add_constraint({'non_negative_qty': 'quantity >= 0'})
        except Exception as exc:
            add_error = dict(type=type(exc).__name__, message=str(exc))
        else:
            raise AssertionError('Adding CHECK must validate existing rows')
        assert 'non_negative_qty' not in DeltaTable(str(existing)).metadata().configuration
        assert 'delta.constraints.non_negative_qty' not in DeltaTable(str(existing)).metadata().configuration
        assert DeltaTable(str(existing)).version() == version
        assert sorted(r['quantity'] for r in rows(existing)) == [-1, 1]
        result = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(), passed=True,
                      engine='delta-rs', deltalake_version=deltalake.__version__, pyarrow_version=pa.__version__,
                      negative_batch=negative_batch, null_check=null_check,
                      valid_zero_and_positive_accepted=True, nullable_policy_rows=rows(nullable),
                      nullable_negative=nullable_negative, required_null=required_null,
                      add_constraint_existing_invalid=dict(error=add_error, version_unchanged=True),
                      actual_unity_catalog_verified=False, actual_databricks_runtime_verified=False,
                      uc_grants_masks_lineage_sharing_tested=False,
                      source_edits=0, ids_changed=0, project_database_writes=0,
                      source_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                                     ['learn/unity-catalog-governance.yaml', 'library/unity-catalog-essentials.md',
                                      'decks/dbx-unity-catalog.yaml', 'questions/governance.yaml']})
        del table
        gc.collect()
    result['fixture_directory_removed'] = not root.exists()
    assert result['fixture_directory_removed']
    target = ROOT / 'practice/runtime-evidence/delta-constraints.json'
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'deltalake_version', 'pyarrow_version',
                       'fixture_directory_removed', 'actual_unity_catalog_verified']}))


if __name__ == '__main__':
    main()

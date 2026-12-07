"""Execute two local reference cases; never connect to a Databricks workspace."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/duplicate-local-reference.json'


def database():
    con = sqlite3.connect(':memory:')
    con.executescript('CREATE TABLE done(batch INTEGER PRIMARY KEY);'
                      'CREATE TABLE effects(batch INTEGER PRIMARY KEY, amount INTEGER);')
    return con


def main():
    with database() as bad:
        bad.execute('INSERT INTO done VALUES (0)')
        bad.commit()
        # Crash after flag commit, before target effect. Restart checks that flag.
        skipped = bool(bad.execute('SELECT 1 FROM done WHERE batch=0').fetchone())
        if not skipped:
            bad.execute('INSERT INTO effects VALUES (0,100)')
        missing = bad.execute('SELECT COUNT(*) FROM effects').fetchone()[0]
        assert skipped and missing == 0
    with database() as good:
        try:
            with good:
                good.execute('INSERT INTO effects VALUES (0,100)')
                good.execute('INSERT INTO done VALUES (0)')
                raise RuntimeError('injected crash before atomic commit')
        except RuntimeError:
            pass
        rolled_back = [good.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
                       for t in ['effects', 'done']]
        assert rolled_back == [0, 0]
        for attempt in range(2):
            with good:
                if not good.execute('SELECT 1 FROM done WHERE batch=0').fetchone():
                    good.execute('INSERT INTO effects VALUES (0,100)')
                    good.execute('INSERT INTO done VALUES (0)')
        after_replay = good.execute('SELECT COUNT(*),SUM(amount) FROM effects').fetchone()
        assert after_replay == (1, 100)
    with duckdb.connect(':memory:') as sql:
        try:
            sql.execute("SELECT CAST('N/A' AS DOUBLE)").fetchall()
            raise AssertionError('strict cast unexpectedly succeeded')
        except duckdb.ConversionException as error:
            cast_error = str(error)
        rows = sql.execute("""
            WITH parsed AS (
              SELECT raw, TRY_CAST(raw AS DOUBLE) AS amount
              FROM (VALUES ('12.5'),('N/A'),('-2'),(NULL)) input(raw)
            )
            SELECT raw,amount,amount IS NOT NULL AND amount >= 0 AS accepted
            FROM parsed
        """).fetchall()
        assert rows == [('12.5', 12.5, True), ('N/A', None, False),
                        ('-2', -2.0, False), (None, None, False)]
    result = dict(
        passed=True, checked_at_utc=datetime.now(timezone.utc).isoformat(),
        engines=dict(sqlite=sqlite3.sqlite_version, duckdb=duckdb.__version__),
        mark_before_effect=dict(replay_skipped=skipped, target_effects=missing),
        same_database_atomic_protocol=dict(after_crash_counts=rolled_back,
                                          after_retry_and_replay=list(after_replay)),
        strict_cast_error=cast_error, try_cast_and_explicit_validity_rows=rows,
        limits=['SQLite transaction covers these two local tables only, not arbitrary sinks or APIs.',
                'DuckDB cast behavior is a reference, not execution of DBR ANSI or Lakeflow expectations.'],
        actual_databricks_runtime_verified=False, actual_lakeflow_runtime_verified=False,
        project_database_writes=0, source_edits=0,
        helper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, bad_effects=missing, atomic_effects=after_replay[0],
                          valid_cast_rows=sum(r[2] for r in rows))))


if __name__ == '__main__':
    main()

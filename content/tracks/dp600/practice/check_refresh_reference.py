"""Execute native M range/aggregation cases;not Power BI partitions,aggregation hits or DAX."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import tempfile

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def main(executable):
    query = R / 'practice/refresh-window-cases.pq'
    version = subprocess.run([str(executable), 'version'], capture_output=True, timeout=20)
    assert version.returncode == 0
    with tempfile.TemporaryDirectory(prefix='learning-os-pq-refresh-') as temporary:
        command = [str(executable), 'run-test', '--queryFile', str(query),
            '--CredentialsFilePath', str(Path(temporary) / 'private-credentials.json'), '--prettyPrint']
        process = subprocess.run(command, cwd=temporary, capture_output=True, timeout=60)
        (E / 'refresh-reference-run.json').write_bytes(process.stdout)
        (E / 'refresh-reference-stderr.log').write_bytes(process.stderr)
        assert process.returncode == 0, process.stderr.decode('utf-8', errors='replace')
        rows = json.loads(process.stdout.decode('utf-8-sig'))
        assert len(rows) == 1 and rows[0]['Status'] == 'Passed' and rows[0]['DataSourceAnalysis'] == []
        cases = rows[0]['Output']
        assert len(cases) == 11 and all(row['Passed'] for row in cases), cases
    sources = ['library/incremental-refresh-aggregations.md','library/performance-tuning.md',
        'library/semantic-storage-modes-direct-lake.md','questions/semantic-1.yaml']
    result = dict(passed=True, scope='Actual Microsoft M filtering/aggregation on literal data;not service refresh or aggregation-hit validation',
        engine_version=json.loads(version.stdout.decode('utf-8-sig')), executable_sha256=hashlib.sha256(executable.read_bytes()).hexdigest(),
        command=command, exit_code=process.returncode, case_count=11, cases=cases,
        raw_output='practice/runtime-evidence/refresh-reference-run.json', raw_output_sha256=hashlib.sha256(process.stdout).hexdigest(),
        query_sha256=hashlib.sha256(query.read_bytes()).hexdigest(),
        source_sha256={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in sources},
        external_data_sources_used=False,user_credential_store_used=False,fixture_directory_removed=True,
        source_sql_folding_tested=False,power_bi_service_refresh_tested=False,dax_engine_tested=False,
        source_edits=0,ids_changed=0,project_database_writes=0,full_track_complete=False,seeded=False,deployed=False)
    (E / 'refresh-reference-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,native_m_cases=11,engine=result['engine_version'],service_refresh_tested=False)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pqtest',type=Path,required=True)
    main(parser.parse_args().pqtest.resolve())

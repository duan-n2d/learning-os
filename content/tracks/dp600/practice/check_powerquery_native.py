"""Run literal-table M cases in Microsoft's PQTest;never access credentials or Fabric data."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import tempfile

R = Path(__file__).resolve().parents[1]
E = R / 'practice/runtime-evidence'


def main(executable):
    query = R / 'practice/modeling-powerquery-cases.pq'
    engine = subprocess.run([str(executable), 'version'], capture_output=True, timeout=20)
    assert engine.returncode == 0
    engine_version = json.loads(engine.stdout.decode('utf-8-sig'))
    with tempfile.TemporaryDirectory(prefix='learning-os-pqtest-review-') as directory:
        command = [str(executable), 'run-test', '--queryFile', str(query),
            '--CredentialsFilePath', str(Path(directory) / 'private-credentials.json'), '--prettyPrint']
        run = subprocess.run(command, cwd=directory, capture_output=True, timeout=60)
        log = E / 'powerquery-native-run.json'
        log.write_bytes(run.stdout)
        (E / 'powerquery-native-stderr.log').write_bytes(run.stderr)
        assert run.returncode == 0, run.stderr.decode('utf-8', errors='replace')
        rows = json.loads(run.stdout.decode('utf-8-sig'))
        assert len(rows) == 1 and rows[0]['Status'] == 'Passed', rows
        tests = rows[0]['Output']
        assert len(tests) == 12 and all(x['Passed'] for x in tests), tests
        assert rows[0]['DataSourceAnalysis'] == []
    paths = ['learn/medallion-in-fabric.yaml', 'learn/star-schema-semantic-model.yaml',
        'library/power-query-m-essentials.md', 'library/star-schema-design.md',
        'decks/dp600-dataflows-powerquery.yaml', 'decks/dp600-semantic-model-design.yaml']
    result = dict(passed=True, scope='Actual Microsoft Mashup/PQTest engine on local literal M tables;not Fabric,connector folding or DAX',
        engine_version=engine_version, executable_sha256=hashlib.sha256(executable.read_bytes()).hexdigest(),
        command=command, exit_code=run.returncode, cases=tests, case_count=len(tests),
        raw_output='practice/runtime-evidence/' + log.name, raw_output_sha256=hashlib.sha256(run.stdout).hexdigest(),
        query_sha256=hashlib.sha256(query.read_bytes()).hexdigest(),
        source_sha256={p: hashlib.sha256((R / p).read_bytes()).hexdigest() for p in paths},
        external_data_sources_used=False, user_credential_store_used=False, fixture_directory_removed=True,
        query_folding_backend_tested=False, fabric_service_tested=False, dax_engine_tested=False,
        source_edits=0, ids_changed=0, project_database_writes=0, full_track_complete=False, seeded=False, deployed=False)
    (E / 'powerquery-native-check.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, case_count=12, engine=engine_version, external_data_sources=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pqtest', type=Path, required=True)
    main(parser.parse_args().pqtest.resolve())

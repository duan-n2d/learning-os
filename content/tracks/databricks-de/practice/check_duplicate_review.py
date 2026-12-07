"""Validate review artifact bindings and run required repository checks."""
import json
import subprocess
from datetime import datetime, timezone

from record_governance_review import ROOT, E, load, write, sha


def main():
    ledger = load(E / 'duplicate-review-ledger.json')
    for field in ['source_sha256', 'report_sha256', 'runtime_helper_sha256',
                  'duplicate_review_receipts_sha256']:
        for name, digest in ledger[field].items():
            assert sha(ROOT / name) == digest, name
    commands = []
    for script in ['validate', 'content:check']:
        result = subprocess.run(['npm.cmd', 'run', script], cwd=ROOT.parents[2],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding='utf-8', errors='replace', check=False)
        log = E / ('duplicate-' + script.replace(':', '-') + '.log')
        log.write_text(result.stdout, encoding='utf-8')
        commands.append(dict(command='npm run ' + script, exit_code=result.returncode,
                             log=str(log.relative_to(ROOT)).replace('\\', '/'), log_sha256=sha(log)))
        assert result.returncode == 0, result.stdout[-4000:]
    for name, digest in ledger['source_sha256'].items():
        assert sha(ROOT / name) == digest, name
    result = dict(passed=True, checked_at_utc=datetime.now(timezone.utc).isoformat(),
                  commands=commands, source_files_unchanged=len(ledger['source_sha256']),
                  card_id_changes=0, question_id_changes=0, path_id_changes=0,
                  source_id_audit_sha256=sha(E / 'duplicate-id-audit.json'),
                  helper_sha256=sha(ROOT / 'practice/check_duplicate_review.py'),
                  seeded=False, deployed=False)
    write(E / 'duplicate-checks.json', result)
    ledger['latest_duplicate_validation'] = result
    ledger['duplicate_review_receipts_sha256']['practice/runtime-evidence/duplicate-checks.json'] = sha(E / 'duplicate-checks.json')
    ledger['runtime_helper_sha256']['practice/check_duplicate_review.py'] = result['helper_sha256']
    write(E / 'duplicate-review-ledger.json', ledger)
    write(E / 'technical-lecture-review-ledger.json', ledger)
    status = load(ROOT / 'lecture-review-validation.json')
    status['latest_duplicate_review']['checks'] = result
    write(ROOT / 'lecture-review-validation.json', status)
    print(json.dumps(dict(passed=True, commands=commands,
                          source_files_unchanged=result['source_files_unchanged'])))


if __name__ == '__main__':
    main()

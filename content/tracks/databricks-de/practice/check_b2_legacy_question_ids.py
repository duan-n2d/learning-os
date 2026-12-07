"""Compare legacy B2 source question IDs to the current Git base revision."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

import yaml


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
FILES = [
    'content/tracks/databricks-de/questions/ingestion.yaml',
    'content/tracks/databricks-de/questions/platform.yaml',
]
OUT = ROOT / 'practice/runtime-evidence/b2-legacy-question-id-preservation.json'


def ids(source: str) -> list[str]:
    doc = yaml.safe_load(source)
    domain = doc['domain']
    values = []
    for question in doc['questions']:
        raw = '\0'.join(['databricks-de', domain, question['stem'].strip()]).encode('utf-8')
        values.append('s_' + hashlib.sha1(raw).hexdigest()[:16])
    return sorted(values)


def main() -> None:
    base = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip()
    results = []
    for relative in FILES:
        old_text = subprocess.check_output(['git', 'show', f'{base}:{relative}'], cwd=REPO, text=True, encoding='utf-8')
        current_path = REPO / relative
        new_text = current_path.read_text(encoding='utf-8')
        old_ids, new_ids = ids(old_text), ids(new_text)
        results.append({
            'file': relative,
            'baseline_questions': len(old_ids),
            'current_questions': len(new_ids),
            'ids_equal': old_ids == new_ids,
            'baseline_only_ids': sorted(set(old_ids) - set(new_ids)),
            'current_only_ids': sorted(set(new_ids) - set(old_ids)),
            'baseline_sha256': hashlib.sha256(old_text.encode('utf-8')).hexdigest(),
            'current_sha256': hashlib.sha256(current_path.read_bytes()).hexdigest(),
        })
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': all(row['ids_equal'] for row in results),
        'baseline_revision': base,
        'scope': 'Legacy ingestion/platform question IDs derived from file domain and stem; new B2 questions are not migrations of legacy IDs.',
        'files': results,
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'passed': result['passed'], 'baseline_revision': base, 'files': results}, ensure_ascii=False))
    if not result['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()

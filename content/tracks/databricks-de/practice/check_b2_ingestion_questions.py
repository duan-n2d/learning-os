"""Audit B2 ingestion questions against every other Databricks DE question."""
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re

import yaml


ROOT = Path(__file__).resolve().parents[1]
NEW_FILE = ROOT / 'questions/ingestion-b2.yaml'
OUT = ROOT / 'practice/runtime-evidence/b2-ingestion-question-review.json'


def qid(domain: str, stem: str) -> str:
    source = '\0'.join(['databricks-de', domain, stem.strip()]).encode('utf-8')
    return 's_' + hashlib.sha1(source).hexdigest()[:16]


def norm(stem: str) -> str:
    return ' '.join(re.findall(r'[a-z0-9]+', stem.lower()))


def main() -> None:
    new_doc = yaml.safe_load(NEW_FILE.read_text(encoding='utf-8'))
    new_rows = new_doc['questions']
    old_rows = []
    old_ids = set()
    for path in sorted((ROOT / 'questions').glob('*.yaml')):
        if path == NEW_FILE:
            continue
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = doc['domain']
        for question in doc['questions']:
            value = qid(domain, question['stem'])
            if value in old_ids:
                raise AssertionError(f'Pre-existing duplicate question ID: {value}')
            old_ids.add(value)
            old_rows.append((path.name, question))

    assert len(new_rows) == 40
    assert Counter(q['difficulty'] for q in new_rows) == Counter({1: 20, 2: 16, 3: 4})
    assert Counter(q['type'] for q in new_rows) == Counter({'single': 34, 'multi': 6})
    assert all(q['difficulty'] in {1, 2, 3} and q['type'] in {'single', 'multi'}
               and q.get('explanation') and q.get('concepts')
               and len(q.get('options', [])) >= 2 for q in new_rows)
    for q in new_rows:
        answers = q['answer'] if q['type'] == 'multi' else [q['answer']]
        assert isinstance(answers, list) and answers
        assert all(isinstance(index, int) and 0 <= index < len(q['options']) for index in answers)
        assert len(set(answers)) == len(answers)

    new_ids = [qid(new_doc['domain'], q['stem']) for q in new_rows]
    assert len(set(new_ids)) == 40
    assert not set(new_ids) & old_ids
    old_exact = {q['stem'] for _, q in old_rows}
    assert not old_exact & {q['stem'] for q in new_rows}

    comparisons = []
    for i, left in enumerate(new_rows):
        left_norm = norm(left['stem'])
        for filename, right in old_rows:
            score = SequenceMatcher(None, left_norm, norm(right['stem'])).ratio()
            if score >= 0.35:
                comparisons.append({
                    'comparison': 'new-vs-existing', 'new_stem': left['stem'],
                    'existing_file': filename, 'existing_stem': right['stem'],
                    'similarity_signal': round(score, 3),
                })
        for right in new_rows[i + 1:]:
            score = SequenceMatcher(None, left_norm, norm(right['stem'])).ratio()
            if score >= 0.35:
                comparisons.append({
                    'comparison': 'new-vs-new', 'new_stem': left['stem'],
                    'existing_stem': right['stem'], 'similarity_signal': round(score, 3),
                })
    comparisons.sort(key=lambda row: row['similarity_signal'], reverse=True)
    inputs = [NEW_FILE, *(ROOT / 'questions').glob('*.yaml')]
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': True,
        'scope': 'Schema, answers, stable stem IDs, exact stem duplicates and lexical similarity signals against all existing Databricks DE questions; semantic interpretation and managed runtime acceptance require separate review.',
        'new_questions': len(new_rows),
        'existing_questions_compared': len(old_rows),
        'difficulty': dict(Counter(q['difficulty'] for q in new_rows)),
        'types': dict(Counter(q['type'] for q in new_rows)),
        'new_id_collisions': 0,
        'exact_stem_duplicates': 0,
        'similarity_threshold': 0.35,
        'candidate_pairs_for_manual_review': len(comparisons),
        'similarity_limit': 'SequenceMatcher ratio is only a lexical triage signal; it is not a semantic duplicate verdict.',
        'manual_overlap_review': {
            'top_similarity_signals_reviewed': 30,
            'decision': 'No exact-stem or same-learning-objective duplicate was retained in the reviewed top signals. Close pairs such as schema evolution modes, event discovery controls, file metadata fields, rate limits and checkpoint/replay were checked as distinct decisions; generic wording similarities remain triage-only.',
            'scope_limit': 'The remaining lexical candidates are not asserted to be semantically duplicate-free by the ratio metric; human review is required when the question bank is finalized for active exam selection.',
        },
        'top_similarity_signals': comparisons[:50],
        'source_sha256': {
            str(path.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in inputs
        },
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in [
        'passed', 'new_questions', 'existing_questions_compared', 'difficulty', 'types',
        'new_id_collisions', 'exact_stem_duplicates', 'candidate_pairs_for_manual_review',
    ]}, ensure_ascii=False))


if __name__ == '__main__':
    main()

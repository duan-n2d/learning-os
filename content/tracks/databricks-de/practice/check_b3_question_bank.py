"""Validate the final B3 Professional question pool and record duplicate triage."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re

import yaml


ROOT = Path(__file__).resolve().parents[1]
FILES = {
    'code-processing': ROOT / 'questions/code-processing-b3.yaml',
    'manipulation': ROOT / 'questions/manipulation-b3.yaml',
}
OUT = ROOT / 'practice/runtime-evidence/b3-question-review.json'


def question_id(domain: str, stem: str) -> str:
    raw = '\0'.join(['databricks-de', domain, stem.strip()]).encode('utf-8')
    return 's_' + hashlib.sha1(raw).hexdigest()[:16]


def normalize(stem: str) -> str:
    return ' '.join(re.findall(r'[a-z0-9]+', stem.lower()))


def main() -> None:
    new_rows: list[dict] = []
    expected = {
        'code-processing': (58, Counter({1: 14, 2: 33, 3: 11}), Counter({'single': 46, 'multi': 12})),
        'manipulation': (51, Counter({1: 11, 2: 28, 3: 12}), Counter({'single': 42, 'multi': 9})),
    }
    ids: set[str] = set()
    for domain, path in FILES.items():
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        assert doc['domain'] == domain
        rows = doc['questions']
        count, difficulty, types = expected[domain]
        assert len(rows) == count
        assert Counter(q['difficulty'] for q in rows) == difficulty
        assert Counter(q['type'] for q in rows) == types
        answer_positions = Counter(q['answer'] for q in rows if q['type'] == 'single')
        assert set(answer_positions) == {0, 1, 2, 3}
        assert max(answer_positions.values()) - min(answer_positions.values()) <= 1, answer_positions
        for number, q in enumerate(rows, 1):
            assert q.get('domain') == domain, (path.name, number, q.get('domain'))
            assert q['type'] in {'single', 'multi'}
            assert q['difficulty'] in {1, 2, 3}
            assert len(q.get('options', [])) == 4
            assert q.get('explanation') and q.get('concepts')
            answers = q['answer'] if q['type'] == 'multi' else [q['answer']]
            assert answers and all(isinstance(x, int) and 0 <= x < 4 for x in answers)
            assert len(set(answers)) == len(answers)
            assert q['type'] != 'multi' or len(answers) >= 2
            key = question_id(domain, q['stem'])
            assert key not in ids, f'duplicate B3 ID: {key}'
            ids.add(key)
            new_rows.append({'file': path.name, 'number': number, 'id': key, 'question': q})

    existing = []
    old_ids: set[str] = set()
    for path in sorted((ROOT / 'questions').glob('*.yaml')):
        if path.name.endswith('-b3.yaml'):
            continue
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = doc['domain']
        for number, q in enumerate(doc['questions'], 1):
            key = question_id(domain, q['stem'])
            assert key not in old_ids, f'pre-existing repeated ID: {key}'
            old_ids.add(key)
            existing.append({'file': path.name, 'number': number, 'id': key, 'question': q})

    new_stems = {normalize(row['question']['stem']) for row in new_rows}
    old_stems = {normalize(row['question']['stem']) for row in existing}
    assert len(new_stems) == len(new_rows), 'exact/normalized duplicate inside B3 pool'
    assert not new_stems & old_stems, 'exact/normalized duplicate against existing Databricks pool'
    assert not ids & old_ids, 'B3 stem ID collides with an existing question'

    candidates = []
    for i, left in enumerate(new_rows):
        left_stem = normalize(left['question']['stem'])
        for right in existing:
            score = SequenceMatcher(None, left_stem, normalize(right['question']['stem'])).ratio()
            if score >= 0.42:
                candidates.append({
                    'comparison': 'new-vs-existing', 'score': round(score, 3),
                    'new': f"{left['file']}#{left['number']}",
                    'new_stem': left['question']['stem'],
                    'existing': f"{right['file']}#{right['number']}",
                    'existing_stem': right['question']['stem'],
                })
        for right in new_rows[i + 1:]:
            score = SequenceMatcher(None, left_stem, normalize(right['question']['stem'])).ratio()
            if score >= 0.50:
                candidates.append({
                    'comparison': 'new-vs-new', 'score': round(score, 3),
                    'new': f"{left['file']}#{left['number']}",
                    'new_stem': left['question']['stem'],
                    'existing': f"{right['file']}#{right['number']}",
                    'existing_stem': right['question']['stem'],
                })
    candidates.sort(key=lambda x: x['score'], reverse=True)

    reviewed_files = [*FILES.values(), ROOT / 'path.yaml']
    reviewed_files.extend(sorted((ROOT / 'decks').glob('dbx-b3-*.yaml')))
    reviewed_files.extend(sorted((ROOT / 'learn').glob('b3-*.yaml')))
    reviewed_files.extend(sorted((ROOT / 'library').glob('professional-b3-*.md')))
    hashes = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in reviewed_files}
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': True,
        'scope': 'B3 bank shape, exact normalized stems, stable IDs and lexical duplicate triage against every existing Databricks question; semantic interpretation is recorded separately.',
        'new_questions': len(new_rows),
        'existing_questions_compared': len(existing),
        'domains': {
            domain: {
                'count': len(yaml.safe_load(path.read_text(encoding='utf-8'))['questions']),
                'difficulty': dict(Counter(q['difficulty'] for q in yaml.safe_load(path.read_text(encoding='utf-8'))['questions'])),
                'types': dict(Counter(q['type'] for q in yaml.safe_load(path.read_text(encoding='utf-8'))['questions'])),
            }
            for domain, path in FILES.items()
        },
        'single_answer_position_counts': {
            domain: dict(Counter(q['answer'] for q in yaml.safe_load(path.read_text(encoding='utf-8'))['questions']
                                 if q['type'] == 'single'))
            for domain, path in FILES.items()
        },
        'exact_or_normalized_duplicate_stems': 0,
        'stable_id_collisions': 0,
        'lexical_candidate_threshold': 0.42,
        'lexical_candidate_pairs': len(candidates),
        'lexical_limit': 'SequenceMatcher is a triage signal, not a semantic duplicate verdict; general wording and shared exam vocabulary create false positives.',
        'semantic_review': 'See b3-question-semantic-review.md for reviewed overlap decisions and remaining scope limits.',
        'top_lexical_candidates': candidates[:100],
        'source_sha256': hashes,
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'new_questions', 'existing_questions_compared',
                                             'exact_or_normalized_duplicate_stems', 'stable_id_collisions',
                                             'lexical_candidate_pairs', 'domains']}))


if __name__ == '__main__':
    main()

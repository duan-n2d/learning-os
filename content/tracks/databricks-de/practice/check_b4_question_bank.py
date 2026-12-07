"""Validate B4 question quotas, stem IDs, and overlap signals across Databricks."""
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
    'governance': ROOT / 'questions/governance-b4.yaml',
    'security-compliance': ROOT / 'questions/security-compliance-b4.yaml',
}
OUT = ROOT / 'practice/runtime-evidence/b4-question-review.json'


def qid(domain: str, stem: str) -> str:
    raw = '\0'.join(['databricks-de', domain, stem.strip()]).encode('utf-8')
    return 's_' + hashlib.sha1(raw).hexdigest()[:16]


def norm(stem: str) -> str:
    return ' '.join(re.findall(r'[a-z0-9]+', stem.lower()))


def main() -> None:
    fresh = []
    expected = {
        'governance': (39, Counter({1: 6, 2: 21, 3: 12}), Counter({'single': 33, 'multi': 6})),
        'security-compliance': (42, Counter({1: 8, 2: 19, 3: 15}), Counter({'single': 34, 'multi': 8})),
    }
    positions = {}
    for domain, path in FILES.items():
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        assert doc['domain'] == domain
        rows = doc['questions']
        count, expected_difficulty, expected_types = expected[domain]
        assert len(rows) == count
        assert Counter(q['difficulty'] for q in rows) == expected_difficulty
        assert Counter(q['type'] for q in rows) == expected_types
        position_counts = Counter(q['answer'] for q in rows if q['type'] == 'single')
        assert set(position_counts) == {0, 1, 2, 3}
        assert max(position_counts.values()) - min(position_counts.values()) <= 2
        positions[domain] = dict(position_counts)
        for number, q in enumerate(rows, 1):
            assert q['domain'] == domain
            assert len(q['options']) == 4
            assert q['explanation']
            answers = q['answer'] if q['type'] == 'multi' else [q['answer']]
            assert answers and all(type(i) is int and 0 <= i < 4 for i in answers)
            assert len(set(answers)) == len(answers)
            assert q['type'] != 'multi' or len(answers) >= 2
            fresh.append({'file': path.name, 'number': number, 'id': qid(domain, q['stem']), 'question': q})

    existing = []
    for path in sorted((ROOT / 'questions').glob('*.yaml')):
        if path.name.endswith('-b4.yaml'):
            continue
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = doc['domain']
        for number, q in enumerate(doc['questions'], 1):
            existing.append({'file': path.name, 'number': number, 'id': qid(domain, q['stem']), 'question': q})
    fresh_norm = [norm(x['question']['stem']) for x in fresh]
    old_norm = {norm(x['question']['stem']) for x in existing}
    assert len(fresh_norm) == len(set(fresh_norm)), 'duplicate normalized stem within B4'
    exact = [x for x in fresh if norm(x['question']['stem']) in old_norm]
    fresh_ids = {x['id'] for x in fresh}
    old_ids = {x['id'] for x in existing}
    collisions = sorted(fresh_ids & old_ids)

    candidates = []
    for left in fresh:
        for right in existing:
            score = SequenceMatcher(None, norm(left['question']['stem']), norm(right['question']['stem'])).ratio()
            if score >= 0.46:
                candidates.append({'comparison': 'new-vs-existing', 'score': round(score, 3), 'new': left, 'existing': right})
    for i, left in enumerate(fresh):
        for right in fresh[i + 1:]:
            score = SequenceMatcher(None, norm(left['question']['stem']), norm(right['question']['stem'])).ratio()
            if score >= 0.50:
                candidates.append({'comparison': 'new-vs-new', 'score': round(score, 3), 'new': left, 'existing': right})
    candidates.sort(key=lambda x: x['score'], reverse=True)
    hashes = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in [*FILES.values(), ROOT / 'path.yaml']}
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': not exact and not collisions,
        'new_questions': len(fresh),
        'existing_questions_compared': len(existing),
        'domains': {
            domain: {
                'count': len(yaml.safe_load(FILES[domain].read_text(encoding='utf-8'))['questions']),
                'difficulty': dict(Counter(q['difficulty'] for q in yaml.safe_load(FILES[domain].read_text(encoding='utf-8'))['questions'])),
                'types': dict(Counter(q['type'] for q in yaml.safe_load(FILES[domain].read_text(encoding='utf-8'))['questions'])),
                'single_answer_position_counts': positions[domain],
            }
            for domain in FILES
        },
        'exact_normalized_duplicate_stems': exact,
        'stable_id_collisions': collisions,
        'lexical_candidate_threshold': 0.46,
        'lexical_candidate_pairs': len(candidates),
        'lexical_limit': 'SequenceMatcher is a triage signal, not a semantic duplicate verdict.',
        'top_lexical_candidates': candidates[:200],
        'source_sha256': hashes,
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'new_questions', 'existing_questions_compared',
                                             'exact_normalized_duplicate_stems', 'stable_id_collisions',
                                             'lexical_candidate_pairs', 'domains']}))


if __name__ == '__main__':
    main()

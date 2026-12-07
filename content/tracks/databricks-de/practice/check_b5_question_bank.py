"""Validate the B5 question quotas and compare stems/IDs to all prior Databricks banks."""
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
    'monitoring': ROOT / 'questions/monitoring-b5.yaml',
    'optimization': ROOT / 'questions/optimization-b5.yaml',
}
OUT = ROOT / 'practice/runtime-evidence/b5-question-review.json'


def qid(domain: str, stem: str) -> str:
    raw = '\0'.join(['databricks-de', domain, stem.strip()]).encode('utf-8')
    return 's_' + hashlib.sha1(raw).hexdigest()[:16]


def norm(stem: str) -> str:
    return ' '.join(re.findall(r'[a-z0-9]+', stem.lower()))


def main() -> None:
    targets = {
        'monitoring': (48, Counter({1: 5, 2: 23, 3: 20}), Counter({'single': 40, 'multi': 8})),
        'optimization': (53, Counter({1: 5, 2: 26, 3: 22}), Counter({'single': 45, 'multi': 8})),
    }
    fresh = []
    positions = {}
    for domain, path in FILES.items():
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        rows = doc['questions']
        count, difficulties, types = targets[domain]
        assert doc['domain'] == domain and len(rows) == count
        assert Counter(q['difficulty'] for q in rows) == difficulties
        assert Counter(q['type'] for q in rows) == types
        answer_positions = Counter(q['answer'] for q in rows if q['type'] == 'single')
        assert set(answer_positions) == {0, 1, 2, 3}
        assert max(answer_positions.values()) - min(answer_positions.values()) <= 2
        positions[domain] = dict(answer_positions)
        for number, q in enumerate(rows, 1):
            assert q['domain'] == domain and q.get('explanation')
            assert len(q.get('options', [])) == 4
            answers = q['answer'] if q['type'] == 'multi' else [q['answer']]
            assert answers and len(set(answers)) == len(answers)
            assert all(type(i) is int and 0 <= i < 4 for i in answers)
            assert q['type'] != 'multi' or len(answers) >= 2
            fresh.append({'file': path.name, 'number': number, 'id': qid(domain, q['stem']), 'question': q})

    existing = []
    for path in sorted((ROOT / 'questions').glob('*.yaml')):
        if path.name.endswith('-b5.yaml'):
            continue
        doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = doc['domain']
        for number, q in enumerate(doc['questions'], 1):
            existing.append({'file': path.name, 'number': number,
                             'id': qid(domain, q['stem']), 'question': q})
    new_stems = [norm(x['question']['stem']) for x in fresh]
    old_stems = {norm(x['question']['stem']) for x in existing}
    assert len(set(new_stems)) == len(new_stems), 'duplicate normalized B5 stems'
    exact = [x for x in fresh if norm(x['question']['stem']) in old_stems]
    collisions = sorted({x['id'] for x in fresh} & {x['id'] for x in existing})

    candidates = []
    for left in fresh:
        a = norm(left['question']['stem'])
        for right in existing:
            score = SequenceMatcher(None, a, norm(right['question']['stem'])).ratio()
            if score >= 0.46:
                candidates.append({'comparison': 'new-vs-existing', 'score': round(score, 3),
                                   'new': left, 'existing': right})
    for i, left in enumerate(fresh):
        a = norm(left['question']['stem'])
        for right in fresh[i + 1:]:
            score = SequenceMatcher(None, a, norm(right['question']['stem'])).ratio()
            if score >= 0.50:
                candidates.append({'comparison': 'new-vs-new', 'score': round(score, 3),
                                   'new': left, 'existing': right})
    candidates.sort(key=lambda x: x['score'], reverse=True)
    paths = [*FILES.values(), ROOT / 'path.yaml']
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': not exact and not collisions,
        'new_questions': len(fresh),
        'existing_questions_compared': len(existing),
        'domains': {domain: {'count': targets[domain][0],
                             'difficulty': dict(targets[domain][1]),
                             'types': dict(targets[domain][2]),
                             'single_answer_position_counts': positions[domain]}
                    for domain in FILES},
        'exact_normalized_duplicate_stems': exact,
        'stable_id_collisions': collisions,
        'lexical_candidate_threshold': 0.46,
        'lexical_candidate_pairs': len(candidates),
        'lexical_limit': 'Similarity is an editorial triage signal, not a semantic verdict.',
        'top_lexical_candidates': candidates[:250],
        'source_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in paths},
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('passed', 'new_questions', 'existing_questions_compared',
                                             'exact_normalized_duplicate_stems', 'stable_id_collisions',
                                             'lexical_candidate_pairs', 'domains')}))
    assert result['passed']


if __name__ == '__main__':
    main()

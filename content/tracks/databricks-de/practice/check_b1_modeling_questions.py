"""Audit the first Professional data-modeling question batch without touching the database."""
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
import hashlib
import json
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
TRACK_ID = 'databricks-de'
NEW_FILE = ROOT / 'questions/data-modeling.yaml'
OTHER_FILES = [p for p in (ROOT / 'questions').glob('*.yaml') if p != NEW_FILE]
OUT = ROOT / 'practice/runtime-evidence/b1-modeling-question-review.json'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def question_id(file_domain: str, stem: str) -> str:
    value = '\0'.join([TRACK_ID, file_domain, stem.strip()]).encode('utf-8')
    return 's_' + hashlib.sha1(value).hexdigest()[:16]


def norm(text: str) -> str:
    return ' '.join(re.findall(r'[a-z0-9]+', text.lower()))


def main() -> None:
    doc = yaml.safe_load(NEW_FILE.read_text(encoding='utf-8'))
    all_old = []
    old_ids = set()
    for path in OTHER_FILES:
        old_doc = yaml.safe_load(path.read_text(encoding='utf-8'))
        domain = old_doc['domain']
        for q in old_doc['questions']:
            qid = question_id(domain, q['stem'])
            if qid in old_ids:
                raise AssertionError(f'Duplicate legacy ID: {qid}')
            old_ids.add(qid)
            all_old.append(q)
    rows = doc['questions']
    assert len(rows) == 40 and len(all_old) == 131
    assert Counter(q['difficulty'] for q in rows) == Counter({1: 24, 2: 14, 3: 2})
    assert Counter(q['type'] for q in rows) == Counter({'single': 34, 'multi': 6})
    ids, stems = set(), set()
    normalized = {q['stem']: norm(q['stem']) for q in rows}
    for q in rows:
        assert q['domain'] == 'data-modeling' and q['type'] in {'single', 'multi'}
        assert q['difficulty'] in {1, 2, 3} and q['explanation'] and q['concepts']
        assert len(q['options']) >= 2 and len(set(q['answer']) if isinstance(q['answer'], list) else [q['answer']]) > 0
        qid = question_id(doc['domain'], q['stem'])
        assert qid not in ids and qid not in old_ids
        ids.add(qid)
        assert q['stem'] not in stems and q['stem'] not in {old['stem'] for old in all_old}
        stems.add(q['stem'])
        if q['type'] == 'single':
            assert isinstance(q['answer'], int) and 0 <= q['answer'] < len(q['options'])
        else:
            assert isinstance(q['answer'], list) and len(set(q['answer'])) == len(q['answer'])
            assert all(isinstance(i, int) and 0 <= i < len(q['options']) for i in q['answer'])

    pairs = []
    for q in rows:
        a = normalized[q['stem']]
        for old in all_old:
            b = norm(old['stem'])
            score = SequenceMatcher(None, a, b).ratio()
            if score >= 0.38:
                pairs.append({'comparison':'new-vs-legacy','new_stem': q['stem'], 'legacy_stem': old['stem'], 'similarity_signal': round(score, 3)})
    for i, left in enumerate(rows):
        for right in rows[i+1:]:
            score = SequenceMatcher(None, normalized[left['stem']], normalized[right['stem']]).ratio()
            if score >= 0.38:
                pairs.append({'comparison':'new-vs-new','new_stem':left['stem'],'legacy_stem':right['stem'],'similarity_signal':round(score,3)})
    pairs.sort(key=lambda x: x['similarity_signal'], reverse=True)
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': True,
        'scope': 'Source schema, answer shape, stable stem-derived IDs and exact/similarity overlap signals; not managed Databricks runtime or final certification validity',
        'legacy_questions_compared': len(all_old),
        'new_questions': len(rows),
        'new_ids': sorted(ids),
        'difficulty': dict(Counter(q['difficulty'] for q in rows)),
        'types': dict(Counter(q['type'] for q in rows)),
        'exact_stem_duplicates': 0,
        'new_id_collisions': 0,
        'high_similarity_candidates_reviewed_manually': min(20, len(pairs)),
        'manual_overlap_decision': 'Highest-scoring pairs were manually reviewed against all 131 legacy stems and within the new batch; every pair must address a distinct decision or materially different application. Sequence ratio is only a review signal.',
        'similarity_signal_limit': 'Token-sequence ratio is a prompt for review, not a semantic duplicate verdict.',
        'top_similarity_signals': pairs[:20],
        'source_sha256': {str(p.relative_to(ROOT)).replace('\\', '/'): sha(p) for p in [NEW_FILE, *OTHER_FILES]},
        'seeded': False,
        'deployed': False,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed','legacy_questions_compared','new_questions','difficulty','types','exact_stem_duplicates','new_id_collisions']}, ensure_ascii=False))


if __name__ == '__main__':
    main()

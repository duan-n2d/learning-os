"""Check B4 deck quotas and scan new fronts against all Databricks decks."""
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
FILES = [ROOT / 'decks/dbx-b4-governance.yaml', ROOT / 'decks/dbx-b4-security.yaml']
OUT = ROOT / 'practice/runtime-evidence/b4-deck-review.json'


def norm(value: str) -> str:
    return ' '.join(re.findall(r'[a-z0-9]+', value.lower()))


def main() -> None:
    fresh = []
    expected = {'dbx-b4-governance': 25, 'dbx-b4-security': 25}
    for path in FILES:
        deck = yaml.safe_load(path.read_text(encoding='utf-8'))
        assert deck['id'] in expected
        assert len(deck['cards']) == expected[deck['id']]
        for i, card in enumerate(deck['cards'], 1):
            assert card.get('front') and card.get('back') and card.get('example') and card.get('tags')
            fresh.append({'deck': deck['id'], 'file': path.name, 'number': i, 'front': card['front']})
    all_cards = []
    for path in sorted((ROOT / 'decks').glob('*.yaml')):
        deck = yaml.safe_load(path.read_text(encoding='utf-8'))
        for i, card in enumerate(deck['cards'], 1):
            all_cards.append({'deck': deck['id'], 'file': path.name, 'number': i, 'front': card['front']})
    fresh_keys = [norm(x['front']) for x in fresh]
    assert len(set(fresh_keys)) == len(fresh_keys), 'duplicate normalized B4 card fronts'
    old = [x for x in all_cards if x['deck'] not in expected]
    old_keys = {norm(x['front']) for x in old}
    exact = [x for x in fresh if norm(x['front']) in old_keys]
    candidates = []
    for new in fresh:
        a = norm(new['front'])
        for prior in old:
            score = SequenceMatcher(None, a, norm(prior['front'])).ratio()
            if score >= 0.62:
                candidates.append({'score': round(score, 3), 'new': new, 'existing': prior})
    candidates.sort(key=lambda x: x['score'], reverse=True)
    hashes = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in FILES}
    result = {
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'passed': not exact,
        'new_cards': len(fresh),
        'existing_cards_compared': len(old),
        'exact_normalized_front_duplicates': exact,
        'lexical_candidate_threshold': 0.62,
        'lexical_candidate_pairs': len(candidates),
        'lexical_limit': 'Character similarity is a review signal, not a semantic duplicate verdict.',
        'top_lexical_candidates': candidates[:100],
        'source_sha256': hashes,
        'seeded': False,
        'deployed': False,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['passed', 'new_cards', 'existing_cards_compared',
                                             'exact_normalized_front_duplicates', 'lexical_candidate_pairs']}))


if __name__ == '__main__':
    main()

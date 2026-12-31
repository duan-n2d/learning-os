"""Verify card candidate-review coverage against current deck sources.

Non-deck content (path/library/learn) may evolve after the card scan and cannot
invalidate a deck-only comparison. Report those historical snapshot differences
separately; do not infer semantic recall or apply proposals.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'practice/runtime-evidence/card-semantic-review'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify():
    screen = read(OUT / 'lexical-screen.json')
    cards = {card['id']: card for card in screen['cards']}
    assert len(cards) == 324
    assert len(screen['candidates']) == 782
    deck_sources = {name: digest for name, digest in screen['source_sha256'].items()
                    if name.startswith('decks/')}
    assert deck_sources and all(sha(ROOT / name) == digest for name, digest in deck_sources.items())
    changed_non_deck_sources = sorted(
        name for name, digest in screen['source_sha256'].items()
        if not name.startswith('decks/') and sha(ROOT / name) != digest
    )
    rows = []
    for number in range(1, 7):
        name = f'ledger-{number:02d}.json'
        ledger = read(OUT / name)
        assert ledger['source_sha256'] == screen['source_sha256']
        assert ledger['screen_sha256'] == sha(OUT / 'lexical-screen.json')
        assert ledger['applied'] is False and ledger['fully_duplicate_free'] is False
        assert ledger['study_file_changes'] == 0
        assert ledger['decisions_sha256'] == sha(ROOT / f'card-semantic-decisions-{number:02d}.json')
        if number > 1:
            previous = f'ledger-{number - 1:02d}.json'
            assert ledger['previous_ledger'] == previous
            assert ledger['previous_ledger_sha256'] == sha(OUT / previous)
        rows.extend(ledger['pair_rows'])
    keys = [row['pair_key'] for row in rows]
    assert len(keys) == len(set(keys)) == 783
    candidate_keys = {pair['key'] for pair in screen['candidates']}
    assert len(candidate_keys) == 782 and candidate_keys <= set(keys)
    assert len(set(keys) - candidate_keys) == 1
    participants = set()
    for row in rows:
        assert row['applied'] is False
        assert row['verdict'] in ['distinct', 'merge', 'revise-scope']
        for side in ['left', 'right']:
            card = row[side]
            assert card == cards[card['id']], (row['pair_key'], side)
            participants.add(card['id'])
        assert row['pair_key'] == '|'.join(sorted([row['left']['id'], row['right']['id']]))
        if row['verdict'] != 'distinct':
            assert row['approval_received'] is False
    assert participants == set(cards)
    totals = dict(Counter(row['verdict'] for row in rows))
    assert totals == {'distinct': 771, 'merge': 9, 'revise-scope': 3}
    assert ledger['cumulative_totals'] == totals
    retirements = {row['proposed_retire'] for row in rows if row['verdict'] == 'merge'}
    assert len(retirements) == 9 and ledger['projected_active_cards_before_rebalancing'] == 315
    assert set(ledger['proposed_retirement_ids']) == retirements
    return dict(passed=True, manually_reviewed_pairs=len(rows), candidate_pairs_reviewed=len(candidate_keys),
        unreviewed_candidates=0, extra_manual_pairs=1, cards_in_manual_pairs=len(participants),
        totals=totals, source_files_verified=len(screen['source_sha256']),
        current_deck_sources_verified=len(deck_sources),
        non_deck_sources_changed_since_screen=changed_non_deck_sources,
        all_possible_pairs=len(cards) * (len(cards) - 1) // 2,
        lexical_recall_known=False, fully_duplicate_free=False, proposals_applied=False,
        source_changes=0, ledger_sha256=sha(OUT / 'ledger-06.json'))

if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False))

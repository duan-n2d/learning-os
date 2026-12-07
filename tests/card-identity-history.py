"""Verify approved card migration without modifying production or exposing backup data.

Optional --backup accepts a private base-table D1 export. Reports counts only.
"""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser()
p.add_argument('--backup', type=Path)
p.add_argument('--output', type=Path)
args = p.parse_args()
registry = json.loads((root / 'content/identities/cards.json').read_text('utf-8'))
moves, retired = registry['overrides'][:14], registry['retirements'][:9]
assert len(registry['overrides']) == 18 and len(registry['retirements']) == 18
migration = (root / 'migrations/0018_ai_card_identity.sql').read_text('utf-8')


def snapshot(db, table):
    return db.execute(f'SELECT * FROM {table} ORDER BY 1').fetchall()


def verify(db):
    before_ids = db.execute('SELECT id FROM cards ORDER BY id').fetchall()
    before_history = {t: snapshot(db, t) for t in ('card_state', 'review_log')}
    before_cards = {r[0]: r for r in snapshot(db, 'cards')}
    db.executescript(migration)
    assert before_ids == db.execute('SELECT id FROM cards ORDER BY id').fetchall()
    assert before_history == {t: snapshot(db, t) for t in before_history}
    for row in moves:
        old = before_cards.get(row['id'])
        if old and old[8] == 'seed' and old[1] == row['previous_deck_id']:
            assert db.execute('SELECT deck_id FROM cards WHERE id=?', (row['id'],)).fetchone()[0] == row['deck_id']
    for row in retired:
        old = before_cards.get(row['id'])
        canonical = db.execute("SELECT 1 FROM cards WHERE id=? AND source='seed'", (row['canonical_id'],)).fetchone()
        if old and old[8] == 'seed' and canonical:
            assert db.execute('SELECT suspended FROM cards WHERE id=?', (row['id'],)).fetchone()[0] == 1
    # A migration must not edit any unregistered card or any user-owned card.
    affected = {r['id'] for r in moves + retired}
    for row in snapshot(db, 'cards'):
        if row[0] not in affected or before_cards[row[0]][8] != 'seed':
            assert row == before_cards[row[0]]
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    after = {t: snapshot(db, t) for t in ('cards', 'decks', 'card_state', 'review_log')}
    db.executescript(migration)
    assert after == {t: snapshot(db, t) for t in after}, 'Migration must be idempotent'
    return {t: len(v) for t, v in before_history.items()}


def fixture(user_ids=False, canonical_present=True):
    db = sqlite3.connect(':memory:')
    db.execute('PRAGMA foreign_keys=ON')
    db.executescript((root / 'migrations/0001_init.sql').read_text('utf-8'))
    db.execute("INSERT INTO tracks(id,kind,name,created_at) VALUES ('ai-eng','tech','AI',1)")
    for deck in ('ai-agents-mcp-graph', 'canonical'):
        db.execute('INSERT INTO decks(id,track_id,name,created_at) VALUES (?,\'ai-eng\',?,1)', (deck, deck))
    cards = [(r['id'], 'ai-agents-mcp-graph') for r in moves + retired]
    if canonical_present:
        cards += [(i, 'canonical') for i in sorted({r['canonical_id'] for r in retired})]
    for index, (id_, deck) in enumerate(cards):
        db.execute('INSERT INTO cards(id,deck_id,front,back,source,created_at) VALUES (?,?,?,?,?,1)',
                   (id_, deck, f'front-{index}', 'back', 'user' if user_ids else 'seed'))
        db.execute('INSERT INTO card_state VALUES (?,?,2,?,?,?,?)',
                   (id_, 10000 + index, index + 1, index % 3, json.dumps({'fixture': index}), 500 + index))
        for rating in (1, 3):
            db.execute('INSERT INTO review_log(card_id,rating,prev_state,next_due,duration_ms,revlog,reviewed_at) VALUES (?,?,2,?,100,?,?)',
                       (id_, rating, 20000 + index, json.dumps({'fixture': index, 'rating': rating}), 800 + index))
    db.commit()
    return db


report = {'passed': True, 'moves': 14, 'retirements': 9, 'production_writes': 0,
          'migration_sha256': hashlib.sha256(migration.encode()).hexdigest(),
          'fixture_history': verify(fixture()),
          'user_owned_identity_collision_preserved': bool(verify(fixture(user_ids=True))),
          'missing_canonical_history_preserved': bool(verify(fixture(canonical_present=False)))}
if args.backup:
    db = sqlite3.connect(':memory:')
    db.executescript(args.backup.read_text('utf-8'))
    expected = {r['id'] for r in moves + retired}
    actual = {r[0] for r in db.execute("SELECT id FROM cards WHERE source='seed'")}
    report['backup_original_ids_present'] = len(expected & actual)
    assert expected <= actual, 'Missing original seed identities: inspect privately before release'
    wrong_ids = {'s_' + hashlib.sha1((r['deck_id'] + '\0' + r['front']).encode()).hexdigest()[:16] for r in moves}
    assert not wrong_ids & actual, 'Unexpected location-derived cards: inspect privately before release'
    report['backup_history'] = verify(db)
    report['backup_ids_unchanged'] = True
if args.output:
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report))

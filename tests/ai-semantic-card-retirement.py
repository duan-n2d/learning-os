"""Verify semantic card retirement preserves IDs and review history."""
from pathlib import Path
import hashlib
import json
import sqlite3

import yaml

ROOT = Path(__file__).resolve().parent.parent
registry = json.loads((ROOT / 'content/identities/cards.json').read_text('utf-8'))
moves = registry['overrides'][14:17]
retired = registry['retirements'][9:]
assert len(moves) == 3 and len(retired) == 9
assert len({r['id'] for r in retired}) == 9

source_ids = set()
pins = {(r['deck_id'], r['front']): r['id'] for r in registry['overrides']}
for path in (ROOT / 'content/tracks/ai-eng/decks').glob('*.yaml'):
    deck = yaml.safe_load(path.read_text('utf-8'))
    for card in deck['cards']:
        front = card['front'].strip()
        source_ids.add(pins.get((deck['id'], front),
                               's_' + hashlib.sha1((deck['id'] + '\0' + front).encode()).hexdigest()[:16]))
assert all(r['id'] not in source_ids and r['canonical_id'] in source_ids for r in retired)
assert all(r['id'] in source_ids for r in moves)

sql = (ROOT / 'migrations/0021_retire_semantic_duplicate_ai_cards.sql').read_text('utf-8')
db = sqlite3.connect(':memory:')
db.execute('PRAGMA foreign_keys=ON')
db.executescript((ROOT / 'migrations/0001_init.sql').read_text('utf-8'))
db.execute("INSERT INTO tracks(id,kind,name,created_at) VALUES('ai-eng','tech','AI',0)")
for deck in {'ai-llm-rag', 'ai-rag-data', 'ai-safety-ethics', 'canonical'}:
    db.execute("INSERT INTO decks(id,track_id,name,created_at) VALUES(?,'ai-eng',?,0)", (deck, deck))
rows = [(r['id'], r['previous_deck_id'], 'seed') for r in moves]
rows += [(r['id'], 'canonical', 'seed') for r in retired]
rows += [(i, 'canonical', 'seed') for i in {r['canonical_id'] for r in retired}]
rows += [('user-control', 'canonical', 'user')]
for index, (card_id, deck, source) in enumerate(rows):
    db.execute('INSERT INTO cards(id,deck_id,front,back,source,created_at) VALUES(?,?,?,?,?,0)',
               (card_id, deck, card_id, 'back', source))
    db.execute('INSERT INTO card_state(card_id,due,state,reps,lapses,fsrs,updated_at) VALUES(?,?,2,1,0,?,0)',
               (card_id, index, '{}'))
    db.execute('INSERT INTO review_log(card_id,rating,prev_state,next_due,duration_ms,revlog,reviewed_at) VALUES(?,3,1,1,1,?,1)',
               (card_id, '{}'))
before = {table: list(db.execute(f'SELECT * FROM {table} ORDER BY 1'))
          for table in ('card_state', 'review_log')}
db.executescript(sql)
for row in moves:
    assert db.execute('SELECT deck_id FROM cards WHERE id=?', (row['id'],)).fetchone() == (row['deck_id'],)
for row in retired:
    assert db.execute('SELECT suspended FROM cards WHERE id=?', (row['id'],)).fetchone() == (1,)
assert db.execute("SELECT suspended FROM cards WHERE id='user-control'").fetchone() == (0,)
assert before == {table: list(db.execute(f'SELECT * FROM {table} ORDER BY 1')) for table in before}
assert not db.execute('PRAGMA foreign_key_check').fetchall()
assert db.execute("SELECT front FROM cards WHERE id='s_69eb1ea6625ec22c'").fetchone() == ('Query/document embedding compatibility',)
after = list(db.execute('SELECT id,deck_id,front,suspended FROM cards ORDER BY id'))
db.executescript(sql)
assert after == list(db.execute('SELECT id,deck_id,front,suspended FROM cards ORDER BY id'))
print(json.dumps({'passed': True, 'new_retirements': len(retired), 'moves': len(moves),
                  'history_rows_preserved': sum(map(len, before.values())), 'idempotent': True}))

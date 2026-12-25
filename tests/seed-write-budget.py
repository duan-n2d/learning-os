"""Replay generated seed in private SQLite; never call a production database.
Usage: node scripts/seed.mjs --emit-sql <temp.sql>
       python tests/seed-write-budget.py <temp.sql> [--output <receipt.json>]
"""
import argparse
import json
import sqlite3
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('sql', type=Path)
p.add_argument('--output', type=Path)
args = p.parse_args()
root = Path(__file__).resolve().parent.parent
db = sqlite3.connect(':memory:')
db.execute('PRAGMA foreign_keys=ON')
for migration in sorted((root / 'migrations').glob('*.sql')):
    db.executescript(migration.read_text(encoding='utf-8'))
sql = args.sql.read_text(encoding='utf-8')
db.executescript(sql)
core = ['concepts', 'tracks', 'decks', 'cards', 'articles', 'learn_lessons', 'track_plans', 'chapters', 'lessons', 'questions']
ids = {t: db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall() for t in core}
concept = db.execute("SELECT id FROM concepts WHERE source='seed' LIMIT 1").fetchone()
# A private source linked to a retained registry concept must survive every seed.
if concept and db.execute("SELECT 1 FROM sqlite_master WHERE name='knowledge_concept_links'").fetchone():
    db.execute("INSERT INTO knowledge_sources(id,title,revision,content_hash,created_at,updated_at) VALUES ('ks_0000000000000001','Private',1,'hash',1,1)")
    db.execute("INSERT INTO knowledge_revisions(source_id,revision,title,body,content_hash,created_at) VALUES ('ks_0000000000000001',1,'Private','Private evidence','hash',1)")
    db.execute("INSERT INTO knowledge_concept_links(source_id,revision,concept_id,role,position,quote,provider,approved_at) VALUES ('ks_0000000000000001',1,?,'related',0,'Private evidence','fixture',1)", concept)
    links = db.execute('SELECT * FROM knowledge_concept_links').fetchall()
else:
    links = None
card = db.execute('SELECT id FROM cards LIMIT 1').fetchone()
if card:
    db.execute("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) VALUES (?,123,2,'{}',1)", card)
before = db.total_changes
updates = {t: 0 for t in core}
def count_write(table):
    updates[table] += 1
db.create_function('count_write', 1, count_write)
for t in core:
    for op in ['INSERT', 'UPDATE', 'DELETE']:
        db.execute(f"CREATE TEMP TRIGGER watch_{t}_{op} AFTER {op} ON {t} BEGIN SELECT count_write('{t}'); END")
db.executescript(sql)
replay_changes = db.total_changes - before
assert all(n == 0 for n in updates.values()), updates
assert replay_changes == 0, replay_changes
assert ids == {t: db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall() for t in core}
if links is not None:
    assert links == db.execute('SELECT * FROM knowledge_concept_links').fetchall()
if card:
    assert db.execute('SELECT due FROM card_state WHERE card_id=?', card).fetchone()[0] == 123
assert not db.execute('PRAGMA foreign_key_check').fetchall()
# Relation pruning removes only obsolete seed mappings; user ownership is retained.
if concept:
    db.execute("INSERT INTO content_concepts(content_type,content_id,concept_id,role,source) VALUES ('article','__manual__',?,'related','user')", concept)
    db.execute("INSERT INTO content_concepts(content_type,content_id,concept_id,role,source) VALUES ('article','__obsolete__',?,'related','seed')", concept)
    # Range-partitioned pruning must cover absent keys below, between and above
    # desired keys. User rows in the same ranges must survive unchanged.
    range_keys = ['', '000-old', 'ai-eng/missing-range-key', '~old', '\u03a9-old']
    for key in range_keys:
        db.execute("INSERT INTO content_concepts(content_type,content_id,concept_id,role,source) VALUES ('article',?,?,'related','seed')", (key, concept[0]))
        db.execute("INSERT INTO content_concepts(content_type,content_id,concept_id,role,source) VALUES ('lesson',?,?,'related','user')", (key, concept[0]))
    db.executescript(sql)
    assert db.execute("SELECT count(*) FROM content_concepts WHERE content_id='__manual__' AND source='user'").fetchone()[0] == 1
    assert db.execute("SELECT count(*) FROM content_concepts WHERE content_id='__obsolete__'").fetchone()[0] == 0
    for key in range_keys:
        assert db.execute("SELECT count(*) FROM content_concepts WHERE content_type='article' AND content_id=? AND source='seed'", (key,)).fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM content_concepts WHERE content_type='lesson' AND content_id=? AND source='user'", (key,)).fetchone()[0] == 1
    # sqlite3.complete_statement respects quoted newlines and semicolons in
    # article bodies; splitting on semicolons would produce false measurements.
    pending, prune_sizes = '', []
    for line in sql.splitlines(keepends=True):
        pending += line
        if sqlite3.complete_statement(pending):
            if pending.lstrip().startswith('WITH desired('):
                prune_sizes.append(len(pending.strip().encode('utf-8')))
            pending = ''
    assert prune_sizes and max(prune_sizes) <= 90000, prune_sizes
# Changed records must still repair correctly; no-op guards must not freeze content.
db.execute("UPDATE articles SET summary=summary || ' drift' WHERE id=(SELECT id FROM articles WHERE source='seed' LIMIT 1)")
updates = {t: 0 for t in core}
db.executescript(sql)
assert updates['articles'] == (1 if ids['articles'] else 0), updates
assert ids == {t: db.execute(f'SELECT * FROM {t} ORDER BY 1').fetchall() for t in core}
result = {'passed': True, 'core_rows': {t: len(rows) for t, rows in ids.items()}, 'identical_replay_core_mutations': 0,
          'identical_replay_total_SQLite_changes': replay_changes, 'remaining_relation_rebuilds': False,
          'changed_article_repaired': True, 'IDs_and_SRS_state_preserved': True,
          'private_concept_links_preserved': links is not None, 'production_writes': 0,
          'measurement': 'SQLite mutations, not Cloudflare billed rows/index costs'}
# Validate explicit question retirements on a disposable pre-upgrade fixture.
manifest = root / 'content/identities/questions.json'
if manifest.exists():
    replacements = json.loads(manifest.read_text(encoding='utf-8'))['retirements']
    retirement_db = sqlite3.connect(':memory:')
    retirement_db.execute('PRAGMA foreign_keys=ON')
    for migration in sorted((root / 'migrations').glob('*.sql')):
        retirement_db.executescript(migration.read_text(encoding='utf-8'))
    # Start with the replacement missing. Running the retirement statement alone
    # (e.g. a partial content seed) cannot deactivate the previous question.
    for i, row in enumerate(replacements):
        track, old, replacement = (row[k] for k in ('track_id', 'id', 'replacement_id'))
        retirement_db.execute('INSERT OR IGNORE INTO tracks(id,kind,name,created_at) VALUES(?,?,?,0)', (track, 'tech', track))
        retirement_db.execute("INSERT INTO questions(id,track_id,domain,type,stem,answer,source,created_at) VALUES(?,?,'test','single','old fixture','0','seed',0)", (old,track))
        retirement_db.execute("INSERT INTO exams(id,track_id,mode,title,question_ids,started_at) VALUES(?,?,'short','Existing exam',?,0)", (f'fixture-{i}',track,json.dumps([old])))
        retirement_db.execute("INSERT INTO exam_answers(exam_id,question_id,response,score) VALUES(?,?,'0',1)", (f'fixture-{i}',old))
        deck = 'mistakes-'+track
        retirement_db.execute("INSERT OR IGNORE INTO decks(id,track_id,name,source,created_at) VALUES(?,?,'Mistakes','mistake',0)",(deck,track))
        retirement_db.execute("INSERT INTO cards(id,deck_id,front,back,source,suspended,created_at) VALUES(?,?,'Historical','Answer',?,?,0)",('m_'+old,deck,'user' if i==0 else 'mistake',int(i==1)))
        retirement_db.execute("INSERT INTO card_state(card_id,due,state,fsrs,updated_at) VALUES(?,123,2,'{}',1)",('m_'+old,))
        retirement_db.execute("INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at) VALUES(?,2,0,123,'{}',1)",('m_'+old,))

        statement = next(line for line in sql.splitlines() if line.startswith('UPDATE questions SET active=0') and old in line)
        retirement_db.execute(statement)
        assert retirement_db.execute('SELECT active FROM questions WHERE id=?',(old,)).fetchone() == (1,)
        card_statement=next(line for line in sql.splitlines() if line.startswith('UPDATE cards SET suspended=1') and ('m_'+old) in line)
        retirement_db.execute(card_statement)
        assert retirement_db.execute('SELECT suspended FROM cards WHERE id=?',('m_'+old,)).fetchone()==(int(i==1),)

    old_exams = retirement_db.execute('SELECT * FROM exams ORDER BY id').fetchall()
    old_card_state=retirement_db.execute('SELECT * FROM card_state ORDER BY card_id').fetchall()
    old_review_log=retirement_db.execute('SELECT * FROM review_log ORDER BY id').fetchall()

    # Retired historical concept evidence must not be pruned. Seed a real concept
    # fixture before upgrading, and preserve its link without exposing it to the active pool.
    retirement_db.execute("INSERT INTO concepts(id,title,aliases,created_at) VALUES ('data/lakehouse','Historical','[]',0)")
    if replacements:
        retirement_db.execute("INSERT INTO content_concepts(content_type,content_id,concept_id,role,source) VALUES ('question',?,'data/lakehouse','assesses','seed')", (replacements[0]['id'],))
    old_answers = retirement_db.execute('SELECT * FROM exam_answers ORDER BY exam_id').fetchall()
    retirement_db.executescript(sql)
    for i,row in enumerate(replacements):
        old, replacement = row['id'], row['replacement_id']
        assert retirement_db.execute('SELECT suspended,source FROM cards WHERE id=?',('m_'+old,)).fetchone()==(int(i!=0),'user' if i==0 else 'mistake')
        assert retirement_db.execute('SELECT active,stem FROM questions WHERE id=?',(old,)).fetchone() == (0,'old fixture')
        assert retirement_db.execute('SELECT active FROM questions WHERE id=?',(replacement,)).fetchone() == (1,)
    if replacements:
        assert retirement_db.execute("SELECT count(*) FROM content_concepts WHERE content_type='question' AND content_id=? AND concept_id='data/lakehouse'",(replacements[0]['id'],)).fetchone() == (1,)
    assert retirement_db.execute('SELECT * FROM exams ORDER BY id').fetchall() == old_exams
    assert retirement_db.execute('SELECT * FROM exam_answers ORDER BY exam_id').fetchall() == old_answers
    assert retirement_db.execute('SELECT * FROM card_state ORDER BY card_id').fetchall()==old_card_state
    assert retirement_db.execute('SELECT * FROM review_log ORDER BY id').fetchall()==old_review_log

    assert retirement_db.execute('PRAGMA foreign_key_check').fetchall() == []
    before = retirement_db.total_changes
    retirement_db.executescript(sql)
    assert retirement_db.total_changes == before
    result['explicit_question_retirements'] = len(replacements)
    result['replacement_presence_and_exam_history_preserved'] = True
    retirement_db.close()

print(json.dumps(result))
if args.output:
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')

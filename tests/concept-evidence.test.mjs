import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { registerHooks, stripTypeScriptTypes } from 'node:module'
import { DatabaseSync } from 'node:sqlite'
import { test } from 'node:test'

registerHooks({
  resolve(specifier, context, next) {
    if (specifier.startsWith('.') && context.parentURL?.endsWith('.ts') && !/\.[a-z]+$/.test(specifier)) specifier += '.ts'
    return next(specifier, context)
  },
  load(url, context, next) {
    if (url.endsWith('.ts')) return { format: 'module', source: stripTypeScriptTypes(readFileSync(new URL(url), 'utf8'), { mode: 'transform' }), shortCircuit: true }
    return next(url, context)
  },
})
const { loadConceptEvidence, summarizeEvidence } = await import('../worker/concept-evidence.ts')

test('two distinct correct questions support demonstrated evidence; a later error requests review', () => {
  const base = [
    { concept_id: 'data/spark', source_type: 'question', source_id: 'q1', positive: 1, observed_at: 1 },
    { concept_id: 'data/spark', source_type: 'question', source_id: 'q2', positive: 1, observed_at: 2 },
  ]
  assert.equal(summarizeEvidence(base).get('data/spark').status, 'demonstrated')
  assert.equal(summarizeEvidence([...base, { ...base[0], positive: 0, observed_at: 3 }]).get('data/spark').status, 'needs_review')
  assert.equal(summarizeEvidence([...base, { ...base[0], positive: 0, observed_at: 3 }, { concept_id: 'data/spark', source_type: 'review', source_id: 'card', positive: 1, observed_at: 4 }]).get('data/spark').status, 'developing')
  assert.equal(summarizeEvidence([{ ...base[0] }, { ...base[0], observed_at: 2 }]).get('data/spark').status, 'developing')
})

test('only submitted linked objective answers and directly linked review cards count', async () => {
  const db = new DatabaseSync(':memory:')
  db.exec(`
    CREATE TABLE exams(id TEXT PRIMARY KEY, submitted_at INTEGER);
    CREATE TABLE questions(id TEXT PRIMARY KEY, type TEXT);
    CREATE TABLE exam_answers(exam_id TEXT, question_id TEXT, correct INTEGER, answered_at INTEGER);
    CREATE TABLE content_concepts(content_type TEXT, content_id TEXT, concept_id TEXT);
    CREATE TABLE review_log(card_id TEXT, rating INTEGER, reviewed_at INTEGER);
    CREATE TABLE cards(id TEXT PRIMARY KEY, source TEXT);
    INSERT INTO exams VALUES ('submitted', 10), ('draft', NULL);
    INSERT INTO questions VALUES ('q1','single'),('q2','single'),('essay','essay');
    INSERT INTO content_concepts VALUES ('question','q1','data/spark'),('question','q2','data/spark'),('question','essay','data/spark'),('card','direct','data/spark');
    INSERT INTO exam_answers VALUES ('submitted','q1',1,9),('draft','q2',0,11),('submitted','essay',1,9);
    INSERT INTO cards VALUES ('direct','seed'),('m_q1','mistake'),('unlinked','seed');
    INSERT INTO review_log VALUES ('direct',2,12),('m_q1',3,13),('unlinked',1,14);
  `)
  const env = { DB: { prepare(sql) { return { async all() { return { results: db.prepare(sql).all() } } } } } }
  const spark = (await loadConceptEvidence(env)).get('data/spark')
  assert.deepEqual([spark.correct_questions, spark.wrong_questions, spark.review_passes, spark.review_lapses], [1, 0, 1, 1])
  assert.equal(spark.status, 'developing')
  db.close()
})

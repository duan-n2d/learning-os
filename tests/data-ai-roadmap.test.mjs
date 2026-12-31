import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { test } from 'node:test'
import { openSandbox } from '../scripts/data-ai-roadmap/publish-local.mjs'
import { readCandidate } from '../scripts/data-ai-roadmap/release.mjs'
import { loadMain } from './fixtures/roadmap-main.mjs'

// Independent operator input. Never derive approvals from the candidate.
const approval = {
  revision: '46ea2b61420d47a2afeb3ac740e35b59dc981bc1',
  reviewedSha256: '51d7f47963fcba7cf04457dc52827febfe01ff18e72b02e5e9261f6427d61efe',
}
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const counts = { tracks: 1, chapters: 7, lessons: 21, articles: 22, content_concepts: 102 }
const receipt = {
  track_id: 'data-ai-roadmap', version: 1, revision: approval.revision,
  manifest_sha256: approval.reviewedSha256,
  source_sha256: '639e31e015e6c384b2576f1e03121f31c01ac27e41b54c785481c077b1d9589e',
}

const history = `
  INSERT INTO tracks(id, kind, name, created_at) VALUES('other', 'tech', 'Personal', 1);
  INSERT INTO chapters VALUES('other--one', 'other', 1, 'Notes');
  INSERT INTO lessons(id, chapter_id, track_id, position, title)
    VALUES('other--lab', 'other--one', 'other', 1, 'Private lab');
  INSERT INTO lesson_progress VALUES('other--lab','learning',10,NULL,11);
  INSERT INTO lesson_progress SELECT id,'mastered',12,13,14 FROM lessons WHERE track_id='sysdesign' LIMIT 1;
  INSERT INTO learn_progress VALUES('sysdesign/request-lifecycle',3,1,'[0, 1]',88,15);
  INSERT INTO practice_attempts(lesson_id,response,reflection,created_at)
    VALUES('sysdesign/request-lifecycle','answer','takeaway',16);
  INSERT INTO article_progress SELECT id,17 FROM articles WHERE track_id='data-eng' LIMIT 1;
  INSERT INTO notes(id,track_id,lesson_id,body,created_at,updated_at)
    VALUES('memo','other','other--lab','Résumé  ',18,19);
  INSERT INTO card_state SELECT id,21,2,4,1,'{"due":21}',20 FROM cards LIMIT 1;
  INSERT INTO review_log(card_id,rating,prev_state,next_due,revlog,reviewed_at)
    SELECT card_id,3,1,21,'{}',20 FROM card_state;
  INSERT INTO questions(id,track_id,domain,type,stem,answer,source,active,created_at)
    VALUES('historical','other','lab','text','Original?','["yes"]','seed',0,22);
  INSERT INTO exams(id,track_id,mode,title,question_ids,started_at,submitted_at,question_snapshot_json)
    VALUES('exam','other','short','History','["historical"]',23,24,'[{"id":"historical"}]');
  INSERT INTO exam_answers(exam_id,question_id,response,correct,answered_at)
    VALUES('exam','historical','"yes"',1,24);
  INSERT INTO content_concepts VALUES('lesson','other--lab','data/cdc','explains','user');
  INSERT INTO settings VALUES('month_start:other','2026-12-01');
`

// Include old rowids, all columns (also timestamps), FTS shadow BLOBs and
// sqlite_sequence. WITHOUT ROWID shadow tables are ordered by their keys.
async function snapshot(db) {
  const tables = await db.prepare(`SELECT name, wr FROM pragma_table_list
    WHERE schema='main' AND type<>'view' AND name<>'sqlite_schema' ORDER BY name`).all()
  const result = {}
  for (const { name, wr } of tables.results) {
    const sql = wr ? `SELECT * FROM "${name}" ORDER BY 1,2` : `SELECT rowid AS rid,* FROM "${name}" ORDER BY rowid`
    const { results } = await db.prepare(sql).all()
    result[name] = results.map(({ rid, ...row }) => ({
      rid, hash: sha(JSON.stringify(row)),
      key: name === 'content_concepts' ? [row.content_type, row.content_id, row.concept_id].join(':') : row.id,
    }))
  }
  return result
}

function verifyDelta(before, after, expected) {
  assert.deepEqual(Object.keys(after), Object.keys(before))
  for (const [table, original] of Object.entries(before)) {
    const rows = after[table]
    assert.deepEqual(rows.slice(0, original.length), original, 'old row changed in ' + table)
    const added = rows.slice(original.length)
    if (table === 'roadmap_local_receipt') {
      assert.deepEqual(added.map(r => r.hash), [sha(JSON.stringify(receipt))])
    } else {
      assert.equal(added.length, counts[table] ?? 0, table)
      assert.deepEqual(Object.fromEntries(added.map(r => [r.key, r.hash])), expected[table] ?? {}, table)
    }
  }
}

test('first install over current main in disposable Workerd D1', async t => {
  const { db, publish, dispose } = await openSandbox()
  t.after(dispose)
  await loadMain(db)
  const run = sql => db.prepare(sql).run()
  const scalar = async sql => (await db.prepare(sql).raw())[0][0]
  const changes = () => scalar('SELECT total_changes()')
  const reject = async (invoke, error) => {
    const initial = await changes()
    await assert.rejects(invoke, error)
    assert.equal(await changes(), initial, 'preflight must reject before writes')
  }
  assert.equal(await scalar('SELECT count(*) FROM tracks'), 10)
  assert.equal(await scalar("SELECT count(*) FROM learn_lessons WHERE track_id='sysdesign'"), 80)
  assert.equal(await scalar("SELECT count(*) FROM tracks WHERE id='data-ai-roadmap'"), 0)
  await run(history)
  assert.ok(await scalar(`SELECT count(DISTINCT l.track_id) FROM content_concepts c
    JOIN lessons l ON c.content_type='lesson' AND c.content_id=l.id WHERE c.concept_id='data/cdc'`) >= 2)
  const candidate = readCandidate()
  const release = JSON.parse(candidate.manifest)
  assert.equal(sha(candidate.manifest), approval.reviewedSha256)
  assert.equal(release.source_sha256, receipt.source_sha256)
  assert.equal(sha(JSON.stringify(release.sources)), receipt.source_sha256)
  assert.equal(Object.keys(release.reuse).length, 26)
  assert.equal(candidate.files.size, 53)

  await t.test('operator pin, signature, revision, intent and exact source inventory', async () => {
    await reject(() => publish(), /Unapproved/)
    await reject(() => publish({ ...approval, reviewedSha256: '0'.repeat(64) }), /Unapproved/)
    await reject(() => publish({ ...approval, revision: release.predecessor }), /Stale/)
    for (const signature of ['', Buffer.alloc(64).toString('base64'), candidate.signature + '!']) {
      await reject(() => publish(approval, { ...candidate, signature }), /signature/)
    }
    for (const edit of [{ action: 'revert' }, { version: 0 }, { rows: {} }]) {
      const manifest = Buffer.from(JSON.stringify({ ...release, ...edit }, null, 2) + '\n')
      await reject(() => publish({ ...approval, reviewedSha256: sha(manifest) }, { ...candidate, manifest }), /Unapproved/)
    }
    for (const path of ['content/tracks/data-ai-roadmap/path.yaml', 'content/concepts/data/cdc.yaml',
      'content/tracks/data-ai-roadmap/library/asof-features.md', 'extra.yaml']) {
      const files = new Map(candidate.files)
      files.set(path, Buffer.from('changed'))
      await reject(() => publish(approval, { ...candidate, files }), /digest mismatch/)
    }
    const files = new Map(candidate.files)
    files.delete('content/tracks/data-ai-roadmap/track.yaml')
    await reject(() => publish(approval, { ...candidate, files }), /digest mismatch/)
  })

  await t.test('shared metadata, ownership and existing keys must agree before any insert', async () => {
    for (const [id, field, drift] of [
      ['data/cdc', 'summary', 'different CDC definition'],
      ['data/cdc', 'title', 'CDC'],
      ['data/cdc', 'kind', 'concept'],
      ['data/cdc', 'source', 'user'],
      ['ai/evaluation', 'aliases', null],
    ]) {
      const old = await scalar(`SELECT ${field} FROM concepts WHERE id='${id}'`)
      const update = value => db.prepare(`UPDATE concepts SET ${field}=? WHERE id=?`).bind(value, id).run()
      await update(drift ?? old + ' ')
      await reject(() => publish(approval), new RegExp('shared concept: ' + id))
      await update(old)
    }
    for (const [insert, cleanup] of [
      ["INSERT INTO tracks(id,kind,name,created_at) VALUES('data-ai-roadmap','tech','Mine',1)",
        "DELETE FROM tracks WHERE id='data-ai-roadmap'"],
      ["INSERT INTO chapters VALUES('data-ai-roadmap--foundations','other',4,'Wrong owner')",
        "DELETE FROM chapters WHERE id='data-ai-roadmap--foundations'"],
      ["INSERT INTO content_concepts VALUES('lesson','data-ai-roadmap--asof-features','data/cdc','other','user')",
        "DELETE FROM content_concepts WHERE content_id='data-ai-roadmap--asof-features'"],
      ["INSERT INTO roadmap_local_receipt VALUES('data-ai-roadmap',2,'later','other','other')",
        "DELETE FROM roadmap_local_receipt WHERE version=2"],
    ]) {
      await run(insert)
      await reject(() => publish(approval), /Conflicting/)
      await run(cleanup)
    }
  })

  const before = await snapshot(db)
  const size = state => Object.values(state).reduce((n, rows) => n + rows.length, 0)
  for (const [name, n] of Object.entries({
    tracks: 11, chapters: 85, lessons: 467, articles: 328, concepts: 39, content_concepts: 2733,
    concept_edges: 79, decks: 118, cards: 3946, questions: 2070, learn_lessons: 807, track_plans: 4,
  })) assert.equal(before[name].length, n, name)
  for (const name of ['lesson_progress', 'learn_progress', 'article_progress', 'card_state', 'review_log',
    'practice_attempts', 'exams', 'exam_answers', 'lesson_step_documents']) assert.ok(before[name].length, name)

  await t.test('late receipt failure and in-batch drift roll back all writes', async () => {
    await run(`CREATE TRIGGER fail_receipt BEFORE INSERT ON roadmap_local_receipt
      WHEN (SELECT count(*) FROM content_concepts WHERE content_id GLOB 'data-ai-roadmap*') = 102
      BEGIN SELECT RAISE(ABORT, 'injected receipt failure'); END`)
    await assert.rejects(() => publish(approval), /injected receipt failure/)
    await run('DROP TRIGGER fail_receipt')
    assert.deepEqual(await snapshot(db), before)
    await run(`CREATE TRIGGER late_drift AFTER INSERT ON roadmap_local_receipt
      BEGIN UPDATE concepts SET summary='changed' WHERE id='data/cdc'; END`)
    await assert.rejects(() => publish(approval), /malformed JSON/)
    await run('DROP TRIGGER late_drift')
    assert.deepEqual(await snapshot(db), before)
  })

  const installed = await publish(approval)
  assert.deepEqual(installed, { status: 'installed', queries: 102, changes: 154, receipt })
  const after = await snapshot(db)
  verifyDelta(before, after, release.rows)
  t.diagnostic(`${Object.keys(before).length} tables: ${size(before)} original rows identical, ${size(after)} after retry`)
  for (const table of [...Object.keys(counts), 'concepts', 'roadmap_local_receipt']) {
    t.diagnostic(`${table}: ${before[table].length} -> ${after[table].length}`)
  }
  assert.deepEqual((await db.prepare('PRAGMA foreign_key_check').all()).results, [])

  await t.test('lost response retry is a verified zero-write replay', async () => {
    const initial = await changes()
    const replay = await publish(approval)
    assert.deepEqual(replay, { status: 'replay', queries: 32, changes: 0, receipt })
    assert.equal(await changes(), initial)
    assert.deepEqual(await snapshot(db), after)
    t.diagnostic(`D1 statements per invocation: ${installed.queries} install, ${replay.queries} replay`)
  })

  await t.test('replay preserves new learner progress on the installed rows', async () => {
    await run(`INSERT INTO lesson_progress VALUES('data-ai-roadmap--asof-features','mastered',31,32,33);
      INSERT INTO article_progress VALUES('data-ai-roadmap/asof-features',34)`)
    const initial = await changes()
    assert.equal((await publish(approval)).status, 'replay')
    assert.equal(await changes(), initial)
    assert.equal(await scalar("SELECT mastered_at FROM lesson_progress WHERE lesson_id='data-ai-roadmap--asof-features'"), 32)
    assert.equal(await scalar("SELECT read_at FROM article_progress WHERE article_id='data-ai-roadmap/asof-features'"), 34)
  })

  await t.test('a receipt cannot mask drift, missing rows or a newer release', async () => {
    for (const [table, field, where] of [
      ['tracks', 'name', "id='data-ai-roadmap'"],
      ['chapters', 'title', "id='data-ai-roadmap--foundations'"],
      ['lessons', 'guide', "id='data-ai-roadmap--asof-features'"],
      ['articles', 'body', "id='data-ai-roadmap/asof-features'"],
      ['content_concepts', 'role', "content_id='data-ai-roadmap--asof-features' AND concept_id='data/cdc'"],
      ['roadmap_local_receipt', 'manifest_sha256', '1'],
    ]) {
      const old = await scalar(`SELECT ${field} FROM ${table} WHERE ${where}`)
      const update = value => db.prepare(`UPDATE ${table} SET ${field}=? WHERE ${where}`).bind(value).run()
      await update(old + ' ')
      await reject(() => publish(approval), /Conflicting/)
      await update(old)
    }
    await run("DELETE FROM articles WHERE id='data-ai-roadmap/cluster-distances'")
    await reject(() => publish(approval), /Conflicting/)
    await run("DELETE FROM concepts WHERE id='data/cdc'")
    await reject(() => publish(approval), /shared concept: data\/cdc/)
  })
})

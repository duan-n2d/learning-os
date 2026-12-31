import assert from 'node:assert/strict'
import { createHash, createPublicKey, generateKeyPairSync, sign } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { openDisposable } from '../scripts/data-ai-roadmap/publish-local.mjs'
import { createPublisher } from '../scripts/data-ai-roadmap/publish.mjs'
import { localPublicKey, readCandidate, readInventory } from '../scripts/data-ai-roadmap/release.mjs'
import { counts, history, snapshot, verifyDelta } from './fixtures/roadmap-evidence.mjs'
import { gitObject } from './fixtures/roadmap-main.mjs'
import { migratedMain, migration } from './fixtures/roadmap-operator.mjs'

const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const der = key => key.export({ type: 'spki', format: 'der' })
const manifest = readFileSync(new URL('../scripts/data-ai-roadmap/operator-release.json', import.meta.url))
const release = JSON.parse(manifest)
const reviewedSha256 = '272cbd0c3baf34b01e572d45ff93433936b8567f4f37fa94a66c9ef55247263e'
const revision = '7a18cd048e9722c7311e5f22e26744586d6bcc2b'
const backupSha256 = sha('synthetic offline restore drill')
const headroom = () => ({
  checkedAt: Date.now(), remainingReads: 500_000, remainingWrites: 10_000,
  accountFreeBytes: 32_000_000, databaseFreeBytes: 16_000_000,
})
const approval = () => ({ action: 'install', reviewedSha256, revision, backupSha256, headroom: headroom() })

// Simulated protected binding descriptor. No credentials, production binding,
// network or persistent test signer. Compare fingerprints to public config only.
const config = JSON.parse(readFileSync(new URL('../wrangler.jsonc', import.meta.url), 'utf8')
  .replace(/^\s*\/\/.*$/gm, ''))
const target = {
  binding: config.d1_databases[0].binding, database_name: config.d1_databases[0].database_name,
  account_id_sha256: sha(config.vars.CF_ACCOUNT_ID), database_id_sha256: sha(config.d1_databases[0].database_id),
}
const { publicKey, privateKey } = generateKeyPairSync('ed25519')
const reviewerSha256 = sha(der(publicKey))
const bundle = {
  manifest, signature: sign(null, manifest, privateKey).toString('base64'),
  publicKeyDer: der(publicKey), inventory: readInventory(),
}
const receipt = {
  track_id: 'data-ai-roadmap', version: 1, revision, predecessor: '92890f9d011b9b167ae2488fa610cd47e0e2b569',
  source_sha256: '639e31e015e6c384b2576f1e03121f31c01ac27e41b54c785481c077b1d9589e',
  manifest_sha256: reviewedSha256, signer_sha256: reviewerSha256, backup_sha256: backupSha256,
}

test('the operator inventory is exactly the PR34 source in the local object store', () => {
  const parent = 'dbcd9a5e2a5486d386151a2443efa7e29193e9d1'
  const prior = gitObject('show', parent + ':scripts/data-ai-roadmap/operator-release.json') + '\n'
  assert.equal(sha(prior), 'c30ed373b347ef010e40928b568dd58842b110569bc63609f94437ef35a8d3ee')
  assert.deepEqual(release, { ...JSON.parse(prior), published_sha256: release.published_sha256 })
  assert.equal(gitObject('rev-parse', revision + '^{tree}'), release.tree)
  assert.equal(gitObject('merge-base', revision, receipt.predecessor), release.predecessor)
  const entries = gitObject('ls-tree', '-r', revision, '--', 'content/tracks/data-ai-roadmap',
    ...[...bundle.inventory.files.keys()].filter(p => p.startsWith('content/concepts/'))).split('\n')
  assert.equal(entries.length, 53)
  for (const entry of entries) {
    const [mode, type, oid, path] = entry.split(/\s+/)
    assert.equal(mode + ' ' + type, '100644 blob')
    const bytes = bundle.inventory.files.get(path)
    assert.equal(createHash('sha1').update('blob ' + bytes.length + '\0').update(bytes).digest('hex'), oid, path)
  }
})

// Independently reconstruct the normalized rows from the Git-rendered fixture.
// Use actual owner IDs (including hashed questions), not the publisher SQL.
async function verifyPredecessor(db) {
  const rows = async (table, where, order = 'id') =>
    (await db.prepare(`SELECT * FROM ${table} WHERE ${where} ORDER BY ${order}`).all()).results
  const owner = "track_id='sysdesign'"
  const groups = [await rows('tracks', "source='seed'")]
  for (const table of ['chapters', 'lessons', 'learn_lessons', 'decks']) groups.push(await rows(table, owner))
  const decks = new Set(groups.at(-1).map(row => row.id))
  groups.push((await rows('cards', '1')).filter(row => decks.has(row.deck_id)), await rows('questions', owner))
  const ids = new Set(groups.slice(1).flat().map(row => row.id))
  const links = (await rows('content_concepts', '1', 'content_type,content_id,concept_id'))
    .filter(row => ids.has(row.content_id))
  const concepts = new Set(links.map(row => row.concept_id))
  groups.push(links, (await rows('concepts', '1')).filter(row => concepts.has(row.id)),
    await rows('articles', owner), await rows('track_plans', owner, 'track_id'))
  assert.deepEqual(groups.map(g => g.length), [10, 12, 81, 80, 6, 275, 147, 141, 28, 0, 0])
  assert.equal(links.filter(row => row.content_type === 'question').length, 9)
  const normalized = groups.map(group => group.map(({ created_at, ...row }) => Object.values(row)))
  assert.equal(sha(JSON.stringify(normalized.slice(0, 4))),
    'f336fabcef43b9216fc6bb69cb508a3f8dd68b9c8600a9216d0bf95202110a12')
  assert.equal(sha(JSON.stringify(normalized)), release.published_sha256)
}

test('operator admission rejects before D1', async () => {
  assert.equal(sha(manifest), reviewedSha256)
  assert.equal(sha(migration), release.receipt_migration_sha256)
  assert.deepEqual(release.target, target)
  const DB = { prepare() { assert.fail('unexpected D1 access') } }
  const gate = options => createPublisher({ DB, reviewerSha256, target, ...options })
  const publish = gate()
  for (const key of Object.keys(target)) {
    await assert.rejects(gate({ target: { ...target, [key]: 'elsewhere' } })(approval(), bundle), /target/)
  }
  for (const edit of [{ action: undefined }, { action: 'rollback' }, { reviewedSha256: undefined },
    { reviewedSha256: release.inventory_sha256 }, { revision: release.predecessor }, { backupSha256: '' }]) {
    await assert.rejects(publish({ ...approval(), ...edit }, bundle), /Unapproved|revision|backup/)
  }
  for (const edit of [{ remainingReads: 499999 }, { remainingWrites: 9999 }, { remainingWrites: NaN },
    { checkedAt: Date.now() - 301000 }, { checkedAt: Date.now() + 60000 },
    { accountFreeBytes: null }, { databaseFreeBytes: 0 }]) {
    await assert.rejects(publish({ ...approval(), headroom: { ...headroom(), ...edit } }, bundle), /headroom/)
  }
  for (const edit of [{ version: 2 }, { predecessor: revision }, { schema_sha256: '' }, { published_sha256: '' },
    { inventory_sha256: '' }, { action: 'repair' }, { target: {} }]) {
    const bytes = Buffer.from(JSON.stringify({ ...release, ...edit }, null, 2) + '\n')
    await assert.rejects(publish({ ...approval(), reviewedSha256: sha(bytes) },
      { ...bundle, manifest: bytes, signature: sign(null, bytes, privateKey).toString('base64') }), /Unapproved/)
  }
  for (const signature of ['', readCandidate().signature, bundle.signature + '!', Buffer.alloc(64).toString('base64')]) {
    await assert.rejects(publish(approval(), { ...bundle, signature }), /signature/)
  }
  const fixture = der(createPublicKey(localPublicKey))
  await assert.rejects(gate({ reviewerSha256: sha(fixture) })(approval(), { ...bundle, publicKeyDer: fixture }), /Untrusted/)
  await assert.rejects(gate({ reviewerSha256: undefined })(approval(), bundle), /Untrusted/)
  const other = generateKeyPairSync('ed25519')
  await assert.rejects(publish(approval(), { ...bundle, publicKeyDer: der(other.publicKey),
    signature: sign(null, manifest, other.privateKey).toString('base64') }), /Untrusted/)
  const files = new Map(bundle.inventory.files)
  files.set('content/concepts/data/cdc.yaml', Buffer.from('changed'))
  await assert.rejects(publish(approval(), { ...bundle, inventory: { ...bundle.inventory, files } }), /digest mismatch/)
})

// Observe only the real publisher's queries. Faults are injected outside the
// entry point and executed on the very same Workerd D1 transaction.
function invocation(db, intercept, damagePreflight) {
  const batches = []
  let pending = []
  const DB = {
    prepare(sql) {
      assert.match(sql, /^(SELECT |INSERT INTO )/)
      assert.doesNotMatch(sql, /;|\b(UPDATE|DELETE|REPLACE|ON CONFLICT|PRAGMA|DROP|ALTER|CREATE|JOIN)\b/i)
      for (const [, name] of sql.matchAll(/\b(?:FROM|INTO)\s+(\w+)/gi)) {
        assert.ok([...Object.keys(counts), 'concepts', 'roadmap_release_receipt', 'track_plans', 'decks',
          'cards', 'questions', 'learn_lessons', 'links', 'json_each', 'sqlite_schema', 'sqlite_temp_schema',
          'pragma_foreign_keys', 'd1_migrations'].includes(name), name)
      }
      pending.push(sql)
      return db.prepare(sql)
    },
    async batch(statements) {
      const sql = pending
      pending = []
      batches.push(sql)
      if (intercept && sql.some(s => s.startsWith('INSERT'))) return intercept(statements, sql)
      if (damagePreflight && batches.length === 2) {
        const result = await db.batch(statements)
        damagePreflight(result)
        return result
      }
      return db.batch(statements)
    },
  }
  const publish = createPublisher({ DB, reviewerSha256, target })
  return { batches, run: (edit = {}) => publish({ ...approval(), ...edit }, bundle) }
}

test('exact gated entry on migrated disposable Workerd D1', async t => {
  const { db, dispose } = await openDisposable()
  t.after(dispose)
  await migratedMain(db)
  const run = sql => db.prepare(sql).run()
  const scalar = async sql => (await db.prepare(sql).raw())[0][0]
  await run(history)
  const inspect = () => invocation(db).run({ action: 'inspect' })
  const changes = () => scalar('SELECT total_changes()')
  async function reject(pattern, edit) {
    const initial = await changes()
    const call = invocation(db)
    await assert.rejects(call.run(edit), pattern)
    assert.ok(call.batches.flat().every(q => q.startsWith('SELECT')))
    assert.equal(await changes(), initial)
  }
  const initial = await changes()
  await reject(/Schema mismatch/)
  await run(migration)
  for (const primary of [false, undefined]) {
    const DB = {
      prepare: sql => db.prepare(sql),
      async batch(statements) {
        assert.equal(statements.length, 1)
        const result = await db.batch(statements)
        result[0].meta.served_by_primary = primary
        return result
      },
    }
    await assert.rejects(createPublisher({ DB, reviewerSha256, target })(approval(), bundle), /Unconfirmed/)
  }
  const empty = await inspect()
  assert.equal(empty.status, 'vacant')
  assert.equal(await changes(), initial)
  async function rejectEvidence(damage, action = 'inspect') {
    const call = invocation(db, undefined, damage)
    await assert.rejects(call.run({ action }), /Unconfirmed D1 response, reconcile on primary/)
    assert.deepEqual(call.batches.map(b => b.length), [1, 12])
  }
  await t.test('damaged primary evidence cannot confirm vacancy, replay or authorize writes', async () => {
    const start = await changes()
    for (const damage of [
      r => { for (const item of r.slice(-6)) item.results[0].ok = 1 },
      r => { delete r.at(-1).results[0].ok },
      r => { r.at(-1).results[0].vacant = '1' },
      r => { r.at(-1).results[0].n = 1 },
      r => { r[0].results[0].ok = 0 },
      r => { r[1].results = [{}] },
      r => { r[2].results = [] },
      r => { r[3].results[0].value = null },
      r => { r[4].results[0].ok = true },
      r => { r[5].results[0].vacant = 1 },
      r => { delete r[6].success },
      r => { r[6].success = 1 },
      r => { r[6].error = 'inconsistent success' },
      r => { r[6].meta.changed_db = true },
      r => { delete r[6].meta.changed_db },
      r => { r[6].meta.total_attempts = 2 },
      r => { r[6].meta = null },
      r => { delete r[6].meta.rows_read },
      r => { r[6].meta.rows_written = -1 },
      r => { r[6].meta.served_by_primary = false },
      r => { r[6].results = { 0: r[6].results[0], length: 1 } },
      r => { r[6].results.push(null) },
      r => { delete r[6] },
      r => { r.pop() },
    ]) await rejectEvidence(damage)
    await rejectEvidence(r => { delete r.at(-1).results[0].ok }, 'install')
    assert.equal(await changes(), start)
  })
  const question = `INSERT INTO questions(id,track_id,domain,type,stem,answer,active,created_at)
    VALUES('data-ai-roadmap--asof-features','other','lab','text','Other?','[]',0,1)`
  const removeQuestion = "DELETE FROM questions WHERE id='data-ai-roadmap--asof-features'"
  const deck = "WHERE id='sd-architecture'"
  const card = "WHERE deck_id='sd-architecture' AND position=0"
  const assessment = "WHERE id='s_26cd27c026941c9a'"
  const link = "WHERE content_id='s_26cd27c026941c9a'"
  const drift = [
    [`CREATE TRIGGER surprise AFTER INSERT ON tracks BEGIN DELETE FROM settings; END`,
      'DROP TRIGGER surprise', /Schema/],
    ["UPDATE d1_migrations SET name='stale' WHERE id=29",
      "UPDATE d1_migrations SET name='0029_unscoped_exam_snapshot.sql' WHERE id=29", /predecessor/],
    ["UPDATE learn_lessons SET data=data||' ' WHERE id='sysdesign/request-lifecycle'",
      "UPDATE learn_lessons SET data=substr(data,1,length(data)-1) WHERE id='sysdesign/request-lifecycle'", /predecessor/],
    [`UPDATE decks SET description=description||' ' ${deck}`,
      `UPDATE decks SET description=substr(description,1,length(description)-1) ${deck}`, /predecessor/],
    [`UPDATE cards SET back=back||' ' ${card}`,
      `UPDATE cards SET back=substr(back,1,length(back)-1) ${card}`, /predecessor/],
    [`UPDATE cards SET suspended=1 ${card}`, `UPDATE cards SET suspended=0 ${card}`, /predecessor/],
    [`UPDATE questions SET answer=answer||' ' ${assessment}`,
      `UPDATE questions SET answer=substr(answer,1,length(answer)-1) ${assessment}`, /predecessor/],
    [`UPDATE questions SET active=0 ${assessment}`, `UPDATE questions SET active=1 ${assessment}`, /predecessor/],
    [`UPDATE content_concepts SET role=role||' ' ${link}`,
      `UPDATE content_concepts SET role=substr(role,1,length(role)-1) ${link}`, /predecessor/],
    ["UPDATE concepts SET aliases=aliases||' ' WHERE id='data/pii-protection'",
      "UPDATE concepts SET aliases=rtrim(aliases) WHERE id='data/pii-protection'", /predecessor/],
    [`UPDATE decks SET name=name||hex(zeroblob(75000)) ${deck}`,
      `UPDATE decks SET name=substr(name,1,length(name)-150000) ${deck}`, /malformed JSON/],
    ["UPDATE concepts SET aliases=aliases||' ' WHERE id='data/cdc'",
      "UPDATE concepts SET aliases=rtrim(aliases) WHERE id='data/cdc'", /shared concept/],
    ["INSERT INTO content_concepts VALUES('unknown','data-ai-roadmap/foreign','data/cdc','other','user')",
      "DELETE FROM content_concepts WHERE content_type='unknown'", /Conflicting/],
    ["INSERT INTO decks(id,track_id,name,created_at) VALUES('data-ai-roadmap--x','other','conflict',1)",
      "DELETE FROM decks WHERE id='data-ai-roadmap--x'", /namespace/],
    [question, removeQuestion, /namespace/],
    ["UPDATE questions SET domain='data-ai-roadmap--asof-features' WHERE id='historical'",
      "UPDATE questions SET domain='lab' WHERE id='historical'", /namespace/],
    ["UPDATE questions SET import_id='data-ai-roadmap--asof-features' WHERE id='historical'",
      "UPDATE questions SET import_id=NULL WHERE id='historical'", /namespace/],
    [`INSERT INTO track_plans VALUES('other','{"weeks":[{"lessons":["data-ai-roadmap--asof-features"]}]}')`,
      "DELETE FROM track_plans WHERE track_id='other'", /namespace/],
    ["UPDATE lessons SET deck_id='data-ai-roadmap--x' WHERE id='other--lab'",
      "UPDATE lessons SET deck_id=NULL WHERE id='other--lab'", /Conflicting/],
    ["INSERT INTO cards(id,deck_id,front,back,created_at) SELECT 'data-ai-roadmap/x',id,'a','b',1 FROM decks WHERE track_id='en' LIMIT 1",
      "DELETE FROM cards WHERE id='data-ai-roadmap/x'", /namespace/],
  ]
  await t.test('reject drift both before admission and between preflight and write', async () => {
    await run(`INSERT INTO tracks(id,kind,name,created_at)
      SELECT 'size-'||id,'tech','Other',1 FROM lessons LIMIT 128`)
    await reject(/malformed JSON/)
    await run("DELETE FROM tracks WHERE id GLOB 'size-*'")
    await run(`INSERT INTO questions(id,track_id,domain,type,stem,answer,created_at)
      SELECT 'size-'||id,'other','lab','text','Other?','[]',1 FROM questions`)
    await reject(/malformed JSON/)
    await run("DELETE FROM questions WHERE id GLOB 'size-*'")
    for (const [alter, undo, error] of drift) {
      await run(alter)
      try {
        await reject(error)
      } finally {
        await run(undo)
      }
      const call = invocation(db, async statements => {
        await run(alter)
        try {
          return await db.batch(statements)
        } finally {
          await run(undo)
        }
      })
      await assert.rejects(call.run(), /malformed JSON/, alter)
      assert.equal(await scalar("SELECT count(*) FROM tracks WHERE id='data-ai-roadmap'"), 0)
      assert.equal(await scalar('SELECT count(*) FROM roadmap_release_receipt'), 0)
    }
    await run("INSERT INTO chapters VALUES('data-ai-roadmap--foundations','other',1,'Conflict')")
    await reject(/Conflicting/)
    await run("DELETE FROM chapters WHERE id='data-ai-roadmap--foundations'")
  })

  await t.test('predecessor drift after receipt insertion rolls back with the install', async () => {
    const call = invocation(db, (statements, sql) => {
      const i = sql.findIndex(q => q.startsWith('INSERT INTO roadmap_release_receipt'))
      statements.splice(i + 1, 0, db.prepare(`UPDATE decks SET name='changed' ${deck}`))
      return db.batch(statements)
    })
    await assert.rejects(call.run(), /malformed JSON/)
    assert.equal((await inspect()).status, 'vacant')
  })

  const before = await snapshot(db)
  const total = state => Object.values(state).reduce((n, rows) => n + rows.length, 0)
  t.diagnostic(`${total(before)} old rows in ${Object.keys(before).length} tables`)
  await t.test('late SQL failure and failed postcondition each roll back the entire batch', async () => {
    for (const afterReceipt of [false, true]) {
      const call = invocation(db, (statements, sql) => {
        const i = sql.findIndex(q => q.startsWith('INSERT INTO roadmap_release_receipt'))
        assert.ok(i > 0)
        if (afterReceipt) {
          statements.splice(i + 1, 0, db.prepare("UPDATE roadmap_release_receipt SET version=2"))
        } else {
          statements[i] = db.prepare('INSERT INTO roadmap_release_receipt DEFAULT VALUES')
        }
        return db.batch(statements)
      })
      await assert.rejects(call.run(), afterReceipt ? /malformed JSON/ : /NOT NULL/)
      assert.deepEqual(await snapshot(db), before)
    }
  })

  await t.test('concurrent admission, lost acknowledgment, primary reconciliation and replay', async () => {
    const winner = invocation(db, async statements => {
      await db.batch(statements)
      throw Error('lost acknowledgment')
    })
    const stale = invocation(db, async statements => {
      await assert.rejects(winner.run(), /lost acknowledgment/)
      return db.batch(statements)
    })
    await assert.rejects(stale.run(), /malformed JSON/)
    assert.deepEqual(winner.batches.map(b => b.length), [1, 12, 30])
    assert.deepEqual(winner.batches.flat().filter(q => q.startsWith('INSERT')).map(q => q.split(' ')[2]),
      [...Object.keys(counts), 'roadmap_release_receipt'])
    const after = await snapshot(db)
    verifyDelta(before, after, JSON.parse(bundle.inventory.manifest).rows, receipt, 'roadmap_release_receipt')
    const initial = await changes()
    const observed = await inspect()
    assert.equal(observed.status, 'replay')
    assert.deepEqual(observed.receipt, receipt)
    await rejectEvidence(r => { for (const item of r.slice(-6)) item.results[0].vacant = 1 })
    await rejectEvidence(r => { delete r.at(-1).results[0].vacant })
    await rejectEvidence(r => { r.at(-1).results[0].ok = 2 })
    await rejectEvidence(r => { r.at(-1).results[0].n = 0 })
    const retry = await invocation(db).run()
    assert.equal(retry.usage.statements, 13)
    assert.equal(retry.usage.changes, 0)
    assert.equal(retry.usage.rowsWritten, 0)
    assert.ok(retry.usage.rowsRead < 50_000)
    t.diagnostic('Replay ' + JSON.stringify(retry.usage))
    assert.equal(await changes(), initial)
    assert.deepEqual(await snapshot(db), after)
    assert.deepEqual((await db.prepare('PRAGMA foreign_key_check').all()).results, [])
  })

  await t.test('learner writes survive retries, partial content or receipt drift stops reconciliation', async () => {
    await run(question)
    await reject(/namespace/, { action: 'inspect' })
    await run(removeQuestion)
    await run(`UPDATE questions SET active=0 ${assessment}`)
    await reject(/predecessor/, { action: 'inspect' })
    await reject(/predecessor/)
    await run(`UPDATE questions SET active=1 ${assessment}`)
    await run(`INSERT INTO lesson_progress VALUES('data-ai-roadmap--asof-features','mastered',31,32,33);
      INSERT INTO article_progress VALUES('data-ai-roadmap/asof-features',34)`)
    const learned = await snapshot(db)
    assert.equal((await invocation(db).run()).status, 'replay')
    await reject(/Conflicting/, { backupSha256: sha('different') })
    assert.deepEqual(await snapshot(db), learned)
    await run('UPDATE roadmap_release_receipt SET version=2')
    await reject(/Conflicting/)
    await run('UPDATE roadmap_release_receipt SET version=1')
    await run("UPDATE lessons SET guide='changed' WHERE id='data-ai-roadmap--asof-features'")
    await reject(/Conflicting/, { action: 'inspect' })
    await run("DELETE FROM content_concepts WHERE content_id='data-ai-roadmap--asof-features'")
    await reject(/Conflicting/)
    await run("DELETE FROM concepts WHERE id='data/cdc'")
    await reject(/shared concept/)
    assert.equal(await scalar("SELECT mastered_at FROM lesson_progress WHERE lesson_id='data-ai-roadmap--asof-features'"), 32)
    assert.equal(await scalar("SELECT read_at FROM article_progress WHERE article_id='data-ai-roadmap/asof-features'"), 34)
  })
})

test('complete pinned System Design content and ambiguous install evidence on Workerd D1', async t => {
  const { db, dispose } = await openDisposable()
  t.after(dispose)
  await migratedMain(db)
  await db.prepare(migration).run()
  await verifyPredecessor(db)

  // Save exact fixture rows before adding any history. Restore only our
  // deliberate deletions between cases, never the publisher's destination.
  async function removal(table, where, count) {
    const { results } = await db.prepare(`SELECT rowid,* FROM ${table} WHERE ${where}`).all()
    assert.equal(results.length, count)
    const columns = Object.keys(results[0])
    const values = columns.map(k => `value ->> '$.${k}'`)
    return {
      remove: db.prepare(`DELETE FROM ${table} WHERE ${where}`),
      restore: db.prepare(`INSERT INTO ${table} (${columns}) SELECT ${values} FROM json_each(?)`)
        .bind(JSON.stringify(results)),
    }
  }
  const cards = await removal('cards', "deck_id IN (SELECT id FROM decks WHERE track_id='sysdesign')", 275)
  const questions = await removal('questions', "track_id='sysdesign'", 147)
  const lessons = await removal('content_concepts', "content_id GLOB 'sysdesign*'", 132)
  const assessments = await removal('content_concepts',
    "content_id IN (SELECT id FROM questions WHERE track_id='sysdesign')", 9)
  for (const deleted of [[cards, questions, lessons], [cards], [questions], [lessons], [assessments]]) {
    const remove = () => db.batch(deleted.map(item => item.remove))
    const restore = () => db.batch(deleted.map(item => item.restore))
    await remove()
    const call = invocation(db)
    await assert.rejects(call.run(), /predecessor/)
    assert.deepEqual(call.batches.map(b => b.length), [1, 12])
    await restore()
    const race = invocation(db, async statements => {
      await remove()
      return db.batch(statements)
    })
    await assert.rejects(race.run(), /malformed JSON/)
    await restore()
    assert.equal((await invocation(db).run({ action: 'inspect' })).status, 'vacant')
  }

  // Historical creation times are not authored metadata.
  await db.prepare("UPDATE decks SET created_at=42 WHERE track_id='sysdesign'").run()
  await db.prepare(history).run()
  const before = await snapshot(db)
  const damaged = invocation(db, async (statements, sql) => {
    const result = await db.batch(statements)
    // Keep the total at 154 but contradict the per-statement evidence.
    const i = sql.findIndex(s => s.startsWith('INSERT INTO roadmap_release_receipt'))
    result[i].meta.changes = 0
    result[i - 1].meta.changes++
    return result
  })
  await assert.rejects(damaged.run(), /Unconfirmed D1 response, reconcile on primary/)
  assert.deepEqual(damaged.batches.map(b => b.length), [1, 12, 30])
  const reconciled = await invocation(db).run({ action: 'inspect' })
  assert.equal(reconciled.status, 'replay')
  assert.deepEqual(reconciled.receipt, receipt)
  assert.equal(reconciled.usage.rowsWritten, 0)
  verifyDelta(before, await snapshot(db), JSON.parse(bundle.inventory.manifest).rows, receipt, 'roadmap_release_receipt')
})

test('scoped restore drill from the signed inventory on a fresh disposable predecessor', async t => {
  const { db, dispose } = await openDisposable()
  t.after(dispose)
  await migratedMain(db)
  await db.prepare(migration).run()
  await db.prepare(history).run()
  const before = await snapshot(db)
  const installed = await createPublisher({ DB: db, reviewerSha256, target })(approval(), bundle)
  assert.equal(installed.status, 'installed')
  assert.deepEqual(installed.receipt, receipt)
  assert.equal(installed.usage.statements, 43)
  assert.equal(installed.usage.changes, 154)
  assert.ok(installed.usage.rowsRead < 80_000 && installed.usage.rowsWritten < 1_000)
  t.diagnostic('Install ' + JSON.stringify(installed.usage))
  verifyDelta(before, await snapshot(db), JSON.parse(bundle.inventory.manifest).rows, receipt, 'roadmap_release_receipt')
  const restored = await invocation(db).run({ action: 'inspect' })
  assert.equal(restored.status, 'replay')
  assert.deepEqual(restored.receipt, installed.receipt)
  assert.deepEqual((await db.prepare('PRAGMA foreign_key_check').all()).results, [])
})

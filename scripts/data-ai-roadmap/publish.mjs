import { createPublicKey } from 'node:crypto'
import { isDeepStrictEqual } from 'node:util'
import { guard, noOtherCurriculum, projection } from './guards.mjs'
import { bounded, migrations, published, schema } from './predecessor.mjs'
import { checkSignature, compileInventory, localPublicKey, sha } from './release.mjs'

const pin = 'c30ed373b347ef010e40928b568dd58842b110569bc63609f94437ef35a8d3ee'
const fingerprint = key => sha(key.export({ type: 'spki', format: 'der' }))

// Trusted host configuration, never fields in a release request. A D1 binding
// cannot discover its account or UUID. Its custodian must attest both out of band.
export function createPublisher({ DB, target, reviewerSha256 }) {
  const attested = structuredClone(target)
  return async function publish(
    { action, reviewedSha256, revision, backupSha256, headroom },
    { manifest, signature, publicKeyDer, inventory },
  ) {
    if (!Buffer.isBuffer(manifest) || sha(manifest) !== pin || reviewedSha256 !== pin ||
        !['inspect', 'install'].includes(action)) throw Error('Unapproved release or action')
    const release = JSON.parse(manifest)
    if (!isDeepStrictEqual(attested, release.target)) throw Error('Wrong D1 target')
    if (revision !== release.revision || sha(inventory.manifest) !== release.inventory_sha256) {
      throw Error('Wrong revision or inventory')
    }
    const key = createPublicKey({ type: 'spki', format: 'der', key: publicKeyDer })
    if (key.asymmetricKeyType !== 'ed25519' || fingerprint(key) !== reviewerSha256 ||
        reviewerSha256 === fingerprint(createPublicKey(localPublicKey))) throw Error('Untrusted reviewer')
    checkSignature(manifest, signature, key)
    const { rows, concepts, receipt: local } = compileInventory(release.inventory_revision, inventory)
    if (local.source_sha256 !== release.source_sha256 ||
        JSON.parse(inventory.manifest).predecessor !== release.predecessor) throw Error('Wrong source')
    if (typeof backupSha256 !== 'string' || !/^[a-f0-9]{64}$/.test(backupSha256) ||
        backupSha256 === '0'.repeat(64)) throw Error('Missing validated backup digest')
    const receipt = {
      track_id: local.track_id, version: release.version, revision, predecessor: release.predecessor,
      source_sha256: release.source_sha256, manifest_sha256: pin,
      signer_sha256: reviewerSha256, backup_sha256: backupSha256,
    }
    return execute(DB, release, action, structuredClone(headroom), rows, concepts, receipt)
  }
}

// A fresh operator reservation across the entire account, never inferred
// from the size of this database or from local Miniflare counters.
function requireHeadroom(h) {
  const now = Date.now()
  const between = (n, min, max) => Number.isSafeInteger(n) && n >= min && n <= max
  if (!h || !between(h.checkedAt, now - 300_000, now) ||
      Math.floor(h.checkedAt / 86_400_000) !== Math.floor(now / 86_400_000) ||
      !between(h.remainingReads, 500_000, 5_000_000) || !between(h.remainingWrites, 10_000, 100_000) ||
      !between(h.databaseFreeBytes, 16_000_000, 500_000_000) ||
      !between(h.accountFreeBytes, 16_000_000, 5_000_000_000)) throw Error('Missing or stale Free headroom')
}

async function execute(db, release, action, headroom, rows, concepts, receipt) {
  const usage = { statements: 0, rowsRead: 0, rowsWritten: 0, changes: 0 }
  const targets = Object.entries({ ...rows, roadmap_release_receipt: [receipt] })
    .map(([table, records]) => projection(table, records))
  const dependencies = `NOT EXISTS (SELECT 1 FROM json_each(?) expected
    WHERE NOT EXISTS (SELECT 1 FROM concepts WHERE ${Object.keys(concepts[0])
      .map(k => `${k} IS (expected.value ->> '$.${k}')`).join(' AND ')}))`
  const metadata = JSON.stringify(concepts)
  const safeSchema = `(${schema}) IS ? AND NOT EXISTS (SELECT 1 FROM sqlite_temp_schema)
    AND (SELECT foreign_keys FROM pragma_foreign_keys) = 1`

  async function batch(queries) {
    requireHeadroom(headroom)
    usage.statements += queries.length
    if (usage.statements > 45) throw Error('D1 statement budget exceeded')
    const result = await db.batch(queries.map(([sql, value]) => {
      if (Buffer.byteLength(sql) > 90_000 || (value !== undefined && Buffer.byteLength(value) > 900_000)) {
        throw Error('Oversized D1 statement')
      }
      const statement = db.prepare(sql)
      return value === undefined ? statement : statement.bind(value)
    }))
    if (result.length !== queries.length) throw Error('Incomplete D1 response')
    return result.map(({ success, results, meta }, i) => {
      if (success !== true || meta.served_by_primary !== true ||
          (queries[i][0].startsWith('SELECT') && results.length !== 1) ||
          ![meta.rows_read, meta.rows_written, meta.changes].every(n => Number.isSafeInteger(n) && n >= 0)) {
        throw Error('Unconfirmed D1 response')
      }
      usage.rowsRead += meta.rows_read
      usage.rowsWritten += meta.rows_written
      usage.changes += meta.changes
      return results[0]
    })
  }

  // Authenticate the schema before addressing application objects. Repeat
  // first in each snapshot so a new trigger or substituted view aborts it.
  const [ddl] = await batch([[`SELECT (${schema}) AS value`]])
  if (sha(ddl.value) !== release.schema_sha256) throw Error('Schema mismatch')
  const schemaCheck = [guard(safeSchema), ddl.value]
  const [, , ledger, catalog, other, shared, ...state] = await batch([
    schemaCheck, [guard(bounded)],
    [`SELECT (${migrations}) AS value`],
    [`SELECT (${published}) AS value`],
    [`SELECT ${noOtherCurriculum} AS ok`],
    [`SELECT ${dependencies} AS ok`, metadata],
    ...targets.map(t => [`SELECT ${t.empty} AS vacant, ${t.matches} AS ok`, t.data]),
  ])
  if (usage.rowsRead > 50_000 || usage.rowsWritten || usage.changes) throw Error('Unexpected D1 preflight usage')
  if (sha(ledger.value) !== release.migrations_sha256 || sha(catalog.value) !== release.published_sha256) {
    throw Error('Wrong published predecessor or migrations')
  }
  if (shared.ok !== 1) throw Error('Missing or conflicting shared concept')
  if (other.ok !== 1) throw Error('Reserved namespace occupied')
  if (state.every(t => t.ok === 1)) return { status: 'replay', receipt, usage }
  if (!state.every(t => t.vacant === 1)) throw Error('Conflicting or incomplete release or receipt')
  if (action === 'inspect') return { status: 'vacant', usage }

  // Only authenticated snapshot bytes are rebound. One atomic write batch,
  // no splitting, automatic retry, repair or receipt-only success path.
  const invariants = [
    schemaCheck, [guard(bounded)],
    [guard(`(${migrations}) IS ?`), ledger.value],
    [guard(`(${published}) IS ?`), catalog.value],
    [guard(noOtherCurriculum)],
    [guard(dependencies), metadata],
  ]
  await batch([
    ...invariants,
    ...targets.map(t => [guard(t.empty)]),
    ...targets.map(t => [t.insert, t.data]),
    ...targets.map(t => [guard(t.matches), t.data]),
    ...invariants,
  ])
  if (usage.changes !== 154 || usage.rowsWritten > 1_000 || usage.rowsRead > 150_000) {
    throw Error('Unexpected install usage, reconcile on primary')
  }
  return { status: 'installed', receipt, usage }
}

import { createPublicKey } from 'node:crypto'
import { isDeepStrictEqual } from 'node:util'
import { guard, noOtherCurriculum, projection } from './guards.mjs'
import { bounded, maxBytes, migrations, published, schema } from './predecessor.mjs'
import { checkSignature, compileInventory, localPublicKey, sha } from './release.mjs'

const pin = '272cbd0c3baf34b01e572d45ff93433936b8567f4f37fa94a66c9ef55247263e'
const fingerprint = key => sha(key.export({ type: 'spki', format: 'der' }))

// Production HOLD. This module cannot authenticate its host or actual binding,
// validate a backup or reserve account quota. The trusted runner and independent
// authorities are absent. Only the disposable tests supply these inputs here.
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

const unconfirmed = () => { throw Error('Unconfirmed D1 response, reconcile on primary') }
const counter = n => Number.isSafeInteger(n) && n >= 0
const bit = n => n === 0 || n === 1

// Validate every statement, including SQL guards and the receipt INSERT.
// A successful batch can already have committed when its response is lost
// or damaged. Never infer a zero, a vacant scope or a replay from missing data.
function evidence(result, kind = 'guard', size) {
  const changes = kind === 'insert' ? size : 0
  const { success, results, meta } = result ?? {}
  if (success !== true || Array.isArray(result) || 'error' in result ||
      meta?.served_by_primary !== true || Array.isArray(meta) ||
      meta.total_attempts !== 1 || meta.changed_db !== (changes > 0) ||
      !counter(meta.rows_read) || !counter(meta.rows_written) || meta.changes !== changes ||
      (changes ? meta.rows_written < changes : meta.rows_written !== 0) ||
      !Array.isArray(results) || results.length !== (changes ? 0 : 1)) unconfirmed()
  if (changes) return

  const row = results[0]
  if (!row || typeof row !== 'object' || Array.isArray(row)) unconfirmed()
  const fields = Object.keys(row)
  if (kind === 'value') {
    if (fields.length !== 1 || fields[0] !== 'value' || typeof row.value !== 'string' ||
        !row.value.length || Buffer.byteLength(row.value) > maxBytes) unconfirmed()
  } else if (kind === 'state') {
    const { n, vacant, ok } = row
    if (!isDeepStrictEqual(fields.sort(), ['n', 'ok', 'vacant']) ||
        !counter(n) || !bit(vacant) || !bit(ok) || (vacant === 1) !== (n === 0) ||
        (ok === 1 && (vacant === 1 || n !== size))) unconfirmed()
  } else if (fields.length !== 1 || fields[0] !== 'ok' ||
      (kind === 'flag' ? !bit(row.ok) : row.ok !== 1)) unconfirmed()
  return row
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
      if (Buffer.byteLength(sql) > 90_000 || (value !== undefined && Buffer.byteLength(value) > maxBytes)) {
        throw Error('Oversized D1 statement')
      }
      const statement = db.prepare(sql)
      return value === undefined ? statement : statement.bind(value)
    }))
    if (!Array.isArray(result) || result.length !== queries.length) unconfirmed()
    // Iterate the request so a hole in a sparse response cannot skip validation.
    return queries.map(([, , kind, size], i) => {
      const row = evidence(result[i], kind, size)
      const { meta } = result[i]
      usage.rowsRead += meta.rows_read
      usage.rowsWritten += meta.rows_written
      usage.changes += meta.changes
      return row
    })
  }

  // Authenticate the schema before addressing application objects. Repeat
  // first in each snapshot so a new trigger or substituted view aborts it.
  const fingerprintQuery = sql => [`SELECT (${sql}) AS value`, undefined, 'value']
  const [ddl] = await batch([fingerprintQuery(schema)])
  if (sha(ddl.value) !== release.schema_sha256) throw Error('Schema mismatch')
  const schemaCheck = [guard(safeSchema), ddl.value]
  const [, , ledger, catalog, other, shared, ...state] = await batch([
    schemaCheck, [guard(bounded)],
    fingerprintQuery(migrations), fingerprintQuery(published),
    [`SELECT ${noOtherCurriculum} AS ok`, undefined, 'flag'],
    [`SELECT ${dependencies} AS ok`, metadata, 'flag'],
    ...targets.map(t => [t.inspect, t.data, 'state', t.size]),
  ])
  if (usage.rowsRead > 50_000 || usage.rowsWritten || usage.changes) {
    throw Error('Unexpected D1 preflight usage, reconcile on primary')
  }
  if (shared.ok !== 1) throw Error('Missing or conflicting shared concept')
  if (other.ok !== 1) throw Error('Reserved namespace occupied')
  if (sha(ledger.value) !== release.migrations_sha256 || sha(catalog.value) !== release.published_sha256) {
    throw Error('Wrong published predecessor or migrations')
  }
  if (state.every(t => t.ok === 1)) return { status: 'replay', receipt, usage }
  if (!state.every(t => t.vacant === 1)) throw Error('Conflicting or incomplete release or receipt, reconcile on primary')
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
    ...targets.map(t => [t.insert, t.data, 'insert', t.size]),
    ...targets.map(t => [guard(t.matches), t.data]),
    ...invariants,
  ])
  if (usage.changes !== 154 || usage.rowsWritten > 1_000 || usage.rowsRead > 150_000) {
    throw Error('Unexpected install usage, reconcile on primary')
  }
  return { status: 'installed', receipt, usage }
}

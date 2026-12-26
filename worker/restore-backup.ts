import { HttpError } from './util'

const MAX_BACKUP_BYTES = 16 * 1024 * 1024
const MAX_BACKUP_ROWS = 50_000
type Cell = string | number | null
type BackupRow = Record<string, Cell>
type Column = { name: string; type: string; notnull: number; dflt_value: string | null; pk: number }
function object(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

/** Bound the bytes before parsing, including requests without Content-Length. */
export async function readRestoreBackup(request: Request): Promise<unknown> {
  const declared = request.headers.get('content-length')
  if (declared !== null && Number(declared) > MAX_BACKUP_BYTES) throw new HttpError(413, 'Backup exceeds staging size limit.')
  const reader = request.body?.getReader()
  if (!reader) throw new HttpError(400, 'Missing backup body.')
  const decoder = new TextDecoder('utf-8', { fatal: true, ignoreBOM: false })
  let bytes = 0
  let text = ''
  try {
    for (;;) {
      const { done, value } = await reader.read()
      if (done) break
      bytes += value.byteLength
      if (bytes > MAX_BACKUP_BYTES) {
        await reader.cancel()
        throw new HttpError(413, 'Backup exceeds staging size limit.')
      }
      text += decoder.decode(value, { stream: true })
    }
    text += decoder.decode()
    return JSON.parse(text) as unknown
  } catch (error) {
    if (error instanceof HttpError) throw error
    throw new HttpError(400, 'Invalid backup JSON.')
  } finally {
    reader.releaseLock()
  }
}

/** Read-only structural preflight against the migrated destination schema.
 * This is not a transaction, foreign-key/UNIQUE/CHECK validator or writer lock.
 */
export async function validateRestoreBackup(db: D1Database, tableNames: readonly string[], input: unknown) {
  if (!object(input) || (input.version !== 1 && input.version !== 2) || !object(input.tables))
    throw new HttpError(400, 'Unsupported backup format.')
  const version = input.version
  const raw = input.tables
  const known = new Set(tableNames)
  for (const name of Object.keys(raw)) if (!known.has(name)) throw new HttpError(400, 'Unknown backup table.')
  const tables: Record<string, BackupRow[]> = Object.create(null)
  let total = 0
  for (const name of tableNames) {
    if (!Object.hasOwn(raw, name)) {
      if (version === 2) throw new HttpError(400, `Version 2 backup is missing table ${name}.`)
      tables[name] = []
      continue
    }
    const rows = raw[name]
    if (!Array.isArray(rows)) throw new HttpError(400, `Invalid rows for ${name}.`)
    total += rows.length
    if (total > MAX_BACKUP_ROWS) throw new HttpError(413, 'Backup exceeds staging row limit.')
    const columns = (await db.prepare(`PRAGMA table_info(${name})`).all<Column>()).results
    if (!columns.length) throw new HttpError(409, 'Destination schema is not ready.')
    const schema = new Map(columns.map(col => [col.name, col]))
    const primary = columns.filter(col => col.pk > 0).sort((a,b) => a.pk-b.pk)
    const seen = new Set<string>()
    tables[name] = rows.map((row: unknown) => {
      if (!object(row)) throw new HttpError(400, `Invalid row in ${name}.`)
      for (const key of Object.keys(row)) {
        const col = schema.get(key)
        if (!col) throw new HttpError(400, `Unknown column in ${name}.`)
        const value = row[key]
        if (value === null) {
          if (col.notnull || col.pk) throw new HttpError(400, `Null required column in ${name}.`)
        } else if (col.type === 'TEXT' ? typeof value !== 'string'
          : col.type === 'INTEGER' ? !Number.isSafeInteger(value)
          : col.type === 'REAL' ? typeof value !== 'number' || !Number.isFinite(value)
          : typeof value !== 'string' && (typeof value !== 'number' || !Number.isFinite(value))) {
          throw new HttpError(400, `Invalid value in ${name}.`)
        }
      }
      for (const col of columns) {
        if ((version === 2 || col.pk > 0 || (col.notnull && col.dflt_value === null)) && !Object.hasOwn(row,col.name))
          throw new HttpError(400, `Missing required column in ${name}.`)
      }
      const pk = JSON.stringify(primary.map(col => row[col.name]))
      if (primary.length && seen.has(pk)) throw new HttpError(400, `Duplicate primary key in ${name}.`)
      seen.add(pk)
      return row as BackupRow
    })
  }
  return { version, tables }
}

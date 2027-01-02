import { HttpError } from './util'

/** Every table a restore needs, parents before the rows that reference them.
 * Left out on purpose: ai_log (diagnostics) and lesson_step_documents (rebuilt by triggers). */
export const BACKUP_TABLES = ['tracks', 'track_plans', 'decks', 'cards', 'card_state', 'review_log', 'questions', 'exams', 'exam_answers', 'chapters', 'lessons', 'lesson_progress', 'focus_sessions', 'notes', 'weekly_reflections', 'goals', 'imports', 'articles', 'article_progress', 'learn_lessons', 'learn_progress', 'practice_attempts', 'chat_threads', 'chat_messages', 'chat_rate_limits', 'chat_feedback', 'settings', 'concepts', 'concept_edges', 'content_concepts', 'concept_name_keys', 'knowledge_sources', 'knowledge_revisions', 'knowledge_chunks', 'brain_runs', 'knowledge_import_jobs', 'knowledge_vector_jobs', 'knowledge_vector_ids', 'knowledge_link_proposals', 'knowledge_concept_links', 'knowledge_concept_edges', 'knowledge_safety'] as const

type Table = (typeof BACKUP_TABLES)[number]
type Row = Record<string, unknown>

// D1 accepts at most 2,000,000 bytes per bound value.
const MAX_CHUNK_BYTES = 1_800_000

// Encrypted AI keys never leave the database, so backups stay key-free.
const where = (t: Table) => (t === 'settings' ? " WHERE key NOT LIKE 'ai_key_%'" : '')

// Vectorize sits outside D1, so a restored database has no matching vectors. Index
// state and the cloud consent behind it start over; the owner opts in again to rebuild.
const SEMANTIC_TABLES: readonly Table[] = ['knowledge_vector_jobs', 'knowledge_vector_ids']
const SEMANTIC_SETTINGS = ['knowledge_semantic_enabled', 'knowledge_semantic_applied']
const isObject = (v: unknown): v is Row => typeof v === 'object' && v !== null && !Array.isArray(v)

/** One batch is one transaction, so no child row can outrun its parent between reads. */
export async function exportBackup(db: D1Database): Promise<Record<string, unknown[]>> {
  const results = await db.batch(BACKUP_TABLES.map((t) => db.prepare(`SELECT * FROM ${t}${where(t)}`)))
  return Object.fromEntries(BACKUP_TABLES.map((t, i) => [t, results[i].results]))
}

/** Restore into an empty, migrated database. All rows land in one transaction or none do.
 * Never merges: replacing a parent row cascades into progress and practice history. */
export async function importBackup(db: D1Database, input: unknown, policyRequired: boolean) {
  if (!isObject(input) || !isObject(input.tables)) throw new HttpError(400, 'File không đúng định dạng xuất của learning-os (thiếu "tables").')
  const tables = input.tables
  const unknown = Object.keys(tables).filter((t) => !(BACKUP_TABLES as readonly string[]).includes(t))
  if (unknown.length) throw new HttpError(400, `File có bảng không hỗ trợ: ${unknown.join(', ')}. Chưa ghi dữ liệu nào.`)

  const occupied = (t: Table) => `EXISTS (SELECT 1 FROM ${t}${where(t)})`
  // Repeat the emptiness check inside the transaction: settings.value is NOT NULL,
  // so a writer that slipped in after the check below aborts the whole batch.
  const statements = [db.prepare(`INSERT INTO settings (key, value) SELECT '__restore_guard__', NULL WHERE ${BACKUP_TABLES.map(occupied).join(' OR ')}`)]
  let rows = 0
  let semanticReset = false
  for (const t of BACKUP_TABLES) {
    const list = tables[t] ?? []
    if (!Array.isArray(list)) throw new HttpError(400, `Dữ liệu bảng ${t} không hợp lệ. Chưa ghi dữ liệu nào.`)
    // Backup JSON is caller supplied: imported audit rows cannot authorize content.
    if (policyRequired && t === 'knowledge_safety') continue
    if (SEMANTIC_TABLES.includes(t)) { semanticReset ||= list.length > 0; continue }
    for (const { columns, json, count } of chunks(t, list)) {
      statements.push(db.prepare(`INSERT INTO ${t} (${columns.join(',')}) SELECT ${columns.map((c) => `value ->> '$.${c}'`).join(',')} FROM json_each(?1)`).bind(json))
      rows += count
    }
  }

  const state = await db.prepare(`SELECT ${BACKUP_TABLES.map((t) => `${occupied(t)} AS ${t}`).join(', ')}`).first<Record<string, number>>()
  const used = BACKUP_TABLES.filter((t) => state?.[t])
  if (used.length) throw new HttpError(409, `Chỉ khôi phục được vào cơ sở dữ liệu trống đã chạy migration. Đang có dữ liệu ở: ${used.join(', ')}. Chưa ghi dữ liệu nào.`)

  await db.batch(statements)
  // Exports made before practice_attempts and track_plans were included cannot bring them back.
  return { rows, missing_tables: BACKUP_TABLES.filter((t) => !(t in tables)), semantic_reset: semanticReset }
}

/** Split rows into JSON arrays that fit one bound value and share the same columns. */
function* chunks(t: Table, list: unknown[]) {
  const encoder = new TextEncoder()
  let columns: string[] = []
  let parts: string[] = []
  let bytes = 0
  const flush = () => ({ columns, json: `[${parts.join(',')}]`, count: parts.length })
  for (const row of list) {
    if (!isObject(row)) throw new HttpError(400, `Dữ liệu bảng ${t} không hợp lệ. Chưa ghi dữ liệu nào.`)
    if (t === 'settings' && (String(row.key).startsWith('ai_key_') || SEMANTIC_SETTINGS.includes(String(row.key)))) continue
    const keys = Object.keys(row)
    if (!keys.length || keys.some((k) => !/^[a-z_]+$/.test(k) || (typeof row[k] === 'object' && row[k] !== null))) {
      throw new HttpError(400, `Dữ liệu bảng ${t} không hợp lệ. Chưa ghi dữ liệu nào.`)
    }
    const json = JSON.stringify(row)
    const size = encoder.encode(json).byteLength + 1
    if (parts.length && (bytes + size > MAX_CHUNK_BYTES || keys.join() !== columns.join())) {
      yield flush()
      parts = []
      bytes = 0
    }
    columns = keys
    parts.push(json)
    bytes += size
  }
  if (parts.length) yield flush()
}

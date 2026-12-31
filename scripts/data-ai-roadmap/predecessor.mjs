// Ordered SQLite JSON, hashed as UTF-8. Keep the verified bytes to repeat
// the same tests inside D1.batch without a SQL hash extension.
// Bound the encoded rows before building an aggregate, even on read-only
// inspect. Allow for the brackets and separators of the outer arrays too.
export const maxBytes = 900_000
function ordered(columns, source, order = 'id') {
  const row = `json_array(${columns})`
  return {
    bytes: `(SELECT coalesce(sum(octet_length(${row}) + 1), 0) FROM ${source})`,
    data: `(SELECT json_group_array(${row} ORDER BY ${order}) FROM ${source})`,
  }
}

// Workerd can create its session table on first withSession(), and SQLite
// can collect planner stats. Never exclude triggers, views or index definitions.
const ddl = ordered('type,name,tbl_name,sql', `sqlite_schema WHERE NOT
  (type='table' AND name IN ('_cf_METADATA','sqlite_stat1','sqlite_stat4'))`, 'type,name')
export const schema = `SELECT CASE
  WHEN EXISTS (SELECT 1 FROM sqlite_schema LIMIT 1 OFFSET 512) THEN json('oversize')
  WHEN ${ddl.bytes} + 2 <= ${maxBytes} THEN ${ddl.data} ELSE json('oversize') END`

const ledger = ordered('id,name', 'd1_migrations')
export const migrations = `SELECT CASE WHEN ${ledger.bytes} + 2 <= ${maxBytes}
  THEN ${ledger.data} ELSE json('oversize') END`

// Bound scans before comparing the projections, including in the transaction.
// LIMIT + OFFSET stops at the first excess row even on a much larger DB.
export const bounded = Object.entries({
  d1_migrations: 64, tracks: 128, chapters: 256, lessons: 1024, articles: 1024,
  content_concepts: 8192, learn_lessons: 1536, decks: 512, cards: 8192,
  questions: 4096, track_plans: 128, concepts: 1024, roadmap_release_receipt: 1,
}).map(([table, limit]) => `NOT EXISTS (SELECT 1 FROM ${table} LIMIT 1 OFFSET ${limit})`)
  .concat(`(SELECT coalesce(sum(octet_length(data)), 0) FROM track_plans) <= ${maxBytes}`).join(' AND ')

// #35 also emitted hashed question IDs and non-namespaced deck IDs. Resolve
// ownership without trusting content_type or source on the links themselves.
const owner = "track_id='sysdesign'"
const decks = `SELECT id FROM decks WHERE ${owner}`
const cards = `cards WHERE deck_id IN (${decks})`
const links = `WITH links AS MATERIALIZED (
  SELECT * FROM content_concepts WHERE content_id = 'sysdesign'
    OR content_id GLOB 'sysdesign--*' OR content_id GLOB 'sysdesign/*'
    OR content_id IN (${decks} UNION ALL SELECT id FROM ${cards}
      UNION ALL SELECT id FROM questions WHERE ${owner})
)`

// All non-historical columns, in schema order. Preserve NULLs, flags, JSON
// text, attribution and ownership. No progress, reviews or exam history.
const groups = [
  ordered('id,kind,name,description,lang,exam,source', "tracks WHERE source='seed' AND id <> 'data-ai-roadmap'"),
  ordered('id,track_id,position,title', `chapters WHERE ${owner}`),
  ordered('id,chapter_id,track_id,position,title,minutes,guide,resources,deck_id,domain', `lessons WHERE ${owner}`),
  ordered('id,track_id,slug,chapter,position,title,level,minutes,summary,steps,data,source', `learn_lessons WHERE ${owner}`),
  ordered('id,track_id,name,description,source', `decks WHERE ${owner}`),
  ordered('id,deck_id,front,back,reading,example,tags,position,source,suspended,han_viet,import_id,extra', cards),
  ordered('id,track_id,domain,type,stem,options,answer,explanation,difficulty,source,active,import_id', `questions WHERE ${owner}`),
  ordered('content_type,content_id,concept_id,role,source', 'links', 'content_type,content_id,concept_id'),
  ordered('id,title,kind,summary,aliases,source', 'concepts WHERE id IN (SELECT concept_id FROM links)'),
  // Neither a library nor a plan was present in this release.
  ordered('id', `articles WHERE ${owner}`),
  ordered('track_id', `track_plans WHERE ${owner}`, 'track_id'),
]
export const published = `${links} SELECT CASE
  WHEN ${groups.map(g => g.bytes).join(' + ')} + ${3 * groups.length + 1} <= ${maxBytes}
  THEN json_array(${groups.map(g => g.data).join(',')}) ELSE json('oversize') END`

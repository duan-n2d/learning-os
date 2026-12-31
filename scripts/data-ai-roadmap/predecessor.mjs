// Ordered SQLite JSON, hashed as UTF-8. Keep the verified bytes to repeat
// the same tests inside D1.batch without a SQL hash extension.
// Workerd can create its session table on first withSession(), and SQLite
// can collect planner stats. Never exclude triggers, views or index definitions.
export const schema = `SELECT json_group_array(json_array(type,name,tbl_name,sql) ORDER BY type,name)
  FROM sqlite_schema WHERE NOT (type='table' AND name IN ('_cf_METADATA','sqlite_stat1','sqlite_stat4'))`

export const migrations = `SELECT json_group_array(json_array(id,name) ORDER BY id) FROM d1_migrations`

// Bound scans before comparing the projections, including in the transaction.
// LIMIT + OFFSET stops at the first excess row even on a much larger DB.
export const bounded = Object.entries({
  d1_migrations: 64, tracks: 128, chapters: 256, lessons: 1024, articles: 1024,
  content_concepts: 8192, learn_lessons: 1536, decks: 512,
}).map(([table, limit]) => `NOT EXISTS (SELECT 1 FROM ${table} LIMIT 1 OFFSET ${limit})`).join(' AND ')

// The catalog plus #35's published path and step lessons, excluding historical
// timestamps. Never read learner tables or export the returned payloads.
export const published = `SELECT json_array(
  (SELECT json_group_array(json_array(id,kind,name,description,lang,exam,source) ORDER BY id)
    FROM tracks WHERE source='seed' AND id <> 'data-ai-roadmap'),
  (SELECT json_group_array(json_array(id,track_id,position,title) ORDER BY id)
    FROM chapters WHERE track_id='sysdesign'),
  (SELECT json_group_array(json_array(id,chapter_id,track_id,position,title,minutes,guide,resources,deck_id,domain) ORDER BY id)
    FROM lessons WHERE track_id='sysdesign'),
  (SELECT json_group_array(json_array(id,track_id,slug,chapter,position,title,level,minutes,summary,steps,data,source) ORDER BY id)
    FROM learn_lessons WHERE track_id='sysdesign')
)`

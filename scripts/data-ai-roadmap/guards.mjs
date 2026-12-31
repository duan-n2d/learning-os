// Reserve the namespace as well as the FK owner. A primary key can already
// belong to another track. content_concepts has no FK to the content itself.
const reserved = key => `(${key} = 'data-ai-roadmap' OR ${key} GLOB 'data-ai-roadmap--*'
  OR ${key} GLOB 'data-ai-roadmap/*')`
const owned = "track_id = 'data-ai-roadmap' OR " + reserved('id')
const scopes = {
  tracks: reserved('id'),
  chapters: owned,
  lessons: owned + ' OR ' + reserved('chapter_id'),
  articles: owned,
  content_concepts: reserved('content_id'),
  roadmap_local_receipt: "track_id = 'data-ai-roadmap'",
  roadmap_release_receipt: '1',
}

export const noOtherCurriculum = `
  NOT EXISTS (SELECT 1 FROM learn_lessons WHERE ${owned})
  AND NOT EXISTS (SELECT 1 FROM track_plans WHERE track_id = 'data-ai-roadmap')
  AND NOT EXISTS (SELECT 1 FROM decks WHERE ${owned})
  AND NOT EXISTS (SELECT 1 FROM questions WHERE track_id = 'data-ai-roadmap')`

// One bound JSON array per table. EXCEPT compares the entire projection
// (including nulls, JSON text and timestamps). Unique keys + counts rule out extras.
export function projection(table, records) {
  const columns = Object.keys(records[0])
  const fields = columns.map(name => `value ->> '$.${name}'`)
  const expected = `SELECT ${fields} FROM json_each(?)`
  const actual = `FROM ${table} WHERE ${scopes[table]}`
  const count = `(SELECT count(*) ${actual})`
  const matches = `${count} = ${records.length} AND NOT EXISTS (
    ${expected} EXCEPT SELECT ${columns} ${actual}
  )`
  return {
    table, empty: `${count} = 0`, matches, data: JSON.stringify(records),
    insert: `INSERT INTO ${table} (${columns}) ${expected}`,
  }
}

// SQLite RAISE is trigger-only. CASE is lazy and malformed JSON aborts the
// statement (and thus the D1 batch) if a guard no longer holds.
export const guard = condition => `SELECT CASE WHEN (${condition}) THEN 1 ELSE json('conflict') END AS ok`

// Reserve the namespace as well as the FK owner. A primary key can already
// belong to another track. content_concepts has no FK to the content itself.
const reserved = (...keys) => keys.map(key => `(${key} = 'data-ai-roadmap' OR ${key} GLOB 'data-ai-roadmap--*'
  OR ${key} GLOB 'data-ai-roadmap/*')`).join(' OR ')
const owned = reserved('track_id', 'id')
const scopes = {
  tracks: reserved('id'),
  chapters: owned,
  lessons: reserved('track_id', 'id', 'chapter_id', 'deck_id', 'domain'),
  articles: reserved('track_id', 'id', 'import_id'),
  content_concepts: reserved('content_id', 'concept_id'),
  roadmap_local_receipt: "track_id = 'data-ai-roadmap'",
  roadmap_release_receipt: '1',
}

export const noOtherCurriculum = `
  NOT EXISTS (SELECT 1 FROM learn_lessons WHERE ${owned})
  AND NOT EXISTS (SELECT 1 FROM track_plans WHERE ${reserved('track_id')} OR EXISTS (
    SELECT 1 FROM json_each(data, '$.weeks') week WHERE
      EXISTS (SELECT 1 FROM json_each(week.value, '$.decks') WHERE ${reserved('value')})
      OR EXISTS (SELECT 1 FROM json_each(week.value, '$.lessons') WHERE ${reserved('value')})
  ))
  AND NOT EXISTS (SELECT 1 FROM decks WHERE ${owned})
  AND NOT EXISTS (SELECT 1 FROM cards WHERE ${reserved('id', 'deck_id', 'import_id')})
  AND NOT EXISTS (SELECT 1 FROM questions WHERE ${reserved('track_id', 'id', 'domain', 'import_id')})
  AND NOT EXISTS (SELECT 1 FROM concepts WHERE ${reserved('id')})`

// One bound JSON array per table. EXCEPT compares the entire projection
// (including nulls, JSON text and timestamps). Unique keys + counts rule out extras.
export function projection(table, records) {
  const columns = Object.keys(records[0])
  const fields = columns.map(name => `value ->> '$.${name}'`)
  const expected = `SELECT ${fields} FROM json_each(?)`
  const actual = `FROM ${table} WHERE ${scopes[table]}`
  const count = `(SELECT count(*) ${actual})`
  const same = `NOT EXISTS (
    ${expected} EXCEPT SELECT ${columns} ${actual}
  )`
  return {
    table, size: records.length, empty: `${count} = 0`, data: JSON.stringify(records),
    matches: `${count} = ${records.length} AND ${same}`,
    inspect: `SELECT n, n = 0 AS vacant, n = ${records.length} AND ${same} AS ok
      FROM (SELECT count(*) AS n ${actual})`,
    insert: `INSERT INTO ${table} (${columns}) ${expected}`,
  }
}

// SQLite RAISE is trigger-only. CASE is lazy and malformed JSON aborts the
// statement (and thus the D1 batch) if a guard no longer holds.
export const guard = condition => `SELECT CASE WHEN (${condition}) THEN 1 ELSE json('conflict') END AS ok`

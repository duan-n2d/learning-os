import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'

const sha = bytes => createHash('sha256').update(bytes).digest('hex')
export const counts = { tracks: 1, chapters: 7, lessons: 21, articles: 22, content_concepts: 102 }
export const history = `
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
export async function snapshot(db) {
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

export function verifyDelta(before, after, expected, receipt, receiptTable) {
  assert.deepEqual(Object.keys(after), Object.keys(before))
  for (const [table, original] of Object.entries(before)) {
    const rows = after[table]
    assert.deepEqual(rows.slice(0, original.length), original, 'old row changed in ' + table)
    const added = rows.slice(original.length)
    if (table === receiptTable) {
      assert.deepEqual(added.map(r => r.hash), [sha(JSON.stringify(receipt))])
    } else {
      assert.equal(added.length, counts[table] ?? 0, table)
      assert.deepEqual(Object.fromEntries(added.map(r => [r.key, r.hash])), expected[table] ?? {}, table)
    }
  }
}

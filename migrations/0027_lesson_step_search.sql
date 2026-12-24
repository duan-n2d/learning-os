-- Derived from reviewed seed lessons. Progress, practice attempts and quiz data stay outside the index.
CREATE TABLE lesson_step_documents (
  id INTEGER PRIMARY KEY,
  lesson_id TEXT NOT NULL REFERENCES learn_lessons(id) ON DELETE CASCADE ON UPDATE CASCADE,
  step_index INTEGER NOT NULL,
  scope TEXT NOT NULL,
  lesson_title TEXT NOT NULL,
  step_title TEXT NOT NULL,
  body TEXT NOT NULL,
  UNIQUE(lesson_id, step_index)
);

CREATE VIRTUAL TABLE lesson_step_fts USING fts5(
  scope, lesson_title, step_title, body,
  content='lesson_step_documents', content_rowid='id',
  tokenize='unicode61 remove_diacritics 2'
);

CREATE TRIGGER lesson_step_document_insert AFTER INSERT ON lesson_step_documents BEGIN
  INSERT INTO lesson_step_fts(rowid, scope, lesson_title, step_title, body)
  VALUES (new.id, new.scope, new.lesson_title, new.step_title, new.body);
END;

CREATE TRIGGER lesson_step_document_delete AFTER DELETE ON lesson_step_documents BEGIN
  INSERT INTO lesson_step_fts(lesson_step_fts, rowid, scope, lesson_title, step_title, body)
  VALUES ('delete', old.id, old.scope, old.lesson_title, old.step_title, old.body);
END;

CREATE TRIGGER lesson_step_document_update AFTER UPDATE OF scope, lesson_title, step_title, body ON lesson_step_documents BEGIN
  INSERT INTO lesson_step_fts(lesson_step_fts, rowid, scope, lesson_title, step_title, body)
  VALUES ('delete', old.id, old.scope, old.lesson_title, old.step_title, old.body);
  INSERT INTO lesson_step_fts(rowid, scope, lesson_title, step_title, body)
  VALUES (new.id, new.scope, new.lesson_title, new.step_title, new.body);
END;

-- unicode61 folds diacritics, but Đ and ß require explicit mappings for unaccented searches.
CREATE VIEW lesson_step_input AS
SELECT
  l.id AS lesson_id,
  step.key AS step_index,
  l.track_id AS scope,
  replace(replace(replace(replace(l.title, 'đ', 'd'), 'Đ', 'D'), 'ß', 'ss'), 'ẞ', 'SS') AS lesson_title,
  replace(replace(replace(replace(step.value ->> '$.title', 'đ', 'd'), 'Đ', 'D'), 'ß', 'ss'), 'ẞ', 'SS') AS step_title,
  replace(replace(replace(replace(
    (step.value ->> '$.body') || char(10) || coalesce(step.value ->> '$.key', ''),
    'đ', 'd'), 'Đ', 'D'), 'ß', 'ss'), 'ẞ', 'SS') AS body
FROM learn_lessons l
CROSS JOIN json_each(CASE WHEN json_valid(l.data) THEN l.data ELSE '{}' END, '$.steps') step
WHERE l.source = 'seed'
  AND l.id = l.track_id || '/' || l.slug
  AND length(l.id) <= 160
  AND ((l.track_id = 'de' AND l.slug GLOB 'goethe-a1-[a-z0-9]*')
    OR (l.track_id = 'en' AND l.slug GLOB 'ielts-[a-z0-9]*'))
  AND l.slug NOT GLOB '*[^a-z0-9-]*'
  AND l.slug NOT GLOB '*--*' AND l.slug NOT GLOB '*-'
  AND typeof(step.key) = 'integer'
  AND json_type(CASE WHEN step.type = 'object' THEN step.value END, '$.title') = 'text'
  AND json_type(CASE WHEN step.type = 'object' THEN step.value END, '$.body') = 'text'
  AND trim(CASE WHEN step.type = 'object' THEN step.value ->> '$.body' END) <> '';

INSERT INTO lesson_step_documents(lesson_id, step_index, scope, lesson_title, step_title, body)
SELECT lesson_id, step_index, scope, lesson_title, step_title, body FROM lesson_step_input;

CREATE TRIGGER learn_lesson_index_insert AFTER INSERT ON learn_lessons BEGIN
  INSERT INTO lesson_step_documents(lesson_id, step_index, scope, lesson_title, step_title, body)
  SELECT lesson_id, step_index, scope, lesson_title, step_title, body
  FROM lesson_step_input WHERE lesson_id = new.id;
END;

CREATE TRIGGER learn_lesson_index_update AFTER UPDATE OF id, track_id, slug, title, data, source ON learn_lessons BEGIN
  DELETE FROM lesson_step_documents
  WHERE lesson_id = new.id AND NOT EXISTS (
    SELECT 1 FROM lesson_step_input input
    WHERE input.lesson_id = new.id AND input.step_index = lesson_step_documents.step_index
  );
  INSERT INTO lesson_step_documents(lesson_id, step_index, scope, lesson_title, step_title, body)
  SELECT lesson_id, step_index, scope, lesson_title, step_title, body
  FROM lesson_step_input WHERE lesson_id = new.id
  ON CONFLICT(lesson_id, step_index) DO UPDATE SET
    scope = excluded.scope, lesson_title = excluded.lesson_title, step_title = excluded.step_title, body = excluded.body
  WHERE lesson_step_documents.scope IS NOT excluded.scope
    OR lesson_step_documents.lesson_title IS NOT excluded.lesson_title
    OR lesson_step_documents.step_title IS NOT excluded.step_title
    OR lesson_step_documents.body IS NOT excluded.body;
END;

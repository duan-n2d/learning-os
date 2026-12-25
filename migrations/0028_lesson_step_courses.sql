-- Keep the FTS table and maintenance triggers from 0027. The derived
-- projection now carries a track token and an exam-level token.
DROP VIEW lesson_step_input;

CREATE VIEW lesson_step_input AS
WITH scoped_lessons AS (
  SELECT id, track_id, title, data,
    CASE
      WHEN track_id = 'de' AND slug GLOB 'goethe-a[12]-[a-z0-9]*' THEN substr(slug, 1, 9)
      WHEN track_id = 'en' AND slug GLOB 'ielts-[a-z0-9]*' THEN 'ielts'
      WHEN track_id = 'fr' AND slug GLOB 'delf-[ab][12]-[a-z0-9]*' THEN substr(slug, 1, 7)
      WHEN track_id = 'fr' AND slug = 'ecrire-message-delf-a2' THEN 'delf-a2'
      WHEN track_id = 'zh' AND slug GLOB 'hsk[1-9]-[a-z0-9]*' THEN substr(slug, 1, 4)
    END AS course
  FROM learn_lessons
  WHERE source = 'seed'
    AND id = track_id || '/' || slug
    AND length(id) <= 160
    AND slug NOT GLOB '*[^a-z0-9-]*'
    AND slug NOT GLOB '*--*' AND slug NOT GLOB '*-'
),
raw_steps AS (
  SELECT l.id AS lesson_id, step.key AS step_index, l.track_id, l.course,
    l.title AS lesson_title, step.value ->> '$.title' AS step_title,
    (step.value ->> '$.body') || char(10) || coalesce(step.value ->> '$.key', '') AS body
  FROM scoped_lessons l
  CROSS JOIN json_each(CASE WHEN json_valid(l.data) THEN l.data ELSE '{}' END, '$.steps') step
  WHERE l.course IS NOT NULL
    AND typeof(step.key) = 'integer'
    AND json_type(CASE WHEN step.type = 'object' THEN step.value END, '$.title') = 'text'
    AND json_type(CASE WHEN step.type = 'object' THEN step.value END, '$.body') = 'text'
    AND trim(CASE WHEN step.type = 'object' THEN step.value ->> '$.body' END) <> ''
)
SELECT s.lesson_id, s.step_index, s.track_id || ' ' || s.course AS scope,
  replace(replace(replace(replace(index_text.value ->> '$[0]', 'đ', 'd'), 'Đ', 'D'), 'ß', 'ss'), 'ẞ', 'SS') AS lesson_title,
  replace(replace(replace(replace(index_text.value ->> '$[1]', 'đ', 'd'), 'Đ', 'D'), 'ß', 'ss'), 'ẞ', 'SS') AS step_title,
  replace(replace(replace(replace(index_text.value ->> '$[2]', 'đ', 'd'), 'Đ', 'D'), 'ß', 'ss'), 'ẞ', 'SS') AS body
FROM raw_steps s
CROSS JOIN json_each(json_array(
  CASE WHEN s.track_id = 'zh' THEN (
    -- unicode61 treats continuous Han text as one token. Insert spaces so a
    -- quoted phrase can match inside a run. A private-use token prevents
    -- phrases from joining separate runs across punctuation. Keep BMP and
    -- supplementary ranges separate for D1's 50-byte GLOB pattern limit.
    WITH RECURSIVE scan(field, remaining, indexed_text, in_run) AS (
      SELECT key, value, '', 0
      FROM json_each(json_array(s.lesson_title, s.step_title, s.body))
      UNION ALL
      SELECT field, substr(remaining, 2),
        CASE WHEN substr(remaining, 1, 1) GLOB '[㐀-䶿一-鿿豈-﫿〇々]'
          OR substr(remaining, 1, 1) GLOB '[𠀀-𮹟丽-𯨟𰀀-𲎯]'
          THEN indexed_text || CASE WHEN in_run THEN ' ' ELSE ' ' || char(57344) || ' ' END || substr(remaining, 1, 1)
          ELSE indexed_text || CASE WHEN in_run THEN ' ' ELSE '' END || substr(remaining, 1, 1) END,
        substr(remaining, 1, 1) GLOB '[㐀-䶿一-鿿豈-﫿〇々]'
          OR substr(remaining, 1, 1) GLOB '[𠀀-𮹟丽-𯨟𰀀-𲎯]'
      FROM scan WHERE remaining <> ''
    )
    SELECT json_array(
      max(CASE WHEN field = 0 THEN indexed_text END),
      max(CASE WHEN field = 1 THEN indexed_text END),
      max(CASE WHEN field = 2 THEN indexed_text END)
    )
    FROM scan WHERE remaining = ''
  ) ELSE json_array(s.lesson_title, s.step_title, s.body) END
)) index_text;

INSERT INTO lesson_step_documents(lesson_id, step_index, scope, lesson_title, step_title, body)
SELECT lesson_id, step_index, scope, lesson_title, step_title, body
FROM lesson_step_input WHERE 1
ON CONFLICT(lesson_id, step_index) DO UPDATE SET
  scope = excluded.scope, lesson_title = excluded.lesson_title, step_title = excluded.step_title, body = excluded.body
WHERE lesson_step_documents.scope IS NOT excluded.scope
  OR lesson_step_documents.lesson_title IS NOT excluded.lesson_title
  OR lesson_step_documents.step_title IS NOT excluded.step_title
  OR lesson_step_documents.body IS NOT excluded.body;

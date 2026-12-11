CREATE TABLE IF NOT EXISTS practice_attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  lesson_id TEXT NOT NULL REFERENCES learn_lessons(id) ON DELETE CASCADE,
  response TEXT NOT NULL,
  reflection TEXT NOT NULL DEFAULT '',
  created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_practice_attempts_lesson ON practice_attempts(lesson_id, id DESC);

-- Learning path, focus sessions, notes, weekly reflection, goals (design direction A).

ALTER TABLE cards ADD COLUMN han_viet TEXT;

CREATE TABLE chapters (
  id        TEXT PRIMARY KEY,
  track_id  TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  position  INTEGER NOT NULL,
  title     TEXT NOT NULL
);
CREATE INDEX idx_chapters_track ON chapters(track_id, position);

CREATE TABLE lessons (
  id          TEXT PRIMARY KEY,
  chapter_id  TEXT NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  track_id    TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  position    INTEGER NOT NULL,
  title       TEXT NOT NULL,
  minutes     INTEGER NOT NULL DEFAULT 25,
  guide       TEXT NOT NULL DEFAULT '',   -- markdown: what to do + guiding questions
  resources   TEXT NOT NULL DEFAULT '[]', -- JSON [{title, url}]
  deck_id     TEXT,                       -- related deck (optional)
  domain      TEXT                        -- related exam domain (optional)
);
CREATE INDEX idx_lessons_chapter ON lessons(chapter_id, position);
CREATE INDEX idx_lessons_track ON lessons(track_id);

CREATE TABLE lesson_progress (
  lesson_id   TEXT PRIMARY KEY REFERENCES lessons(id) ON DELETE CASCADE,
  status      TEXT NOT NULL CHECK (status IN ('todo', 'learning', 'mastered')),
  started_at  INTEGER,
  mastered_at INTEGER,
  updated_at  INTEGER NOT NULL
);

CREATE TABLE focus_sessions (
  id           TEXT PRIMARY KEY,
  track_id     TEXT REFERENCES tracks(id) ON DELETE SET NULL,
  lesson_id    TEXT REFERENCES lessons(id) ON DELETE SET NULL,
  planned_min  INTEGER NOT NULL,
  extra_min    INTEGER NOT NULL DEFAULT 0,
  started_at   INTEGER NOT NULL,
  ended_at     INTEGER,
  ended_early  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_focus_started ON focus_sessions(started_at);

CREATE TABLE notes (
  id          TEXT PRIMARY KEY,
  track_id    TEXT REFERENCES tracks(id) ON DELETE SET NULL,
  lesson_id   TEXT REFERENCES lessons(id) ON DELETE SET NULL,
  session_id  TEXT REFERENCES focus_sessions(id) ON DELETE SET NULL,
  kind        TEXT NOT NULL DEFAULT 'long' CHECK (kind IN ('quick', 'long')),
  title       TEXT NOT NULL DEFAULT '',
  body        TEXT NOT NULL DEFAULT '',
  created_at  INTEGER NOT NULL,
  updated_at  INTEGER NOT NULL
);
CREATE INDEX idx_notes_updated ON notes(updated_at);
CREATE INDEX idx_notes_lesson ON notes(lesson_id);

CREATE TABLE weekly_reflections (
  week_start  TEXT PRIMARY KEY,          -- Monday, YYYY-MM-DD (learner's time zone)
  answers     TEXT NOT NULL DEFAULT '{}',-- JSON {fast, stuck, next}
  updated_at  INTEGER NOT NULL
);

CREATE TABLE goals (
  id          TEXT PRIMARY KEY,
  track_id    TEXT REFERENCES tracks(id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  target_date TEXT NOT NULL,             -- YYYY-MM-DD
  created_at  INTEGER NOT NULL
);

-- Seeded mistake decks follow the new naming rule.
UPDATE decks SET name = 'Câu làm sai (' || (SELECT name FROM tracks WHERE tracks.id = decks.track_id) || ')' WHERE source = 'mistake';

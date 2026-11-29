-- Step-by-step lessons (animated diagram + short explanation per step) and the learner's progress through them.
CREATE TABLE learn_lessons (
  id         TEXT PRIMARY KEY,              -- <track_id>/<slug>
  track_id   TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  slug       TEXT NOT NULL,
  chapter    TEXT NOT NULL,
  position   INTEGER NOT NULL DEFAULT 0,
  title      TEXT NOT NULL,
  level      TEXT,
  minutes    INTEGER NOT NULL DEFAULT 10,
  summary    TEXT NOT NULL DEFAULT '',
  steps      INTEGER NOT NULL DEFAULT 0,
  data       TEXT NOT NULL,                 -- JSON: learn[], diagram, steps[], check[]
  source     TEXT NOT NULL DEFAULT 'seed',
  created_at INTEGER NOT NULL
);
CREATE INDEX idx_learn_track ON learn_lessons(track_id, position);

CREATE TABLE learn_progress (
  lesson_id  TEXT PRIMARY KEY REFERENCES learn_lessons(id) ON DELETE CASCADE,
  step       INTEGER NOT NULL DEFAULT 0,    -- furthest step reached (0-based)
  done       INTEGER NOT NULL DEFAULT 0,
  checked    TEXT NOT NULL DEFAULT '[]',    -- JSON: indexes of the "you will learn" items ticked
  quiz_score INTEGER,
  updated_at INTEGER NOT NULL
);

-- learning-os schema. Times are epoch milliseconds (UTC).

CREATE TABLE tracks (
  id          TEXT PRIMARY KEY,
  kind        TEXT NOT NULL CHECK (kind IN ('language', 'tech', 'cert')),
  name        TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  lang        TEXT,                       -- TTS voice, e.g. en-US / fr-FR / zh-CN
  exam        TEXT,                       -- JSON blueprint: {title, questions, minutes, pass_pct, domains:[{id,name,weight}]}
  source      TEXT NOT NULL DEFAULT 'user',
  created_at  INTEGER NOT NULL
);

CREATE TABLE decks (
  id          TEXT PRIMARY KEY,
  track_id    TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  name        TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  source      TEXT NOT NULL DEFAULT 'user',
  created_at  INTEGER NOT NULL
);
CREATE INDEX idx_decks_track ON decks(track_id);

CREATE TABLE cards (
  id          TEXT PRIMARY KEY,
  deck_id     TEXT NOT NULL REFERENCES decks(id) ON DELETE CASCADE,
  front       TEXT NOT NULL,
  back        TEXT NOT NULL,
  reading     TEXT,                       -- IPA / pinyin
  example     TEXT,
  tags        TEXT NOT NULL DEFAULT '[]', -- JSON array
  position    INTEGER NOT NULL DEFAULT 0, -- order new cards are introduced
  source      TEXT NOT NULL DEFAULT 'user', -- seed | ai | user | mistake
  suspended   INTEGER NOT NULL DEFAULT 0,
  created_at  INTEGER NOT NULL
);
CREATE INDEX idx_cards_deck ON cards(deck_id, position);

-- FSRS state; a card without a row here is "new".
CREATE TABLE card_state (
  card_id     TEXT PRIMARY KEY REFERENCES cards(id) ON DELETE CASCADE,
  due         INTEGER NOT NULL,
  state       INTEGER NOT NULL,           -- 0 new, 1 learning, 2 review, 3 relearning
  reps        INTEGER NOT NULL DEFAULT 0,
  lapses      INTEGER NOT NULL DEFAULT 0,
  fsrs        TEXT NOT NULL,              -- full ts-fsrs card JSON
  updated_at  INTEGER NOT NULL
);
CREATE INDEX idx_card_state_due ON card_state(due);

CREATE TABLE review_log (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  card_id      TEXT NOT NULL REFERENCES cards(id) ON DELETE CASCADE,
  rating       INTEGER NOT NULL,          -- 1 again, 2 hard, 3 good, 4 easy
  prev_state   INTEGER NOT NULL,
  next_due     INTEGER NOT NULL,
  duration_ms  INTEGER,
  revlog       TEXT NOT NULL,             -- ts-fsrs revlog JSON (for future parameter optimisation)
  reviewed_at  INTEGER NOT NULL
);
CREATE INDEX idx_review_log_time ON review_log(reviewed_at);
CREATE INDEX idx_review_log_card ON review_log(card_id);

CREATE TABLE questions (
  id          TEXT PRIMARY KEY,
  track_id    TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  domain      TEXT NOT NULL,
  type        TEXT NOT NULL CHECK (type IN ('single', 'multi', 'text', 'essay')),
  stem        TEXT NOT NULL,
  options     TEXT,                       -- JSON array (single/multi)
  answer      TEXT NOT NULL,              -- JSON: int | int[] | string[] | rubric string
  explanation TEXT NOT NULL DEFAULT '',
  difficulty  INTEGER NOT NULL DEFAULT 2,
  source      TEXT NOT NULL DEFAULT 'user', -- seed | ai | user
  active      INTEGER NOT NULL DEFAULT 1,
  created_at  INTEGER NOT NULL
);
CREATE INDEX idx_questions_track ON questions(track_id, domain);

CREATE TABLE exams (
  id            TEXT PRIMARY KEY,
  track_id      TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  mode          TEXT NOT NULL CHECK (mode IN ('short', 'long')),
  title         TEXT NOT NULL,
  question_ids  TEXT NOT NULL,            -- JSON array, in display order
  time_limit_s  INTEGER,                  -- null = untimed
  pass_pct      INTEGER NOT NULL DEFAULT 70,
  started_at    INTEGER NOT NULL,
  submitted_at  INTEGER,
  score         REAL,
  max_score     REAL,
  result        TEXT                      -- JSON: {pct, passed, domains:[{id,name,score,max}]}
);
CREATE INDEX idx_exams_track ON exams(track_id, started_at);

CREATE TABLE exam_answers (
  exam_id     TEXT NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
  question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  response    TEXT,                       -- JSON
  flagged     INTEGER NOT NULL DEFAULT 0,
  correct     INTEGER,                    -- 1/0, null = not graded
  score       REAL,                       -- 0..1
  feedback    TEXT,
  answered_at INTEGER,
  PRIMARY KEY (exam_id, question_id)
);
CREATE INDEX idx_exam_answers_q ON exam_answers(question_id, answered_at);

CREATE TABLE ai_log (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  task        TEXT NOT NULL,
  provider    TEXT NOT NULL,
  model       TEXT NOT NULL,
  ok          INTEGER NOT NULL,
  ms          INTEGER NOT NULL,
  error       TEXT,
  created_at  INTEGER NOT NULL
);
CREATE INDEX idx_ai_log_time ON ai_log(created_at);

CREATE TABLE settings (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

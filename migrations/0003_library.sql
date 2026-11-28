-- Reading library (articles) and uploaded content batches.

-- One row per uploaded file or paste, so a whole batch can be removed again.
CREATE TABLE imports (
  id         TEXT PRIMARY KEY,
  filename   TEXT NOT NULL,
  kind       TEXT NOT NULL CHECK (kind IN ('cards', 'questions', 'article')),
  format     TEXT NOT NULL,                 -- csv | tsv | json | yaml | md | txt | paste
  size       INTEGER NOT NULL DEFAULT 0,    -- bytes of the original text
  counts     TEXT NOT NULL DEFAULT '{}',    -- JSON {added, skipped, ...}
  created_at INTEGER NOT NULL
);

CREATE TABLE articles (
  id         TEXT PRIMARY KEY,              -- <track_id>/<slug>
  track_id   TEXT NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
  slug       TEXT NOT NULL,
  title      TEXT NOT NULL,
  summary    TEXT NOT NULL DEFAULT '',
  category   TEXT NOT NULL DEFAULT '',
  level      TEXT,
  minutes    INTEGER,
  position   INTEGER NOT NULL DEFAULT 0,
  tags       TEXT NOT NULL DEFAULT '[]',    -- JSON array
  body       TEXT NOT NULL,                 -- Markdown
  source     TEXT NOT NULL DEFAULT 'seed' CHECK (source IN ('seed', 'upload', 'user')),
  import_id  TEXT REFERENCES imports(id) ON DELETE SET NULL,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX idx_articles_track ON articles(track_id, category, position);

CREATE TABLE article_progress (
  article_id TEXT PRIMARY KEY REFERENCES articles(id) ON DELETE CASCADE,
  read_at    INTEGER NOT NULL
);

ALTER TABLE cards ADD COLUMN import_id TEXT;
ALTER TABLE questions ADD COLUMN import_id TEXT;
CREATE INDEX idx_cards_import ON cards(import_id);
CREATE INDEX idx_questions_import ON questions(import_id);

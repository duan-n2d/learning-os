-- Personal sources are independent of seed content. Only current chunks are searchable.
CREATE TABLE knowledge_sources (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  url TEXT,
  track_id TEXT REFERENCES tracks(id) ON DELETE SET NULL,
  revision INTEGER NOT NULL CHECK (revision > 0),
  content_hash TEXT NOT NULL UNIQUE,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX idx_knowledge_updated ON knowledge_sources(updated_at DESC, id);
CREATE TABLE knowledge_revisions (
  source_id TEXT NOT NULL REFERENCES knowledge_sources(id) ON DELETE CASCADE,
  revision INTEGER NOT NULL,
  title TEXT NOT NULL,
  url TEXT,
  track_id TEXT,
  body TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  created_at INTEGER NOT NULL,
  PRIMARY KEY (source_id, revision)
);
CREATE TABLE knowledge_chunks (
  id INTEGER PRIMARY KEY,
  source_id TEXT NOT NULL REFERENCES knowledge_sources(id) ON DELETE CASCADE,
  revision INTEGER NOT NULL,
  position INTEGER NOT NULL,
  title TEXT NOT NULL,
  body TEXT NOT NULL,
  UNIQUE(source_id, position)
);
CREATE VIRTUAL TABLE knowledge_fts USING fts5(title, body, content='knowledge_chunks', content_rowid='id', tokenize='unicode61 remove_diacritics 2');
CREATE TRIGGER knowledge_chunk_insert AFTER INSERT ON knowledge_chunks BEGIN
  INSERT INTO knowledge_fts(rowid, title, body) VALUES(new.id, new.title, new.body);
END;
CREATE TRIGGER knowledge_chunk_delete AFTER DELETE ON knowledge_chunks BEGIN
  INSERT INTO knowledge_fts(knowledge_fts, rowid, title, body) VALUES('delete', old.id, old.title, old.body);
END;
CREATE TRIGGER knowledge_chunk_update AFTER UPDATE ON knowledge_chunks BEGIN
  INSERT INTO knowledge_fts(knowledge_fts, rowid, title, body) VALUES('delete', old.id, old.title, old.body);
  INSERT INTO knowledge_fts(rowid, title, body) VALUES(new.id, new.title, new.body);
END;
CREATE TABLE brain_runs (
  id TEXT PRIMARY KEY,
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  sources TEXT NOT NULL,
  trace TEXT NOT NULL,
  provider TEXT NOT NULL,
  mode TEXT NOT NULL CHECK(mode IN ('local', 'cloud')),
  stopped_by_limit INTEGER NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE INDEX idx_brain_runs_created ON brain_runs(created_at DESC, id);

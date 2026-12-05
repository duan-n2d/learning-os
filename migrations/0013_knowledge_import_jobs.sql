CREATE TABLE knowledge_import_jobs (
  id TEXT PRIMARY KEY,
  url TEXT NOT NULL,
  final_url TEXT,
  track_id TEXT REFERENCES tracks(id) ON DELETE SET NULL,
  status TEXT NOT NULL CHECK(status IN ('queued','fetching','review','saved','failed')),
  title TEXT NOT NULL DEFAULT '',
  body TEXT NOT NULL DEFAULT '',
  error TEXT,
  attempts INTEGER NOT NULL DEFAULT 0,
  lease_token TEXT,
  lease_until INTEGER NOT NULL DEFAULT 0,
  source_id TEXT REFERENCES knowledge_sources(id) ON DELETE SET NULL,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX idx_knowledge_import_work ON knowledge_import_jobs(status,lease_until,updated_at);
CREATE INDEX idx_knowledge_import_recent ON knowledge_import_jobs(created_at DESC,id DESC);
CREATE UNIQUE INDEX idx_knowledge_import_active_url ON knowledge_import_jobs(url)
  WHERE status IN ('queued','fetching','review');

-- No foreign key to sources: deletion cleanup must survive deletion of the source.
CREATE TABLE knowledge_vector_jobs (
  source_id TEXT PRIMARY KEY,
  generation INTEGER NOT NULL DEFAULT 1,
  state TEXT NOT NULL CHECK(state IN ('queued','indexing','ready','failed')),
  lease_token TEXT,
  lease_until INTEGER NOT NULL DEFAULT 0,
  failures INTEGER NOT NULL DEFAULT 0,
  next_attempt_at INTEGER NOT NULL DEFAULT 0,
  indexed_revision INTEGER NOT NULL DEFAULT 0,
  visible_revision INTEGER NOT NULL DEFAULT 0,
  probe_vector TEXT,
  updated_at INTEGER NOT NULL
);
CREATE INDEX idx_knowledge_vector_work ON knowledge_vector_jobs(state,next_attempt_at,lease_until);
CREATE TABLE knowledge_vector_ids (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL,
  revision INTEGER NOT NULL,
  position INTEGER NOT NULL,
  retired_at INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_knowledge_vector_ids_source ON knowledge_vector_ids(source_id,revision);

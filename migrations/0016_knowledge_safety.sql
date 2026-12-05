-- Only approved current saves carry a signed, content-bound review receipt.
CREATE TABLE knowledge_safety (
  source_id TEXT NOT NULL,
  revision INTEGER NOT NULL,
  policy TEXT NOT NULL,
  provider TEXT NOT NULL,
  mode TEXT NOT NULL,
  assessed_at INTEGER NOT NULL,
  PRIMARY KEY(source_id,revision),
  FOREIGN KEY(source_id,revision) REFERENCES knowledge_revisions(source_id,revision) ON DELETE CASCADE
);

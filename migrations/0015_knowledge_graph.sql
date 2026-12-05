-- Approved links are versioned evidence; edits never inherit old AI assertions.
CREATE TABLE concept_name_keys (
  normalized_name TEXT PRIMARY KEY,
  concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE
);
CREATE TRIGGER reject_conflicting_concept_name BEFORE INSERT ON concept_name_keys
WHEN EXISTS(SELECT 1 FROM concept_name_keys WHERE normalized_name=NEW.normalized_name AND concept_id!=NEW.concept_id)
BEGIN SELECT RAISE(ABORT,'concept alias conflict'); END;
CREATE TABLE knowledge_link_proposals (
  source_id TEXT NOT NULL,
  revision INTEGER NOT NULL,
  state TEXT NOT NULL CHECK(state IN ('analyzing','ready','approved','rejected','failed')),
  data TEXT NOT NULL DEFAULT '{}',
  mode TEXT NOT NULL CHECK(mode IN ('cloud','local')),
  provider TEXT NOT NULL DEFAULT '',
  error TEXT,
  lease TEXT NOT NULL,
  updated_at INTEGER NOT NULL,
  PRIMARY KEY(source_id, revision),
  FOREIGN KEY(source_id,revision) REFERENCES knowledge_revisions(source_id,revision) ON DELETE CASCADE
);
CREATE TABLE knowledge_concept_links (
  source_id TEXT NOT NULL,
  revision INTEGER NOT NULL,
  concept_id TEXT NOT NULL REFERENCES concepts(id),
  role TEXT NOT NULL CHECK(role IN ('explains','practices','assesses','related')),
  position INTEGER NOT NULL,
  quote TEXT NOT NULL,
  provider TEXT NOT NULL,
  approved_at INTEGER NOT NULL,
  PRIMARY KEY(source_id,revision,concept_id),
  FOREIGN KEY(source_id,revision) REFERENCES knowledge_revisions(source_id,revision) ON DELETE CASCADE
);
CREATE INDEX idx_knowledge_concept ON knowledge_concept_links(concept_id, source_id, revision);
CREATE TABLE knowledge_concept_edges (
  source_id TEXT NOT NULL,
  revision INTEGER NOT NULL,
  from_id TEXT NOT NULL REFERENCES concepts(id),
  to_id TEXT NOT NULL REFERENCES concepts(id),
  type TEXT NOT NULL CHECK(type IN ('prerequisite','related')),
  PRIMARY KEY(source_id,revision,from_id,to_id,type),
  FOREIGN KEY(source_id,revision) REFERENCES knowledge_revisions(source_id,revision) ON DELETE CASCADE
);
CREATE INDEX idx_knowledge_edges_from ON knowledge_concept_edges(from_id, to_id);
ALTER TABLE brain_runs ADD COLUMN learning_sources TEXT NOT NULL DEFAULT '[]';

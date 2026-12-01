-- Shared concept graph. Content remains owned by its track; this layer only
-- records stable concepts, their relationships and where each concept appears.
CREATE TABLE concepts (
  id         TEXT PRIMARY KEY,
  title      TEXT NOT NULL,
  kind       TEXT NOT NULL DEFAULT 'concept',
  summary    TEXT NOT NULL DEFAULT '',
  aliases    TEXT NOT NULL DEFAULT '[]',
  source     TEXT NOT NULL DEFAULT 'seed',
  created_at INTEGER NOT NULL
);

CREATE TABLE concept_edges (
  from_id    TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  to_id      TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  type       TEXT NOT NULL CHECK (type IN ('prerequisite', 'related', 'specializes', 'applies', 'assesses', 'practices')),
  position   INTEGER NOT NULL DEFAULT 0,
  source     TEXT NOT NULL DEFAULT 'seed',
  PRIMARY KEY (from_id, to_id, type)
);
CREATE INDEX idx_concept_edges_to ON concept_edges(to_id, type);

CREATE TABLE content_concepts (
  content_type TEXT NOT NULL,
  content_id   TEXT NOT NULL,
  concept_id   TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
  role         TEXT NOT NULL DEFAULT 'related',
  source       TEXT NOT NULL DEFAULT 'seed',
  PRIMARY KEY (content_type, content_id, concept_id)
);
CREATE INDEX idx_content_concepts_concept ON content_concepts(concept_id, content_type);
CREATE INDEX idx_content_concepts_content ON content_concepts(content_type, content_id);

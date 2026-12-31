-- Operator-only, outside Wrangler's automatic migrations. Apply once before admission.
CREATE TABLE roadmap_release_receipt (
  track_id TEXT PRIMARY KEY NOT NULL CHECK (track_id = 'data-ai-roadmap'),
  version INTEGER NOT NULL,
  revision TEXT NOT NULL,
  predecessor TEXT NOT NULL,
  source_sha256 TEXT NOT NULL,
  manifest_sha256 TEXT NOT NULL,
  signer_sha256 TEXT NOT NULL,
  backup_sha256 TEXT NOT NULL
);

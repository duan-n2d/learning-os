-- Lightweight single-user chat budget. Buckets are retained briefly and cleaned by the API.
CREATE TABLE chat_rate_limits (
  bucket      TEXT PRIMARY KEY,
  requests    INTEGER NOT NULL DEFAULT 0,
  updated_at  INTEGER NOT NULL
);

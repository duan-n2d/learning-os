CREATE TABLE chat_feedback (
  message_id INTEGER PRIMARY KEY REFERENCES chat_messages(id) ON DELETE CASCADE,
  rating     TEXT NOT NULL CHECK (rating IN ('up', 'down')),
  reason     TEXT,
  created_at INTEGER NOT NULL
);

ALTER TABLE chat_threads ADD COLUMN summary TEXT NOT NULL DEFAULT '';
ALTER TABLE chat_threads ADD COLUMN summary_updated_at INTEGER;

CREATE INDEX idx_chat_messages_created ON chat_messages(created_at);

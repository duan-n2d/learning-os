-- AI chat bubble: conversations and their messages (history is kept until deleted).
CREATE TABLE chat_threads (
  id         TEXT PRIMARY KEY,
  title      TEXT NOT NULL DEFAULT 'Cuộc trò chuyện mới',
  track_id   TEXT REFERENCES tracks(id) ON DELETE SET NULL,
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX idx_chat_threads_updated ON chat_threads(updated_at);

CREATE TABLE chat_messages (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  thread_id  TEXT NOT NULL REFERENCES chat_threads(id) ON DELETE CASCADE,
  role       TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
  content    TEXT NOT NULL,
  created_at INTEGER NOT NULL
);
CREATE INDEX idx_chat_messages_thread ON chat_messages(thread_id, id);

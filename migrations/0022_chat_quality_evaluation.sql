-- One assistant INSERT records attribution; feedback consent shares its existing write.
ALTER TABLE chat_messages ADD COLUMN provider TEXT;
ALTER TABLE chat_messages ADD COLUMN model TEXT;
ALTER TABLE chat_messages ADD COLUMN prompt_version TEXT;
ALTER TABLE chat_messages ADD COLUMN latency_ms INTEGER;
ALTER TABLE chat_feedback ADD COLUMN eval_consent INTEGER NOT NULL DEFAULT 0 CHECK (eval_consent IN (0, 1));

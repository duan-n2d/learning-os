-- Private immutable question versions for new unscoped exams.
-- Existing rows remain NULL; scope_json retains its existing scoped-only meaning.
ALTER TABLE exams ADD COLUMN question_snapshot_json TEXT;

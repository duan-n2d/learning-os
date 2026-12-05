-- Existing exams keep NULL and their original behavior. New scoped exams persist
-- their exact reviewed scope and question versions alongside the selected IDs.
ALTER TABLE exams ADD COLUMN scope_json TEXT;

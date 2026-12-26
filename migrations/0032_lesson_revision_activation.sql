-- Draft one-hop material revision activation. No content is activated by this migration.
CREATE TABLE lesson_revision_activation (
 old_id TEXT PRIMARY KEY REFERENCES learn_lessons(id) ON DELETE RESTRICT ON UPDATE RESTRICT,
 new_id TEXT NOT NULL UNIQUE REFERENCES learn_lessons(id) ON DELETE RESTRICT ON UPDATE RESTRICT DEFERRABLE INITIALLY DEFERRED,
 new_slug TEXT NOT NULL,
 old_data TEXT NOT NULL,
 new_data TEXT NOT NULL,
 new_steps INTEGER NOT NULL CHECK(new_steps > 0),
 activated_at INTEGER NOT NULL,
 CHECK(old_id <> new_id)
);
CREATE TRIGGER lesson_activation_validate BEFORE INSERT ON lesson_revision_activation BEGIN
 SELECT CASE WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id=NEW.old_id AND new_id=NEW.new_id AND new_slug=NEW.new_slug AND old_data=NEW.old_data AND new_data=NEW.new_data AND new_steps=NEW.new_steps AND activated_at=NEW.activated_at) THEN RAISE(IGNORE) END;
 SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM learn_lessons l WHERE l.id=NEW.old_id AND l.source='seed' AND l.data=NEW.old_data AND NEW.new_id=l.track_id||'/'||NEW.new_slug AND NEW.new_slug<>l.slug)
 OR EXISTS(SELECT 1 FROM learn_lessons WHERE id=NEW.new_id)
 OR EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(NEW.old_id,NEW.new_id) OR new_id IN(NEW.old_id,NEW.new_id))
 OR NEW.old_data=NEW.new_data OR NOT json_valid(NEW.new_data)
 OR json_array_length(NEW.new_data,'$.steps') IS NOT NEW.new_steps
 THEN RAISE(ABORT,'invalid lesson revision receipt') END;
END;
CREATE TRIGGER lesson_activation_apply AFTER INSERT ON lesson_revision_activation BEGIN
 INSERT INTO learn_lessons(id,track_id,slug,chapter,position,title,level,minutes,summary,steps,data,source,created_at)
 SELECT NEW.new_id,track_id,NEW.new_slug,chapter,position,title,level,minutes,summary,NEW.new_steps,NEW.new_data,source,NEW.activated_at FROM learn_lessons WHERE id=NEW.old_id;
 -- Indexed receipt must be present and exactly match the generated projection.
 SELECT CASE WHEN (SELECT count(*) FROM lesson_step_input WHERE lesson_id=NEW.new_id)<>NEW.new_steps
 OR (SELECT count(*) FROM lesson_step_documents WHERE lesson_id=NEW.new_id)<>NEW.new_steps
 OR EXISTS(SELECT step_index,scope,lesson_title,step_title,body FROM lesson_step_input WHERE lesson_id=NEW.new_id EXCEPT SELECT step_index,scope,lesson_title,step_title,body FROM lesson_step_documents WHERE lesson_id=NEW.new_id)
 OR EXISTS(SELECT step_index,scope,lesson_title,step_title,body FROM lesson_step_documents WHERE lesson_id=NEW.new_id EXCEPT SELECT step_index,scope,lesson_title,step_title,body FROM lesson_step_input WHERE lesson_id=NEW.new_id)
 THEN RAISE(ABORT,'missing lesson search receipt') END;
 DELETE FROM lesson_step_documents WHERE lesson_id=NEW.old_id;
END;
CREATE TRIGGER lesson_activation_no_update BEFORE UPDATE ON lesson_revision_activation BEGIN SELECT RAISE(ABORT,'immutable lesson receipt'); END;
CREATE TRIGGER lesson_activation_no_delete BEFORE DELETE ON lesson_revision_activation BEGIN SELECT RAISE(ABORT,'immutable lesson receipt'); END;
CREATE TRIGGER lesson_identity_no_replace BEFORE INSERT ON learn_lessons
 WHEN EXISTS(SELECT 1 FROM learn_lessons WHERE id=NEW.id) AND EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id=NEW.id OR new_id=NEW.id)
 BEGIN SELECT RAISE(ABORT,'protected lesson identity'); END;
CREATE TRIGGER lesson_identity_no_update BEFORE UPDATE ON learn_lessons
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(OLD.id,NEW.id) OR new_id IN(OLD.id,NEW.id))
 BEGIN SELECT RAISE(ABORT,'protected lesson identity'); END;
CREATE TRIGGER lesson_identity_no_delete BEFORE DELETE ON learn_lessons
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id=OLD.id OR new_id=OLD.id)
 BEGIN SELECT RAISE(ABORT,'protected lesson identity'); END;
CREATE TRIGGER archived_learn_progress_insert BEFORE INSERT ON learn_progress
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(NEW.lesson_id))
 BEGIN SELECT RAISE(ABORT,'archived lesson is read-only'); END;
CREATE TRIGGER archived_learn_progress_update BEFORE UPDATE ON learn_progress
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(OLD.lesson_id,NEW.lesson_id))
 BEGIN SELECT RAISE(ABORT,'archived lesson is read-only'); END;
CREATE TRIGGER archived_learn_progress_delete BEFORE DELETE ON learn_progress
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(OLD.lesson_id))
 BEGIN SELECT RAISE(ABORT,'archived lesson is read-only'); END;
-- SQLite REPLACE can bypass implicit DELETE triggers with recursive_triggers OFF.
-- Defend the existing archived attempt's globally unique integer PK as well.
CREATE TRIGGER archived_practice_attempts_insert BEFORE INSERT ON practice_attempts
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(NEW.lesson_id))
 OR EXISTS(SELECT 1 FROM practice_attempts p JOIN lesson_revision_activation a ON a.old_id=p.lesson_id WHERE p.id=NEW.id)
 BEGIN SELECT RAISE(ABORT,'archived lesson is read-only'); END;
CREATE TRIGGER archived_practice_attempts_update BEFORE UPDATE ON practice_attempts
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(OLD.lesson_id,NEW.lesson_id))
 OR EXISTS(SELECT 1 FROM practice_attempts p JOIN lesson_revision_activation a ON a.old_id=p.lesson_id WHERE p.id=NEW.id)
 BEGIN SELECT RAISE(ABORT,'archived lesson is read-only'); END;
CREATE TRIGGER archived_practice_attempts_delete BEFORE DELETE ON practice_attempts
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(OLD.lesson_id))
 BEGIN SELECT RAISE(ABORT,'archived lesson is read-only'); END;
CREATE TRIGGER archived_lesson_index_insert BEFORE INSERT ON lesson_step_documents
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id=NEW.lesson_id)
 BEGIN SELECT RAISE(ABORT,'archived lesson index'); END;
CREATE TRIGGER archived_lesson_index_update BEFORE UPDATE ON lesson_step_documents
 WHEN EXISTS(SELECT 1 FROM lesson_revision_activation WHERE old_id IN(OLD.lesson_id,NEW.lesson_id))
 BEGIN SELECT RAISE(ABORT,'archived lesson index'); END;


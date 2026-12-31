-- Dormant prototype: no card is activated by applying this schema.
-- A single INSERT is the activation transaction; no external stage is exposed.
CREATE TABLE card_revision_activation (
  predecessor_id TEXT PRIMARY KEY REFERENCES cards(id) ON DELETE RESTRICT,
  replacement_id TEXT NOT NULL UNIQUE REFERENCES cards(id) ON DELETE RESTRICT,
  deck_id TEXT NOT NULL REFERENCES decks(id) ON DELETE RESTRICT,
  track_id TEXT NOT NULL REFERENCES tracks(id) ON DELETE RESTRICT,
  predecessor_payload TEXT NOT NULL,
  replacement_payload TEXT NOT NULL,
  activated_at INTEGER NOT NULL
);
-- Payload is a canonical JSON array [front,back,reading,han_viet,example,tags,position,extra].
CREATE TRIGGER card_revision_activate BEFORE INSERT ON card_revision_activation BEGIN
  SELECT CASE WHEN EXISTS(
    SELECT 1 FROM card_revision_activation a
    WHERE a.predecessor_id=NEW.predecessor_id AND a.replacement_id=NEW.replacement_id
      AND a.deck_id=NEW.deck_id AND a.track_id=NEW.track_id AND a.predecessor_payload=NEW.predecessor_payload
      AND a.replacement_payload=NEW.replacement_payload AND a.activated_at=NEW.activated_at
      AND EXISTS (SELECT 1 FROM decks d JOIN tracks t ON t.id=d.track_id
        WHERE d.id=a.deck_id AND t.id=a.track_id AND d.source='seed' AND t.source='seed')
  ) THEN RAISE(IGNORE) END;
  SELECT CASE WHEN NEW.predecessor_id=NEW.replacement_id
    OR length(NEW.replacement_id)!=18 OR substr(NEW.replacement_id,1,2)!='s_'
    OR substr(NEW.replacement_id,3) GLOB '*[^0-9a-f]*'
    OR EXISTS(SELECT 1 FROM card_revision_activation a WHERE
      a.predecessor_id IN (NEW.predecessor_id,NEW.replacement_id)
      OR a.replacement_id IN (NEW.predecessor_id,NEW.replacement_id))
    OR EXISTS(SELECT 1 FROM cards WHERE id=NEW.replacement_id)
    OR NOT EXISTS(SELECT 1 FROM cards c JOIN decks d ON d.id=c.deck_id JOIN tracks t ON t.id=d.track_id
      WHERE c.id=NEW.predecessor_id AND c.deck_id=NEW.deck_id AND c.source='seed'
        AND d.source='seed' AND t.source='seed' AND t.id=NEW.track_id AND c.suspended=0 AND c.import_id IS NULL
        AND json_array(c.front,c.back,c.reading,c.han_viet,c.example,c.tags,c.position,c.extra)=NEW.predecessor_payload)
    THEN RAISE(ABORT,'invalid card revision identity or predecessor') END;
  SELECT CASE WHEN json_valid(NEW.replacement_payload)!=1 THEN RAISE(ABORT,'invalid card revision payload') END;
  SELECT CASE WHEN json_type(NEW.replacement_payload)!='array' OR json_array_length(NEW.replacement_payload)!=8
    OR json_type(NEW.replacement_payload,'$[0]')!='text' OR trim(json_extract(NEW.replacement_payload,'$[0]'))=''
    OR json_type(NEW.replacement_payload,'$[1]')!='text' OR trim(json_extract(NEW.replacement_payload,'$[1]'))=''
    OR json_type(NEW.replacement_payload,'$[2]') NOT IN ('text','null')
    OR json_type(NEW.replacement_payload,'$[3]') NOT IN ('text','null')
    OR json_type(NEW.replacement_payload,'$[4]') NOT IN ('text','null')
    OR json_type(NEW.replacement_payload,'$[5]')!='text'
    OR json_type(NEW.replacement_payload,'$[6]')!='integer'
    OR json_type(NEW.replacement_payload,'$[7]') NOT IN ('text','null')
    OR NEW.replacement_payload=NEW.predecessor_payload
    THEN RAISE(ABORT,'invalid card revision payload') END;
  UPDATE cards SET suspended=1 WHERE id=NEW.predecessor_id;
  INSERT INTO cards(id,deck_id,front,back,reading,han_viet,example,tags,position,source,created_at,extra)
    VALUES(NEW.replacement_id,NEW.deck_id,json_extract(NEW.replacement_payload,'$[0]'),json_extract(NEW.replacement_payload,'$[1]'),
      json_extract(NEW.replacement_payload,'$[2]'),json_extract(NEW.replacement_payload,'$[3]'),json_extract(NEW.replacement_payload,'$[4]'),
      json_extract(NEW.replacement_payload,'$[5]'),json_extract(NEW.replacement_payload,'$[6]'),'seed',NEW.activated_at,json_extract(NEW.replacement_payload,'$[7]'));
END;
CREATE TRIGGER card_revision_record_update BEFORE UPDATE ON card_revision_activation BEGIN SELECT RAISE(ABORT,'immutable card revision'); END;
CREATE TRIGGER card_revision_record_delete BEFORE DELETE ON card_revision_activation BEGIN SELECT RAISE(ABORT,'immutable card revision'); END;
CREATE TRIGGER card_revision_cards_insert BEFORE INSERT ON cards
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE NEW.id IN (a.predecessor_id,a.replacement_id))
BEGIN SELECT RAISE(ABORT,'immutable card revision payload'); END;
CREATE TRIGGER card_revision_cards_update BEFORE UPDATE ON cards
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE OLD.id IN (a.predecessor_id,a.replacement_id) OR NEW.id IN (a.predecessor_id,a.replacement_id))
BEGIN SELECT RAISE(ABORT,'immutable card revision payload'); END;
CREATE TRIGGER card_revision_cards_delete BEFORE DELETE ON cards
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE OLD.id IN (a.predecessor_id,a.replacement_id))
BEGIN SELECT RAISE(ABORT,'immutable card revision payload'); END;
CREATE TRIGGER card_revision_card_state_insert BEFORE INSERT ON card_state
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE NEW.card_id=a.predecessor_id)
BEGIN SELECT RAISE(ABORT,'immutable card revision history'); END;
CREATE TRIGGER card_revision_card_state_update BEFORE UPDATE ON card_state
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE OLD.card_id=a.predecessor_id OR NEW.card_id=a.predecessor_id)
BEGIN SELECT RAISE(ABORT,'immutable card revision history'); END;
CREATE TRIGGER card_revision_card_state_delete BEFORE DELETE ON card_state
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE OLD.card_id=a.predecessor_id)
BEGIN SELECT RAISE(ABORT,'immutable card revision history'); END;
CREATE TRIGGER card_revision_review_log_insert BEFORE INSERT ON review_log
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE NEW.card_id=a.predecessor_id OR EXISTS (SELECT 1 FROM review_log r WHERE r.id=NEW.id AND r.card_id=a.predecessor_id))
BEGIN SELECT RAISE(ABORT,'immutable card revision history'); END;
CREATE TRIGGER card_revision_review_log_update BEFORE UPDATE ON review_log
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE OLD.card_id=a.predecessor_id OR NEW.card_id=a.predecessor_id OR EXISTS (SELECT 1 FROM review_log r WHERE r.id=NEW.id AND r.card_id=a.predecessor_id))
BEGIN SELECT RAISE(ABORT,'immutable card revision history'); END;
CREATE TRIGGER card_revision_review_log_delete BEFORE DELETE ON review_log
WHEN EXISTS (SELECT 1 FROM card_revision_activation a WHERE OLD.card_id=a.predecessor_id)
BEGIN SELECT RAISE(ABORT,'immutable card revision history'); END;

-- Only ownership, not display metadata, is frozen; an empty ledger affects no parent.
CREATE TRIGGER card_revision_deck_owner_update BEFORE UPDATE ON decks
WHEN EXISTS(SELECT 1 FROM card_revision_activation a WHERE a.deck_id=OLD.id)
  AND (NEW.id IS NOT OLD.id OR NEW.source IS NOT OLD.source OR NEW.track_id IS NOT OLD.track_id)
BEGIN SELECT RAISE(ABORT,'immutable card revision parent ownership'); END;
CREATE TRIGGER card_revision_track_owner_update BEFORE UPDATE ON tracks
WHEN EXISTS(SELECT 1 FROM card_revision_activation a WHERE a.track_id=OLD.id)
  AND (NEW.id IS NOT OLD.id OR NEW.source IS NOT OLD.source)
BEGIN SELECT RAISE(ABORT,'immutable card revision parent ownership'); END;

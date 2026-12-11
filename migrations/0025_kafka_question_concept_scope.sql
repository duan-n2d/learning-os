-- The old file-level tags attached CDC and exactly-once to every Kafka question.
-- The seed now restores only question-level tags where the question tests that concept.
DELETE FROM content_concepts
WHERE content_type = 'question'
  AND concept_id IN ('data/cdc', 'data/exactly-once')
  AND content_id IN (SELECT id FROM questions WHERE track_id = 'kafka' AND source = 'seed');

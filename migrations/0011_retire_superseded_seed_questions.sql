-- Approved replacements: data-eng (3), en (1), fr (2).
-- Retain the old IDs and answers for historical and in-progress exams.
-- New exams select active=1; seed upserts do not reactivate existing rows.
UPDATE questions SET active = 0
WHERE source = 'seed' AND (
  (track_id = 'data-eng' AND id IN (
    's_184a641070aef44e', -- processing -> s_504058715f96baa3
    's_f9de5e3726495bd7', -- processing -> s_9812de753995c78b
    's_55abd31e763fd733'  -- storage-formats -> s_91a3c5bb236419f0
  )) OR
  (track_id = 'en' AND id = 's_6cc84391f1dce750') OR -- -> s_1bbabd25217010db
  (track_id = 'fr' AND id IN (
    's_def6a87658329657', -- vocabulary -> s_7fb0ebcbe524d004
    's_e1bd9001e0db6787'  -- comprehension -> s_7b94c1dda3bd240f
  ))
);

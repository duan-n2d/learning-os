-- The 30-day plan of a track (targets, can-do outcomes, weekly schedule); the learner's start date lives in settings (month_start:<track>).
CREATE TABLE track_plans (
  track_id TEXT PRIMARY KEY REFERENCES tracks(id) ON DELETE CASCADE,
  data     TEXT NOT NULL
);

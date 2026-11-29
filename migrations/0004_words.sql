-- Optional rich word data (collocations, synonyms, word family...) as JSON; filled by seed files or by the AI on demand.
ALTER TABLE cards ADD COLUMN extra TEXT;

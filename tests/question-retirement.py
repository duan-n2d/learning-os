"""Exercise the retirement migration against the real schema, without a D1 connection."""
from pathlib import Path
import json
import sqlite3
import unittest

ROOT = Path(__file__).resolve().parents[1]
MIGRATION = ROOT / 'migrations/0011_retire_superseded_seed_questions.sql'
REPLACEMENTS = [
    ('data-eng', 's_184a641070aef44e', 's_504058715f96baa3'),
    ('data-eng', 's_f9de5e3726495bd7', 's_9812de753995c78b'),
    ('data-eng', 's_55abd31e763fd733', 's_91a3c5bb236419f0'),
    ('en', 's_6cc84391f1dce750', 's_1bbabd25217010db'),
    ('fr', 's_def6a87658329657', 's_7fb0ebcbe524d004'),
    ('fr', 's_e1bd9001e0db6787', 's_7b94c1dda3bd240f'),
]


class RetirementTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('PRAGMA foreign_keys=ON')
        for path in sorted((ROOT / 'migrations').glob('*.sql')):
            if path < MIGRATION:
                self.db.executescript(path.read_text(encoding='utf-8-sig'))
        for track in ('data-eng', 'en', 'fr', 'other'):
            self.db.execute('INSERT INTO tracks(id,kind,name,created_at) VALUES(?,?,?,0)',
                            (track, 'tech', track))

    def question(self, track, qid, source='seed'):
        self.db.execute('''INSERT INTO questions
            (id,track_id,domain,type,stem,answer,source,created_at)
            VALUES(?,?, 'test','single',?, '0',?,0)''', (qid, track, qid, source))

    def migrate(self):
        self.db.executescript(MIGRATION.read_text(encoding='utf-8'))

    def test_retire_without_erasing_history_or_in_progress_questions(self):
        for index, (track, old, new) in enumerate(REPLACEMENTS):
            self.question(track, old)
            self.question(track, new)
            self.db.execute('''INSERT INTO exams(id,track_id,mode,title,question_ids,started_at)
                VALUES(?,?,'short','existing exam',?,0)''', (str(index), track, json.dumps([old])))
            self.db.execute('''INSERT INTO exam_answers(exam_id,question_id,response,score)
                VALUES(?,?,'0',1)''', (str(index), old))
        self.question('data-eng', 'unrelated')
        before = list(self.db.execute('SELECT * FROM exam_answers ORDER BY exam_id'))
        exams = list(self.db.execute('SELECT * FROM exams ORDER BY id'))
        self.migrate()
        self.migrate()  # A repeated application must be harmless.
        self.assertEqual(before, list(self.db.execute('SELECT * FROM exam_answers ORDER BY exam_id')))
        self.assertEqual(exams, list(self.db.execute('SELECT * FROM exams ORDER BY id')))
        for track, old, new in REPLACEMENTS:
            self.assertEqual((0,), self.db.execute('SELECT active FROM questions WHERE id=?', (old,)).fetchone())
            self.assertEqual((1,), self.db.execute('SELECT active FROM questions WHERE id=?', (new,)).fetchone())
            pool = {r[0] for r in self.db.execute('SELECT id FROM questions WHERE track_id=? AND active=1', (track,))}
            self.assertNotIn(old, pool)
            self.assertIn(new, pool)
            # Historical lookup by ID must still find the old row.
            self.assertEqual((old,), self.db.execute('SELECT stem FROM questions WHERE id=?', (old,)).fetchone())
        self.assertEqual((1,), self.db.execute("SELECT active FROM questions WHERE id='unrelated'").fetchone())
        self.assertEqual([], list(self.db.execute('PRAGMA foreign_key_check')))

    def test_does_not_retire_user_questions_or_other_tracks(self):
        for index, (track, old, _) in enumerate(REPLACEMENTS):
            self.question(track if index % 2 else 'other', old, 'user' if index % 2 else 'seed')
        self.migrate()
        self.assertEqual([(1,)] * 6, list(self.db.execute('SELECT active FROM questions')))


if __name__ == '__main__':
    unittest.main()

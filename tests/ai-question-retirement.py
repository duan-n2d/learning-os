"""Exercise the approved AI question retirement migration with preserved history."""
from pathlib import Path
import json
import sqlite3
import unittest

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / 'migrations'
MIGRATION = MIGRATIONS / '0019_retire_superseded_ai_eng_questions.sql'
RECORD = ROOT / 'content/tracks/ai-eng/practice/runtime-evidence/question-id-migration-2026-12-07/migration.json'
REPLACEMENTS = json.loads(RECORD.read_text(encoding='utf-8'))['old_to_new']


class AiQuestionRetirementTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('PRAGMA foreign_keys=ON')
        for path in sorted(MIGRATIONS.glob('*.sql')):
            if path < MIGRATION:
                self.db.executescript(path.read_text(encoding='utf-8-sig'))
        self.db.execute("INSERT INTO tracks(id,kind,name,created_at) VALUES('ai-eng','tech','AI Engineering',0)")

    def insert_question(self, qid, source='seed'):
        self.db.execute('''INSERT INTO questions
            (id,track_id,domain,type,stem,answer,source,created_at)
            VALUES(?,'ai-eng','fixture','single',?,'0',?,0)''', (qid, qid, source))

    def test_retire_old_ids_and_keep_exam_history(self):
        for row in REPLACEMENTS:
            self.insert_question(row['old_id'])
            self.insert_question(row['new_id'])
        self.insert_question('user-owned-question', source='user')
        self.db.execute('''INSERT INTO exams(id,track_id,mode,title,question_ids,started_at)
            VALUES('existing','ai-eng','short','Existing exam',?,0)''',
            (json.dumps([r['old_id'] for r in REPLACEMENTS]),))
        for row in REPLACEMENTS:
            self.db.execute('''INSERT INTO exam_answers(exam_id,question_id,response,score)
                VALUES('existing',?,'0',1)''', (row['old_id'],))
        answers_before = list(self.db.execute('SELECT * FROM exam_answers ORDER BY question_id'))
        exam_before = list(self.db.execute('SELECT * FROM exams'))

        self.db.executescript(MIGRATION.read_text(encoding='utf-8'))
        self.db.executescript(MIGRATION.read_text(encoding='utf-8'))

        self.assertEqual(109, len(REPLACEMENTS))
        self.assertEqual(answers_before, list(self.db.execute('SELECT * FROM exam_answers ORDER BY question_id')))
        self.assertEqual(exam_before, list(self.db.execute('SELECT * FROM exams')))
        for row in REPLACEMENTS:
            self.assertEqual((0,), self.db.execute('SELECT active FROM questions WHERE id=?', (row['old_id'],)).fetchone())
            self.assertEqual((1,), self.db.execute('SELECT active FROM questions WHERE id=?', (row['new_id'],)).fetchone())
            self.assertIsNotNone(self.db.execute('SELECT stem FROM questions WHERE id=?', (row['old_id'],)).fetchone())
        self.assertEqual((1,), self.db.execute("SELECT active FROM questions WHERE id='user-owned-question'").fetchone())
        self.assertEqual([], list(self.db.execute('PRAGMA foreign_key_check')))


if __name__ == '__main__':
    unittest.main()

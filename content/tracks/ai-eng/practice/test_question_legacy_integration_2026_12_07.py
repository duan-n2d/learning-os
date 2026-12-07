"""Check that published AI questions are reconciled with source and scope."""
from pathlib import Path
import hashlib
import json
import sqlite3
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[4]
TRACK = ROOT / 'content/tracks/ai-eng'
MIGRATION = ROOT / 'migrations/0020_reconcile_legacy_ai_eng_questions.sql'
OLD_IDS = ('s_c1b705873e287cc0', 's_88393603a7914a11')
CANONICAL_IDS = ('s_f7f40f53f9d3d3af', 's_3307b3f9cf01b9c5')
GRAPH_ID = 's_be07254ebceba6d4'
GRAPH_STEM = 'Trong GraphRAG của Microsoft, bước nào tốn nhiều lệnh gọi LLM nhất khi index và là lý do chi phí cao?'


def question_id(domain, stem):
    value = '\0'.join(('ai-eng', domain, stem.strip())).encode('utf-8')
    return 's_' + hashlib.sha1(value).hexdigest()[:16]


class LegacyQuestionIntegrationTest(unittest.TestCase):
    def test_source_and_scope_reconcile_all_three_questions(self):
        bank = yaml.safe_load((TRACK / 'questions/graph.yaml').read_text(encoding='utf-8'))
        question = next(q for q in bank['questions'] if q['stem'] == GRAPH_STEM)
        self.assertEqual(GRAPH_ID, question_id(bank['domain'], question['stem']))

        catalog = json.loads((ROOT / 'content/assessments/scopes.json').read_text(encoding='utf-8'))
        ai_scopes = [s for s in catalog['scopes'] if s['track_id'] == 'ai-eng']
        optional = next(s for s in ai_scopes if s['id'] == 'ai-eng:graph-optional-checkpoint')
        self.assertTrue(any(q['id'] == GRAPH_ID for q in optional['questions']))
        self.assertFalse(any(q['id'] == GRAPH_ID for s in ai_scopes if not s['optional'] for q in s['questions']))
        self.assertEqual(10, optional['targets']['graph'])

    def test_duplicate_ids_retire_without_changing_exam_history(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('PRAGMA foreign_keys=ON')
        for path in sorted((ROOT / 'migrations').glob('*.sql')):
            if path.name >= MIGRATION.name:
                continue
            db.executescript(path.read_text(encoding='utf-8-sig'))
        db.execute("INSERT OR IGNORE INTO tracks(id,kind,name,created_at) VALUES('ai-eng','tech','AI Engineering',0)")

        for qid in (*OLD_IDS, *CANONICAL_IDS, GRAPH_ID):
            db.execute('''INSERT INTO questions
                (id,track_id,domain,type,stem,answer,source,created_at,active)
                VALUES(?,'ai-eng','fixture','single',?,'0','seed',0,1)''', (qid, qid))
        exam_ids = json.dumps([*OLD_IDS, GRAPH_ID])
        db.execute('''INSERT INTO exams(id,track_id,mode,title,question_ids,started_at)
            VALUES('legacy','ai-eng','short','Legacy attempt',?,0)''', (exam_ids,))
        for qid in (*OLD_IDS, GRAPH_ID):
            db.execute("INSERT INTO exam_answers(exam_id,question_id,response,score) VALUES('legacy',?,'0',1)", (qid,))
        exams_before = list(db.execute('SELECT * FROM exams ORDER BY id'))
        answers_before = list(db.execute('SELECT * FROM exam_answers ORDER BY question_id'))

        sql = MIGRATION.read_text(encoding='utf-8-sig')
        db.executescript(sql)
        db.executescript(sql)

        for qid in OLD_IDS:
            self.assertEqual((0,), db.execute('SELECT active FROM questions WHERE id=?', (qid,)).fetchone())
        for qid in (*CANONICAL_IDS, GRAPH_ID):
            self.assertEqual((1,), db.execute('SELECT active FROM questions WHERE id=?', (qid,)).fetchone())
        self.assertEqual(exams_before, list(db.execute('SELECT * FROM exams ORDER BY id')))
        self.assertEqual(answers_before, list(db.execute('SELECT * FROM exam_answers ORDER BY question_id')))
        self.assertEqual([], list(db.execute('PRAGMA foreign_key_check')))


if __name__ == '__main__':
    unittest.main()

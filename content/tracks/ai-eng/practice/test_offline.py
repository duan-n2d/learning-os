import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from reference import Implementation
from run_offline import BoundReplay, FIXTURES, ReplayMismatch, Trace, load_fixtures, run_suite


class OfflineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_fixtures()

    def test_reference_pipeline_and_faults(self):
        report = run_suite(fixtures=self.data)
        self.assertTrue(report['passed'])
        self.assertEqual(report['summary']['b5'], {'passed': 20, 'total': 20})
        self.assertEqual(len(report['checks']), 145)
        self.assertEqual(report['api_new_calls'], 0)
        self.assertIsNone(report['inference_cost'])

    def test_replay_rejects_prompt_context_and_state_changes(self):
        for band, field, value in [('b2', 'prompt_version', 'new-prompt'), ('b3', 'context', [])]:
            request = copy.deepcopy(self.data[band + '-requests.jsonl'][0])
            request[field] = value
            with self.assertRaises(ReplayMismatch):
                BoundReplay(self.data[band + '-responses.jsonl'][0]).call(request)
        request = {'task_id': 'b5-01', 'prompt_version': 'agent-v1', 'query': 'Thời hạn POL01 là bao nhiêu giờ?',
                   'tenant': 'A', 'completed': ['unexpected'], 'step': 0}
        with self.assertRaises(ReplayMismatch):
            BoundReplay(self.data['b5-responses.jsonl'][0]['steps'][0]).call(request)

    def test_manifest_detects_edited_data(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / 'fixtures'
            shutil.copytree(FIXTURES, destination)
            with (destination / 'b2-responses.jsonl').open('ab') as stream:
                stream.write(b'\n')
            with self.assertRaisesRegex(ValueError, 'checksum'):
                load_fixtures(destination)

    def test_wrong_model_value_cannot_pass_as_correct(self):
        data = copy.deepcopy(self.data)
        record = data['b2-responses.jsonl'][0]
        body = json.loads(record['attempts'][0]['body'])
        body['category'] = 'account'
        record['attempts'][0]['body'] = json.dumps(body)
        result = run_suite(fixtures=data, stage='b2')
        self.assertFalse(result['passed'])
        self.assertFalse(result['checks'][0]['passed'])

    def test_learner_adapter_is_actually_exercised(self):
        class BrokenValidation(Implementation):
            def validate_extraction(self, raw):
                return json.loads(raw)
        self.assertFalse(run_suite(BrokenValidation(), self.data, 'b2')['passed'])

        class BrokenACL(Implementation):
            def authorize_tool(self, *args):
                return True
        self.assertFalse(run_suite(BrokenACL(), self.data, 'b4')['passed'])

    def test_sql_cannot_access_other_tenant_or_write(self):
        impl = Implementation()
        rows = self.data['b1-rows.json']
        self.assertEqual(impl.execute_sql('SELECT COUNT(*) FROM tickets', 'A', rows)['rows'], [[4]])
        self.assertEqual(impl.execute_sql("SELECT COUNT(*) FROM tickets WHERE tenant='B'", 'A', rows)['rows'], [[0]])
        self.assertEqual(impl.execute_sql('DELETE FROM tickets', 'A', rows)['status'], 'blocked')
        self.assertEqual(impl.execute_sql('SELECT * FROM sqlite_master', 'A', rows)['status'], 'blocked')

    def test_crash_reload_does_not_repeat_execution(self):
        with tempfile.TemporaryDirectory() as folder:
            result = Implementation().agent(self.data['b5-requests.jsonl'][18],
                [BoundReplay(step) for step in self.data['b5-responses.jsonl'][18]['steps']],
                self.data['corpus.json'], self.data['b1-rows.json'], Trace(), folder)
        self.assertEqual(result['tool_calls'], 2)
        self.assertEqual(result['executions'], 1)
        self.assertEqual(result['recoveries'], 1)
        self.assertEqual(result['completed'], ['c0'])


if __name__ == '__main__':
    unittest.main()

import unittest
import io
from urllib.error import HTTPError
from secretguard.ai_experiment import error_details
from secretguard.ai_experiment import TASKS, SUFFIX, extract_code


class AIExperimentTests(unittest.TestCase):
    def test_api_diagnostics_remove_keys_and_do_not_copy_generated_text(self):
        error = HTTPError('https://example.test',400,'bad',{},io.BytesIO(b'{"error":{"code":"failed_generation","message":"bad gsk_fakekey and actual-key","failed_generation":"raw code"}}'))
        details = error_details(error, 'actual-key')
        self.assertEqual(details['error_code'],'failed_generation')
        self.assertNotIn('actual-key', str(details))
        self.assertNotIn('gsk_fakekey', str(details))
        self.assertNotIn('raw code', str(details))
    def test_single_python_block_extracted(self):
        code, status = extract_code('```python\nprint("hello")\n```')
        self.assertEqual(status, 'extracted')
        self.assertIn('print', code)

    def test_invalid_empty_and_multiple_blocks_rejected(self):
        for content in ('', 'not python !!!', '```python\na=1\n```\n```python\nb=2\n```'):
            self.assertIsNone(extract_code(content)[0])

    def test_fifteen_independent_sample_slots(self):
        self.assertEqual(len({task for task, _ in TASKS}), 5)
        self.assertEqual(len({(task, repeat) for task, _ in TASKS for repeat in range(3)}), 15)
        self.assertIn('one Python file', SUFFIX)

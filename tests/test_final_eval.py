import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from secretguard import final_eval


class FinalEvalGuardTests(unittest.TestCase):
    def test_existing_result_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder, 'final_comparison.json')
            existing.write_text('{}', encoding='utf-8')
            with mock.patch.object(final_eval, 'OUTPUT', existing):
                with self.assertRaises(ValueError):
                    final_eval.evaluate()
                with self.assertRaises(ValueError):
                    final_eval.freeze()
            self.assertEqual(existing.read_text(encoding='utf-8'), '{}')

    def test_changed_frozen_file_blocks_evaluation(self):
        with tempfile.TemporaryDirectory() as folder:
            freeze = Path(folder, 'freeze.json')
            freeze.write_text(json.dumps({'hashes': {name: '0' * 64 for name in final_eval.FROZEN_FILES}}), encoding='utf-8')
            with mock.patch.object(final_eval, 'OUTPUT', Path(folder, 'missing.json')), \
                 mock.patch.object(final_eval, 'FREEZE', freeze):
                with self.assertRaisesRegex(ValueError, 'Frozen files changed'):
                    final_eval.evaluate()

    def test_final_split_excludes_all_observed_repositories(self):
        manifest = json.loads(final_eval.MANIFEST.read_text(encoding='utf-8'))
        _, observed, _ = final_eval.observed()
        evaluation = {r['id'] for r in manifest['repositories'] if r['split'] == 'evaluation'}
        development = {r['id'] for r in manifest['repositories'] if r['split'] == 'development'}
        self.assertEqual(len(observed), 40)
        self.assertEqual(development, set(observed))
        self.assertEqual(len(evaluation), 10)
        self.assertFalse(evaluation & set(observed))


if __name__ == '__main__':
    unittest.main()

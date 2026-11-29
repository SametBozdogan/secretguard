import json
from pathlib import Path
import tempfile
import unittest
from secretguard.scanner import scan_directory
from secretguard.ui_support import check_target, csv_bytes, finding_rows


class UISupportTests(unittest.TestCase):
    def test_export_masks_values_and_neutralizes_formula_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path/'=sample.py').write_text('password="FakeOnlyPassword42!"')
            report = scan_directory(path).to_dict()
            rows = finding_rows(report)
            self.assertNotIn('FakeOnlyPassword42!', json.dumps(rows))
            self.assertNotIn(b'FakeOnlyPassword42!', csv_bytes(rows))
            self.assertIn("'=sample.py", csv_bytes(rows).decode('utf-8-sig'))

    def test_reserved_evaluation_ancestor_and_child_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project/'experiments').mkdir()
            (project/'experiments/creddata_manifest.json').write_text(json.dumps({'repositories':[{'id':'testrepo','split':'evaluation'}]}))
            reserved = project/'data/external/CredData/data/testrepo'
            (reserved/'child').mkdir(parents=True)
            for path in (project, reserved, reserved/'child'):
                with self.assertRaises(ValueError):check_target(str(path), project)
            (project/'demo').mkdir()
            self.assertEqual(check_target('demo',project), (project/'demo').resolve())

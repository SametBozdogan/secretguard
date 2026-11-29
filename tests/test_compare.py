from pathlib import Path
import tempfile
import unittest

from secretguard.compare import normalize_report


class ComparisonTests(unittest.TestCase):
    def test_gitleaks_multiline_and_raw_values_removed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = [{"File": "./data/a.pem", "StartLine": 2, "EndLine": 4, "RuleID": "private-key", "Secret": "FakeSensitiveValue", "Match": "FakeSourceLine"}]
            finding, = normalize_report("gitleaks", report, root, {"data/a.pem": 5})
            self.assertEqual((finding["line"], finding["end_line"]), (2, 4))
            self.assertNotIn("FakeSensitiveValue", repr(finding))
            self.assertNotIn("FakeSourceLine", repr(finding))

    def test_detect_secrets_discards_value_hash(self):
        report = {"results": {"data/a.py": [{"line_number": 2, "type": "Secret Keyword", "hashed_secret": "discard-me"}]}}
        result = normalize_report("detect-secrets", report, Path("."), {"data/a.py": 3})
        self.assertNotIn("discard-me", repr(result))
        self.assertEqual(result[0]["end_line"], 2)

    def test_outside_manifest_or_invalid_line_fails(self):
        for path, first, last in (("../a", 1, 1), ("data/a", 0, 1), ("data/a", 1, 4), ("data/a", 3, 1)):
            report = [{"File": path, "StartLine": first, "EndLine": last, "RuleID": "rule"}]
            with self.assertRaises(ValueError):
                normalize_report("gitleaks", report, Path("."), {"data/a": 3})

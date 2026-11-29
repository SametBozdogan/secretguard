import json
from pathlib import Path
import tempfile
import unittest

from secretguard.scanner import MAX_BYTES, entropy, finding_lines, scan_directory, scan_text


class ScannerTests(unittest.TestCase):
    def test_entropy_known_values(self):
        self.assertEqual(entropy(""), 0)
        self.assertEqual(entropy("aaaa"), 0)
        self.assertEqual(entropy("abcd"), 2)

    def test_masking_and_position(self):
        raw = "LocalFakePassword42!"
        line = f'password = "{raw}"'
        finding, = scan_text(line)
        self.assertEqual(finding.column, line.index(raw) + 1)
        self.assertEqual(finding.end_column - finding.column, len(raw))
        self.assertNotIn(raw, json.dumps(finding.to_dict()))
        self.assertNotIn(raw, repr(finding))

    def test_placeholder_filter_only_in_filtered_mode(self):
        text = 'password = "<YOUR_PASSWORD>"'
        self.assertEqual(len(scan_text(text, mode="regex")), 1)
        self.assertEqual(len(scan_text(text, mode="regex_entropy")), 1)
        self.assertEqual(scan_text(text, mode="filtered"), [])

    def test_entropy_adds_non_keyword_candidate(self):
        text = 'value = "aB3dE6gH9jK2mN5pQ8sT1vW4yZ7"'
        self.assertEqual(scan_text(text, mode="regex"), [])
        self.assertEqual(len(scan_text(text, mode="regex_entropy")), 1)

    def test_environment_access_is_not_literal(self):
        self.assertEqual(scan_text('password = os.getenv("DB_PASSWORD")'), [])

    def test_no_duplicate_for_same_span(self):
        text = 'api_key = "aB3dE6gH9jK2mN5pQ8sT1vW4yZ7"'
        finding, = scan_text(text, mode="regex_entropy")
        self.assertEqual(finding.methods, ("assignment", "entropy"))

    def test_json_key_and_provider_token(self):
        self.assertEqual(len(scan_text('{"api_key": "LocalFakeValue42!"}')), 1)
        self.assertEqual(len(scan_text('AKIA' + 'Z' * 16)), 1)

    def test_files_safety_and_test_directory_inclusion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tests").mkdir()
            (root / "tests" / "sample.py").write_text('password="FakeButSuspicious42!"', encoding="utf-8")
            (root / "binary.bin").write_bytes(b"\0password='fake'")
            (root / "large.txt").write_bytes(b"a" * (MAX_BYTES + 1))
            (root / ".git").mkdir()
            (root / ".git" / "ignored").write_text('password="ignored"')
            result = scan_directory(root)
            self.assertEqual(result.scanned_files, 1)
            self.assertEqual(result.findings[0].path, "tests/sample.py")
            self.assertEqual(len(result.skipped), 2)

    def test_invalid_mode_and_path(self):
        with self.assertRaises(ValueError):
            scan_text("", mode="invalid")
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                scan_directory(Path(directory) / "absent")

    def test_unquoted_config_but_not_python_expression(self):
        for path in ("settings.yml", ".env", ".env.local", "settings.ini"):
            finding, = scan_text('DB_PASSWORD=FakeLocalPassword42!', path)
            self.assertIn("config_assignment", finding.methods)
        self.assertEqual(scan_text('password=some_variable', "app.py"), [])
        self.assertEqual(scan_text('password=${DB_PASSWORD}', ".env"), [])

    def test_escaped_quote_keeps_full_span(self):
        text = r'''password = "Fake\"Password42!"'''
        finding, = scan_text(text, "app.py")
        self.assertEqual(text[finding.column-1:finding.end_column-1], r'Fake\"Password42!')

    def test_url_password_and_masking(self):
        finding, = scan_text('db="postgres://alice:FakeLocal42!@localhost/db"', "app.py", "regex")
        self.assertEqual(finding.methods, ("url_password",))
        self.assertNotIn("FakeLocal42!", json.dumps(finding.to_dict()))

    def test_private_key_spans_all_lines_and_public_key_is_excluded(self):
        text = "intro\n-----BEGIN PRIVATE KEY-----\nU3ludGhldGlj\n-----END PRIVATE KEY-----\n"
        finding, = scan_text(text)
        self.assertEqual(list(finding_lines(finding)), [2, 3, 4])
        self.assertEqual(scan_text(text.replace('PRIVATE', 'PUBLIC')), [])
        self.assertEqual(scan_text(text.replace('END PRIVATE', 'END RSA PRIVATE')), [])

    def test_context_filter_suppresses_entropy_noise(self):
        text = 'asset = "aB3dE6gH9jK2mN5pQ8sT1vW4yZ7"'
        self.assertEqual(len(scan_text(text, mode="regex_entropy")), 1)
        self.assertEqual(scan_text(text, mode="filtered"), [])
        text = 'send_token("aB3dE6gH9jK2mN5pQ8sT1vW4yZ7")'
        self.assertEqual(len(scan_text(text, mode="filtered")), 1)

    def test_generic_key_requires_token_like_value(self):
        self.assertEqual(scan_text('{"key": "username"}', "data.json"), [])
        text = '{"key": "aB3dE6gH9jK2mN5pQ8sT"}'
        self.assertEqual(len(scan_text(text, "data.json")), 1)
        self.assertEqual(scan_text(text, "data.json", "regex"), [])
        self.assertEqual(len(scan_text(text, "data.json", "regex_entropy")), 1)


if __name__ == "__main__":
    unittest.main()

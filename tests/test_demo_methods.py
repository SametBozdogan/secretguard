"""Fixed expectations for the live demo folders, so the presentation cannot drift silently."""
import json
import unittest
from pathlib import Path

from secretguard.scanner import scan_directory

ROOT = Path(__file__).resolve().parents[1] / 'examples'


def found(folder, mode):
    result = scan_directory(ROOT / folder, mode)
    return sorted((f.path, f.line) for f in result.findings), result


class DemoTests(unittest.TestCase):
    def test_original_demo(self):
        lines, result = found('demo', 'filtered')
        self.assertEqual(lines, [('sample.py', 2)])
        self.assertEqual(result.skipped, [])

    def test_empty_demo_reports_skipped_binary(self):
        for mode in ['regex', 'regex_entropy', 'filtered']:
            lines, result = found('demo_empty', mode)
            self.assertEqual(lines, [])
            self.assertEqual(result.scanned_files, 1)
            self.assertEqual(result.skipped, [{'path': 'logo.bin', 'reason': 'binary_or_unsupported_encoding'}])

    def test_method_demo_shows_three_modes(self):
        real = [('client.js', 2), ('config.yml', 3), ('vectors.txt', 3)]
        regex, _ = found('demo_methods', 'regex')
        entropy, _ = found('demo_methods', 'regex_entropy')
        filtered, result = found('demo_methods', 'filtered')
        self.assertEqual(len(regex), 8)
        self.assertEqual(sorted(set(entropy) - set(regex)), [('client.js', 4)])
        self.assertEqual(filtered, real)
        self.assertEqual(result.scanned_files, 4)
        # Exports carry masked values only.
        exported = json.dumps(result.to_dict())
        for raw in ['SyntheticDemoPass-77', 'Demo-Only-Pass-9', '3f9a1c7e5b2d8f40a6c1e9b7d3f5a2c8']:
            self.assertNotIn(raw, exported)


if __name__ == '__main__':
    unittest.main()

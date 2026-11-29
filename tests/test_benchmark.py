from pathlib import Path
import tempfile
import unittest

from secretguard.benchmark import dataset_path, line_labels, score


class BenchmarkTests(unittest.TestCase):
    def test_line_scoring_deduplicates_and_excludes_ambiguous(self):
        rows = [
            {"FilePath": "a", "LineStart": "1", "LineEnd": "2", "GroundTruth": "T"},
            {"FilePath": "a", "LineStart": "1", "LineEnd": "1", "GroundTruth": "T"},
            {"FilePath": "a", "LineStart": "3", "LineEnd": "3", "GroundTruth": "F"},
            {"FilePath": "a", "LineStart": "4", "LineEnd": "4", "GroundTruth": "X"},
            {"FilePath": "a", "LineStart": "5", "LineEnd": "5", "GroundTruth": "T"},
            {"FilePath": "a", "LineStart": "5", "LineEnd": "5", "GroundTruth": "F"},
        ]
        result = score(line_labels(rows), {("a", 1), ("a", 3), ("a", 4), ("a", 5), ("a", 6)})
        self.assertEqual((result["tp"], result["fp"], result["fn"]), (1, 1, 1))
        self.assertEqual(result["precision_labeled"], .5)
        self.assertEqual(result["recall_labeled"], .5)
        self.assertEqual(result["f1_labeled"], .5)
        self.assertEqual(result["conflicting_lines"], 1)
        self.assertEqual(result["x_predicted_lines"], 1)
        self.assertEqual(result["unlabeled_predicted_lines"], 1)

    def test_undefined_metrics_are_null(self):
        result = score({}, set())
        self.assertIsNone(result["precision_labeled"])
        self.assertIsNone(result["recall_labeled"])
        self.assertIsNone(result["f1_labeled"])

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            for path in ("../outside", "/absolute", "data/../../outside", "data\\outside"):
                with self.assertRaises(ValueError):
                    dataset_path(Path(directory), path)


if __name__ == "__main__":
    unittest.main()

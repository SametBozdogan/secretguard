import unittest
from secretguard.supplement import views


def row(start, end, label='T', category='PEM Private Key'):
    return {'FilePath': 'a', 'LineStart': str(start), 'LineEnd': str(end),
            'GroundTruth': label, 'Category': category}


class SupplementTests(unittest.TestCase):
    def test_header_and_full_block_get_equal_credit(self):
        rows = [row(1, 20), row(21, 21, 'F', 'Password')]
        header = views(rows, {('a', 1), ('a', 21)})
        full = views(rows, {('a', n) for n in range(1, 22)})
        self.assertEqual(header, full)
        self.assertEqual(header['pem_blocks']['tp'], 1)
        self.assertEqual(header['non_pem_lines']['fp'], 1)

    def test_duplicates_conflicts_and_unlabeled(self):
        result = views([row(1, 3), row(1, 3), row(5, 7), row(6, 6, 'F', 'Other')], {('a', 1), ('a', 6), ('a', 10)})
        self.assertEqual(result['pem_annotation_blocks'], 2)
        self.assertEqual(result['pem_blocks']['tp'], 1)
        self.assertEqual(result['pem_blocks']['conflicting_lines'], 1)
        self.assertEqual(result['non_pem_lines']['unlabeled_predicted_lines'], 1)

    def test_missing_block_and_overlap_rejection(self):
        self.assertEqual(views([row(1, 3)], set())['pem_blocks']['fn'], 1)
        with self.assertRaises(ValueError):
            views([row(1, 3), row(3, 5)], set())

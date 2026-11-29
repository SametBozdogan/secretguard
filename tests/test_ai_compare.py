import unittest
from secretguard.ai_compare import summarize


class AICoverageTests(unittest.TestCase):
    def test_overlap_and_unannotated_are_not_false_positives(self):
        review={'samples':[{'id':'a','annotations':[
            {'start_line':1,'end_line':1,'category':'hardcoded_candidate'},
            {'start_line':2,'end_line':2,'category':'placeholder'},
            {'start_line':2,'end_line':2,'category':'external_secret_reference'}]}]}
        result=summarize(review,{('a.py',1),('a.py',2),('a.py',3)})
        self.assertEqual(result['hardcoded_sample_coverage']['detected_samples'],1)
        self.assertEqual(result['placeholder']['detected_lines'],1)
        self.assertEqual(result['external_secret_reference']['detected_lines'],1)
        self.assertEqual(result['other_predicted_lines'],1)

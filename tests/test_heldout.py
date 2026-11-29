import csv
from pathlib import Path
import tempfile
import unittest
from secretguard.benchmark import digest, evaluate_development


class HeldoutSplitTests(unittest.TestCase):
    def test_only_selected_split_is_scored(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'meta').mkdir()
            repos=[]
            for repo,split,label in [('a','development','F'),('b','evaluation','T')]:
                code=root/f'{repo}.py';code.write_text('password="FakeLiteral42!"')
                meta=root/'meta'/f'{repo}.csv'
                with meta.open('w',newline='') as stream:
                    writer=csv.DictWriter(stream,fieldnames=['FilePath','LineStart','LineEnd','GroundTruth'])
                    writer.writeheader();writer.writerow(dict(FilePath=code.name,LineStart=1,LineEnd=1,GroundTruth=label))
                repos.append({'id':repo,'split':split,'metadata_sha256':digest(meta),'files':[{'path':code.name,'sha256':digest(code),'bytes':code.stat().st_size}]})
            manifest={'creddata_commit':'fixture','repositories':repos}
            dev=evaluate_development(root,manifest)
            held=evaluate_development(root,manifest,'evaluation')
            self.assertEqual(dev['modes']['regex']['fp'],1)
            self.assertEqual(held['modes']['regex']['tp'],1)
            self.assertEqual(held['modes']['regex']['fp'],0)
            self.assertTrue(held['evaluation_split_scanned'])
            self.assertFalse(dev['evaluation_split_scanned'])

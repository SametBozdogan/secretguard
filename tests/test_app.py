import importlib.util
from pathlib import Path
import unittest


@unittest.skipUnless(importlib.util.find_spec('streamlit'), 'Streamlit UI dependency not installed')
class AppTests(unittest.TestCase):
    def test_scan_error_and_comparison_navigation(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py')).run()
        self.assertFalse(app.exception)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state['scan_report']['findings'])
        # Form widgets are submitted together with the button, as in the browser.
        app.text_input(key='target').set_value('nonexistent-directory-123')
        app.button[0].click().run()
        self.assertTrue(app.error)
        app.radio(key='page').set_value('Araç karşılaştırması').run()
        self.assertFalse(app.exception)
        self.assertTrue(app.dataframe)
        self.assertIn('v0.5.0 Regex + entropi + filtre', app.dataframe[0].value['Araç / yöntem'].tolist())
        app.radio(key='page').set_value('AI kodu deneyi').run()
        self.assertFalse(app.exception)
        self.assertTrue(app.dataframe)

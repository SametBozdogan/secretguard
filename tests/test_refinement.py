"""Regression pairs: reduce noise without discarding real weak credentials."""
import json
import unittest
from secretguard.scanner import scan_text


class RefinementTests(unittest.TestCase):
    def test_metadata_names_and_real_secret_are_distinguished(self):
        code = 'secret_name="production/service"\nsecret="SyntheticallyWeak"'
        self.assertEqual([f.line for f in scan_text(code)], [2])
        self.assertEqual([f.line for f in scan_text(code, mode='regex')], [1, 2])

    def test_weak_defaults_remain_findings(self):
        for value in ['password', 'secret', 'changeme', 'test', 'x', 'no']:
            # Quoted weak passwords must not be silently treated as config booleans.
            self.assertTrue(scan_text(f'password="{value}"', 'a.py'), value)

    def test_typed_and_perl_assignments_and_short_pass(self):
        for code, path in [('val password: String = "Synthetic42!"', 'a.scala'),
                           ('pass => "tiny"', 'a.pl'), ('PASS="abc"', 'a.py')]:
            self.assertEqual(len(scan_text(code, path, 'regex')), 1)

    def test_dependency_version_and_actual_numeric_password(self):
        self.assertEqual(scan_text('{"parse-passwd": "^1.2.3"}', 'package.json'), [])
        self.assertEqual(len(scan_text('{"password": "1.2.3"}', 'settings.json')), 1)

    def test_template_references_and_literal_yaml_list(self):
        for value in ['$DB_PASSWORD', '${DB_PASSWORD}', '{{ secrets.DB_PASSWORD }}']:
            self.assertEqual(scan_text(f'password="{value}"', 'a.py'), [])
        self.assertEqual(len(scan_text('- ACCESS_KEY=SyntheticSecret42!', 'config.yml')), 1)

    def test_mapping_requires_password_comparison(self):
        code = 'users={"alice":"Synthetic42!", "bob":"Other42!"}\nif users.get(username) != password:\n    raise ValueError()'
        findings = scan_text(code, 'a.py')
        self.assertEqual(len(findings), 2)
        self.assertTrue(all('password_mapping' in f.methods for f in findings))
        self.assertNotIn('Synthetic42!', json.dumps([f.to_dict() for f in findings]))
        self.assertEqual(scan_text('users={"alice":"administrator"}', 'a.py'), [])
        self.assertEqual(scan_text(code.replace('password:', 'role:'), 'a.py'), [])

    def test_sql_and_openssl_literal_passwords(self):
        for code in ["CREATE USER example WITH PASSWORD 'Synthetic42!';", 'openssl req -passin pass:Synthetic42!']:
            self.assertEqual(len(scan_text(code, 'demo.sh', 'regex')), 1)

    def test_xml_key_attribute_is_not_authentication_key(self):
        self.assertEqual(scan_text('<mask key="aB3dE6gH9jK2mN5pQ"/>', 'screen.storyboard'), [])
        self.assertEqual(len(scan_text('api_key="aB3dE6gH9jK2mN5pQ"', 'a.py')), 1)

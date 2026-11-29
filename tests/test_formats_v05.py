"""v0.5 regressions: each rule has a literal credential and a benign look-alike. Values are synthetic."""
import unittest
from secretguard.scanner import name_words, scan_text, secret_name


def lines(text, path, mode='filtered'):
    return [f.line for f in scan_text(text, path, mode)]


class NameTests(unittest.TestCase):
    def test_camel_case_words(self):
        self.assertEqual(name_words('proxyPass'), ['proxy', 'pass'])
        self.assertEqual(name_words('expectedAuthCode'), ['expected', 'auth', 'code'])
        self.assertTrue(secret_name('proxyPass'))
        self.assertTrue(secret_name('authCode'))
        self.assertFalse(secret_name('bypassMode'))
        self.assertFalse(secret_name('authorName'))

    def test_camel_case_constant_is_reported(self):
        self.assertEqual(lines('const string proxyPass = "Synthetic42!";', 'a.cs'), [1])
        self.assertEqual(lines('const string bypassMode = "Synthetic42!";', 'a.cs'), [])

    def test_index_assignment(self):
        self.assertEqual(lines('settings["password"] = "Synthetic42!";', 'a.cs'), [1])
        self.assertEqual(lines('settings["username"] = "example";', 'a.cs'), [])


class CryptoVectorTests(unittest.TestCase):
    def test_hex_option(self):
        self.assertEqual(lines('openssl mac -macopt hexkey:9f3a61c0be5d47a2 -in x', 'run.t'), [1])
        self.assertEqual(lines('IKM = hexkey:0b1c2d3e4f5a6b7c8d9e', 'vectors.txt'), [1])
        self.assertEqual(lines('openssl mac -macopt hexkey:0000000000000000 -in x', 'run.t'), [])
        self.assertEqual(lines('openssl mac -macopt hexkey:$KEY -in x', 'run.t'), [])

    def test_salt_and_ctrl_key_need_crypto_context(self):
        vector = 'Count = 0\nSalt = 7c1e9a03fd52b864\nCtrl.hexkey = 5a0f93c2e1d7b648\n'
        self.assertEqual(lines(vector, 'vectors.txt'), [2, 3])
        self.assertEqual(lines('Salt = 7c1e9a03fd52b864\n', 'notes.txt'), [])


class FilterTests(unittest.TestCase):
    def test_oid_and_template_values(self):
        self.assertEqual(lines('passwordModifyOID = "1.3.6.1.4.1.4203.1.11.1"', 'a.go'), [])
        self.assertEqual(lines('token = "Bearer {}".format(value)', 'a.py'), [])
        self.assertEqual(lines('password = "%s"', 'a.py'), [])
        self.assertEqual(lines('password = "1.2.3.4-Synthetic!"', 'a.go'), [1])

    def test_constant_named_after_itself_but_weak_password_kept(self):
        self.assertEqual(lines('public static final String X_CLIENT_TOKEN_USER = "x-client-token-user";', 'A.java'), [])
        self.assertEqual(lines('public const string AuthorizationCodeParameter = "code";', 'A.cs'), [])
        # A weak default password is still a hard-coded credential.
        self.assertEqual(lines('password = "password"', 'a.py'), [1])

    def test_localization_catalog(self):
        self.assertEqual(lines('"Password" = "Contrasena";', 'Localizable.strings'), [])
        self.assertEqual(lines('"Password" = "Contrasena";', 'config.js', 'regex'), [1])

    def test_error_table_and_prose(self):
        self.assertEqual(lines('PEM_READ_BIO_PRIVATEKEY:131:missing private key', 'err.txt'), [])
        self.assertEqual(lines('session_secret: Session Secret goes here', 'app.example'), [])
        self.assertEqual(lines('Private-Key: (2048 bit)', 'notes.txt'), [])
        self.assertEqual(lines('session_secret: Synthetic42Value', 'app.example'), [1])

    def test_go_struct_tag_and_annotation_and_identifier_key(self):
        self.assertEqual(lines('Token string `json:"token" yaml:"access_token_value_x"`', 'a.go'), [])
        self.assertEqual(lines('@Cacheable(key = "user.profile.cache.k1")', 'A.java'), [])
        self.assertEqual(lines('ROUTING_KEY = "orders.created.eu-west.primary"', 'A.java'), [])
        self.assertEqual(lines('API_KEY = "Q2x7Zm9vYmFyU3ludGhldGljNDI"', 'a.py'), [1])

    def test_ternary_is_not_assignment(self):
        self.assertEqual(lines('print(ok ? "PASS" : "FAIL")', 'a.c'), [])
        self.assertEqual(lines('pass: "Synthetic42!"', 'a.yml'), [1])


if __name__ == '__main__':
    unittest.main()

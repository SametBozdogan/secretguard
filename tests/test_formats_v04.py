import base64
import json
import unittest
from secretguard.scanner import scan_text


class FormatTests(unittest.TestCase):
    def test_plain_text_config_and_cipher_key(self):
        for path in ['fixture.txt','settings.cnf','readme.md']:
            code='Cipher = AES-128-GCM\nKey = 0123456789abcdef0123456789abcdef\nSecret = Synthetic42!'
            self.assertEqual([f.line for f in scan_text(code,path,'regex')],[2,3])
        self.assertEqual(scan_text('Key = ordinary_identifier','settings.txt'),[])
        self.assertEqual(scan_text('secret = existing_variable','app.py'),[])

    def test_low_entropy_key_requires_crypto_context(self):
        text='Key = ' + 'a'*32
        self.assertEqual(scan_text(text,'fixture.txt'),[])
        self.assertTrue(scan_text('Algorithm = AES-128\n'+text,'fixture.txt','regex'))
        self.assertEqual(scan_text('Algorithm = AES-128\n'+text,'fixture.txt','filtered'),[])
        self.assertEqual(scan_text('Algorithm = AES-128\nKey = ${CIPHER_KEY}','fixture.txt'),[])

    def test_basic_auth_is_structurally_checked_and_masked(self):
        encoded=base64.b64encode(b'example:Synthetic42!').decode()
        f,=scan_text(f'Authorization: Basic {encoded}','request.http')
        self.assertEqual(f.methods,('basic_auth',))
        self.assertNotIn(encoded,json.dumps(f.to_dict()))
        for value in ['not-base64-value',base64.b64encode(b'example:').decode(),base64.b64encode(b'no-colon-here').decode()]:
            self.assertEqual(scan_text(f'Authorization: Basic {value}','request.http'),[])

    def test_bearer_literal_but_not_dynamic_header(self):
        f,=scan_text('Authorization: Bearer SyntheticOpaqueValue42','request.http')
        self.assertIn('bearer_token',f.methods)
        self.assertEqual(scan_text('headers={"Authorization": "Bearer " + value}','a.py'),[])

    def test_jwt_checks_json_objects_and_algorithm(self):
        def token(header,payload):
            encode=lambda value:base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip('=')
            return encode(header)+'.'+encode(payload)+'.synthetic_signature'
        good=token({'alg':'HS256','typ':'JWT'},{'sub':'example'})
        f,=scan_text(good,'fixture.txt','regex')
        self.assertEqual(f.methods,('jwt',))
        self.assertEqual(scan_text(token({'alg':'none'},{}),'fixture.txt','regex'),[])
        self.assertEqual(scan_text(token({'alg':'HS256'},[]),'fixture.txt','regex'),[])

    def test_literal_key_call_and_npm_reference(self):
        self.assertEqual(len(scan_text('cipher.SetKey("Synthetic42!");','a.cpp','regex')),1)
        self.assertEqual(scan_text('cipher.SetKey(key);','a.cpp'),[])
        self.assertEqual(len(scan_text('//registry.example/:_authToken=Synthetic42!','.npmrc')),1)
        self.assertEqual(scan_text('//registry.example/:_authToken=${NPM_TOKEN}','config.ini'),[])

    def test_pem_name_is_not_a_second_secret_and_references_stay_separate(self):
        code='PrivateKey = example-key\n-----BEGIN PRIVATE KEY-----\nU3ludGhldGlj\n-----END PRIVATE KEY-----\nPrivateKey = example-key'
        found=scan_text(code,'fixture.txt')
        self.assertEqual([f.methods for f in found],[('pem_private_key',)])
        self.assertEqual(len(scan_text('PrivateKey = SyntheticInlineValue42!','settings.txt')),1)


if __name__=='__main__':unittest.main()

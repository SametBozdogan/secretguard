"""Offline detector. Findings never retain source text or raw secret values."""

from collections import Counter
from dataclasses import asdict, dataclass
from math import log2
from pathlib import Path
import ast
import base64
import binascii
import json
import os
import re

MODES = ("regex", "regex_entropy", "filtered")
IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}
MAX_BYTES = 1_000_000
STRING = r'''(?P<quote>["'])(?P<value>(?:\\.|(?!(?P=quote))[^\\\r\n])*)(?P=quote)'''
ASSIGNMENT = re.compile(r'''["']?\b(?P<key>[A-Za-z_$][\w$.-]{0,99})["']?\]?\s*(?::\s*[A-Za-z][\w.\[\]<>?, ]{0,60}\s*)?(?:=>|[:=])\s*''' + STRING)
QUOTED = re.compile(STRING)
SECRET_CONTEXT = re.compile(r"password|passwd|pwd|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|auth[_-]?key|authorization|credential|(?:^|[_\W])pass(?:$|[_\W])|^_?auth$", re.I)
UNQUOTED = re.compile(r'''^\s*(?:\#\s*)?(?:-\s+)?(?:export\s+)?(?P<key>[A-Za-z_][\w.-]{0,99})\s*[:=]\s*(?P<value>[^\s\#;'"`]+)''')
COMMAND_PASSWORD = re.compile(r'''(?:\bIDENTIFIED\s+BY|\bWITH\s+PASSWORD)\s+''' + STRING, re.I)
OPENSSL_PASSWORD = re.compile(r'''-pass(?:in|out)\s+pass:(?P<value>[^\s'";]+)''')
NON_SECRET_FIELD = re.compile(r'(?:password|passwd|secret|token)[_.-]?(?:name|id|type|length|size|scheme|algorithm|file|path|verify)$', re.I)
CONFIG_SUFFIXES = {"", ".env", ".ini", ".cfg", ".conf", ".cnf", ".txt", ".md", ".markdown", ".npmrc", ".properties", ".yml", ".yaml", ".toml", ".example", ".ldif"}
# v0.5: crypto test-vector field names (v0.4 used only Cipher/Algorithm/KDF/MAC).
CRYPTO_CONTEXT = re.compile(r'^\s*(?:Cipher|Algorithm|KDF|MAC|PRF|Digest|Ctrl\.digest|IV|Nonce|Plaintext|Ciphertext|AAD|Tag|Iterations?|Count|Password)\s*[:=]\s*[\w-]+', re.I | re.M)
NAMED_PEM = re.compile(r'^\s*(?:PrivateKey|PublicKey)\s*=\s*(?P<name>[\w.-]+)[ \t]*\r?\n(?:[ \t]*\r?\n)*[ \t]*-----BEGIN [A-Z ]+KEY-----', re.M)
FILTERED_HEX_MIN_ENTROPY = 3.0
AUTH_LITERAL = re.compile(r'\b(?P<scheme>Basic|Bearer)[ \t]+(?P<value>[A-Za-z0-9._~+/=-]{8,4096})(?![A-Za-z0-9._~+/=-])', re.I)
JWT_LITERAL = re.compile(r'(?<![\w.-])eyJ[A-Za-z0-9_-]{5,2048}\.[A-Za-z0-9_-]{2,4096}\.[A-Za-z0-9_-]{8,2048}(?![\w.-])')
KEY_CALL = re.compile(r'\bSet(?:Encryption|Decryption)?Key\s*\(\s*' + STRING)
# v0.5: OpenSSL CLI/test-file hex options such as "-macopt hexkey:<hex>" or "IKM = hexkey:<hex>".
HEX_OPTION = re.compile(r'(?<![\w-])hex(?:key|salt|pass|secret|seed):(?P<value>[A-Fa-f0-9]{8,1024})(?!\w)', re.I)
SECRET_WORDS = {"password", "passwd", "pwd", "pass", "psw", "passphrase", "secret", "token", "credential", "credentials", "apikey"}
AUTH_WORDS = {"code", "token", "key"}
# Key/salt names used by crypto test-vector files; only reported with a hex value in crypto context.
CRYPTO_KEY_NAMES = re.compile(r'(?:ctrl\.)?(?:hex)?(?:key|salt)', re.I)
DOTTED_NUMBER = re.compile(r'\d+(?:\.\d+){3,}')
TEMPLATE = re.compile(r'%[-+ #0]*\d*(?:\.\d+)?[sdif]|%\(\w+\)[sd]|\{\d*\}|\{\w+(?::[^{}]*)?\}')
ERROR_TABLE = re.compile(r'^\s*[A-Za-z_][\w.]*:\d+:\S')
IDENTIFIER_VALUE = re.compile(r'[a-z]+(?:[._:-][a-z]+)+|[A-Z]+(?:_[A-Z]+)+')
LOCALIZATION_SUFFIXES ={".strings", ".po", ".pot", ".resx", ".xlf", ".xliff"}
NPM_AUTH = re.compile(r'(?P<key>_authToken|_auth)\s*=\s*(?P<value>[^\s\#;\'"`]+)', re.I)
URL_PASSWORD = re.compile(r'''[a-zA-Z][a-zA-Z0-9+.-]*://[^\s'"<>/:@]+:(?P<value>[^\s'"<>/@]+)@''')
PEM_PRIVATE = re.compile(r"-----BEGIN (?P<kind>(?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY)-----[\s\S]*?-----END (?P=kind)-----")
PROVIDER_PATTERNS = (
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,255}\b")),
)
# Weak defaults such as "password" and "changeme" can be operational secrets.
# Only explicit substitution markers are suppressed, never entire test folders.
PLACEHOLDERS = {"your_password", "your_api_key"}


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    column: int
    end_column: int
    methods: tuple[str, ...]
    masked_value: str = "[REDACTED]"
    end_line: int | None = None

    def to_dict(self):
        return asdict(self)


@dataclass
class ScanResult:
    findings: list[Finding]
    scanned_files: int
    skipped: list[dict]
    mode: str

    def to_dict(self):
        return {
            "mode": self.mode,
            "scanned_files": self.scanned_files,
            "skipped": self.skipped,
            "findings": [item.to_dict() for item in self.findings],
        }


def entropy(value: str) -> float:
    if not value:
        return 0.0
    return -sum((count / len(value)) * log2(count / len(value)) for count in Counter(value).values())


def is_placeholder(value: str) -> bool:
    normalized = value.strip().lower()
    return (
        not normalized
        or normalized in PLACEHOLDERS
        or bool(re.fullmatch(r"<[^<>]+>|\$\{[^{}]+\}|\{\{.+\}\}", normalized))
        or bool(re.fullmatch(r'\$[a-z_][\w]*(?:\.[\w]+)*', normalized))
    )


def finding_lines(finding: Finding):
    """Yield the line-level comparison units covered by a finding."""
    return range(finding.line, (finding.end_line or finding.line) + 1)


def name_words(key: str) -> list[str]:
    """Split identifiers such as proxyPass, AUTH_CODE or db.password into lowercase words."""
    words = []
    for part in re.split(r'[^A-Za-z0-9]+', key):
        words += re.findall(r'[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+', part)
    return [word.lower() for word in words]


def secret_name(key: str) -> bool:
    if SECRET_CONTEXT.search(key):
        return True
    words = name_words(key)
    return any(word in SECRET_WORDS for word in words) or any(
        first == 'auth' and second in AUTH_WORDS for first, second in zip(words, words[1:]))


def names_itself(key: str, value: str) -> bool:
    """Constant whose value is just its own name, e.g. TOKEN_HEADER = "X-Token-Header"."""
    normalized = re.sub(r'[^a-z0-9]', '', value.lower())
    words = name_words(key)
    joined = ''.join(words)
    if len(normalized) < 4 or not re.fullmatch(r'[A-Za-z][A-Za-z0-9 _.-]*', value):
        return False
    # Never treat a literal equal to a credential word as a name: password = "password"
    # is a weak default credential, not a label.
    if normalized in SECRET_WORDS:
        return False
    return normalized in words or (normalized in joined and len(normalized) * 2 >= len(joined))


def credential_key(key: str, value: str, mode: str) -> bool:
    # A generic "key" frequently names ordinary data; require a token-like value.
    return secret_name(key) or (mode != "regex" and bool(re.search(r'(?:^|_)key$', key, re.I)) and len(value) >= 16 and entropy(value) >= 3.5)


def basic_has_password(value):
    try:
        decoded = base64.b64decode(value, validate=True)
        user, separator, password = decoded.partition(b':')
        return bool(user and separator and password and not any(c < 32 for c in decoded))
    except (ValueError, binascii.Error):
        return False


def jwt_structure(value):
    """Recognize signed JWT structure, without verifying or retaining claims."""
    try:
        header, payload, signature = value.split('.')
        decode = lambda part: json.loads(base64.b64decode(part + '=' * (-len(part) % 4), altchars=b'-_', validate=True))
        h, p = decode(header), decode(payload)
        return isinstance(h, dict) and isinstance(h.get('alg'), str) and h['alg'].lower() != 'none' and isinstance(p, dict) and bool(signature)
    except (ValueError, UnicodeError, binascii.Error, RecursionError):
        return False


def python_password_mappings(text):
    """Find literal maps whose lookup is compared with a password, without execution.

    A variable called 'users' alone is not evidence: role/name dictionaries must
    remain unflagged. This deliberately handles direct comparisons only.
    """
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return []
    def is_password(node):
        name = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ''
        return bool(re.fullmatch(r'(?:\w*_)?(?:password|passwd|pwd|passphrase)', name, re.I))
    def mapping_name(node):
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
            return node.value.id
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'get' and isinstance(node.func.value, ast.Name):
            return node.func.value.id
        return None
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            operands = [node.left, *node.comparators]
            for left, right, operator in zip(operands, operands[1:], node.ops):
                if isinstance(operator, (ast.Eq, ast.NotEq)):
                    for lookup, password in ((left, right), (right, left)):
                        if is_password(password) and (name := mapping_name(lookup)):
                            used.add(name)
    values = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict):
            if any(isinstance(target, ast.Name) and target.id in used for target in node.targets):
                values.extend(v for v in node.value.values if isinstance(v, ast.Constant) and isinstance(v.value, str) and v.value)
    return values


def scan_text(text: str, path: str = "input", mode: str = "filtered") -> list[Finding]:
    if mode not in MODES:
        raise ValueError(f"Unknown detection mode: {mode}")
    findings = []
    named_pem_keys = {match['name'] for match in NAMED_PEM.finditer(text)}
    mapped = {}
    if Path(path).suffix.lower() == '.py':
        for node in python_password_mappings(text):
            if node.lineno == node.end_lineno:
                mapped.setdefault(node.lineno, []).append(node)
    pem_ranges = []
    # Split with the same line convention as the regular scanner and benchmark.
    offsets = []
    cursor = 0
    for part in text.splitlines(keepends=True):
        offsets.append(cursor)
        cursor += len(part)
    from bisect import bisect_right
    for match in PEM_PRIVATE.finditer(text):
        first = bisect_right(offsets, match.start())
        last = bisect_right(offsets, match.end() - 1)
        pem_ranges.append((first, last))
        findings.append(Finding(path, first, match.start() - offsets[first - 1] + 1,
                                match.end() - offsets[last - 1] + 1,
                                ("pem_private_key",), end_line=last))
    lines = text.splitlines()
    suffix = Path(path).suffix.lower()
    for line_number, line in enumerate(lines, 1):
        if any(first <= line_number <= last for first, last in pem_ranges):
            continue
        candidates = {}
        struct_tags = [m.span() for m in re.finditer(r'`[^`]*`', line)] if suffix == '.go' else []

        def add(start, end, value, method, key=''):
            if mode == "filtered" and is_placeholder(value):
                return
            if mode == 'filtered':
                if key and NON_SECRET_FIELD.search(key):
                    return
                named = method in {'assignment', 'config_assignment', 'key_entropy', 'entropy', 'setter_call'}
                if named and (DOTTED_NUMBER.fullmatch(value) or TEMPLATE.search(value)):
                    # OIDs/version-like dotted numbers and format templates are not literal credentials.
                    return
                if named and key and names_itself(key, value):
                    return
                if named and suffix in LOCALIZATION_SUFFIXES:
                    # Translation catalogs map UI labels such as "Password" to display text.
                    return
                if method == 'config_assignment' and ERROR_TABLE.match(line):
                    # NAME:code:reason error-code tables (e.g. OpenSSL *.txt) are messages, not assignments.
                    return
                if named and any(s <= start < e for s, e in struct_tags):
                    # Go struct tags (`json:"token"`) are field metadata.
                    return
                if method == 'config_assignment' and (
                        value.startswith('(') or re.match(r'[ \t]+[A-Za-z]{2,}[ \t]+[A-Za-z]{2,}', line[end:])):
                    # "Secret: goes here", "Key: (2048 bit)": documentation prose, not a value.
                    return
                if method == 'key_entropy' and (
                        line.lstrip().startswith('@') or IDENTIFIER_VALUE.fullmatch(value)):
                    # Generic "key" names: annotation arguments and dotted/snake identifiers
                    # (cache, routing or i18n keys) are names, not key material.
                    return
                if method == 'config_assignment' and re.fullmatch(r'(?:true|false|null|none|yes|no)', value, re.I):
                    return
                if method == 'config_assignment' and re.search(r'(?:private|public|peer)[_-]?key$', key, re.I) and value in named_pem_keys:
                    # A label referring to a separately detected PEM block is not key material.
                    return
                if method in {'crypto_key', 'hex_option'} and entropy(value) < FILTERED_HEX_MIN_ENTROPY:
                    return
                # Dependency versions are not credentials; a password like 1.2.3
                # in an ordinary credential field must still be reported.
                if Path(path).suffix == '.json' and '-' in key and re.fullmatch(r'[~^]?\d+\.\d+(?:\.\d+)?(?:[-+][\w.-]+)?', value):
                    return
                if key.lower() == 'key' and re.search(r'<\w+\b', line[:start]):
                    return
            candidates.setdefault((start, end), set()).add(method)

        for match in ASSIGNMENT.finditer(line):
            if ('auth' in match['key'].lower() and match['value'].strip().lower() in {'basic', 'bearer'}):
                # A scheme prefix concatenated with a runtime token contains no literal credential.
                continue
            if mode == 'filtered' and re.search(r'\?\s*["\']?$', line[:match.start()]):
                # cond ? "PASS" : "FAIL" is a conditional expression, not a key/value pair.
                continue
            if match["value"] and credential_key(match["key"], match["value"], mode):
                method = "assignment" if secret_name(match["key"]) else "key_entropy"
                add(*match.span("value"), match["value"], method, match['key'])
        if suffix in CONFIG_SUFFIXES or Path(path).name.startswith(".env"):
            for match in UNQUOTED.finditer(line):
                if re.match(r"[A-Za-z_$][\w$.]*\(", match["value"]):
                    continue
                crypto_name = (match['key'].lower() == 'key' or
                               CRYPTO_KEY_NAMES.fullmatch(match['key']))
                crypto_key = (crypto_name and re.fullmatch(r'[A-Fa-f0-9]{10,512}', match['value'])
                              and CRYPTO_CONTEXT.search('\n'.join(lines[max(0,line_number-9):line_number+8])))
                if crypto_key or credential_key(match["key"], match["value"], mode):
                    method = 'crypto_key' if crypto_key else "config_assignment" if secret_name(match["key"]) else "key_entropy"
                    add(*match.span("value"), match["value"], method, match['key'])
            for match in NPM_AUTH.finditer(line):
                add(*match.span('value'), match['value'], 'config_assignment', match['key'])
        for pattern, method in ((COMMAND_PASSWORD, 'sql_password'), (OPENSSL_PASSWORD, 'command_password')):
            for match in pattern.finditer(line):
                add(*match.span('value'), match['value'], method)
        for node in mapped.get(line_number, []):
            # AST columns count UTF-8 bytes; exported columns count characters.
            start = len(line.encode('utf-8')[:node.col_offset].decode('utf-8'))
            end = len(line.encode('utf-8')[:node.end_col_offset].decode('utf-8'))
            add(start, end, node.value, 'password_mapping')
        for match in KEY_CALL.finditer(line):
            add(*match.span('value'), match['value'], 'key_call')
        for match in HEX_OPTION.finditer(line):
            add(*match.span('value'), match['value'], 'hex_option')
        for match in AUTH_LITERAL.finditer(line):
            value = match['value']
            if match['scheme'].lower() == 'basic' and not basic_has_password(value):
                continue
            add(*match.span('value'), value, 'basic_auth' if match['scheme'].lower() == 'basic' else 'bearer_token')
        for match in JWT_LITERAL.finditer(line):
            if jwt_structure(match[0]):
                add(*match.span(), match[0], 'jwt')
        for match in URL_PASSWORD.finditer(line):
            add(*match.span("value"), match["value"], "url_password")
        for rule, pattern in PROVIDER_PATTERNS:
            for match in pattern.finditer(line):
                add(*match.span(), match[0], rule)
        if mode != "regex":
            for match in QUOTED.finditer(line):
                value = match["value"]
                # Initial development defaults, not benchmark-tuned thresholds.
                if 20 <= len(value) <= 256 and not any(c.isspace() for c in value) and entropy(value) >= 4.0:
                    key = ''
                    if mode == "filtered":
                        prefix = line[max(0, match.start() - 100):match.start()]
                        if not SECRET_CONTEXT.search(prefix):
                            continue
                        assignment = next((m for m in ASSIGNMENT.finditer(line) if m.span('value') == match.span('value')), None)
                        key = assignment['key'] if assignment else ''
                    add(*match.span("value"), value, "entropy", key)
        for (start, end), methods in sorted(candidates.items()):
            findings.append(Finding(path, line_number, start + 1, end + 1, tuple(sorted(methods))))
    return sorted(findings, key=lambda item: (item.line, item.column))


def scan_directory(directory: str | Path, mode: str = "filtered") -> ScanResult:
    if mode not in MODES:
        raise ValueError(f"Unknown detection mode: {mode}")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise ValueError("Scan target must be an existing directory")
    result = ScanResult([], 0, [], mode)

    def walk_error(error):
        # Avoid retaining OS error messages, which can contain arbitrary text.
        result.skipped.append({"path": str(error.filename), "reason": "directory_unreadable"})

    for parent, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS and not Path(parent, d).is_symlink())
        for name in sorted(files):
            file = Path(parent, name)
            relative = file.relative_to(root).as_posix()
            reason = None
            try:
                if file.is_symlink():
                    reason = "symlink"
                else:
                    with file.open("rb") as stream:
                        data = stream.read(MAX_BYTES + 1)
                    if len(data) > MAX_BYTES:
                        reason = "too_large"
                    elif b"\0" in data:
                        reason = "binary_or_unsupported_encoding"
                    else:
                        text = data.decode("utf-8-sig")
                        result.findings.extend(scan_text(text, relative, mode))
                        result.scanned_files += 1
            except UnicodeDecodeError:
                reason = "unsupported_encoding"
            except OSError:
                reason = "unreadable"
            if reason:
                result.skipped.append({"path": relative, "reason": reason})
    return result

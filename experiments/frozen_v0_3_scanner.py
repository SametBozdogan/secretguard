"""Offline detector. Findings never retain source text or raw secret values."""

from collections import Counter
from dataclasses import asdict, dataclass
from math import log2
from pathlib import Path
import ast
import os
import re

MODES = ("regex", "regex_entropy", "filtered")
IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}
MAX_BYTES = 1_000_000
STRING = r'''(?P<quote>["'])(?P<value>(?:\\.|(?!(?P=quote))[^\\\r\n])*)(?P=quote)'''
ASSIGNMENT = re.compile(r'''["']?\b(?P<key>[A-Za-z_$][\w$.-]{0,99})["']?\s*(?::\s*[A-Za-z][\w.\[\]<>?, ]{0,60}\s*)?(?:=>|[:=])\s*''' + STRING)
QUOTED = re.compile(STRING)
SECRET_CONTEXT = re.compile(r"password|passwd|pwd|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|auth[_-]?key|authorization|credential|(?:^|[_\W])pass(?:$|[_\W])|^_?auth$", re.I)
UNQUOTED = re.compile(r'''^\s*(?:\#\s*)?(?:-\s+)?(?:export\s+)?(?P<key>[A-Za-z_][\w.-]{0,99})\s*[:=]\s*(?P<value>[^\s\#;'"`]+)''')
COMMAND_PASSWORD = re.compile(r'''(?:\bIDENTIFIED\s+BY|\bWITH\s+PASSWORD)\s+''' + STRING, re.I)
OPENSSL_PASSWORD = re.compile(r'''-pass(?:in|out)\s+pass:(?P<value>[^\s'";]+)''')
NON_SECRET_FIELD = re.compile(r'(?:password|passwd|secret|token)[_.-]?(?:name|id|type|length|size|scheme|algorithm|file|path|verify)$', re.I)
CONFIG_SUFFIXES = {"", ".env", ".ini", ".cfg", ".conf", ".properties", ".yml", ".yaml", ".toml", ".example"}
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


def credential_key(key: str, value: str, mode: str) -> bool:
    # A generic "key" frequently names ordinary data; require a token-like value.
    return bool(SECRET_CONTEXT.search(key)) or (mode != "regex" and bool(re.search(r'(?:^|_)key$', key, re.I)) and len(value) >= 16 and entropy(value) >= 3.5)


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
    for line_number, line in enumerate(text.splitlines(), 1):
        if any(first <= line_number <= last for first, last in pem_ranges):
            continue
        candidates = {}

        def add(start, end, value, method, key=''):
            if mode == "filtered" and is_placeholder(value):
                return
            if mode == 'filtered':
                if key and NON_SECRET_FIELD.search(key):
                    return
                if method == 'config_assignment' and re.fullmatch(r'(?:true|false|null|none|yes|no)', value, re.I):
                    return
                # Dependency versions are not credentials; a password like 1.2.3
                # in an ordinary credential field must still be reported.
                if Path(path).suffix == '.json' and '-' in key and re.fullmatch(r'[~^]?\d+\.\d+(?:\.\d+)?(?:[-+][\w.-]+)?', value):
                    return
                if key.lower() == 'key' and re.search(r'<\w+\b', line[:start]):
                    return
            candidates.setdefault((start, end), set()).add(method)

        for match in ASSIGNMENT.finditer(line):
            if match["value"] and credential_key(match["key"], match["value"], mode):
                method = "assignment" if SECRET_CONTEXT.search(match["key"]) else "key_entropy"
                add(*match.span("value"), match["value"], method, match['key'])
        if Path(path).suffix.lower() in CONFIG_SUFFIXES or Path(path).name.startswith(".env"):
            for match in UNQUOTED.finditer(line):
                if re.match(r"[A-Za-z_$][\w$.]*\(", match["value"]):
                    continue
                if credential_key(match["key"], match["value"], mode):
                    method = "config_assignment" if SECRET_CONTEXT.search(match["key"]) else "key_entropy"
                    add(*match.span("value"), match["value"], method, match['key'])
        for pattern, method in ((COMMAND_PASSWORD, 'sql_password'), (OPENSSL_PASSWORD, 'command_password')):
            for match in pattern.finditer(line):
                add(*match.span('value'), match['value'], method)
        for node in mapped.get(line_number, []):
            # AST columns count UTF-8 bytes; exported columns count characters.
            start = len(line.encode('utf-8')[:node.col_offset].decode('utf-8'))
            end = len(line.encode('utf-8')[:node.end_col_offset].decode('utf-8'))
            add(start, end, node.value, 'password_mapping')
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

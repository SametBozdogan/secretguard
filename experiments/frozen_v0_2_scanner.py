"""Offline detector. Findings never retain source text or raw secret values."""

from collections import Counter
from dataclasses import asdict, dataclass
from math import log2
from pathlib import Path
import os
import re

MODES = ("regex", "regex_entropy", "filtered")
IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}
MAX_BYTES = 1_000_000
STRING = r'''(?P<quote>["'])(?P<value>(?:\\.|(?!(?P=quote))[^\\\r\n])*)(?P=quote)'''
ASSIGNMENT = re.compile(r'''["']?\b(?P<key>[A-Za-z_$][\w$.-]{0,99})["']?\s*[:=]\s*''' + STRING)
QUOTED = re.compile(STRING)
SECRET_CONTEXT = re.compile(r"password|passwd|pwd|secret|token|api[_-]?key|private[_-]?key|access[_-]?key|authorization|credential", re.I)
UNQUOTED = re.compile(r'''^\s*(?:\#\s*)?(?:export\s+)?(?P<key>[A-Za-z_][\w.-]{0,99})\s*[:=]\s*(?P<value>[^\s\#;'"`]+)''')
CONFIG_SUFFIXES = {"", ".env", ".ini", ".cfg", ".conf", ".properties", ".yml", ".yaml", ".toml", ".example"}
URL_PASSWORD = re.compile(r'''[a-zA-Z][a-zA-Z0-9+.-]*://[^\s'"<>/:@]+:(?P<value>[^\s'"<>/@]+)@''')
PEM_PRIVATE = re.compile(r"-----BEGIN (?P<kind>(?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY)-----[\s\S]*?-----END (?P=kind)-----")
PROVIDER_PATTERNS = (
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,255}\b")),
)
PLACEHOLDERS = {"password", "secret", "changeme", "change_me", "example", "dummy", "test", "your_password", "your_api_key"}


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
    )


def finding_lines(finding: Finding):
    """Yield the line-level comparison units covered by a finding."""
    return range(finding.line, (finding.end_line or finding.line) + 1)


def credential_key(key: str, value: str, mode: str) -> bool:
    # A generic "key" frequently names ordinary data; require a token-like value.
    return bool(SECRET_CONTEXT.search(key)) or (mode != "regex" and key.lower() == "key" and len(value) >= 16 and entropy(value) >= 3.5)


def scan_text(text: str, path: str = "input", mode: str = "filtered") -> list[Finding]:
    if mode not in MODES:
        raise ValueError(f"Unknown detection mode: {mode}")
    findings = []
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

        def add(start, end, value, method):
            if mode == "filtered" and is_placeholder(value):
                return
            candidates.setdefault((start, end), set()).add(method)

        for match in ASSIGNMENT.finditer(line):
            if match["value"] and credential_key(match["key"], match["value"], mode):
                method = "assignment" if SECRET_CONTEXT.search(match["key"]) else "key_entropy"
                add(*match.span("value"), match["value"], method)
        if Path(path).suffix.lower() in CONFIG_SUFFIXES or Path(path).name.startswith(".env"):
            for match in UNQUOTED.finditer(line):
                if re.match(r"[A-Za-z_$][\w$.]*\(", match["value"]):
                    continue
                if credential_key(match["key"], match["value"], mode):
                    method = "config_assignment" if SECRET_CONTEXT.search(match["key"]) else "key_entropy"
                    add(*match.span("value"), match["value"], method)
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
                    if mode == "filtered" and not SECRET_CONTEXT.search(line[max(0, match.start() - 100):match.start()]):
                        continue
                    add(*match.span("value"), value, "entropy")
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

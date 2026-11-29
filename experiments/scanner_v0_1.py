"""Initial detector. Findings never retain source text or raw secret values."""

from collections import Counter
from dataclasses import asdict, dataclass
from math import log2
from pathlib import Path
import os
import re

MODES = ("regex", "regex_entropy", "filtered")
IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}
MAX_BYTES = 1_000_000
ASSIGNMENT = re.compile(
    r'''(?i)["']?\b(?:[\w]*[_-])?(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|token)(?:[_-][\w]+)?\b["']?\s*[:=]\s*(?P<quote>["'])(?P<value>[^\r\n]*?)(?P=quote)'''
)
QUOTED = re.compile(r'''(?P<quote>["'])(?P<value>[^\r\n]*?)(?P=quote)''')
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


def scan_text(text: str, path: str = "input", mode: str = "filtered") -> list[Finding]:
    if mode not in MODES:
        raise ValueError(f"Unknown detection mode: {mode}")
    findings = []
    for line_number, line in enumerate(text.splitlines(), 1):
        candidates = {}

        def add(start, end, value, method):
            if mode == "filtered" and is_placeholder(value):
                return
            candidates.setdefault((start, end), set()).add(method)

        for match in ASSIGNMENT.finditer(line):
            if match["value"]:
                add(*match.span("value"), match["value"], "assignment")
        for rule, pattern in PROVIDER_PATTERNS:
            for match in pattern.finditer(line):
                add(*match.span(), match[0], rule)
        if mode != "regex":
            for match in QUOTED.finditer(line):
                value = match["value"]
                # Initial development defaults, not benchmark-tuned thresholds.
                if 20 <= len(value) <= 256 and not any(c.isspace() for c in value) and entropy(value) >= 4.0:
                    add(*match.span("value"), value, "entropy")
        for (start, end), methods in sorted(candidates.items()):
            findings.append(Finding(path, line_number, start + 1, end + 1, tuple(sorted(methods))))
    return findings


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

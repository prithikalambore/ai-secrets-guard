"""Core scan engine: runs known-key patterns + entropy fallback over a block of text."""

from __future__ import annotations

from dataclasses import dataclass

from .entropy import find_high_entropy_candidates
from .patterns import KNOWN_KEY_PATTERNS, is_placeholder


@dataclass
class Finding:
    source: str  # file path, optionally with #cell/#output suffix for notebooks
    line: int
    kind: str
    snippet: str

    def __str__(self) -> str:
        return f"{self.source}:{self.line}  [{self.kind}]  {self.snippet}"


def _line_number(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def scan_text(text: str, source: str, ignore_list: set[str] | None = None) -> list[Finding]:
    ignore_list = ignore_list or set()
    findings: list[Finding] = []

    for name, pattern in KNOWN_KEY_PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(0)
            if is_placeholder(value) or any(entry in value for entry in ignore_list):
                continue
            findings.append(
                Finding(
                    source=source,
                    line=_line_number(text, match.start()),
                    kind=name,
                    snippet=_redact(value),
                )
            )

    for matched_text, value, entropy in find_high_entropy_candidates(text):
        if is_placeholder(value) or any(entry in value for entry in ignore_list):
            continue
        # Skip values already caught by a known-key pattern above.
        if any(f.snippet == _redact(value) for f in findings):
            continue
        idx = text.find(matched_text)
        findings.append(
            Finding(
                source=source,
                line=_line_number(text, idx),
                kind=f"high-entropy secret (entropy={entropy:.1f})",
                snippet=_redact(value),
            )
        )

    return findings


def _redact(value: str) -> str:
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}...{value[-4:]}"

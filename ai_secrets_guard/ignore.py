"""Loads .secretsignore: one exact leaked-value or substring per line to allowlist."""

from pathlib import Path

IGNORE_FILENAME = ".secretsignore"


def load_ignore_list(repo_root: Path) -> set[str]:
    ignore_path = repo_root / IGNORE_FILENAME
    if not ignore_path.exists():
        return set()
    entries = set()
    for line in ignore_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        entries.add(line)
    return entries


def is_ignored(value: str, ignore_list: set[str]) -> bool:
    return any(entry in value for entry in ignore_list)

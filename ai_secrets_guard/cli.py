"""Entry point used both as a pre-commit hook and a GitHub Action: scans the
files passed on argv (pre-commit passes the staged file list automatically)."""

from __future__ import annotations

import sys
from pathlib import Path

from .ignore import load_ignore_list
from .notebook import scan_notebook
from .scanner import scan_text


def _find_repo_root(start: Path) -> Path:
    current = start.resolve()
    for parent in [current, *current.parents]:
        if (parent / ".git").exists():
            return parent
    return start.resolve()


def scan_file(path: str, ignore_list: set[str]) -> list:
    if path.endswith(".ipynb"):
        return scan_notebook(path, ignore_list)
    try:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    return scan_text(text, path, ignore_list)


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    files = argv or [str(p) for p in Path(".").rglob("*") if p.is_file()]

    repo_root = _find_repo_root(Path(files[0]) if files else Path("."))
    ignore_list = load_ignore_list(repo_root)

    all_findings = []
    for path in files:
        all_findings.extend(scan_file(path, ignore_list))

    if all_findings:
        print(f"ai-secrets-guard: blocked commit — {len(all_findings)} potential secret(s) found:\n")
        for finding in all_findings:
            print(f"  {finding}")
        print(
            "\nIf this is a real key: remove it, rotate it at the provider, then recommit."
            "\nIf this is a false positive: add the exact string (or a unique substring) to"
            " .secretsignore."
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

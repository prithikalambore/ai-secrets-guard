"""Scans .ipynb files: source cells AND output cells (the leak vector plain
secret scanners miss, since a printed key in a cell's output never shows up
in a normal source-code diff review)."""

from __future__ import annotations

import json

from .scanner import Finding, scan_text


def scan_notebook(path: str, ignore_list: set[str] | None = None) -> list[Finding]:
    findings: list[Finding] = []
    try:
        with open(path, encoding="utf-8") as f:
            notebook = json.load(f)
    except (json.JSONDecodeError, OSError):
        return findings

    for cell_index, cell in enumerate(notebook.get("cells", [])):
        source = "".join(cell.get("source", []))
        source_label = f"{path}#cell[{cell_index}].source"
        for finding in scan_text(source, source_label, ignore_list):
            findings.append(finding)

        for output in cell.get("outputs", []):
            output_text = _extract_output_text(output)
            output_label = f"{path}#cell[{cell_index}].output"
            for finding in scan_text(output_text, output_label, ignore_list):
                findings.append(finding)

    return findings


def _extract_output_text(output: dict) -> str:
    parts = []
    if "text" in output:
        text = output["text"]
        parts.append("".join(text) if isinstance(text, list) else str(text))
    data = output.get("data", {})
    for mime, value in data.items():
        if mime.startswith("text/") or mime == "application/json":
            parts.append("".join(value) if isinstance(value, list) else str(value))
    return "\n".join(parts)

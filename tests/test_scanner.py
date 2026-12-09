from pathlib import Path

from ai_secrets_guard.cli import scan_file

FIXTURES = Path(__file__).parent / "fixtures"


def test_catches_every_known_key_format():
    findings = scan_file(str(FIXTURES / "leaked_keys.py"), ignore_list=set())
    kinds = {f.kind for f in findings}
    assert any("OpenAI" in k for k in kinds)
    assert any("Groq" in k for k in kinds)
    assert any("Gemini" in k for k in kinds)
    assert any("Hugging Face" in k for k in kinds)
    assert any("Anthropic" in k for k in kinds)
    assert any("AWS" in k for k in kinds)
    # random_secret has no known key prefix; the entropy fallback catches it.
    assert any("entropy" in k for k in kinds)
    assert len(findings) >= 7


def test_no_false_positives_on_placeholders():
    findings = scan_file(str(FIXTURES / "clean.py"), ignore_list=set())
    assert findings == []


def test_catches_key_leaked_in_notebook_output_not_just_source():
    findings = scan_file(str(FIXTURES / "leaked_in_notebook.ipynb"), ignore_list=set())
    assert any("output" in f.source for f in findings)
    assert any("OpenAI" in f.kind for f in findings)


def test_ignore_list_suppresses_known_false_positive():
    ignore_list = {"abcdefghijklmnopqrstuvwxyz1234567890ABCD"}
    findings = scan_file(str(FIXTURES / "leaked_keys.py"), ignore_list=ignore_list)
    assert not any("OpenAI" in f.kind for f in findings)


def test_catches_non_standard_length_key_under_generic_key_name():
    # Regression: a Gemini-shaped key shorter than the usual 35 chars, under a
    # generic "_KEY" variable name, previously slipped past both the known-pattern
    # check (exact-length regex) and the entropy fallback (keyword list didn't
    # include standalone "key"). Found via a real-world test on another project.
    findings = scan_file(str(FIXTURES / "non_standard_key.py"), ignore_list=set())
    assert len(findings) >= 1

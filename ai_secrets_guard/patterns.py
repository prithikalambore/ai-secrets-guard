"""Known key formats for AI provider APIs and common cloud secrets."""

import re

# (name, compiled pattern) -- patterns look for the key shape itself,
# not the variable name, so they catch keys pasted anywhere in a file.
KNOWN_KEY_PATTERNS = [
    ("OpenAI API key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("OpenAI project key", re.compile(r"\bsk-proj-[A-Za-z0-9_-]{20,}\b")),
    ("Groq API key", re.compile(r"\bgsk_[A-Za-z0-9]{20,}\b")),
    ("Google / Gemini API key", re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}\b")),
    ("Hugging Face token", re.compile(r"\bhf_[A-Za-z0-9]{30,}\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9\-_]{20,}\b")),
    ("OpenRouter API key", re.compile(r"\bsk-or-[A-Za-z0-9\-_]{20,}\b")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]

# Placeholder values that should never be flagged even though they match
# the generic assignment pattern above.
PLACEHOLDER_VALUES = {
    "your-api-key-here",
    "your_api_key_here",
    "changeme",
    "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "example",
    "dummy",
    "insert-your-key",
    "<your-api-key>",
    "replace-me",
}


def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    if v in PLACEHOLDER_VALUES:
        return True
    if v.count("x") / max(len(v), 1) > 0.6:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

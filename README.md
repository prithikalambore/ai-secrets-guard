# ai-secrets-guard

A pre-commit hook + GitHub Action that blocks commits containing AI provider
API keys (OpenAI, Groq, Gemini, Hugging Face, Anthropic, OpenRouter), AWS
keys, and generic high-entropy secrets — **including keys leaked into
Jupyter notebook output cells**, a vector standard secret scanners miss
because they only scan source, not saved execution output.

## Why

A [Wiz research report covering 50 AI companies](https://www.theregister.com/2025/11/10/ai_companies_private_api_keys_github/)
found that **65% had leaked verified secrets on GitHub**, and
[a related analysis](https://nhimg.org/articles/second-xai-api-key-leak-shows-ai-model-access-remains-fragile/)
found 64% of secrets leaked years ago are still exploitable today — removing
a key from a repo doesn't revoke it. AI notebooks make this worse: it's
routine to `print(api_key)` while debugging, and that value gets saved
permanently into the `.ipynb` file's JSON, invisible to a normal source diff.

## What it catches

| Check | Example | Catches it? |
|---|---|---|
| OpenAI key in source | `OPENAI_API_KEY = "sk-..."` | ✅ |
| Groq key in source | `GROQ_API_KEY = "gsk_..."` | ✅ |
| Gemini key in source | `GEMINI_KEY = "AIza..."` | ✅ |
| Hugging Face token | `HF_TOKEN = "hf_..."` | ✅ |
| Anthropic / OpenRouter key | `sk-ant-...` / `sk-or-...` | ✅ |
| AWS access key | `AKIA...` | ✅ |
| Unlabeled random secret (`token = "..."`, entropy ≥ 4.0 bits/char) | `token = "Zx9qP2..."` | ✅ |
| Key printed into a notebook **output cell** | `print(api_key)` → saved in `.ipynb` output | ✅ |
| Known placeholder value | `"your-api-key-here"`, `"changeme"` | correctly ignored |

Verified by the test suite (`pytest -q`, 4/4 passing) against fixtures in
`tests/fixtures/` covering every row above, including a real `.ipynb` file
with a key leaked only in its output, not its source.

## Install

```bash
pip install -e .
```

Add to your repo's `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: local
    hooks:
      - id: ai-secrets-guard
        name: AI Secrets Guard
        entry: ai-secrets-guard
        language: system
        types_or: [text, jupyter]
```

Or run it directly:

```bash
ai-secrets-guard path/to/file.py notebook.ipynb
```

It exits non-zero and prints each finding (redacted, e.g. `sk-a...ABCD`) with
file and line number if anything is found, and exits `0` silently otherwise.

A GitHub Action in `.github/workflows/ci.yml` runs the same checks on every
push/PR as a backstop for anyone who skips the local hook.

## False positives

Add the exact leaked-looking string (or a unique substring of it) to
`.secretsignore`, one per line. Used in this repo's own `.secretsignore` to
allowlist the intentionally-fake keys in `tests/fixtures/`.

## Limitations (what I'd improve next)

- Detection is regex + entropy based, not a full secret-scanning engine like
  TruffleHog — it will miss key formats it doesn't have a pattern for and
  whose variable name doesn't contain `key`/`secret`/`token`/`password`.
- Entropy threshold (4.0 bits/char) is a fixed heuristic, not tuned against
  a large real-world leak dataset — it may still miss short secrets or flag
  unusual-but-benign strings in edge cases.
- No automatic key revocation — it only stops the commit; rotating the key
  at the provider is still a manual step.

---
name: local-llm
description: Run local Ollama or OpenAI-compatible CLI tasks for private OCR/vision, bulk classification, and strict JSON extraction at zero API cost. Use for local receipt/PDF/screenshot OCR or batch JSON triage; not for interactive coding or >32k context reasoning.
---

# Local LLM CLI (`ollama`)

Run fast, zero-cost, private local inference via the bundled PEP 723 `uv` script (`scripts/local-llm` inside this skill's directory).

- **Use for**: local vision/OCR on private files, high-volume `$0` classification/triage/JSON extraction, and prompt testing.
- **Do not use for**: interactive coding, multi-file refactoring, or >32k context reasoning.

## Setup & Flags

Resolve `LOCAL_LLM="<skill-dir>/scripts/local-llm"` from this `SKILL.md`'s directory, then check server availability (in restricted sandboxes, retry with localhost network permission before declaring Ollama unavailable):

```bash
"$LOCAL_LLM" --check
"$LOCAL_LLM" --help   # authoritative flag reference
```

Key safety defaults enforced in code (`tests/test_local_llm.py`): loopback-only (`--allow-remote` required otherwise), skips `*embed*` and `*-cloud`/`:cloud` models (`--allow-cloud` required otherwise), rejects non-finite `NaN`/`Infinity`, and falls back to prompt-enforced JSON + schema validation on HTTP `400`/`422`/`501`.

## Examples

```bash
# Text classification from stdin
"$LOCAL_LLM" --no-think "Classify this note into work, personal, or finance" < note.txt

# Deterministic JSON extraction
cat email.txt | "$LOCAL_LLM" --no-think --temperature 0 --json \
  --system "Return JSON with keys: category, urgency (low|med|high), summary." \
  "Triage this email"

# Strict JSON Schema + local vision OCR (stdin stays untouched unless --stdin is passed)
"$LOCAL_LLM" --model qwen2.5vl --no-think --temperature 0 \
  --schema '{"type":"object","properties":{"vendor":{"type":"string"},"total":{"type":"number"}},"required":["vendor","total"]}' \
  --image /path/to/receipt.jpg \
  "Extract vendor and total from this receipt"
```

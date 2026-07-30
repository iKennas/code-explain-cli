# code-explain-cli

Point at a Python file, function, or line range and get a **plain-English walkthrough**.
Works offline with an AST-based stub — set `OPENAI_API_KEY` if you want real LLM prose.

Handy when you're onboarding to a repo and don't want to bother a teammate for the fifth time today.

## Install

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Usage

```bash
# whole file (first 120 lines)
code-explain explain ./src/auth.py

# one function
code-explain explain ./src/auth.py --function verify_token

# line slice
code-explain explain ./src/auth.py --lines 40:88
```

## Layout

```
src/code_explain_cli/
  parser.py     AST / line extraction
  explainer.py  offline walkthrough + optional OpenAI
```

## Tests

```bash
pytest
```

MIT — see [LICENSE](LICENSE).

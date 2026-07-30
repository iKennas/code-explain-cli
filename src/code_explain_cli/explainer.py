"""Offline explainer — rule-based walkthrough without an LLM bill."""

from __future__ import annotations

import ast
import os
import re


def explain_slice(target: dict) -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return _openai_explain(target, key)
    return _stub_explain(target)


def _stub_explain(target: dict) -> str:
    code = target["code"]
    path = target["path"]
    loc = f"{path}:{target['start_line']}-{target['end_line']}"
    lines = []

    if target.get("kind") == "function":
        args = ", ".join(target.get("args") or []) or "(no args)"
        lines.append(
            f"This is `{target['name']}({args})` in {path} — "
            f"lines {target['start_line']}–{target['end_line']}."
        )
    else:
        lines.append(f"Here's a slice of {path} ({loc}).")

    try:
        tree = ast.parse(code)
    except SyntaxError:
        lines.append("The snippet isn't valid Python on its own — treating it as text.")
        return "\n\n".join(lines + [_text_walkthrough(code)])

    funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
    if funcs:
        for fn in funcs:
            lines.append(_explain_function(fn, code))
    else:
        lines.append(_explain_module_body(tree, code))

    lines.append(_complexity_note(tree))
    return "\n\n".join(lines)


def _explain_function(fn: ast.FunctionDef, code: str) -> str:
    parts = [f"**{fn.name}** takes {len(fn.args.args)} parameter(s)."]
    body = fn.body
    if not body:
        parts.append("The body is empty — probably a placeholder.")
        return " ".join(parts)

    if len(body) == 1 and isinstance(body[0], ast.Return):
        parts.append("It's a one-liner that immediately returns a value.")
    elif any(isinstance(n, (ast.For, ast.While)) for n in ast.walk(fn)):
        parts.append("There's a loop — walk the iterator with a tiny example in your head.")
    if any(isinstance(n, ast.If) for n in ast.walk(fn)):
        parts.append("Branching (`if`) handles different cases; check both paths.")
    if any(isinstance(n, ast.Try) for n in ast.walk(fn)):
        parts.append("Errors are caught in a `try` block — note what gets retried vs raised.")

    returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return)]
    if returns:
        parts.append(f"It returns in {len(returns)} place(s).")
    return " ".join(parts)


def _explain_module_body(tree: ast.Module, code: str) -> str:
    assigns = [n for n in tree.body if isinstance(n, ast.Assign)]
    exprs = [n for n in tree.body if isinstance(n, ast.Expr)]
    if assigns:
        names = []
        for node in assigns:
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.append(t.id)
        return f"Sets up variables: {', '.join(names) or 'some bindings'}."
    if exprs:
        return "Mostly top-level expressions — likely imports, logging, or side effects."
    return "Read top to bottom; each statement runs once at import or runtime."


def _complexity_note(tree: ast.AST) -> str:
    loops = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.For, ast.While)))
    if loops >= 2:
        return "Heads-up: nested loops often mean O(n²) unless there's an early exit."
    if loops == 1:
        return "Single loop → likely linear time over the collection."
    return "No loops spotted in this slice — probably constant or delegated work."


def _text_walkthrough(code: str) -> str:
    interesting = []
    for line in code.splitlines():
        s = line.strip()
        if s.startswith("def "):
            interesting.append(f"Defines {s.split('(')[0].replace('def ', '')}.")
        elif s.startswith("return "):
            interesting.append("Returns a value to the caller.")
        elif "raise " in s:
            interesting.append("Can raise an error on bad input.")
    return " ".join(interesting) or "Step through each line and say what changes in memory."


def _openai_explain(target: dict, api_key: str) -> str:
    import httpx

    prompt = (
        "Explain this code in plain English for a junior developer.\n\n"
        f"File: {target['path']}\n```\n{target['code']}\n```"
    )
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("CHAT_MODEL", "gpt-4o-mini")
    resp = httpx.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model, "messages": [{"role": "user", "content": prompt}]},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

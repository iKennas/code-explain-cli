"""Extract source slices from Python files."""

from __future__ import annotations

import ast
from pathlib import Path


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def extract_function(path: Path, name: str) -> dict:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            lines = source.splitlines()
            start = node.lineno - 1
            end = node.end_lineno or node.lineno
            snippet = "\n".join(lines[start:end])
            return {
                "kind": "function",
                "name": name,
                "path": str(path),
                "start_line": node.lineno,
                "end_line": end,
                "code": snippet,
                "args": [a.arg for a in node.args.args],
            }
    raise ValueError(f"function '{name}' not found in {path}")


def extract_lines(path: Path, start: int, end: int) -> dict:
    lines = read_lines(path)
    if start < 1 or end > len(lines) or start > end:
        raise ValueError(f"invalid line range {start}-{end} (file has {len(lines)} lines)")
    snippet = "\n".join(lines[start - 1 : end])
    return {
        "kind": "lines",
        "path": str(path),
        "start_line": start,
        "end_line": end,
        "code": snippet,
    }


def parse_target(path: Path, function: str | None, line_range: str | None) -> dict:
    if function:
        return extract_function(path, function)
    if line_range:
        if ":" not in line_range:
            raise ValueError("line range must look like 10:25")
        a, b = line_range.split(":", 1)
        return extract_lines(path, int(a), int(b))
    # whole file (cap length for sanity)
    lines = read_lines(path)
    end = min(len(lines), 120)
    return extract_lines(path, 1, end)

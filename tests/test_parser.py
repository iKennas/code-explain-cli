from pathlib import Path

import pytest

from code_explain_cli.parser import extract_function, extract_lines, parse_target

FIXTURE = Path(__file__).parent / "fixtures" / "sample.py"


def test_extract_function():
    out = extract_function(FIXTURE, "add")
    assert out["name"] == "add"
    assert "return" in out["code"]
    assert out["args"] == ["a", "b"]


def test_extract_lines():
    out = extract_lines(FIXTURE, 1, 5)
    assert out["start_line"] == 1
    assert "def add" in out["code"]


def test_parse_target_requires_selector_for_big_files():
    out = parse_target(FIXTURE, "find_max", None)
    assert out["kind"] == "function"


def test_missing_function_raises():
    with pytest.raises(ValueError, match="not found"):
        extract_function(FIXTURE, "nope")

from pathlib import Path

from code_explain_cli.explainer import explain_slice
from code_explain_cli.parser import extract_function

FIXTURE = Path(__file__).parent / "fixtures" / "sample.py"


def test_stub_explain_mentions_function():
    target = extract_function(FIXTURE, "find_max")
    text = explain_slice(target)
    assert "find_max" in text
    assert "loop" in text.lower()


def test_stub_explain_add():
    target = extract_function(FIXTURE, "add")
    text = explain_slice(target)
    assert "add" in text
    assert len(text) > 40

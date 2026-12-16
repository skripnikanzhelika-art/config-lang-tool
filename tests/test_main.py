"""Tests for all language constructs."""
import pytest
from src.main import parse_text, evaluate, to_xml


def test_number():
    assert parse_text("x = 42")[0][2] == ("number", 42)


def test_string():
    assert parse_text('s = @"hi"')[0][2] == ("string", "hi")


def test_array():
    assert parse_text("a = '( 1 2 )")[0][2][0] == "array"


def test_nested_array():
    res = parse_text("a = '( 1 '( 2 ) )")
    assert res[0][2][1][0] == "array"


def test_comment():
    assert len(parse_text("<!-- c -->\nx = 1")) == 1


def test_eval():
    _, ev = evaluate(parse_text("x = 1\n#{x}"))
    assert ev[0][0] == "x"


def test_undefined():
    with pytest.raises(ValueError):
        evaluate(parse_text("#{nope}"))


def test_syntax_error():
    with pytest.raises(SyntaxError):
        parse_text("x = ")


def test_xml():
    xml = to_xml(*evaluate(parse_text("x = 1\n#{x}")))
    assert "<config>" in xml and "<evaluation" in xml

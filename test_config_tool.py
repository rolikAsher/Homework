import pytest
from config_tool import Parser, SyntaxError


# ---------- ЧИСЛА ----------

def test_number():
    assert Parser("10.5").parse() == 10.5


# ---------- СЛОВАРИ ----------

def test_simple_dict():
    text = "@{ a = 1.0; b = 2.0; }"
    assert Parser(text).parse() == {
        "a": 1.0,
        "b": 2.0
    }


def test_nested_dict():
    text = "@{ a = @{ b = 2.0; }; }"
    assert Parser(text).parse() == {
        "a": {
            "b": 2.0
        }
    }


# ---------- КОНСТАНТЫ ----------

def test_constant_declaration():
    p = Parser("10.0 -> PI;")
    p.parse()
    assert p.constants["PI"] == 10.0


def test_constant_usage():
    text = "10.0 -> X; @{ value = |X|; }"
    assert Parser(text).parse() == {
        "value": 10.0
    }


def test_multiple_constants():
    text = """
    1.0 -> A;
    2.0 -> B;
    @{
        x = |A|;
        y = |B|;
    }
    """
    assert Parser(text).parse() == {
        "x": 1.0,
        "y": 2.0
    }


# ---------- ОШИБКИ ----------

def test_unknown_constant_error():
    with pytest.raises(SyntaxError):
        Parser("|UNDEF|").parse()


def test_missing_semicolon_error():
    with pytest.raises(SyntaxError):
        Parser("@{ a = 1.0 }").parse()


def test_invalid_number_error():
    with pytest.raises(SyntaxError):
        Parser("abc").parse()

#python -m pytest test_config_tool.py

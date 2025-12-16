import subprocess
import yaml
import sys
from pathlib import Path


def run_tool(input_text: str):
    input_file = Path("temp_input.txt")
    output_file = Path("temp_output.yaml")

    input_file.write_text(input_text, encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "config_tool.py",
         "--input", str(input_file),
         "--output", str(output_file)],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stdout + result.stderr)

    data = yaml.safe_load(output_file.read_text(encoding="utf-8"))

    input_file.unlink()
    output_file.unlink()

    return data


def test_number():
    assert run_tool("10.5") == 10.5


def test_dictionary():
    assert run_tool("@{ a = 1.0; b = 2.0; }") == {
        "a": 1.0,
        "b": 2.0
    }


def test_constant_declaration_and_usage():
    text = """
    10.0 -> PI;
    @{ value = |PI|; }
    """
    assert run_tool(text) == {
        "value": 10.0
    }


def test_nested_dictionary():
    text = """
    @{
        outer = @{
            inner = 3.14;
        };
    }
    """
    assert run_tool(text) == {
        "outer": {
            "inner": 3.14
        }
    }


def test_unknown_constant_error():
    try:
        run_tool("@{ a = |X|; }")
        assert False
    except RuntimeError as e:
        assert "Неизвестная константа" in str(e)

#python -m pytest

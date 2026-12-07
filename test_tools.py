import pytest
from tools import calculator

def test_rejects_code_injection():
    result = calculator("__import__('os').getcwd()")
    assert result.startswith("Error")

def test_parentheses():
    assert calculator("12 * (3 + 4)") == "84"

def test_division_by_zero_returns_error():
    result = calculator("10 / 0")
    assert result.startswith("Error")

def test_basic_addition():
    assert calculator("2 + 3") == "5"

def test_rejects_huge_exponent():
    result = calculator("9 ** 99999")
    assert result.startswith("Error")
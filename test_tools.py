import pytest
from tools import calculator, read_file, fetch_page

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


def test_reads_file_in_workspace():
    result = read_file("notes.txt")
    assert "Meeting notes" in result


def test_missing_file_returns_error():
    result = read_file("missing.txt")
    assert result.startswith("Error")


def test_blocks_path_traversal():
    result = read_file("../.env")
    assert result.startswith("Error: access denied")


def test_blocks_absolute_path():
    result = read_file("C:/Windows/win.ini")
    assert result.startswith("Error: access denied")


def test_rejects_non_http_url():
    assert fetch_page("ftp://example.com").startswith("Error")


def test_rejects_file_url():
    assert fetch_page("file://C:/Windows/win.ini").startswith("Error")


def test_rejects_localhost():
    assert fetch_page("http://localhost").startswith("Error")


def test_rejects_private_ip():
    assert fetch_page("http://192.168.1.1").startswith("Error")


def test_fetches_real_page():
    result = fetch_page("https://example.com")
    assert "Example Domain" in result
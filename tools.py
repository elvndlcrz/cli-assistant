import ast
import operator
import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

WORKSPACE = Path(__file__).parent / "workspace"
MAX_CHARS = 5000

MAX_PAGE_CHARS = 5000

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,   # negative numbers like -5
}


def _evaluate(node: ast.AST) -> float:
    """Recursively calculate an AST node, allowing only numbers and safe math operators.

    Raises ValueError for anything else (names, function calls, imports),
    which blocks code injection.
    """
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_OPERATORS:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("Exponent too large")
        return ALLOWED_OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_OPERATORS:
        return ALLOWED_OPERATORS[type(node.op)](_evaluate(node.operand))
    raise ValueError("Only numbers and + - * / ** are allowed")


def calculator(expression: str) -> str:
    """Safely evaluate a math expression like '12 * (3 + 4)'."""
    try:
        tree = ast.parse(expression, mode="eval")
        result = _evaluate(tree.body)
        return str(result)
    except ZeroDivisionError:
        return "Error: division by zero"
    except (ValueError, SyntaxError) as e:
        return f"Error: {e}"


def read_file(filename: str) -> str:
    """Read a text file from the workspace folder."""
    try:
        workspace = WORKSPACE.resolve()
        target = (workspace / filename).resolve()

        if not target.is_relative_to(workspace):
            return "Error: access denied. Only files inside the workspace folder can be read."
        if not target.is_file():
            return f"Error: file not found: {filename}"

        text = target.read_text(encoding="utf-8")
        if len(text) > MAX_CHARS:
            return text[:MAX_CHARS] + f"\n\n[Truncated: showing first {MAX_CHARS} characters]"
        return text
    except UnicodeDecodeError:
        return "Error: this file is not a text file."
    except OSError as e:
        return f"Error: could not read file ({e})"


def _check_url(url: str) -> str | None:
    """Return an error message if the URL is unsafe, or None if it's OK."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return "Only http and https URLs are allowed."
    if not parsed.hostname:
        return "Invalid URL."
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(parsed.hostname))
    except (socket.gaierror, ValueError):
        return "Could not find that website."
    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
        return "Access to local or private network address is not allowed."
    return None


def fetch_page(url: str) -> str:
    """Fetch a web page and return its readable text."""
    problem = _check_url(url)
    if problem:
        return f"Error: {problem}"

    try:
        response = httpx.get(
            url,
            timeout=10,
            follow_redirects=True,
            headers={"User-Agent": "cli-assistant/1.0"},
        )
        response.raise_for_status()
    except httpx.TimeoutException():
        return "Error: the website took too long to respond."
    except httpx.HTTPStatusError as e:
        return f"Error: the website returned status {e.response.status_code}."
    except httpx.RequestError as e:
        return f"Error: could not reach the website ({e})."

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    text = " ".join(soup.get_text(separator=" ").split())

    if len(text) > MAX_PAGE_CHARS:
        return text[:MAX_PAGE_CHARS] + f"\n\n[Truncated: showing first {MAX_PAGE_CHARS} characters]"
    return text
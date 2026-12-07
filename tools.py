import ast
import operator
from pathlib import Path

WORKSPACE = Path(__file__).parent / "workspace"
MAX_CHARS = 5000

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,   # negative numbers like -5
}


def _evaluate(node):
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
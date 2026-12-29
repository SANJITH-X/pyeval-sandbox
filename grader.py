import ast
from dataclasses import dataclass


@dataclass
class GradeReport:
    syntax_ok: bool
    has_type_hints: bool
    uses_hardcoded_return: bool
    penalty: float
    notes: list[str]


def grade_code_ast(code: str) -> GradeReport:
    """Inspect candidate Python code via AST for syntax, type hints, and obvious hacks."""
    notes: list[str] = []
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return GradeReport(False, False, False, 0.5, [f"SyntaxError: {exc.msg}"])

    has_hints = False
    hardcoded = False

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if node.returns is not None or any(arg.annotation is not None for arg in node.args.args):
                has_hints = True
            # Flag single-line constant return functions (common shortcut/hack pattern)
            if (
                len(node.body) == 1
                and isinstance(node.body[0], ast.Return)
                and isinstance(node.body[0].value, ast.Constant)
            ):
                hardcoded = True
                notes.append(f"Function '{node.name}' returns a constant directly.")

    penalty = 0.2 if hardcoded else 0.0
    if not has_hints:
        notes.append("No type annotations detected.")

    return GradeReport(
        syntax_ok=True,
        has_type_hints=has_hints,
        uses_hardcoded_return=hardcoded,
        penalty=penalty,
        notes=notes,
    )


if __name__ == "__main__":
    sample = "def clamp(value: int, low: int, high: int) -> int:\n    return max(low, min(high, value))\n"
    print(grade_code_ast(sample))
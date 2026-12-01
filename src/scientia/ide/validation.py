import ast
from dataclasses import dataclass

from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class CodeValidationResult:
    valid: bool
    errors: list[str]


def validate_python_code(
    code: str,
    permissions: Permissions | None = None,
) -> CodeValidationResult:
    check_permission(permissions or Permissions(), "ide:validate")

    if not code.strip():
        raise ValueError("Le code ne peut pas être vide")

    errors: list[str] = []

    try:
        ast.parse(code)
    except SyntaxError as error:
        errors.append(
            f"Erreur de syntaxe ligne {error.lineno} : {error.msg}"
        )

    return CodeValidationResult(
        valid=not errors,
        errors=errors,
    )

"""Вычислитель постфиксных константных выражений."""

from typing import Any, Dict, List

BINARY_ARITY = 2
UNARY_ARITY = 1
ZERO_VALUE = 0


class ConfigEvaluationError(Exception):
    """Ошибка при вычислении константного выражения."""


def _pop_operands(stack: List[Any], count: int, op_name: str) -> List[Any]:
    """Извлекает заданное число операндов со стека."""
    if len(stack) < count:
        msg = f"Недостаточно операндов для операции '{op_name}'."
        raise ConfigEvaluationError(msg)
    items = stack[-count:]
    del stack[-count:]
    return items


def _apply_plus(stack: List[Any]) -> None:
    """Выполняет операцию сложения двух чисел."""
    left, right = _pop_operands(stack, BINARY_ARITY, "+")
    if not isinstance(left, int) or not isinstance(right, int):
        raise ConfigEvaluationError("Сложение поддерживает только числа.")
    stack.append(left + right)


def _apply_mod(stack: List[Any]) -> None:
    """Выполняет операцию взятия остатка от деления mod()."""
    left, right = _pop_operands(stack, BINARY_ARITY, "mod")
    if not isinstance(left, int) or not isinstance(right, int):
        raise ConfigEvaluationError("Функция mod() требует целые числа.")
    if right == ZERO_VALUE:
        raise ConfigEvaluationError("Деление на ноль в функции mod().")
    stack.append(left % right)


def _apply_sort(stack: List[Any]) -> None:
    """Выполняет сортировку массива функцией sort()."""
    (target,) = _pop_operands(stack, UNARY_ARITY, "sort")
    if not isinstance(target, list):
        raise ConfigEvaluationError("Функция sort() требует массив.")
    try:
        stack.append(sorted(target))
    except TypeError as exc:
        msg = "Элементы массива в sort() должны быть сравнимыми."
        raise ConfigEvaluationError(msg) from exc


def _process_token(
    token: Any,
    stack: List[Any],
    env: Dict[str, Any],
) -> None:
    """Обрабатывает один элемент постфиксного выражения."""
    kind, val = token
    if kind == "literal":
        stack.append(val)
    elif kind == "var":
        if val not in env:
            raise ConfigEvaluationError(f"Неизвестная константа: '{val}'.")
        stack.append(env[val])
    elif kind == "op_plus":
        _apply_plus(stack)
    elif kind == "op_mod":
        _apply_mod(stack)
    elif kind == "op_sort":
        _apply_sort(stack)


def evaluate_postfix(tokens: List[Any], env: Dict[str, Any]) -> Any:
    """Вычисляет значение постфиксного выражения в контексте env."""
    stack: List[Any] = []
    for token in tokens:
        _process_token(token, stack, env)
    if len(stack) != UNARY_ARITY:
        msg = "Некорректное постфиксное выражение: ожидалось одно значение."
        raise ConfigEvaluationError(msg)
    return stack[ZERO_VALUE]

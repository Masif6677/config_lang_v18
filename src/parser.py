"""Синтаксический разбор и трансляция конфигурации в словарь Python."""

from typing import Any, Dict, List

from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError

from src.evaluator import ConfigEvaluationError, evaluate_postfix
from src.grammar import CONFIG_GRAMMAR


class ConfigSyntaxError(Exception):
    """Ошибка синтаксиса входного конфигурационного файла."""


class ConfigTransformer(Transformer):
    """Преобразует дерево разбора Lark в словарь констант."""

    def __init__(self) -> None:
        """Инициализирует окружение констант."""
        super().__init__()
        self.constants: Dict[str, Any] = {}

    def start(self, items: List[Any]) -> Dict[str, Any]:
        """Возвращает итоговый словарь объявленных констант."""
        return dict(self.constants)

    def const_decl(self, items: List[Any]) -> None:
        """Регистрирует новую константу в окружении."""
        name_token, val = items
        name = str(name_token)
        self.constants[name] = val

    def number(self, items: List[Any]) -> int:
        """Преобразует числовой токен в целое число."""
        return int(items[0])

    def array(self, items: List[Any]) -> List[Any]:
        """Формирует список значений массива."""
        return [item for item in items if item is not None]

    def var_ref(self, items: List[Any]) -> tuple:
        """Формирует токен ссылки на переменную."""
        return ("var", str(items[0]))

    def op_plus(self, items: List[Any]) -> tuple:
        """Формирует токен операции сложения."""
        return ("op_plus", "+")

    def op_mod(self, items: List[Any]) -> tuple:
        """Формирует токен функции mod()."""
        return ("op_mod", "mod")

    def op_sort(self, items: List[Any]) -> tuple:
        """Формирует токен функции sort()."""
        return ("op_sort", "sort")

    def const_expr(self, items: List[Any]) -> Any:
        """Вычисляет постфиксное константное выражение."""
        tokens = []
        for item in items:
            if isinstance(item, tuple):
                tokens.append(item)
            else:
                tokens.append(("literal", item))
        return evaluate_postfix(tokens, self.constants)


def parse_config(text: str) -> Dict[str, Any]:
    """Разбирает текст на учебном языке и возвращает словарь значений."""
    parser = Lark(CONFIG_GRAMMAR, start="start", parser="lalr")
    try:
        tree = parser.parse(text)
    except UnexpectedInput as exc:
        msg = f"Синтаксическая ошибка: строка {exc.line}, столбец {exc.column}."
        raise ConfigSyntaxError(msg) from exc
    transformer = ConfigTransformer()
    try:
        return transformer.transform(tree)
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigEvaluationError):
            raise ConfigSyntaxError(str(exc.orig_exc)) from exc
        raise
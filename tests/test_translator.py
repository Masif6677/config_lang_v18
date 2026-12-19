"""Модульные тесты для транслятора учебного конфигурационного языка."""

from pathlib import Path
import pytest
import yaml

from src.cli import main
from src.parser import ConfigSyntaxError, parse_config


def test_numbers_and_comments() -> None:
    """Проверяет разбор целых чисел и комментариев обоих типов."""
    text = """
    C Однострочный комментарий
    {- Многострочный
       комментарий -}
    pos: 42;
    neg: -15;
    plusNum: +7;
    """
    assert parse_config(text) == {"pos": 42, "neg": -15, "plusNum": 7}


def test_nested_arrays() -> None:
    """Проверяет разбор вложенных массивов."""
    text = "matrix: << << 1, 2 >>, << 3, -4 >> >>;"
    assert parse_config(text) == {"matrix": [[1, 2], [3, -4]]}


def test_postfix_operations() -> None:
    """Проверяет вычисление сложения, mod() и sort()."""
    text = """
    base: 10;
    added: ^[base 5 +];
    rem: ^[added 4 mod];
    unsorted: << 9, 1, 5, 2 >>;
    ordered: ^[unsorted sort];
    """
    result = parse_config(text)
    assert result["added"] == 15
    assert result["rem"] == 3
    assert result["ordered"] == [1, 2, 5, 9]


def test_syntax_error_reported() -> None:
    """Проверяет генерацию ошибки при неверном синтаксисе."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("bad: 123")


def test_unknown_constant_error() -> None:
    """Проверяет ошибку при обращении к необъявленной константе."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("val: ^[missing 1 +];")


def test_cli_end_to_end(tmp_path: Path) -> None:
    """Проверяет полный цикл работы CLI от входного файла до YAML."""
    in_file = tmp_path / "in.conf"
    out_file = tmp_path / "out.yaml"
    in_file.write_text("a: 3;\nb: ^[a 4 +];\n", encoding="utf-8")

    code = main(["-i", str(in_file), "-o", str(out_file)])
    assert code == 0
    loaded = yaml.safe_load(out_file.read_text(encoding="utf-8"))
    assert loaded == {"a": 3, "b": 7}

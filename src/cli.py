"""Интерфейс командной строки для транслятора конфигурации."""

import argparse
from pathlib import Path
import sys
from typing import List, Optional

import yaml

from src.parser import ConfigSyntaxError, parse_config

EXIT_ERROR = 1


def build_arg_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в YAML."
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному конфигурационному файлу.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному YAML-файлу.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Запускает чтение, трансляцию и сохранение конфигурации."""
    args = build_arg_parser().parse_args(argv)
    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        raw_text = input_path.read_text(encoding="utf-8")
        result = parse_config(raw_text)
        yaml_text = yaml.safe_dump(result, allow_unicode=True, sort_keys=False)
        output_path.write_text(yaml_text, encoding="utf-8")
    except (OSError, ConfigSyntaxError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


"""Чтение и запись данных фильмотеки в формате JSON."""

import json
from pathlib import Path

from exceptions.custom_exceptions import (
    InvalidJsonError,
    StorageReadError,
    StorageWriteError,
)

FILE_PATH: Path = (
    Path(__file__).resolve().parent.parent / "data" / "movies.json"
)


def write_json(data: list[dict[str, int | str]]) -> None:
    """Записать данные фильмотеки в JSON-файл.

    Args:
        data: Список словарей с данными фильмов.

    Raises:
        StorageWriteError: Если не удалось записать данные в файл.

    """
    try:
        with open(FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.write("\n")

    except OSError as e:
        raise StorageWriteError("Ошибка записи файла") from e


def read_json() -> list[dict[str, int | str]]:
    """Прочитать данные фильмотеки из JSON-файла.

    Returns:
        Список словарей с данными фильмов.

    Raises:
        StorageReadError: Если не удалось прочитать файл.
        InvalidJsonError: Если файл содержит некорректный JSON.

    """
    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            return json.load(file)

    except OSError as e:
        raise StorageReadError("Ошибка чтения файла") from e

    except json.JSONDecodeError as e:
        raise InvalidJsonError("Некорректный JSON") from e

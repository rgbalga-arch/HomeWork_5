
"""Модульные тесты чтения и записи данных в JSON-файл."""

import json
from pathlib import Path

import pytest

from exceptions.custom_exceptions import (
    InvalidJsonError,
    StorageReadError,
    StorageWriteError,
)
from storage import json_read_write


def test_read_json(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить чтение корректных данных из JSON-файла."""
    test_file = tmp_path / "test_movies.json"

    test_file.write_text(
        '[{"title": "Titanic", "year": 1997, '
        '"description": "История любви"}]',
        encoding="utf-8",
    )

    monkeypatch.setattr(json_read_write, "FILE_PATH", test_file)

    result = json_read_write.read_json()

    assert len(result) == 1
    assert result[0]["title"] == "Titanic"
    assert result[0]["year"] == 1997
    assert result[0]["description"] == "История любви"


def test_file_not_found(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить исключение при отсутствии JSON-файла."""
    test_file = tmp_path / "missing.json"

    monkeypatch.setattr(json_read_write, "FILE_PATH", test_file)

    with pytest.raises(StorageReadError):
        json_read_write.read_json()


def test_empty_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить исключение при чтении пустого файла."""
    test_file = tmp_path / "empty.json"

    test_file.touch()

    monkeypatch.setattr(json_read_write, "FILE_PATH", test_file)

    with pytest.raises(InvalidJsonError):
        json_read_write.read_json()


def test_invalid_json(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить исключение при чтении некорректного JSON."""
    test_file = tmp_path / "invalid.json"

    test_file.write_text(
        '{"title": "Titanic"',
        encoding="utf-8",
    )

    monkeypatch.setattr(json_read_write, "FILE_PATH", test_file)

    with pytest.raises(InvalidJsonError):
        json_read_write.read_json()


def test_write_json(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить запись данных и содержимое созданного JSON-файла."""
    test_file = tmp_path / "test_movies.json"

    data: list[dict[str, int | str]] = [
        {
            "title": "Titanic",
            "year": 1997,
            "description": "История любви",
        },
    ]

    monkeypatch.setattr(json_read_write, "FILE_PATH", test_file)

    json_read_write.write_json(data)

    assert test_file.exists()

    content = test_file.read_text(encoding="utf-8")
    result = json.loads(content)

    assert result == data


def test_write_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить исключение при невозможности записи в файл."""
    data: list[dict[str, int | str]] = [
        {
            "title": "Titanic",
            "year": 1997,
        },
    ]

    test_file = tmp_path / "folder"
    test_file.mkdir()

    monkeypatch.setattr(json_read_write, "FILE_PATH", test_file)

    with pytest.raises(StorageWriteError):
        json_read_write.write_json(data)


"""Модульные тесты загрузки, сохранения и генерации ID фильмов."""

import pytest
from pydantic import ValidationError

from schemas import movies_file


@pytest.mark.parametrize(
    "ids, expected",
    [
        ([], 1),
        ([1], 2),
        ([1, 2, 3], 4),
        ([1, 3, 8, 5], 9),
    ],
)
def test_generate_id(
    monkeypatch: pytest.MonkeyPatch,
    ids: list[int],
    expected: int,
) -> None:
    """Проверить генерацию ID для различных списков фильмов."""
    movies: list[movies_file.Movie] = [
        movies_file.Movie(
            id=i,
            title=f"Movie {i}",
            year=2000,
            description="Test description",
        )
        for i in ids
    ]

    monkeypatch.setattr(movies_file, "movies_list", movies)

    result = movies_file.generate_id()

    assert result == expected


def test_load_movies(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверить загрузку фильмов из корректных данных."""
    data: list[dict[str, int | str]] = [
        {
            "id": 1,
            "title": "Titanic",
            "year": 1997,
            "description": "История любви",
        },
    ]

    monkeypatch.setattr(movies_file, "read_json", lambda: data)

    result = movies_file.load_movies()

    assert len(result) == 1
    assert isinstance(result[0], movies_file.Movie)
    assert result[0].id == 1
    assert result[0].title == "Titanic"
    assert result[0].year == 1997
    assert result[0].description == "История любви"


def test_load_movies_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверить загрузку пустого списка фильмов."""
    data: list[dict[str, int | str]] = []

    monkeypatch.setattr(movies_file, "read_json", lambda: data)

    result = movies_file.load_movies()

    assert result == []


def test_load_movies_invalid_data(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверить ошибку валидации при загрузке неполных данных."""
    data: list[dict[str, int | str]] = [
        {
            "id": 1,
            "title": "Titanic",
            "description": "История любви",
        },
    ]

    monkeypatch.setattr(movies_file, "read_json", lambda: data)

    with pytest.raises(ValidationError):
        movies_file.load_movies()


def test_save_movies(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверить преобразование и сохранение данных фильма."""
    movie = movies_file.Movie(
        id=1,
        title="Titanic",
        year=1997,
        description="История любви",
    )

    written_data: list[list[dict[str, int | str]]] = []

    def fake_write_json(data: list[dict[str, int | str]]) -> None:
        """Сохранить переданные данные без записи в файл."""
        written_data.append(data)

    monkeypatch.setattr(movies_file, "movies_list", [movie])
    monkeypatch.setattr(movies_file, "write_json", fake_write_json)

    movies_file.save_movies()

    assert written_data == [
        [
            {
                "id": 1,
                "title": "Titanic",
                "year": 1997,
                "description": "История любви",
            },
        ],
    ]


def test_save_movies_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверить сохранение пустого списка фильмов."""
    written_data: list[list[dict[str, int | str]]] = []

    def fake_write_json(data: list[dict[str, int | str]]) -> None:
        """Сохранить переданные данные без записи в файл."""
        written_data.append(data)

    monkeypatch.setattr(movies_file, "movies_list", [])
    monkeypatch.setattr(movies_file, "write_json", fake_write_json)

    movies_file.save_movies()

    assert written_data == [[]]

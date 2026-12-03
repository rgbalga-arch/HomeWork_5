
"""Тесты API-маршрутов для работы с фильмами."""

import pytest
from fastapi.testclient import TestClient

from app import app
from routers.api import movies as api_movies
from schemas import movies_file

client: TestClient = TestClient(app)


@pytest.fixture
def test_movies(
    monkeypatch: pytest.MonkeyPatch,
) -> list[movies_file.Movie]:
    """Подготовить изолированный список фильмов для тестирования."""
    movies: list[movies_file.Movie] = [
        movies_file.Movie(
            id=1,
            title="Titanic",
            year=1997,
            description="История любви",
        ),
        movies_file.Movie(
            id=2,
            title="Avatar",
            year=2009,
            description="Фантастический фильм",
        ),
    ]

    monkeypatch.setattr(movies_file, "movies_list", movies)
    monkeypatch.setattr(api_movies, "movies_list", movies)
    monkeypatch.setattr(api_movies, "save_movies", lambda: None)

    return movies


def test_get_movies(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить получение списка всех фильмов."""
    response = client.get("/api/movies/")

    assert response.status_code == 200
    assert response.json() == [
        movie.model_dump() for movie in test_movies
    ]


def test_get_movies_empty(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить получение пустого списка фильмов."""
    test_movies.clear()

    response = client.get("/api/movies/")

    assert response.status_code == 200
    assert response.json() == []


def test_get_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить получение фильма по идентификатору."""
    response = client.get("/api/movies/2")

    assert response.status_code == 200
    assert response.json() == test_movies[1].model_dump()


def test_get_movie_not_found(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить запрос несуществующего фильма."""
    response = client.get("/api/movies/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Фильм не найден"}


def test_get_movie_invalid_id(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить запрос с некорректным типом идентификатора."""
    response = client.get("/api/movies/incorrect")

    assert response.status_code == 422


def test_create_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить создание фильма через API."""
    response = client.post(
        "/api/movies/",
        json={
            "title": "Interstellar",
            "year": 2014,
            "description": "Путешествие в космос",
        },
    )

    assert response.status_code == 201
    assert len(test_movies) == 3

    assert response.json() == {
        "id": 3,
        "title": "Interstellar",
        "year": 2014,
        "description": "Путешествие в космос",
    }

    assert test_movies[-1].model_dump() == response.json()


def test_create_movie_invalid_year(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить создание фильма с некорректным годом."""
    response = client.post(
        "/api/movies/",
        json={
            "title": "Interstellar",
            "year": "incorrect",
            "description": "Test description",
        },
    )

    assert response.status_code == 422
    assert len(test_movies) == 2


def test_create_movie_missing_title(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить создание фильма без обязательного названия."""
    response = client.post(
        "/api/movies/",
        json={
            "year": 2014,
            "description": "Test description",
        },
    )

    assert response.status_code == 422
    assert len(test_movies) == 2


def test_update_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить обновление существующего фильма."""
    response = client.put(
        "/api/movies/2",
        json={
            "title": "Avatar Updated",
            "year": 2010,
            "description": "Обновлённое описание",
        },
    )

    assert response.status_code == 200
    assert len(test_movies) == 2

    assert response.json() == {
        "id": 2,
        "title": "Avatar Updated",
        "year": 2010,
        "description": "Обновлённое описание",
    }

    assert test_movies[1].model_dump() == response.json()
    assert test_movies[0].title == "Titanic"


def test_update_movie_not_found(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить обновление несуществующего фильма."""
    original = [movie.model_dump() for movie in test_movies]

    response = client.put(
        "/api/movies/999",
        json={
            "title": "Unknown Movie",
            "year": 2020,
            "description": "Описание фильма",
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Фильм не найден"}
    assert [movie.model_dump() for movie in test_movies] == original


def test_update_movie_invalid_id(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить обновление фильма с некорректным ID."""
    original = [movie.model_dump() for movie in test_movies]

    response = client.put(
        "/api/movies/incorrect",
        json={
            "title": "Avatar Updated",
            "year": 2010,
            "description": "Обновлённое описание",
        },
    )

    assert response.status_code == 422
    assert [movie.model_dump() for movie in test_movies] == original


def test_update_movie_invalid_year(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить обновление фильма с некорректным годом."""
    original = [movie.model_dump() for movie in test_movies]

    response = client.put(
        "/api/movies/1",
        json={
            "title": "Titanic Updated",
            "year": "incorrect",
            "description": "Обновлённое описание",
        },
    )

    assert response.status_code == 422
    assert [movie.model_dump() for movie in test_movies] == original


def test_update_movie_missing_title(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить обновление фильма без названия."""
    original = [movie.model_dump() for movie in test_movies]

    response = client.put(
        "/api/movies/1",
        json={
            "year": 1997,
            "description": "Обновлённое описание",
        },
    )

    assert response.status_code == 422
    assert [movie.model_dump() for movie in test_movies] == original


def test_delete_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить удаление существующего фильма."""
    response = client.delete("/api/movies/2")

    assert response.status_code == 204
    assert response.content == b""
    assert len(test_movies) == 1
    assert test_movies[0].id == 1
    assert test_movies[0].title == "Titanic"


def test_delete_movie_not_found(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить удаление несуществующего фильма."""
    original = [movie.model_dump() for movie in test_movies]

    response = client.delete("/api/movies/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Фильм не найден"}
    assert [movie.model_dump() for movie in test_movies] == original


def test_delete_movie_invalid_id(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить удаление фильма с некорректным ID."""
    original = [movie.model_dump() for movie in test_movies]

    response = client.delete("/api/movies/incorrect")

    assert response.status_code == 422
    assert [movie.model_dump() for movie in test_movies] == original

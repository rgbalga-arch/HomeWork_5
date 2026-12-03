
"""Тесты HTML-маршрутов веб-приложения «Моя фильмотека»."""

import pytest
from fastapi.testclient import TestClient

from app import app
from routers import main_page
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
    monkeypatch.setattr(main_page, "movies_list", movies)
    monkeypatch.setattr(main_page, "save_movies", lambda: None)

    return movies


@pytest.mark.parametrize(
    "url",
    [
        "/",
        "/add",
        "/show-all",
        "/find",
        "/edit",
        "/delete",
        "/about/",
    ],
)
def test_pages(
    url: str,
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить доступность всех HTML-страниц."""
    response = client.get(url)

    assert response.status_code == 200


def test_show_all_movies(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить отображение всех фильмов фильмотеки."""
    response = client.get("/show-all")

    assert response.status_code == 200
    assert "Titanic" in response.text
    assert "Avatar" in response.text


def test_find_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить поиск фильма по названию."""
    response = client.get(
        "/find",
        params={"title": "Titanic"},
    )

    assert response.status_code == 200
    assert "Titanic" in response.text


def test_find_movie_case_insensitive(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить поиск фильма без учёта регистра."""
    response = client.get(
        "/find",
        params={"title": "titanic"},
    )

    assert response.status_code == 200
    assert "Titanic" in response.text


def test_add_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить добавление фильма с корректными данными."""
    response = client.post(
        "/add",
        data={
            "title": "Interstellar",
            "year": 2014,
            "description": "Путешествие в космос",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert len(test_movies) == 3

    movie = test_movies[-1]

    assert movie.id == 3
    assert movie.title == "Interstellar"
    assert movie.year == 2014
    assert movie.description == "Путешествие в космос"


def test_add_movie_invalid_year(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить ошибку при добавлении фильма с неверным годом."""
    response = client.post(
        "/add",
        data={
            "title": "Interstellar",
            "year": "incorrect",
            "description": "Test description",
        },
        follow_redirects=False,
    )

    assert response.status_code == 422
    assert len(test_movies) == 2


def test_add_movie_missing_title(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить ошибку при отсутствии обязательного названия."""
    response = client.post(
        "/add",
        data={
            "year": 2014,
            "description": "Test description",
        },
        follow_redirects=False,
    )

    assert response.status_code == 422
    assert len(test_movies) == 2


def test_edit_movie_page(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить отображение страницы редактирования фильма."""
    response = client.get(
        "/edit",
        params={"title": "Titanic"},
    )

    assert response.status_code == 200
    assert "Titanic" in response.text
    assert "1997" in response.text


def test_edit_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить изменение данных фильма с сохранением его ID."""
    response = client.post(
        "/edit",
        data={
            "old_title": "Titanic",
            "title": "Titanic Updated",
            "year": 1998,
            "description": "Новое описание",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert len(test_movies) == 2

    movie = test_movies[0]

    assert movie.id == 1
    assert movie.title == "Titanic Updated"
    assert movie.year == 1998
    assert movie.description == "Новое описание"


def test_edit_movie_not_found(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить попытку редактирования несуществующего фильма."""
    response = client.post(
        "/edit",
        data={
            "old_title": "Unknown Movie",
            "title": "New Movie",
            "year": 2020,
            "description": "Test description",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert len(test_movies) == 2
    assert test_movies[0].title == "Titanic"
    assert test_movies[1].title == "Avatar"


def test_delete_movie_page(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить отображение страницы удаления фильма."""
    response = client.get(
        "/delete",
        params={"title": "Titanic"},
    )

    assert response.status_code == 200
    assert "Titanic" in response.text


def test_delete_movie(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить удаление существующего фильма."""
    response = client.post(
        "/delete",
        data={"title": "Titanic"},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/"
    assert len(test_movies) == 1
    assert test_movies[0].title == "Avatar"


def test_delete_movie_not_found(
    test_movies: list[movies_file.Movie],
) -> None:
    """Проверить попытку удаления несуществующего фильма."""
    response = client.post(
        "/delete",
        data={"title": "Unknown Movie"},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert len(test_movies) == 2
    assert test_movies[0].title == "Titanic"
    assert test_movies[1].title == "Avatar"

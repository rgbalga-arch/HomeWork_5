
"""Модели фильмов, загрузка и сохранение данных фильмотеки."""

from pydantic import BaseModel

from storage.json_read_write import read_json, write_json


class MovieCreate(BaseModel):
    """Модель данных для создания нового фильма."""

    title: str
    year: int
    description: str


class Movie(BaseModel):
    """Модель фильма с уникальным идентификатором."""

    id: int
    title: str
    year: int
    description: str


def load_movies() -> list[Movie]:
    """Загрузить фильмы из JSON-файла.

    Returns:
        Список объектов класса Movie.

    """
    data = read_json()
    movies: list[Movie] = []

    for movie in data:
        movies.append(Movie(**movie))

    return movies


movies_list: list[Movie] = load_movies()


def save_movies() -> None:
    """Сохранить текущий список фильмов в JSON-файл."""
    data: list[dict[str, int | str]] = []

    for movie in movies_list:
        data.append(
            {
                "id": movie.id,
                "title": movie.title,
                "year": movie.year,
                "description": movie.description,
            }
        )

    write_json(data)


def generate_id() -> int:
    """Сгенерировать идентификатор нового фильма.

    Returns:
        Максимальный существующий ID, увеличенный на единицу.
        Если список фильмов пуст, возвращается 1.

    """
    max_id: int = 0

    for item in movies_list:
        max_id = max(max_id, item.id)

    return max_id + 1

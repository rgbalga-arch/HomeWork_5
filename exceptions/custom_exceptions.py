
"""Пользовательские исключения приложения «Моя фильмотека»."""


class StorageError(Exception):
    """Базовое исключение при работе с хранилищем данных."""


class StorageReadError(StorageError):
    """Ошибка чтения данных из хранилища."""


class StorageWriteError(StorageError):
    """Ошибка записи данных в хранилище."""


class InvalidJsonError(StorageError):
    """Ошибка некорректного формата JSON."""


class MovieError(Exception):
    """Базовое исключение при работе с фильмами."""


class MovieNotFoundError(MovieError):
    """Ошибка отсутствия запрашиваемого фильма."""


class MovieAlreadyExistsError(MovieError):
    """Ошибка добавления уже существующего фильма."""


class InvalidMovieIdError(MovieError):
    """Ошибка некорректного идентификатора фильма."""


class EmptyMovieTitleError(MovieError):
    """Ошибка пустого названия фильма."""

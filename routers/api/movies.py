
"""API-маршруты для работы с фильмами."""

from fastapi import APIRouter, HTTPException, Response, status

from schemas.movies_file import (
    Movie,
    MovieCreate,
    generate_id,
    movies_list,
    save_movies,
)

router: APIRouter = APIRouter(
    prefix="/movies",
    tags=["Movies API"],
)


@router.get("/", response_model=list[Movie])
async def get_movies() -> list[Movie]:
    """Получить список всех фильмов."""
    return movies_list


@router.get("/{movie_id}", response_model=Movie)
async def get_movie(movie_id: int) -> Movie:
    """Получить фильм по идентификатору."""
    for movie in movies_list:
        if movie.id == movie_id:
            return movie

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )


@router.post(
    "/",
    response_model=Movie,
    status_code=status.HTTP_201_CREATED,
)
async def create_movie(movie: MovieCreate) -> Movie:
    """Создать новый фильм и сохранить его в хранилище."""
    new_movie = Movie(
        id=generate_id(),
        title=movie.title,
        year=movie.year,
        description=movie.description,
    )

    movies_list.append(new_movie)
    save_movies()

    return new_movie


@router.put("/{movie_id}", response_model=Movie)
async def update_movie(
    movie_id: int,
    movie: MovieCreate,
) -> Movie:
    """Обновить данные фильма по идентификатору."""
    for item in movies_list:
        if item.id == movie_id:
            item.title = movie.title
            item.year = movie.year
            item.description = movie.description

            save_movies()

            return item

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )


@router.delete(
    "/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_movie(movie_id: int) -> Response:
    """Удалить фильм по идентификатору."""
    for movie in movies_list:
        if movie.id == movie_id:
            movies_list.remove(movie)
            save_movies()

            return Response(
                status_code=status.HTTP_204_NO_CONTENT,
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Фильм не найден",
    )

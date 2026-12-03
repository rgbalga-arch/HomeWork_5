
"""HTML-маршруты веб-приложения «Моя фильмотека»."""

from fastapi import APIRouter, Form, Query, Request
from fastapi.templating import Jinja2Templates
from starlette.responses import HTMLResponse, RedirectResponse

from schemas.movies_file import (
    Movie,
    generate_id,
    movies_list,
    save_movies,
)

router: APIRouter = APIRouter()
templates: Jinja2Templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def movies(request: Request) -> HTMLResponse:
    """Отобразить главную страницу с количеством фильмов."""
    context = {
        "count": len(movies_list),
    }

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=context,
    )


@router.get("/add", response_class=HTMLResponse)
async def add_movie(request: Request) -> HTMLResponse:
    """Отобразить форму добавления нового фильма."""
    return templates.TemplateResponse(
        request=request,
        name="AddOne.html",
        context={},
    )


@router.post("/add")
async def movie_create(
    title: str = Form(...),
    year: int = Form(...),
    description: str = Form(...),
) -> RedirectResponse:
    """Создать фильм, сохранить данные и перенаправить на главную."""
    new_movie = Movie(
        id=generate_id(),
        title=title,
        year=year,
        description=description,
    )

    movies_list.append(new_movie)
    save_movies()

    return RedirectResponse(url="/", status_code=303)


@router.get("/show-all", response_class=HTMLResponse)
async def show_all_movies(request: Request) -> HTMLResponse:
    """Отобразить список всех фильмов фильмотеки."""
    return templates.TemplateResponse(
        request=request,
        name="ShowAll.html",
        context={"movies": movies_list},
    )


@router.get("/find", response_class=HTMLResponse)
async def find_movie(
    request: Request,
    title: str | None = Query(None),
) -> HTMLResponse:
    """Найти фильмы по названию без учёта регистра."""
    result: list[Movie] = []

    if title is not None:
        result = [
            movie for movie in movies_list
            if movie.title.lower() == title.lower()
        ]

    return templates.TemplateResponse(
        request=request,
        name="FindOne.html",
        context={"movies": result},
    )


@router.get("/edit", response_class=HTMLResponse)
async def edit_movie(
    request: Request,
    title: str | None = Query(None),
) -> HTMLResponse:
    """Найти фильмы по названию и отобразить форму редактирования."""
    result: list[Movie] = []

    if title is not None:
        result = [
            movie for movie in movies_list
            if movie.title.lower() == title.lower()
        ]

    context = {
        "movies": result,
    }

    return templates.TemplateResponse(
        request=request,
        name="EditOne.html",
        context=context,
    )


@router.post("/edit")
async def movie_update(
    old_title: str = Form(...),
    title: str = Form(...),
    year: int = Form(...),
    description: str = Form(...),
) -> RedirectResponse:
    """Обновить данные первого фильма с указанным старым названием."""
    for movie in movies_list:
        if movie.title == old_title:
            movie.title = title
            movie.year = year
            movie.description = description
            save_movies()
            break

    return RedirectResponse(url="/", status_code=303)


@router.get("/delete", response_class=HTMLResponse)
async def delete_movie(
    request: Request,
    title: str | None = Query(None),
) -> HTMLResponse:
    """Найти фильмы по названию и отобразить форму удаления."""
    result: list[Movie] = []

    if title is not None:
        result = [
            movie for movie in movies_list
            if movie.title.lower() == title.lower()
        ]

    context = {
        "movies": result,
    }

    return templates.TemplateResponse(
        request=request,
        name="DeleteOne.html",
        context=context,
    )


@router.post("/delete")
async def movie_delete(
    title: str = Form(...),
) -> RedirectResponse:
    """Удалить первый фильм с указанным названием."""
    for movie in movies_list:
        if movie.title.lower() == title.lower():
            movies_list.remove(movie)
            save_movies()
            break

    return RedirectResponse(url="/", status_code=303)


@router.get("/about/", response_class=HTMLResponse)
async def about(request: Request) -> HTMLResponse:
    """Отобразить информацию о сайте и разработчике."""
    return templates.TemplateResponse(
        request=request,
        name="About.html",
        context={},
    )

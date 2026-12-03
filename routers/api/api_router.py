
"""Основной роутер API приложения «Моя фильмотека»."""

from fastapi import APIRouter

from routers.api.movies import router as movies_router

router: APIRouter = APIRouter(prefix="/api")

router.include_router(movies_router)


"""Точка входа веб-приложения «Моя фильмотека»."""

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from routers.api.api_router import router as api_router
from routers.main_page import router as main_page_router

app: FastAPI = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(main_page_router, tags=["main_page"])
app.include_router(api_router)


@app.get("/ping/", tags=["Health"])
def ping() -> dict[str, str]:
    """Проверить работоспособность веб-приложения."""
    return {"message": "pong"}


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )

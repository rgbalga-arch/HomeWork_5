
"""Тестирование маршрута проверки работоспособности приложения."""

from fastapi.testclient import TestClient

from app import app

client: TestClient = TestClient(app)


def test_ping() -> None:
    """Проверить статус и содержимое ответа маршрута ping."""
    response = client.get("/ping/")

    assert response.status_code == 200
    assert response.json() == {"message": "pong"}

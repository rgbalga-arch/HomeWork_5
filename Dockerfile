# Сборка образа:
# docker build -t movieshtml:latest .
#
# Запуск контейнера:
# docker run --rm -p 8000:8000 --name movieshtml \
#     -v movies_json_data:/app/data movieshtml:latest

FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
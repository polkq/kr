# Контрольная работа №5 — Технологии разработки серверных приложений

FastAPI-приложение для управления задачами пользователей с WebSocket-чатом по комнатам, Docker-контейнеризацией и интеграционными тестами.

## Что реализовано

### Задание 1. REST API задач и интеграционные тесты

- CRUD API для задач (`/tasks`) с полями: `id`, `title`, `description`, `status`, `priority`, `owner_id`.
- Авторизация через заголовок `X-User-Id` (ошибка `401`, если заголовок отсутствует или некорректен).
- Маршруты: создание (`POST`), список с фильтрами (`GET`), одна задача (`GET /{id}`), смена статуса (`PATCH /{id}/status`), удаление (`DELETE`).
- HTTP-статусы: `200`, `201`, `204`, `401`, `404`, `422`.
- Тесты в `tests/test_tasks.py` (8 сценариев).

### Задание 2. Docker-контейнеризация

- `Dockerfile` на базе `python:3.12-slim`, запуск через `uvicorn`.
- `docker-compose.yml` с сервисом `api`, портом `8000:8000`, переменной `APP_ENV=docker`, политикой `unless-stopped`.
- `.dockerignore` исключает `.venv`, `.git`, `__pycache__`, `.pytest_cache`.
- Маршрут `GET /health` → `{"status": "ok", "env": "docker"}`.
- Тест в `tests/test_health.py`.

### Задание 3. WebSocket-комнаты

- WebSocket: `/ws/rooms/{room_id}?username=alice`.
- Класс `RoomManager` (`connect`, `disconnect`, `broadcast`, `get_users`).
- События подключения, рассылка сообщений, ошибка при тексте > 300 символов.
- HTTP: `GET /rooms/{room_id}/users` — список активных пользователей комнаты.
- Тесты в `tests/test_websocket.py` (6 сценариев).

### Задание 4. Зависимости и маршрутизация

Структура проекта:

```text
app/
  main.py
  dependencies.py
  schemas.py
  storage.py
  room_manager.py
  routers/
    tasks.py
    users.py
    admin.py
tests/
  test_tasks.py
  test_health.py
  test_websocket.py
  test_dependencies_and_routing.py
```

- `get_current_user` — заголовки `X-User-Id`, `X-User-Role`.
- `require_admin` — доступ только для роли `admin` (`403` иначе).
- `get_storage` — in-memory хранилище задач.
- Роутеры: `/tasks`, `/users/me`, `/users/{id}`, `/admin/stats`, `/admin/tasks/{id}`.
- Тесты в `tests/test_dependencies_and_routing.py` (7 сценариев).

## Запуск локально

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

API: http://127.0.0.1:8000  
Документация Swagger: http://127.0.0.1:8000/docs

### Примеры запросов

```bash
# Создать задачу
curl -X POST http://127.0.0.1:8000/tasks ^
  -H "X-User-Id: 10" ^
  -H "Content-Type: application/json" ^
  -d "{\"title\": \"Подготовить тесты\", \"description\": \"Написать тесты\", \"status\": \"todo\", \"priority\": 4}"

# Список задач
curl http://127.0.0.1:8000/tasks -H "X-User-Id: 10"

# Проверка здоровья
curl http://127.0.0.1:8000/health
```

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
curl http://localhost:8000/health
```

Ожидаемый ответ `/health` в контейнере:

```json
{"status": "ok", "env": "docker"}
```

## Зависимости

- FastAPI
- Uvicorn
- Pydantic v2
- Pytest + httpx (TestClient)

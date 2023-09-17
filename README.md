# Todo API

REST API для задач.

## Setup

```bash
pip install -r requirements.txt
```

`.env`:
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/todo_db
SECRET_KEY=change-me
```

```bash
createdb todo_db
alembic upgrade head
uvicorn main:app --reload
```

## Endpoints

Auth:
- POST /auth/register
- POST /auth/login
- GET /auth/me

Tasks:
- GET /tasks
- POST /tasks
- GET /tasks/{id}
- PATCH /tasks/{id}
- DELETE /tasks/{id}
- PATCH /tasks/{id}/complete
- GET /tasks/stats

## Migrations

```bash
alembic revision --autogenerate -m "msg"
alembic upgrade head
alembic downgrade -1
```

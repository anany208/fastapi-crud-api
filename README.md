# Task Manager CRUD API

A lightweight in-memory REST API built with **Python** and **FastAPI** that supports full CRUD operations (`Create`, `Read`, `Update`, `Delete`) on a to-do task list with interactive Swagger UI documentation.

## How to Install & Run

1. Install dependencies:
   ```bash
   pip install fastapi uvicorn
   ```
2. Start the server (one command):
   ```bash
   python -m uvicorn main:app --reload
   ```
3. Open Swagger UI in your browser at `http://localhost:8000/docs`.

## Endpoints

| Method   | Path               | Description                                     | Status Codes        |
| :------- | :----------------- | :---------------------------------------------- | :------------------ |
| `GET`    | `/`                | API metadata (`name`, `version`, `endpoints`)   | `200`               |
| `GET`    | `/health`          | Server health check                             | `200`               |
| `GET`    | `/tasks`           | List all tasks                                  | `200`               |
| `GET`    | `/tasks/{task_id}` | Retrieve a single task by ID                    | `200`, `404`        |
| `POST`   | `/tasks`           | Create a new task (`title` required)            | `201`, `400`        |
| `PUT`    | `/tasks/{task_id}` | Update an existing task's `title` and/or `done` | `200`, `400`, `404` |
| `DELETE` | `/tasks/{task_id}` | Delete a task by ID                             | `204`, `404`        |

## Sample `curl -i` Output

```http
$ curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
HTTP/1.1 201 Created
date: Tue, 08 Dec 2026 07:54:27 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Swagger UI

![Swagger UI Screenshot](swagger.png)


# SQLite Persistence (Week 3 — A2)

- **Why SQLite:** Lightweight, serverless single-file database (`tasks.db`) built into Python (`sqlite3`) that requires zero setup while persisting tasks across server restarts.
- **Database File Location:** `tasks.db` is created automatically in the project root on startup and is listed in `.gitignore` so every fresh clone starts cleanly with 3 seeded tasks.
- **Run Command:**
  ```bash
  python -m uvicorn main:app --reload

from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from database import get_connection, init_db


app = FastAPI(title="Task API", version="1.0")
init_db()


class TaskCreate(BaseModel):
    title: str = ""


class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


@app.get("/", summary="API overview")
def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health", summary="Server health check")
def health():
    return {"status": "ok"}


@app.get("/tasks", summary="List all tasks")
def get_tasks():
    with get_connection() as conn:
        return conn.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()


@app.get("/tasks/{task_id}", summary="Get a single task by ID")
def get_task(task_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, title, done FROM tasks WHERE id = %s", (task_id,)
        ).fetchone()
    if not row:
        return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})
    return row


@app.post("/tasks", summary="Create a new task")
def create_task(payload: TaskCreate):
    if not payload.title or not payload.title.strip():
        return JSONResponse(
            status_code=400, content={"error": "Field 'title' is required and cannot be empty"}
        )
    with get_connection() as conn:
        new_task = conn.execute(
            "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id, title, done",
            (payload.title.strip(), False),
        ).fetchone()
        conn.commit()
    return JSONResponse(status_code=201, content=new_task)


@app.put("/tasks/{task_id}", summary="Update an existing task")
def update_task(task_id: int, payload: TaskUpdate):
    if payload.title is None and payload.done is None:
        return JSONResponse(
            status_code=400, content={"error": "Provide at least 'title' or 'done'"}
        )
    if payload.title is not None and not payload.title.strip():
        return JSONResponse(
            status_code=400, content={"error": "Field 'title' cannot be empty"}
        )

    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id, title, done FROM tasks WHERE id = %s", (task_id,)
        ).fetchone()
        if not existing:
            return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})

        new_title = payload.title.strip(
        ) if payload.title is not None else existing["title"]
        new_done = payload.done if payload.done is not None else existing["done"]
        updated = conn.execute(
            "UPDATE tasks SET title = %s, done = %s WHERE id = %s RETURNING id, title, done",
            (new_title, new_done, task_id),
        ).fetchone()
        conn.commit()
    return updated


@app.delete("/tasks/{task_id}", summary="Delete a task")
def delete_task(task_id: int):
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
    if cur.rowcount == 0:
        return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})
    return Response(status_code=204)

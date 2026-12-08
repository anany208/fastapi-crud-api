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
    conn = get_connection()
    rows = conn.execute("SELECT id, title, done FROM tasks").fetchall()
    conn.close()
    return [{"id": r["id"], "title": r["title"], "done": bool(r["done"])} for r in rows]


@app.get("/tasks/{task_id}", summary="Get a single task by ID")
def get_task(task_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT id, title, done FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    conn.close()
    if not row:
        return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


@app.post("/tasks", summary="Create a new task")
def create_task(payload: TaskCreate):
    if not payload.title or not payload.title.strip():
        return JSONResponse(
            status_code=400, content={"error": "Field 'title' is required and cannot be empty"}
        )
    clean_title = payload.title.strip()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)", (clean_title, 0))
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return JSONResponse(
        status_code=201, content={"id": new_id, "title": clean_title, "done": False}
    )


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

    conn = get_connection()
    existing = conn.execute(
        "SELECT id, title, done FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    if not existing:
        conn.close()
        return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})

    new_title = payload.title.strip(
    ) if payload.title is not None else existing["title"]
    new_done = int(
        payload.done) if payload.done is not None else existing["done"]

    conn.execute(
        "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
        (new_title, new_done, task_id),
    )
    conn.commit()
    conn.close()
    return {"id": task_id, "title": new_title, "done": bool(new_done)}


@app.delete("/tasks/{task_id}", summary="Delete a task")
def delete_task(task_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    if deleted == 0:
        return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})
    return Response(status_code=204)

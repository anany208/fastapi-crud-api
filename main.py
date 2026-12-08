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


tasks = [
    {"id": 1, "title": "Set up FastAPI server", "done": True},
    {"id": 2, "title": "Build CRUD endpoints", "done": False},
    {"id": 3, "title": "Push project to GitHub", "done": False},
]


@app.get("/", summary="API overview")
def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health", summary="Server health check")
def health():
    return {"status": "ok"}


@app.get("/tasks", summary="List all tasks")
def get_tasks():
    return tasks


@app.get("/tasks/{task_id}", summary="Get a single task by ID")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})


@app.post("/tasks", summary="Create a new task")
def create_task(payload: TaskCreate):
    if not payload.title or not payload.title.strip():
        return JSONResponse(status_code=400, content={"error": "Field 'title' is required and cannot be empty"})
    next_id = max((t["id"] for t in tasks), default=0) + 1
    new_task = {"id": next_id, "title": payload.title.strip(), "done": False}
    tasks.append(new_task)
    return JSONResponse(status_code=201, content=new_task)


@app.put("/tasks/{task_id}", summary="Update an existing task")
def update_task(task_id: int, payload: TaskUpdate):
    target = next((t for t in tasks if t["id"] == task_id), None)
    if target is None:
        return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})
    if payload.title is None and payload.done is None:
        return JSONResponse(status_code=400, content={"error": "Provide at least 'title' or 'done'"})
    if payload.title is not None:
        if not payload.title.strip():
            return JSONResponse(status_code=400, content={"error": "Field 'title' cannot be empty"})
        target["title"] = payload.title.strip()
    if payload.done is not None:
        target["done"] = payload.done
    return target


@app.delete("/tasks/{task_id}", summary="Delete a task")
def delete_task(task_id: int):
    for i, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(i)
            return Response(status_code=204)
    return JSONResponse(status_code=404, content={"error": f"Task {task_id} not found"})

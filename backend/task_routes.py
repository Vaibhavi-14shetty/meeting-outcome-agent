from contextlib import contextmanager
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from database import get_connection, row_to_task

task_router = APIRouter(
    prefix="/tasks",
    tags=["Task Management"],
)

Priority = Literal["High", "Medium", "Low"]
TaskStatus = Literal["Pending", "In Progress", "Completed"]


@contextmanager
def database_session():
    """Commit successful database operations and always close the connection."""
    connection = get_connection()
    try:
        with connection:
            yield connection
    finally:
        connection.close()


class TaskCreate(BaseModel):
    id: str | None = None
    task: str = Field(min_length=1, max_length=2000, strip_whitespace=True)
    owner: str = Field(default="", max_length=200)
    deadline: str = Field(default="", max_length=100)
    priority: Priority = "Medium"
    status: TaskStatus = "Pending"


class BulkTaskCreate(BaseModel):
    tasks: list[TaskCreate] = Field(min_length=1, max_length=500)


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


@task_router.get("")
def get_tasks():
    """Return all saved tasks."""
    with database_session() as connection:
        rows = connection.execute(
            """
            SELECT id, task, owner, deadline, priority, status
            FROM tasks
            ORDER BY created_at DESC, rowid DESC
            """
        ).fetchall()

    return {"tasks": [row_to_task(row) for row in rows]}


@task_router.post("/bulk")
def save_tasks(body: BulkTaskCreate):
    """Save extracted tasks and return the saved records."""
    saved_tasks = []

    with database_session() as connection:
        for item in body.tasks:
            task_id = str(item.id).strip() if item.id else ""

            if not task_id:
                task_id = str(uuid4())

            existing = connection.execute(
                "SELECT 1 FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()

            if existing:
                task_id = str(uuid4())

            connection.execute(
                """
                INSERT INTO tasks (id, task, owner, deadline, priority, status)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    task_id,
                    item.task.strip(),
                    item.owner.strip(),
                    item.deadline.strip(),
                    item.priority,
                    item.status,
                ),
            )

            saved_tasks.append(
                {
                    "id": task_id,
                    "task": item.task.strip(),
                    "owner": item.owner.strip(),
                    "deadline": item.deadline.strip(),
                    "priority": item.priority,
                    "status": item.status,
                }
            )

    return {
        "status": "success",
        "tasks": saved_tasks,
    }


@task_router.patch("/{task_id}")
def update_task_status(task_id: str, body: TaskStatusUpdate):
    """Update a task's status."""
    with database_session() as connection:
        result = connection.execute(
            "UPDATE tasks SET status = ? WHERE id = ?",
            (body.status, task_id),
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Task not found.",
            )

        row = connection.execute(
            """
            SELECT id, task, owner, deadline, priority, status
            FROM tasks
            WHERE id = ?
            """,
            (task_id,),
        ).fetchone()

    return {"task": row_to_task(row)}


@task_router.delete("/{task_id}")
def delete_task(task_id: str):
    """Delete one task."""
    with database_session() as connection:
        result = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,),
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Task not found.",
            )

    return {
        "status": "success",
        "message": "Task deleted successfully.",
    }


@task_router.delete("")
def clear_tasks():
    """Delete all saved tasks."""
    with database_session() as connection:
        connection.execute("DELETE FROM tasks")

    return {
        "status": "success",
        "message": "All tasks deleted successfully.",
    }

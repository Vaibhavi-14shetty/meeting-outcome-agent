import os
import sqlite3
from pathlib import Path

# Use DATABASE_PATH when configured; otherwise keep the database
# inside the backend directory.
DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent / "tasks.db"
DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", str(DEFAULT_DATABASE_PATH))
).expanduser()


def get_connection():
    """Create a SQLite connection with dictionary-like row access."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(DATABASE_PATH), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create the tasks table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                task TEXT NOT NULL,
                owner TEXT NOT NULL DEFAULT '',
                deadline TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Medium'
                    CHECK (priority IN ('High', 'Medium', 'Low')),
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'In Progress', 'Completed')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def row_to_task(row):
    """Convert a database row into a frontend-compatible dictionary."""
    return {
        "id": row["id"],
        "task": row["task"],
        "owner": row["owner"],
        "deadline": row["deadline"],
        "priority": row["priority"],
        "status": row["status"],
    }


# Ensure the table exists when the backend imports this module.
initialize_database()

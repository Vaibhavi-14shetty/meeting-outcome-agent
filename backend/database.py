import os
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row


DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    """Create a PostgreSQL connection with dictionary-like row access."""
    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is not configured. "
            "Add your Supabase PostgreSQL connection string to backend/.env."
        )

    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row,
        connect_timeout=10,
    )


@contextmanager
def database_session():
    """Commit successful database operations and close the connection."""
    connection = get_connection()
    try:
        with connection:
            yield connection
    finally:
        connection.close()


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


def initialize_database():
    """Create the tasks table if it does not already exist."""
    with database_session() as connection:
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
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

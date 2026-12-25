"""Minimal SQLite data access layer. Only this module speaks SQL."""

import sqlite3
from pathlib import Path


class TaskDatabase:
    def __init__(self, path: str = "data/agent.db") -> None:
        db_path = Path(path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority INTEGER NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )"""
        )
        self.connection.commit()

    def list_tasks(self) -> list[dict]:
        rows = self.connection.execute(
            "SELECT id, title, priority, completed FROM tasks ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]

    def add_task(self, title: str, priority: int) -> int:
        cursor = self.connection.execute(
            "INSERT INTO tasks (title, priority) VALUES (?, ?)", (title, priority)
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def complete_task(self, task_id: int) -> bool:
        cursor = self.connection.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,)
        )
        self.connection.commit()
        return cursor.rowcount == 1

    def delete_task(self, task_id: int) -> bool:
        cursor = self.connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.connection.commit()
        return cursor.rowcount == 1

    def close(self) -> None:
        self.connection.close()

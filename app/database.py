"""All SQL is in this file. The rest of the program does not know that SQLite is used."""

import sqlite3

from app.models import Application, NewApplication, Status

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS applications (
    id         INTEGER PRIMARY KEY,
    company    TEXT NOT NULL,
    role       TEXT NOT NULL,
    applied_on TEXT NOT NULL,
    status     TEXT NOT NULL CHECK (status IN ('applied', 'interview', 'offer', 'rejected'))
)
"""


class Database:
    def __init__(self, path: str):
        # FastAPI may use a different thread for each part of a request, hence check_same_thread.
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(CREATE_TABLE)

    def close(self) -> None:
        self.connection.close()

    # The question marks keep user input apart from the SQL, which prevents SQL injection.

    def add(self, new: NewApplication) -> Application:
        with self.connection:  # saves the change, or undoes it after an error
            cursor = self.connection.execute(
                "INSERT INTO applications (company, role, applied_on, status) VALUES (?, ?, ?, ?)",
                (new.company, new.role, new.applied_on.isoformat(), new.status.value))
        return Application(id=cursor.lastrowid, **new.model_dump())

    def get(self, application_id: int) -> Application | None:
        row = self.connection.execute(
            "SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
        return Application(**row) if row else None

    def list(self, status: Status | None, limit: int) -> list[Application]:
        query, values = "SELECT * FROM applications", []
        if status is not None:
            query += " WHERE status = ?"
            values.append(status.value)
        query += " ORDER BY applied_on DESC, id DESC LIMIT ?"
        rows = self.connection.execute(query, [*values, limit])
        return [Application(**row) for row in rows]

    def set_status(self, application_id: int, status: Status) -> bool:
        """Returns False when there is no such application."""
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE applications SET status = ? WHERE id = ?", (status.value, application_id))
        return cursor.rowcount == 1

    def delete(self, application_id: int) -> bool:
        """Returns False when there is no such application."""
        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM applications WHERE id = ?", (application_id,))
        return cursor.rowcount == 1

    def count_by_status(self) -> dict[str, int]:
        rows = self.connection.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
        return dict(rows.fetchall())

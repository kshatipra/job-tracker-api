"""The web addresses of the API. Start it with: uvicorn app.main:app --reload"""

import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query

from app.database import Database
from app.models import Application, NewApplication, Status, StatusUpdate

app = FastAPI(title="Job tracker", description="Keeps track of job applications.")


def get_database() -> Iterator[Database]:
    """Opens the database for one request and closes it afterwards."""
    database = Database(os.environ.get("JOB_TRACKER_DB", "jobs.db"))
    try:
        yield database
    finally:
        database.close()


Db = Annotated[Database, Depends(get_database)]


@app.post("/applications", status_code=201)
def add_application(new: NewApplication, database: Db) -> Application:
    return database.add(new)


@app.get("/applications")
def list_applications(database: Db, status: Status | None = None,
                      limit: Annotated[int, Query(ge=1, le=100)] = 50) -> list[Application]:
    return database.list(status, limit)


@app.get("/applications/{application_id}")
def get_application(application_id: int, database: Db) -> Application:
    application = database.get(application_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    return application


@app.patch("/applications/{application_id}")
def change_status(application_id: int, update: StatusUpdate, database: Db) -> Application:
    if not database.set_status(application_id, update.status):
        raise HTTPException(404, "Application not found")
    return database.get(application_id)


@app.delete("/applications/{application_id}", status_code=204)
def delete_application(application_id: int, database: Db) -> None:
    if not database.delete(application_id):
        raise HTTPException(404, "Application not found")


@app.get("/stats")
def stats(database: Db) -> dict[str, int]:
    """How many applications have each status."""
    counts = database.count_by_status()
    return {status.value: counts.get(status.value, 0) for status in Status}

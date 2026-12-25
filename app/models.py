"""The shape of the data that goes in and out. FastAPI checks every request against it."""

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


class Status(str, Enum):
    applied = "applied"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"


class NewApplication(BaseModel):
    company: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)
    applied_on: date = Field(default_factory=date.today)
    status: Status = Status.applied


class Application(NewApplication):
    id: int


class StatusUpdate(BaseModel):
    status: Status

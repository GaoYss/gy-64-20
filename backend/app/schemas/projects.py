from datetime import date
from typing import Literal

from pydantic import BaseModel, field_validator


ProjectPhase = Literal["design", "demolition", "plumbing", "waterproofing", "carpentry", "finishing", "completed"]
RiskLevel = Literal["low", "medium", "high"]


def _validate_progress(value: int) -> int:
    if not isinstance(value, int):
        raise ValueError("Progress must be a valid number")
    if value < 0:
        raise ValueError("Progress must be at least 0")
    if value > 100:
        raise ValueError("Progress must be at most 100")
    return value


class ProjectBase(BaseModel):
    customer_name: str
    project_name: str
    manager: str
    phase: ProjectPhase = "design"
    progress: int
    start_date: date
    expected_finish: date
    risk_level: RiskLevel = "low"
    latest_update: str = ""

    @field_validator("progress")
    @classmethod
    def check_progress(cls, v: int) -> int:
        return _validate_progress(v)


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    customer_name: str | None = None
    project_name: str | None = None
    manager: str | None = None
    phase: ProjectPhase | None = None
    progress: int | None = None
    start_date: date | None = None
    expected_finish: date | None = None
    risk_level: RiskLevel | None = None
    latest_update: str | None = None

    @field_validator("progress")
    @classmethod
    def check_progress(cls, v: int | None) -> int | None:
        if v is None:
            return v
        return _validate_progress(v)


class Project(ProjectBase):
    id: int

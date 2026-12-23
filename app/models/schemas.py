from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RepairQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    job_card_id: str = Field(pattern=r"^AC-[0-9]{4}$", examples=["AC-1001"])


class RepairStatus(BaseModel):
    demo: Literal[True] = True
    job_card_id: str
    vehicle: str
    status: Literal["in_progress", "ready", "waiting"]
    progress_percent: int = Field(ge=0, le=100)
    current_stage: str

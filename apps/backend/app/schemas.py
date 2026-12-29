from datetime import datetime
from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


class IncidentCreate(BaseModel):
    incident_type: Literal["flood", "medical", "other"] = "flood"
    description: str = Field(min_length=3, max_length=2000)
    caller_name: str | None = Field(default=None, max_length=120)
    callback_number: str | None = Field(default=None, max_length=32)
    location_description: str = Field(min_length=3, max_length=255)
    landmark: str | None = Field(default=None, max_length=255)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    affected_people: int = Field(default=1, ge=1, le=100000)
    trapped: bool = False
    rising_water: bool = False
    mobility_assistance: bool = False
    requested_assistance: str = Field(default="Assistance", max_length=255)
    language: str = Field(default="en", pattern="^(en|hi|gu)$")
    consented: bool = True


class IncidentResponse(BaseModel):
    id: str
    reference: str
    incident_type: str
    description: str
    location_description: str
    affected_people: int
    priority: str
    priority_explanation: str
    status: str
    human_review: bool
    created_at: datetime
    pin: str | None = None


class StatusRequest(BaseModel):
    reference: str = Field(min_length=8, max_length=32)
    pin: str = Field(pattern=r"^\d{6}$")


class StatusUpdate(BaseModel):
    status: Literal["NEW", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED"]
    reason: str = Field(min_length=3, max_length=255)


class DemoMessage(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: Literal["en", "hi", "gu"] = "en"

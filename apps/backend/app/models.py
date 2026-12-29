from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import DateTime, Enum as SAEnum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Priority(str, Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class IncidentStatus(str, Enum):
    NEW = "NEW"
    TRIAGED = "TRIAGED"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class Incident(Base):
    __tablename__ = "incidents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    reference: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    incident_type: Mapped[str] = mapped_column(String(32))
    description: Mapped[str] = mapped_column(Text)
    caller_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    callback_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    location_description: Mapped[str] = mapped_column(String(255))
    landmark: Mapped[str | None] = mapped_column(String(255), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    affected_people: Mapped[int] = mapped_column(Integer, default=1)
    trapped: Mapped[bool] = mapped_column(default=False)
    rising_water: Mapped[bool] = mapped_column(default=False)
    mobility_assistance: Mapped[bool] = mapped_column(default=False)
    requested_assistance: Mapped[str] = mapped_column(String(255), default="Assistance")
    priority: Mapped[Priority] = mapped_column(SAEnum(Priority), default=Priority.P4)
    priority_explanation: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[IncidentStatus] = mapped_column(SAEnum(IncidentStatus), default=IncidentStatus.NEW)
    language: Mapped[str] = mapped_column(String(16), default="en")
    pin_hash: Mapped[str] = mapped_column(String(128))
    human_review: Mapped[bool] = mapped_column(default=False)
    consented: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    history: Mapped[list["StatusHistory"]] = relationship(back_populates="incident", cascade="all, delete-orphan")


class StatusHistory(Base):
    __tablename__ = "status_history"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    incident_id: Mapped[str] = mapped_column(ForeignKey("incidents.id"))
    previous_status: Mapped[str] = mapped_column(String(32))
    new_status: Mapped[str] = mapped_column(String(32))
    reason: Mapped[str] = mapped_column(String(255))
    actor: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    incident: Mapped[Incident] = relationship(back_populates="history")

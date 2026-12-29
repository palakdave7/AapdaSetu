from datetime import datetime, timezone
import hashlib
import secrets
import uuid
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models import Incident, IncidentStatus, Priority, StatusHistory
from app.schemas import IncidentCreate
from app.services.priority import calculate_priority


def incident_reference(db: Session) -> str:
    date = datetime.now(timezone.utc).strftime("%Y%m%d")
    count = db.query(Incident).filter(Incident.reference.like(f"ASD-{date}-%")).count() + 1
    return f"ASD-{date}-{count:04d}"


def create_incident(db: Session, payload: IncidentCreate) -> tuple[Incident, str]:
    priority, explanation = calculate_priority(payload)
    pin = f"{secrets.randbelow(1_000_000):06d}"
    incident = Incident(
        id=str(uuid.uuid4()),
        reference=incident_reference(db),
        incident_type=payload.incident_type,
        description=payload.description,
        caller_name=payload.caller_name,
        callback_number=payload.callback_number,
        location_description=payload.location_description,
        landmark=payload.landmark,
        latitude=payload.latitude,
        longitude=payload.longitude,
        affected_people=payload.affected_people,
        trapped=payload.trapped,
        rising_water=payload.rising_water,
        mobility_assistance=payload.mobility_assistance,
        requested_assistance=payload.requested_assistance,
        priority=Priority(priority),
        priority_explanation=explanation,
        status=IncidentStatus.NEW,
        language=payload.language,
        pin_hash=hashlib.sha256(pin.encode()).hexdigest(),
        consented=payload.consented,
        human_review=priority == "P1",
    )
    db.add(incident)
    db.flush()
    db.add(StatusHistory(incident_id=incident.id, previous_status="NONE", new_status="NEW", reason="Incident registered", actor="system"))
    db.commit()
    db.refresh(incident)
    return incident, pin


def find_duplicates(db: Session, payload: IncidentCreate) -> list[Incident]:
    location = (payload.landmark or payload.location_description).lower()
    candidates = db.query(Incident).filter(
        Incident.incident_type == payload.incident_type,
        or_(Incident.landmark.ilike(f"%{location}%"), Incident.location_description.ilike(f"%{location}%")),
    ).limit(5).all()
    return candidates

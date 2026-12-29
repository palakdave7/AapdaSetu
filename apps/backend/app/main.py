from datetime import datetime, timezone
import asyncio
import hashlib
import json
from fastapi import Depends, FastAPI, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from twilio.jwt.access_token import AccessToken
from twilio.jwt.access_token.grants import VoiceGrant
from twilio.twiml.voice_response import VoiceResponse, Connect, ConversationRelay
from twilio.request_validator import RequestValidator
from app.core.config import settings
from app.database import Base, engine, get_db
from app.models import Incident, IncidentStatus, StatusHistory
from app.schemas import DemoMessage, IncidentCreate, IncidentResponse, StatusRequest, StatusUpdate
from app.services.incidents import create_incident, find_duplicates
from app.agents.gemini_agent import generate_voice_reply

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AapdaSetu Voice", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_url], allow_methods=["*"], allow_headers=["*"])

subscribers: set[asyncio.Queue] = set()
call_sessions: dict[str, dict] = {}


async def broadcast(event: dict):
    for queue in list(subscribers):
        await queue.put(event)


@app.get("/api/health")
def health():
    return {"status": "ok", "demo_mode": settings.demo_mode}


@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    incidents = db.query(Incident).all()
    return {
        "total": len(incidents),
        "critical": sum(i.priority.value == "P1" for i in incidents),
        "high": sum(i.priority.value == "P2" for i in incidents),
        "unassigned": sum(i.status == IncidentStatus.NEW for i in incidents),
        "active": sum(i.status not in (IncidentStatus.RESOLVED, IncidentStatus.CLOSED) for i in incidents),
        "resolved": sum(i.status in (IncidentStatus.RESOLVED, IncidentStatus.CLOSED) for i in incidents),
        "incidents": [
            {"id": i.id, "reference": i.reference, "priority": i.priority.value, "status": i.status.value,
             "location": i.location_description, "description": i.description, "created_at": i.created_at.isoformat()}
            for i in incidents
        ],
    }


@app.post("/api/incidents", response_model=IncidentResponse)
async def register_incident(payload: IncidentCreate, db: Session = Depends(get_db)):
    incident, pin = create_incident(db, payload)
    await broadcast({"type": "incident_created", "reference": incident.reference, "priority": incident.priority.value})
    response = IncidentResponse(
        id=incident.id, reference=incident.reference, incident_type=incident.incident_type,
        description=incident.description, location_description=incident.location_description,
        affected_people=incident.affected_people, priority=incident.priority.value,
        priority_explanation=incident.priority_explanation, status=incident.status.value,
        human_review=incident.human_review, created_at=incident.created_at, pin=pin,
    )
    return response


@app.get("/api/incidents")
def incidents(
    priority: str | None = None, status: str | None = None, search: str | None = None,
    page: int = Query(default=1, ge=1), limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Incident)
    if priority:
        query = query.filter(Incident.priority == priority)
    if status:
        query = query.filter(Incident.status == status)
    if search:
        text = f"%{search}%"
        query = query.filter((Incident.reference.ilike(text)) | (Incident.location_description.ilike(text)))
    total = query.count()
    rows = query.order_by(Incident.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"total": total, "page": page, "items": rows}


@app.get("/api/incidents/{incident_id}")
def incident_detail(incident_id: str, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    return {
        "id": incident.id, "reference": incident.reference, "incident_type": incident.incident_type,
        "description": incident.description, "location": incident.location_description,
        "priority": incident.priority.value, "priority_explanation": incident.priority_explanation,
        "status": incident.status.value, "human_review": incident.human_review,
        "history": [{"previous": h.previous_status, "new": h.new_status, "reason": h.reason,
                     "actor": h.actor, "created_at": h.created_at.isoformat()} for h in incident.history],
    }


@app.post("/api/incidents/{incident_id}/status")
async def update_status(incident_id: str, payload: StatusUpdate, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found")
    previous = incident.status.value
    incident.status = IncidentStatus(payload.status)
    incident.updated_at = datetime.now(timezone.utc)
    db.add(StatusHistory(incident_id=incident.id, previous_status=previous, new_status=payload.status,
                         reason=payload.reason, actor="coordinator"))
    db.commit()
    await broadcast({"type": "status_changed", "reference": incident.reference, "status": payload.status})
    return {"status": payload.status}


@app.post("/api/incidents/status")
def retrieve_status(payload: StatusRequest, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.reference == payload.reference).first()
    if not incident or incident.pin_hash != hashlib.sha256(payload.pin.encode()).hexdigest():
        raise HTTPException(401, "The reference or verification PIN was not recognized")
    return {"reference": incident.reference, "status": incident.status.value,
            "priority": incident.priority.value, "updated_at": incident.updated_at.isoformat()}


@app.post("/api/incidents/duplicates")
def duplicates(payload: IncidentCreate, db: Session = Depends(get_db)):
    return [{"reference": i.reference, "location": i.location_description} for i in find_duplicates(db, payload)]


@app.get("/api/events")
async def events(request: Request):
    queue: asyncio.Queue = asyncio.Queue()
    subscribers.add(queue)

    async def stream():
        try:
            yield ": connected\n\n"
            while True:
                if await request.is_disconnected():
                    break
                event = await asyncio.wait_for(queue.get(), timeout=15)
                yield f"data: {json.dumps(event)}\n\n"
        finally:
            subscribers.discard(queue)

    return StreamingResponse(stream(), media_type="text/event-stream")


@app.post("/api/voice/token")
def voice_token(language: str = "en"):
    if not settings.enable_twilio:
        raise HTTPException(503, "Twilio calling is not enabled")
    token = AccessToken(settings.twilio_account_sid, settings.twilio_api_key_sid,
                        settings.twilio_api_key_secret, identity=f"caller-{datetime.now().timestamp()}")
    token.add_grant(VoiceGrant(outgoing_application_sid=settings.twilio_twiML_app_sid))
    return {"token": token.to_jwt(), "language": language}


@app.post("/api/twilio/voice")
async def twilio_voice(request: Request):
    params = dict(await request.form())
    if settings.enable_twilio:
        validator = RequestValidator(settings.twilio_auth_token)
        signature = request.headers.get("X-Twilio-Signature", "")
        url = str(request.url)
        if not validator.validate(url, params, signature):
            raise HTTPException(403, "Invalid Twilio signature")
    session_id = params.get("CallSid", f"demo-{datetime.now().timestamp()}")
    language = params.get("Language", "en")
    response = VoiceResponse()
    connect = Connect()
    relay = ConversationRelay(
        url=f"{settings.public_base_url.replace('https://', 'wss://').replace('http://', 'ws://')}/ws/conversation-relay",
        welcome_greeting="Namaste. I'm here to help. What emergency are you reporting?",
    )
    relay.language = "en-US" if language == "en" else "hi-IN"
    relay.transcription_provider = "deepgram"
    relay.tts_provider = "google"
    relay.voice = "en-US-Neural2-F" if language == "en" else "hi-IN-Neural2-A"
    relay.custom_parameters = {"session_id": session_id, "language": language}
    connect.append(relay)
    response.append(connect)
    return response


@app.websocket("/ws/conversation-relay")
async def conversation_relay(websocket: WebSocket):
    await websocket.accept()
    session_id = "unknown"
    try:
        first = json.loads(await websocket.receive_text())
        session_id = (first.get("session_id") or first.get("call_sid") or "unknown")
        call_sessions[session_id] = {"messages": [], "transcript": []}
        await websocket.send_text(json.dumps({"type": "text", "token": "I'm here to help. What happened?", "last": True}))
        while True:
            message = json.loads(await websocket.receive_text())
            message_type = message.get("type")
            if message_type == "prompt":
                text = message.get("voice_prompt") or message.get("text") or ""
                call_sessions[session_id]["transcript"].append(text)
                response = await simulator_response(text, session_id)
                await websocket.send_text(json.dumps({"type": "text", "token": response, "last": True}))
            elif message_type == "interrupt":
                continue
            elif message_type == "error":
                call_sessions[session_id]["error"] = message
    except WebSocketDisconnect:
        return
    finally:
        call_sessions.pop(session_id, None)


async def simulator_response(text: str, session_id: str) -> str:
    text_lower = text.lower()
    session = call_sessions.get(session_id, {})
    history = [{"role": "user" if i % 2 == 0 else "model", "text": item}
               for i, item in enumerate(call_sessions.get(session_id, {}).get("transcript", []))]
    reply = await generate_voice_reply(history, text)
    call_sessions[session_id]["messages"].append(reply)
    if any(word in text_lower for word in ("trapped", "rising", "mobility", "cannot leave")):
        session["pending"] = "critical"
    return reply


@app.post("/api/demo/chat")
async def demo_chat(payload: DemoMessage):
    text = payload.text
    lower = text.lower()
    priority = "P1" if any(word in lower for word in ("trapped", "cannot leave", "rising")) else "P3"
    return {"reply": "I understand. Please confirm the location, number of people, and whether anyone needs mobility assistance.",
            "simulated": True, "suggested_priority": priority}

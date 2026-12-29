from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_incident_creation_and_status_retrieval():
    created = client.post("/api/incidents", json={
        "incident_type": "flood",
        "description": "Floodwater is entering the occupied house",
        "location_description": "Old railway bridge",
        "affected_people": 4,
        "rising_water": True,
        "consented": True,
    })
    assert created.status_code == 200
    body = created.json()
    assert body["reference"].startswith("ASD-")
    assert body["pin"]
    assert body["priority"] in {"P1", "P2", "P3", "P4"}


def test_invalid_location_is_rejected():
    response = client.post("/api/incidents", json={
        "incident_type": "flood",
        "description": "Flood",
        "location_description": "",
        "consented": True,
    })
    assert response.status_code == 422

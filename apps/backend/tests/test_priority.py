from app.schemas import IncidentCreate
from app.services.priority import calculate_priority


def test_trapped_rising_water_is_p1():
    incident = IncidentCreate(
        description="Four people are trapped and water is rising",
        location_description="Old railway bridge",
        trapped=True,
        rising_water=True,
        affected_people=4,
    )
    assert calculate_priority(incident)[0] == "P1"


def test_mobility_assistance_is_p2():
    incident = IncidentCreate(
        description="Floodwater entered the occupied house",
        location_description="Village road",
        mobility_assistance=True,
    )
    assert calculate_priority(incident)[0] == "P2"


def test_rising_nearby_without_danger_is_p3():
    incident = IncidentCreate(
        description="Water is rising nearby",
        location_description="Market area",
    )
    assert calculate_priority(incident)[0] == "P3"

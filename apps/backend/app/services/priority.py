from app.schemas import IncidentCreate


def calculate_priority(data: IncidentCreate) -> tuple[str, str]:
    factors: list[str] = []
    text = data.description.lower()
    immediate_danger = any(word in text for word in ("trapped", "cannot leave", "immediate danger", "life-threatening"))
    serious_injury = any(word in text for word in ("injury", "injured", "bleeding"))
    if data.trapped or immediate_danger or serious_injury:
        factors.append("People are trapped or there is an immediate threat to life")
    if data.rising_water and data.trapped:
        factors.append("Water is rising and there is no confirmed safe exit")
    if data.rising_water and (data.affected_people >= 1):
        factors.append("Floodwater is rising")
    if data.mobility_assistance:
        factors.append("Someone requires mobility assistance")
    if factors:
        if data.trapped or immediate_danger or serious_injury:
            return "P1", "; ".join(factors)
        if data.rising_water or data.mobility_assistance:
            return "P2", "; ".join(factors)
    if "rising" in text:
        return "P3", "Rising water nearby without a confirmed immediate threat"
    return "P4", "No immediate-life-threat factors were reported"

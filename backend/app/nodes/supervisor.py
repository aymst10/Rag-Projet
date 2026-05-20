from app.state import MedicalState


def supervisor(state: MedicalState) -> MedicalState:
    if state.get("final_report"):
        return {"next": "FINISH"}

    if state.get("status") == "waiting_patient":
        return {"next": "FINISH"}

    if state.get("status") == "waiting_physician" and not state.get("physician_treatment"):
        return {"next": "FINISH"}

    if state.get("physician_treatment") and state.get("diagnostic_summary"):
        return {"next": "report_agent"}

    if state.get("diagnostic_summary"):
        return {"next": "physician_review"}

    return {"next": "diagnostic_agent"}


def route_next(state: MedicalState) -> str:
    return state.get("next", "diagnostic_agent")

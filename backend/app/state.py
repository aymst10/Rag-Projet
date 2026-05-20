from typing import Annotated, Literal

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


NextStep = Literal["diagnostic_agent", "physician_review", "report_agent", "FINISH"]


class MedicalState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    thread_id: str
    created_at: str
    updated_at: str
    scenario_label: str
    red_flags: list[str]
    initial_case: str
    next: NextStep
    status: Literal["started", "waiting_patient", "waiting_physician", "completed"]
    current_question: str
    question_count: int
    patient_answers: list[str]
    mcp_notice: str
    interim_care: str
    diagnostic_summary: str
    physician_treatment: str
    final_report: str

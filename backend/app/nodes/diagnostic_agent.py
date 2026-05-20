from langchain_core.messages import AIMessage

from app.state import MedicalState
from app.tools.care_tools import recommend_interim_care
from app.tools.patient_tools import PATIENT_QUESTIONS, ask_patient


def diagnostic_agent(state: MedicalState) -> MedicalState:
    question_count = state.get("question_count", 0)
    patient_answers = state.get("patient_answers", [])

    if question_count < len(PATIENT_QUESTIONS):
        question = ask_patient.invoke({"question_index": question_count})
        return {
            "next": "diagnostic_agent",
            "status": "waiting_patient",
            "current_question": question,
            "question_count": question_count,
            "patient_answers": patient_answers,
            "messages": [AIMessage(content=question)],
        }

    initial_case = state.get("initial_case", "")
    answers_text = "\n".join(f"- {answer}" for answer in patient_answers)
    clinical_text = f"{initial_case}\n{answers_text}"
    interim_care = recommend_interim_care.invoke({"clinical_text": clinical_text})

    summary = (
        "Synthèse clinique préliminaire :\n"
        f"Cas initial : {initial_case}\n"
        f"Réponses patient :\n{answers_text}\n"
        "Orientation : analyse préliminaire à confirmer par un médecin traitant."
    )

    return {
        "next": "physician_review",
        "status": "started",
        "diagnostic_summary": summary,
        "interim_care": interim_care,
        "messages": [AIMessage(content=summary)],
    }

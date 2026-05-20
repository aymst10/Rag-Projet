from langchain_core.messages import AIMessage

from app.state import MedicalState


def physician_review(state: MedicalState) -> MedicalState:
    treatment = state.get("physician_treatment", "").strip()

    if not treatment:
        review_prompt = (
            "Validation médecin requise.\n\n"
            "Synthèse clinique à examiner :\n"
            f"{state.get('diagnostic_summary', '')}\n\n"
            "Recommandation intermédiaire proposée :\n"
            f"{state.get('interim_care', '')}\n\n"
            "Ajoutez un traitement ou une conduite à tenir avant la génération du rapport final."
        )
        return {
            "next": "physician_review",
            "status": "waiting_physician",
            "messages": [AIMessage(content=review_prompt)],
        }

    return {
        "next": "report_agent",
        "status": "started",
        "messages": [AIMessage(content="Avis médecin enregistré.")],
    }

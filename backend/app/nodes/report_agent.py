from langchain_core.messages import AIMessage

from app.state import MedicalState


def report_agent(state: MedicalState) -> MedicalState:
    final_report = f"""
# Rapport final d'orientation clinique

## Cas initial
{state.get("initial_case", "")}

## Synthèse clinique préliminaire
{state.get("diagnostic_summary", "")}

## Recommandation intermédiaire
{state.get("interim_care", "")}

## Avis du médecin traitant
{state.get("physician_treatment", "")}

## Notice MCP
{state.get("mcp_notice", "")}

## Mention obligatoire
Ce système ne remplace pas une consultation médicale.
""".strip()

    return {
        "next": "FINISH",
        "status": "completed",
        "final_report": final_report,
        "messages": [AIMessage(content=final_report)],
    }

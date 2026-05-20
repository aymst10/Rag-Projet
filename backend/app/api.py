from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.graph import app as medical_graph
from app.state import MedicalState
from app.tools.mcp_client import get_mcp_medical_notice


api = FastAPI(title="Système multi-agents d'orientation clinique")
SESSIONS: dict[str, MedicalState] = {}
MCP_FALLBACK_NOTICE = (
    "Outil MCP : les informations fournies servent uniquement à une orientation "
    "clinique préliminaire et doivent être validées par un professionnel de santé."
)

DEMO_SCENARIOS = [
    {
        "scenario_label": "Syndrome respiratoire simple",
        "initial_case": "Patient de 28 ans avec toux, fatigue et fièvre modérée depuis 2 jours.",
        "patient_answers": [
            "Depuis deux jours.",
            "Fièvre modérée, pas de gêne respiratoire importante.",
            "Aucun antécédent connu, aucun traitement régulier.",
            "Les symptômes s'améliorent avec le repos.",
            "Pas de malaise, confusion, saignement ou douleur thoracique.",
        ],
        "interim_care": (
            "Recommandation intermédiaire : repos, hydratation, surveillance de "
            "l'évolution et consultation médicale si les symptômes persistent ou s'aggravent."
        ),
        "red_flags": [],
        "physician_treatment": (
            "Repos, hydratation, paracétamol si besoin selon les consignes usuelles, "
            "surveillance et consultation rapide en cas d'aggravation."
        ),
    },
    {
        "scenario_label": "Cas avec red flags",
        "initial_case": "Patient de 54 ans avec douleur thoracique et difficulté respiratoire depuis ce matin.",
        "patient_answers": [
            "Depuis ce matin.",
            "Douleur thoracique et gêne respiratoire.",
            "Hypertension connue, traitement régulier.",
            "Les symptômes s'aggravent malgré le repos.",
            "Malaise observé, sans saignement.",
        ],
        "interim_care": (
            "Recommandation intermédiaire : surveiller les symptômes et demander une "
            "consultation médicale rapide, voire une prise en charge urgente en cas "
            "d'aggravation ou de signe de gravité."
        ),
        "red_flags": ["douleur thoracique", "difficulté respiratoire", "malaise"],
        "physician_treatment": (
            "Orientation vers une évaluation médicale urgente. Surveillance rapprochée "
            "et appel des services d'urgence si la gêne respiratoire ou la douleur persiste."
        ),
    },
    {
        "scenario_label": "Cas bénin",
        "initial_case": "Patient de 20 ans avec fatigue légère après une journée d'effort.",
        "patient_answers": [
            "Depuis hier soir.",
            "Pas de fièvre, pas de douleur importante, pas de gêne respiratoire.",
            "Aucun antécédent, aucun traitement.",
            "Amélioration nette avec le repos.",
            "Aucun signe inhabituel.",
        ],
        "interim_care": (
            "Recommandation intermédiaire : repos, hydratation, surveillance de "
            "l'évolution et consultation médicale si les symptômes persistent ou s'aggravent."
        ),
        "red_flags": [],
        "physician_treatment": (
            "Repos, hydratation, reprise progressive des activités et consultation si "
            "les symptômes persistent ou si un signe inhabituel apparaît."
        ),
    },
]


class StartRequest(BaseModel):
    initial_case: str = Field(..., min_length=3)


class ResumeRequest(BaseModel):
    thread_id: str
    patient_answer: str | None = None
    physician_treatment: str | None = None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_demo_state(scenario: dict) -> MedicalState:
    thread_id = f"demo-{uuid4()}"
    created_at = utc_now()
    answers_text = "\n".join(f"- {answer}" for answer in scenario["patient_answers"])
    diagnostic_summary = (
        "Synthèse clinique préliminaire :\n"
        f"Cas initial : {scenario['initial_case']}\n"
        f"Réponses patient :\n{answers_text}\n"
        "Orientation : analyse préliminaire à confirmer par un médecin traitant."
    )
    final_report = f"""
# Rapport final d'orientation clinique

## Cas initial
{scenario["initial_case"]}

## Synthèse clinique préliminaire
{diagnostic_summary}

## Recommandation intermédiaire
{scenario["interim_care"]}

## Avis du médecin traitant
{scenario["physician_treatment"]}

## Notice MCP
{MCP_FALLBACK_NOTICE}

## Mention obligatoire
Ce système ne remplace pas une consultation médicale.
""".strip()

    return {
        "thread_id": thread_id,
        "created_at": created_at,
        "updated_at": created_at,
        "scenario_label": scenario["scenario_label"],
        "initial_case": scenario["initial_case"],
        "status": "completed",
        "question_count": 5,
        "patient_answers": scenario["patient_answers"],
        "diagnostic_summary": diagnostic_summary,
        "interim_care": scenario["interim_care"],
        "physician_treatment": scenario["physician_treatment"],
        "mcp_notice": MCP_FALLBACK_NOTICE,
        "red_flags": scenario["red_flags"],
        "final_report": final_report,
    }


def seed_demo_consultations(force: bool = False) -> list[MedicalState]:
    existing_demo = [state for state in SESSIONS.values() if state.get("thread_id", "").startswith("demo-")]
    if existing_demo and not force:
        return existing_demo

    created = []
    for scenario in DEMO_SCENARIOS:
        state = build_demo_state(scenario)
        SESSIONS[state["thread_id"]] = state
        created.append(state)
    return created


def serialize_state(state: MedicalState) -> dict:
    data = dict(state)
    data["messages"] = [
        {"type": getattr(message, "type", "message"), "content": getattr(message, "content", str(message))}
        for message in state.get("messages", [])
    ]
    return data


def serialize_summary(state: MedicalState) -> dict:
    return {
        "thread_id": state.get("thread_id"),
        "scenario_label": state.get("scenario_label", "Consultation personnalisée"),
        "initial_case": state.get("initial_case", ""),
        "status": state.get("status"),
        "question_count": state.get("question_count", 0),
        "answers_count": len(state.get("patient_answers", [])),
        "has_report": bool(state.get("final_report")),
        "has_red_flags": bool(state.get("red_flags")),
        "red_flags": state.get("red_flags", []),
        "created_at": state.get("created_at"),
        "updated_at": state.get("updated_at"),
    }


@api.on_event("startup")
def startup_seed_demo_consultations():
    seed_demo_consultations()


@api.get("/")
def root():
    return {"message": "API académique d'orientation clinique préliminaire"}


@api.post("/sessions/start")
def start_session():
    thread_id = str(uuid4())
    now = utc_now()
    SESSIONS[thread_id] = {
        "thread_id": thread_id,
        "created_at": now,
        "updated_at": now,
        "scenario_label": "Session vide",
        "status": "started",
        "question_count": 0,
        "patient_answers": [],
    }
    return {"thread_id": thread_id}


@api.post("/consultation/start")
async def start_consultation(payload: StartRequest):
    thread_id = str(uuid4())
    now = utc_now()
    state: MedicalState = {
        "thread_id": thread_id,
        "created_at": now,
        "updated_at": now,
        "scenario_label": "Consultation personnalisée",
        "initial_case": payload.initial_case,
        "status": "started",
        "question_count": 0,
        "patient_answers": [],
        "mcp_notice": await get_mcp_medical_notice(),
    }
    result = medical_graph.invoke(state)
    result["updated_at"] = utc_now()
    SESSIONS[thread_id] = result
    return {"thread_id": thread_id, "state": serialize_state(result)}


@api.post("/consultation/resume")
def resume_consultation(payload: ResumeRequest):
    state = SESSIONS.get(payload.thread_id)
    if not state:
        raise HTTPException(status_code=404, detail="Consultation introuvable")

    if state.get("status") == "waiting_patient":
        if not payload.patient_answer:
            raise HTTPException(status_code=400, detail="Réponse patient requise")
        answers = [*state.get("patient_answers", []), payload.patient_answer]
        state = {
            **state,
            "patient_answers": answers,
            "question_count": state.get("question_count", 0) + 1,
            "status": "started",
            "current_question": "",
            "updated_at": utc_now(),
        }
    elif state.get("status") == "waiting_physician":
        if not payload.physician_treatment:
            raise HTTPException(status_code=400, detail="Avis médecin requis")
        state = {
            **state,
            "physician_treatment": payload.physician_treatment,
            "status": "started",
            "updated_at": utc_now(),
        }
    else:
        raise HTTPException(status_code=400, detail="Aucune action attendue pour cette consultation")

    result = medical_graph.invoke(state)
    result["updated_at"] = utc_now()
    SESSIONS[payload.thread_id] = result
    return {"thread_id": payload.thread_id, "state": serialize_state(result)}


@api.get("/consultations")
def list_consultations():
    summaries = sorted(
        (serialize_summary(state) for state in SESSIONS.values()),
        key=lambda item: item.get("updated_at") or "",
        reverse=True,
    )
    return {
        "total": len(summaries),
        "completed": sum(1 for item in summaries if item["status"] == "completed"),
        "waiting_patient": sum(1 for item in summaries if item["status"] == "waiting_patient"),
        "waiting_physician": sum(1 for item in summaries if item["status"] == "waiting_physician"),
        "with_red_flags": sum(1 for item in summaries if item["has_red_flags"]),
        "items": summaries,
    }


@api.post("/consultations/demo")
def create_demo_consultations():
    created = seed_demo_consultations(force=True)
    return {"created": len(created), "items": [serialize_summary(state) for state in created]}


@api.get("/consultation/{thread_id}")
def get_consultation(thread_id: str):
    state = SESSIONS.get(thread_id)
    if not state:
        raise HTTPException(status_code=404, detail="Consultation introuvable")
    return {"thread_id": thread_id, "state": serialize_state(state)}


@api.get("/consultation/{thread_id}/report")
def get_report(thread_id: str):
    state = SESSIONS.get(thread_id)
    if not state:
        raise HTTPException(status_code=404, detail="Consultation introuvable")
    if not state.get("final_report"):
        raise HTTPException(status_code=404, detail="Rapport final non disponible")
    return {"thread_id": thread_id, "report": state["final_report"]}

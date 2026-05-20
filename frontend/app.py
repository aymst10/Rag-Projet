from html import escape
from textwrap import dedent

import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"
TOTAL_QUESTIONS = 5
CASE_TEMPLATES = {
    "Syndrome respiratoire simple": "Patient de 28 ans avec toux, fatigue et fièvre modérée depuis 2 jours.",
    "Cas avec red flags": "Patient de 54 ans avec douleur thoracique et difficulté respiratoire depuis ce matin.",
    "Cas bénin": "Patient de 20 ans avec fatigue légère après une journée d'effort.",
    "Cas digestif léger": "Patient de 32 ans avec nausées modérées et fatigue après un repas inhabituel.",
    "Suivi chronique stable": "Patient de 61 ans avec diabète connu, demande d'orientation pour fatigue progressive sans signe aigu.",
}


st.set_page_config(
    page_title="Clinique Nexus",
    page_icon="CN",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root {
        --bg: #050816;
        --panel: rgba(12, 18, 38, 0.78);
        --panel-strong: rgba(16, 24, 50, 0.94);
        --line: rgba(125, 211, 252, 0.22);
        --cyan: #67e8f9;
        --blue: #60a5fa;
        --violet: #a78bfa;
        --green: #86efac;
        --amber: #fcd34d;
        --text: #e5eefb;
        --muted: #94a3b8;
    }

    .stApp {
        color: var(--text);
        background:
            radial-gradient(circle at 12% 8%, rgba(96, 165, 250, 0.26), transparent 30%),
            radial-gradient(circle at 88% 18%, rgba(167, 139, 250, 0.24), transparent 34%),
            radial-gradient(circle at 50% 92%, rgba(103, 232, 249, 0.12), transparent 28%),
            linear-gradient(145deg, #020617 0%, #07111f 52%, #0f172a 100%);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #020617 0%, #0f172a 100%);
        border-right: 1px solid var(--line);
        box-shadow: 18px 0 60px rgba(0, 0, 0, 0.55);
    }

    [data-testid="stSidebar"] * {
        color: #e5eefb;
    }

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #dbeafe;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #e5eefb;
    }

    [data-testid="stSidebar"] .stTextInput input {
        color: #f8fafc;
        background: rgba(15, 23, 42, 0.98);
        border: 1px solid rgba(103, 232, 249, 0.42);
        box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.04);
    }

    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
        background: rgba(15, 23, 42, 0.98);
        border-color: rgba(103, 232, 249, 0.35);
        color: #f8fafc;
    }

    [data-testid="stSidebar"] code {
        color: #86efac;
        background: rgba(2, 6, 23, 0.92);
        border: 1px solid rgba(134, 239, 172, 0.18);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 2rem;
        border: 1px solid var(--line);
        border-radius: 30px;
        background:
            linear-gradient(135deg, rgba(96, 165, 250, 0.18), rgba(167, 139, 250, 0.12)),
            rgba(2, 6, 23, 0.76);
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }

    .hero:before {
        content: "";
        position: absolute;
        inset: -2px;
        background: linear-gradient(100deg, transparent, rgba(103, 232, 249, 0.18), transparent);
        transform: translateX(-55%);
        animation: scan 7s linear infinite;
        pointer-events: none;
    }

    @keyframes scan {
        0% { transform: translateX(-60%); }
        100% { transform: translateX(80%); }
    }

    .eyebrow {
        color: var(--cyan);
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.18em;
        text-transform: uppercase;
    }

    .hero h1 {
        margin: 0.25rem 0 0.55rem 0;
        font-size: clamp(2.4rem, 5vw, 4.7rem);
        line-height: 0.95;
        letter-spacing: -0.06em;
        color: #f8fafc;
    }

    .hero p {
        max-width: 840px;
        color: #cbd5e1;
        font-size: 1.05rem;
        line-height: 1.75;
    }

    .chip-row {
        display: flex;
        gap: 0.75rem;
        flex-wrap: wrap;
        margin-top: 1.25rem;
    }

    .chip {
        padding: 0.55rem 0.9rem;
        border: 1px solid rgba(103, 232, 249, 0.25);
        border-radius: 999px;
        color: #dbeafe;
        background: rgba(15, 23, 42, 0.72);
        box-shadow: inset 0 0 18px rgba(96, 165, 250, 0.08);
        font-size: 0.88rem;
    }

    .glass-card {
        padding: 1.35rem;
        border: 1px solid var(--line);
        border-radius: 24px;
        background: var(--panel);
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.28);
        backdrop-filter: blur(18px);
        margin-bottom: 1rem;
    }

    .glass-card h2, .glass-card h3 {
        color: #f8fafc;
        margin-top: 0;
        letter-spacing: -0.03em;
    }

    .muted {
        color: var(--muted);
        line-height: 1.65;
    }

    .status-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.45rem 0.78rem;
        border-radius: 999px;
        border: 1px solid rgba(134, 239, 172, 0.35);
        color: var(--green);
        background: rgba(22, 101, 52, 0.14);
        font-size: 0.86rem;
        font-weight: 700;
    }

    .metric-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.9rem;
    }

    .metric-card {
        padding: 1rem;
        border-radius: 20px;
        border: 1px solid rgba(148, 163, 184, 0.18);
        background: rgba(2, 6, 23, 0.48);
    }

    .metric-label {
        color: var(--muted);
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
    }

    .metric-value {
        color: #f8fafc;
        font-size: 1.45rem;
        font-weight: 800;
        margin-top: 0.25rem;
    }

    .stepper {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
        margin: 1.3rem 0 0.4rem 0;
    }

    .step {
        padding: 0.95rem;
        border-radius: 18px;
        border: 1px solid rgba(148, 163, 184, 0.16);
        background: rgba(15, 23, 42, 0.55);
        color: var(--muted);
    }

    .step.active {
        color: #f8fafc;
        border-color: rgba(103, 232, 249, 0.55);
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.22), rgba(124, 58, 237, 0.16));
        box-shadow: 0 0 32px rgba(103, 232, 249, 0.14);
    }

    .step-title {
        font-weight: 800;
        margin-bottom: 0.2rem;
    }

    .question-box {
        padding: 1.25rem;
        border-radius: 22px;
        border: 1px solid rgba(103, 232, 249, 0.4);
        background: linear-gradient(135deg, rgba(8, 47, 73, 0.45), rgba(30, 41, 59, 0.58));
        color: #e0f2fe;
        font-size: 1.08rem;
        font-weight: 700;
    }

    .answer-item {
        padding: 0.8rem 0.95rem;
        margin: 0.55rem 0;
        border-radius: 16px;
        border: 1px solid rgba(148, 163, 184, 0.18);
        background: rgba(15, 23, 42, 0.58);
        color: #dbeafe;
    }

    .history-card {
        padding: 0.75rem;
        border-radius: 16px;
        border: 1px solid rgba(103, 232, 249, 0.18);
        background: rgba(15, 23, 42, 0.42);
        margin: 0.5rem 0;
    }

    .history-title {
        color: #f8fafc;
        font-weight: 800;
        font-size: 0.92rem;
    }

    .history-meta {
        color: var(--muted);
        font-size: 0.78rem;
        margin-top: 0.2rem;
    }

    .report-shell {
        border-radius: 24px;
        border: 1px solid rgba(134, 239, 172, 0.28);
        background: rgba(2, 6, 23, 0.64);
        padding: 1.2rem;
        box-shadow: 0 0 50px rgba(34, 197, 94, 0.09);
    }

    .stButton > button {
        border: 1px solid rgba(103, 232, 249, 0.45);
        border-radius: 16px;
        color: #00111c;
        background: linear-gradient(135deg, var(--cyan), var(--blue));
        box-shadow: 0 12px 34px rgba(96, 165, 250, 0.25);
        font-weight: 800;
        letter-spacing: 0.01em;
    }

    .stTextArea textarea, .stTextInput input {
        border-radius: 16px;
        border: 1px solid rgba(103, 232, 249, 0.25);
        background: rgba(2, 6, 23, 0.72);
        color: #f8fafc;
    }

    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, var(--cyan), var(--violet));
    }

    @media (max-width: 900px) {
        .metric-grid, .stepper {
            grid-template-columns: 1fr;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "state" not in st.session_state:
    st.session_state.state = None


def render_html(markup: str) -> None:
    st.markdown(dedent(markup).strip(), unsafe_allow_html=True)



def current_stage(state: dict | None) -> int:
    if not state:
        return 1
    if state.get("final_report"):
        return 4
    if state.get("status") == "waiting_physician" or state.get("diagnostic_summary"):
        return 3
    if state.get("status") == "waiting_patient" or state.get("patient_answers"):
        return 2
    return 1


def render_stepper(stage: int) -> None:
    steps = [
        ("1", "Cas initial", "Entrée patient"),
        ("2", "Questions", "Collecte guidée"),
        ("3", "Médecin", "Validation humaine"),
        ("4", "Rapport", "Synthèse finale"),
    ]
    html = ["<div class='stepper'>"]
    for number, title, caption in steps:
        active = " active" if int(number) <= stage else ""
        html.append(
            f"<div class='step{active}'><div class='step-title'>{number}. {title}</div><div>{caption}</div></div>"
        )
    html.append("</div>")
    render_html("".join(html))


def post_json(url: str, payload: dict) -> requests.Response | None:
    try:
        return requests.post(url, json=payload, timeout=20)
    except requests.RequestException as exc:
        st.error(f"Erreur de connexion API : {exc}")
        return None


def get_json(url: str) -> dict | None:
    try:
        response = requests.get(url, timeout=20)
    except requests.RequestException as exc:
        st.error(f"Erreur de connexion API : {exc}")
        return None
    if not response.ok:
        st.error(response.text)
        return None
    return response.json()


def status_label(state: dict | None) -> str:
    labels = {
        "started": "Workflow actif",
        "waiting_patient": "En attente du patient",
        "waiting_physician": "En attente du médecin",
        "completed": "Rapport finalisé",
    }
    if not state:
        return "Session non démarrée"
    return labels.get(state.get("status", ""), state.get("status", "Inconnu"))


def consultation_label(item: dict) -> str:
    report = "rapport" if item.get("has_report") else "en cours"
    flags = "red flags" if item.get("has_red_flags") else "standard"
    short_id = str(item.get("thread_id", ""))[:8]
    return f"{item.get('scenario_label')} | {item.get('status')} | {report} | {flags} | {short_id}"


state = st.session_state.state
thread_id = st.session_state.thread_id
stage = current_stage(state)


with st.sidebar:
    st.markdown("### Console")

    st.markdown("---")
    st.markdown(f"**Statut**  \n`{status_label(state)}`")
    st.markdown(f"**Thread**  \n`{thread_id or 'aucun'}`")

    if st.button("Réinitialiser l'interface"):
        st.session_state.thread_id = None
        st.session_state.state = None
        st.rerun()

    st.markdown("---")
    st.markdown("### Historique")
    history_data = get_json(f"{API_URL}/consultations") or {"items": [], "total": 0}
    st.markdown(
        f"""
        <div class="history-card">
            <div class="history-title">{history_data.get("total", 0)} consultations</div>
            <div class="history-meta">
                {history_data.get("completed", 0)} finalisées ·
                {history_data.get("waiting_patient", 0)} patient ·
                {history_data.get("waiting_physician", 0)} médecin ·
                {history_data.get("with_red_flags", 0)} red flags
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("Générer des consultations demo", use_container_width=True):
        response = post_json(f"{API_URL}/consultations/demo", {})
        if response and response.ok:
            st.success("Consultations demo générées.")
            st.rerun()
        elif response:
            st.error(response.text)

    items = history_data.get("items", [])
    if items:
        selected_label = st.selectbox(
            "Charger une consultation",
            [consultation_label(item) for item in items],
            index=0,
        )
        selected_index = [consultation_label(item) for item in items].index(selected_label)
        selected_thread = items[selected_index]["thread_id"]
        if st.button("Ouvrir la consultation", use_container_width=True):
            consultation = get_json(f"{API_URL}/consultation/{selected_thread}")
            if consultation:
                st.session_state.thread_id = consultation["thread_id"]
                st.session_state.state = consultation["state"]
                st.rerun()
    else:
        st.caption("Aucune consultation disponible.")


st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">LangGraph Clinical Workflow</div>
        <h1>Clinique Nexus</h1>
        <p>
            Interface futuriste pour piloter une orientation clinique préliminaire :
            collecte patient, synthèse multi-agents, validation médecin et rapport final.
            Ce système reste académique et ne remplace pas une consultation médicale.
        </p>
        <div class="chip-row">
            <span class="chip">Supervisor</span>
            <span class="chip">Diagnostic Agent</span>
            <span class="chip">Human-in-the-Loop</span>
            <span class="chip">Report Agent</span>
            <span class="chip">MCP Ready</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

render_stepper(stage)

answers = state.get("patient_answers", []) if state else []
progress = min(len(answers) / TOTAL_QUESTIONS, 1.0)

left, right = st.columns([1.18, 0.82], gap="large")

with left:
    st.markdown(
        """
        <div class="glass-card">
            <span class="status-chip">Module patient</span>
            <h2>1. Cas initial</h2>
            <p class="muted">
                Décrivez le contexte de départ. Le Diagnostic Agent prendra ensuite le relais
                avec cinq questions successives.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    selected_template = st.selectbox(
        "Modèle rapide",
        ["Consultation personnalisée", *CASE_TEMPLATES.keys()],
        disabled=bool(state and thread_id),
    )
    template_value = CASE_TEMPLATES.get(selected_template, "")
    initial_case = st.text_area(
        "Cas initial patient",
        value=template_value,
        placeholder="Exemple : Patient de 28 ans avec toux, fatigue et fièvre depuis 2 jours.",
        height=145,
        disabled=bool(state and thread_id),
    )

    if not state:
        if st.button("Démarrer la consultation", type="primary", use_container_width=True):
            if not initial_case.strip():
                st.warning("Veuillez saisir un cas initial avant de démarrer.")
            else:
                response = post_json(
                    f"{API_URL}/consultation/start",
                    {"initial_case": initial_case},
                )
                if response and response.ok:
                    data = response.json()
                    st.session_state.thread_id = data["thread_id"]
                    st.session_state.state = data["state"]
                    st.rerun()
                elif response:
                    st.error(response.text)

    if state and thread_id:
        st.markdown(
            """
            <div class="glass-card">
                <span class="status-chip">Module questions</span>
                <h2>2. Questions patient</h2>
                <p class="muted">Le système collecte progressivement les réponses dans l'état partagé du graphe.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(progress, text=f"Progression patient : {len(answers)} / {TOTAL_QUESTIONS} réponses")

        if state.get("status") == "waiting_patient":
            st.markdown(
                f"""
                <div class="question-box">
                    {escape(state.get("current_question", ""))}
                </div>
                """,
                unsafe_allow_html=True,
            )
            patient_answer = st.text_input("Réponse du patient", placeholder="Saisir la réponse puis envoyer")
            if st.button("Envoyer la réponse patient", use_container_width=True):
                if not patient_answer.strip():
                    st.warning("Veuillez saisir une réponse patient.")
                else:
                    response = post_json(
                        f"{API_URL}/consultation/resume",
                        {"thread_id": thread_id, "patient_answer": patient_answer},
                    )
                    if response and response.ok:
                        st.session_state.state = response.json()["state"]
                        st.rerun()
                    elif response:
                        st.error(response.text)

        if answers:
            st.markdown("### Réponses déjà enregistrées")
            for index, answer in enumerate(answers, start=1):
                st.markdown(
                    f"""
                    <div class="answer-item">
                        <strong>Q{index}</strong> {escape(answer)}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

with right:
    st.markdown(
        f"""
        <div class="glass-card">
            <span class="status-chip">{status_label(state)}</span>
            <h3>Tableau de bord</h3>
            <div class="metric-grid">
                <div class="metric-card">
                    <div class="metric-label">Étape</div>
                    <div class="metric-value">{stage}/4</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Questions</div>
                    <div class="metric-value">{len(answers)}/{TOTAL_QUESTIONS}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Rapport</div>
                    <div class="metric-value">{"OK" if state and state.get("final_report") else "..."}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="glass-card">
            <h3>Observatoire</h3>
            <div class="metric-grid">
                <div class="metric-card">
                    <div class="metric-label">Historique</div>
                    <div class="metric-value">{history_data.get("total", 0)}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Finalisées</div>
                    <div class="metric-value">{history_data.get("completed", 0)}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Red flags</div>
                    <div class="metric-value">{history_data.get("with_red_flags", 0)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if state and state.get("diagnostic_summary"):
        st.markdown(
            """
            <div class="glass-card">
                <span class="status-chip">Module médecin</span>
                <h2>3. Revue médecin</h2>
                <p class="muted">Validation humaine obligatoire avant le rapport final.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.text_area("Synthèse clinique préliminaire", state.get("diagnostic_summary"), height=190)
        st.info(state.get("interim_care"))

        if state.get("status") == "waiting_physician":
            physician_treatment = st.text_area(
                "Traitement ou conduite à tenir",
                placeholder="Exemple : repos, hydratation, surveillance, consultation rapide en cas d'aggravation.",
                height=140,
            )
            if st.button("Valider l'avis médecin", use_container_width=True):
                if not physician_treatment.strip():
                    st.warning("Veuillez saisir une conduite à tenir.")
                else:
                    response = post_json(
                        f"{API_URL}/consultation/resume",
                        {"thread_id": thread_id, "physician_treatment": physician_treatment},
                    )
                    if response and response.ok:
                        st.session_state.state = response.json()["state"]
                        st.rerun()
                    elif response:
                        st.error(response.text)
    else:
        st.markdown(
            """
            <div class="glass-card">
                <h3>Revue médecin verrouillée</h3>
                <p class="muted">Elle sera disponible après les cinq réponses patient.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

if state and state.get("final_report"):
    report_filename = f"rapport-{thread_id}.md"
    st.markdown(
        """
        <div class="glass-card">
            <span class="status-chip">Module rapport</span>
            <h2>4. Rapport final structuré</h2>
            <p class="muted">Document généré après la validation du médecin traitant.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown(state["final_report"])
    st.markdown("</div>", unsafe_allow_html=True)
    st.download_button(
        "Télécharger le rapport Markdown",
        data=state["final_report"],
        file_name=report_filename,
        mime="text/markdown",
        use_container_width=True,
    )

# Système multi-agents d'orientation clinique avec LangGraph

Projet académique d'orientation clinique préliminaire basé sur LangGraph, FastAPI, MCP et Streamlit.

> Ce système ne remplace pas une consultation médicale et ne fournit pas de diagnostic définitif.

## Fonctionnalités

- Workflow multi-agents avec `Supervisor`, `DiagnosticAgent`, `PhysicianReview` et `ReportAgent`.
- 5 questions patient gérées par un tool LangChain.
- Recommandation intermédiaire prudente.
- Étape Human-in-the-Loop pour l'avis du médecin traitant.
- Rapport final structuré avec mention obligatoire.
- API FastAPI avec les routes demandées.
- Intégration d'un tool MCP local.
- Frontend Streamlit.

## Structure

```text
backend/
  app/
    graph.py
    state.py
    api.py
    nodes/
    tools/
  langgraph.json
  requirements.txt
mcp_server/
  server.py
frontend/
  app.py
README.md
RAPPORT_TECHNIQUE.md
TESTS_LANGGRAPH_STUDIO.md
```

## Installation

Créer un environnement virtuel :

```bash
python -m venv .venv
```

Activer l'environnement sous Windows PowerShell :

```bash
.\.venv\Scripts\Activate.ps1
```

Installer le backend :

```bash
pip install -r backend/requirements.txt
```

Installer le frontend :

```bash
pip install -r frontend/requirements.txt
```

## Configuration des clés API

Le projet charge les variables d'environnement depuis `backend/.env` pour LangGraph Studio.

Créer le fichier depuis le modèle :

```bash
copy backend\.env.example backend\.env
```

Puis renseigner vos clés personnelles :

```text
OPENAI_API_KEY=sk-or-votre-vraie-cle
OPENROUTER_API_KEY=sk-or-votre-vraie-cle
OPENAI_BASE_URL=https://openrouter.ai/api/v1
LANGSMITH_API_KEY=lsv2_votre-vraie-cle
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=orientation-clinique-langgraph
LLM_MODEL=openai/gpt-4o-mini
```

`OPENAI_API_KEY` et `OPENAI_BASE_URL` permettent d'utiliser un fournisseur OpenAI-compatible comme OpenRouter. `LANGSMITH_API_KEY` est optionnelle mais recommandée pour tracer les exécutions dans LangSmith/LangGraph Studio. Ne partagez jamais le fichier `backend/.env`.

## Lancement

Lancer l'API depuis le dossier `backend` :

```bash
cd backend
uvicorn app.api:api --reload
```

Lancer le frontend dans un autre terminal depuis la racine du projet :

```bash
streamlit run frontend/app.py
```

Le serveur MCP est lancé automatiquement en stdio par le backend quand `/consultation/start` est appelé.

## API

- `POST /sessions/start`
- `POST /consultation/start`
- `POST /consultation/resume`
- `GET /consultation/{thread_id}`
- `GET /consultation/{thread_id}/report`

Exemple de démarrage :

```bash
curl -X POST http://127.0.0.1:8000/consultation/start ^
  -H "Content-Type: application/json" ^
  -d "{\"initial_case\":\"Patient avec toux et fièvre depuis deux jours.\"}"
```

Reprendre la consultation avec une réponse patient :

```bash
curl -X POST http://127.0.0.1:8000/consultation/resume ^
  -H "Content-Type: application/json" ^
  -d "{\"thread_id\":\"THREAD_ID\",\"patient_answer\":\"Depuis deux jours.\"}"
```

Reprendre la consultation avec l'avis du médecin :

```bash
curl -X POST http://127.0.0.1:8000/consultation/resume ^
  -H "Content-Type: application/json" ^
  -d "{\"thread_id\":\"THREAD_ID\",\"physician_treatment\":\"Repos, hydratation, surveillance et consultation rapide en cas d'aggravation.\"}"
```

## Frontend

Le frontend Streamlit couvre les écrans obligatoires :

- écran 1 : saisie du cas initial patient ;
- écran 2 : questions/réponses patient ;
- écran 3 : revue médecin avec traitement ou conduite à tenir ;
- écran 4 : rapport final.

## Tests fonctionnels

Tester au minimum :

- Cas 1 : syndrome respiratoire simple.
- Cas 2 : cas avec red flags, par exemple douleur thoracique ou difficulté respiratoire.
- Cas 3 : cas bénin.

Pour chaque scénario, vérifier :

- 5 questions patient.
- Synthèse clinique préliminaire.
- Recommandation intermédiaire.
- Validation médecin.
- Rapport final.

Les scénarios détaillés sont disponibles dans `TESTS_LANGGRAPH_STUDIO.md`.

## LangGraph Studio

Depuis `backend`, le fichier `langgraph.json` expose le graphe :

```text
medical_workflow -> ./app/graph.py:app
```

Lancer Studio :

```bash
cd backend
langgraph dev
```

Dans LangGraph Studio, vérifier les transitions entre `supervisor`, `diagnostic_agent`, `physician_review` et `report_agent`, ainsi que les interruptions utilisateur lorsque `status` vaut `waiting_patient` ou `waiting_physician`.

## Livrables

- Code source complet : `backend`, `mcp_server`, `frontend`.
- API FastAPI avec les routes obligatoires.
- Intégration MCP via `medical_notice`.
- Frontend Streamlit.
- Instructions d'installation et d'exécution dans ce README.
- Rapport technique court : `RAPPORT_TECHNIQUE.md`.
- Protocole de tests et démonstration LangGraph Studio : `TESTS_LANGGRAPH_STUDIO.md`.

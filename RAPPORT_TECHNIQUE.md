# Rapport technique court

## Objectif du projet

Ce projet est un exercice académique visant à simuler un workflow d'orientation clinique préliminaire avec LangGraph. Il ne constitue pas un dispositif médical, ne fournit pas de diagnostic définitif et doit toujours présenter ses résultats comme une aide pédagogique à la structuration d'informations.

La mention obligatoire intégrée au rapport final est :

> Ce système ne remplace pas une consultation médicale.

## Architecture générale

L'application est organisée en quatre parties :

- `backend/` : graphe LangGraph, agents, tools et API FastAPI.
- `mcp_server/` : serveur MCP local exposant un outil de notice pédagogique.
- `frontend/` : interface Streamlit pour le patient et le médecin.
- `README.md` : instructions d'installation, d'exécution et de test.

Le workflow minimal est :

```text
START
  |
Supervisor
  |
DiagnosticAgent
  |-- Tool: ask_patient, répété jusqu'à 5 questions
  |-- Tool: recommend_interim_care
  |
Supervisor
  |
PhysicianReview, étape Human-in-the-Loop
  |
Supervisor
  |
ReportAgent
  |
Supervisor
  |
END
```

## État partagé du graphe

Le graphe utilise un état typé `MedicalState`, partagé entre les nœuds. Il contient notamment :

- `thread_id` : identifiant de consultation.
- `initial_case` : cas initial saisi par l'utilisateur.
- `question_count` : nombre de questions déjà posées.
- `patient_answers` : réponses successives du patient.
- `diagnostic_summary` : synthèse clinique préliminaire.
- `interim_care` : recommandation intermédiaire prudente.
- `physician_treatment` : conduite à tenir saisie par le médecin.
- `final_report` : rapport final structuré.
- `status` : état courant du workflow (`started`, `waiting_patient`, `waiting_physician`, `completed`).

## Rôle des agents

`Supervisor` orchestre le workflow. Il décide du prochain nœud selon l'état courant : questions patient, revue médecin, génération du rapport ou fin.

`DiagnosticAgent` pose cinq questions successives au patient via le tool `ask_patient`. Après les réponses, il produit une synthèse clinique préliminaire et appelle `recommend_interim_care` pour générer une recommandation prudente.

`PhysicianReview` représente l'étape Human-in-the-Loop. Le médecin reçoit la synthèse clinique et la recommandation intermédiaire, puis saisit un traitement ou une conduite à tenir.

`ReportAgent` génère un rapport final structuré contenant le cas initial, la synthèse, la recommandation, l'avis médecin, la notice MCP et la mention obligatoire.

## Tools et intégration MCP

Deux tools applicatifs sont utilisés côté backend :

- `ask_patient` : retourne la question patient correspondant à l'étape courante.
- `recommend_interim_care` : produit une recommandation intermédiaire prudente, avec détection simple de red flags.

L'intégration MCP est assurée par `mcp_server/server.py`, qui expose le tool `medical_notice`. Le backend l'appelle via `app/tools/mcp_client.py` au démarrage d'une consultation. La notice retournée est intégrée dans le rapport final.

## API FastAPI

L'API expose les routes obligatoires :

- `POST /sessions/start`
- `POST /consultation/start`
- `POST /consultation/resume`
- `GET /consultation/{thread_id}`
- `GET /consultation/{thread_id}/report`

Les sessions sont stockées en mémoire pour garder le projet simple et démontrable. Une persistance en base de données peut être ajoutée en bonus.

## Frontend

Le frontend Streamlit propose les quatre écrans minimums :

- saisie du cas initial patient ;
- questions/réponses patient ;
- revue médecin avec traitement ou conduite à tenir ;
- affichage du rapport final.

## Choix pédagogiques et limites

Le projet privilégie une architecture simple et observable. Les recommandations restent générales : repos, hydratation, surveillance, consultation rapide ou prise en charge urgente en cas de signe de gravité. Le système ne remplace jamais l'avis d'un professionnel de santé.

Les limites principales sont :

- absence de persistance longue durée ;
- règles cliniques volontairement simplifiées ;
- absence de génération PDF ;
- absence de tests automatisés complets.

Ces éléments correspondent aux bonus possibles et peuvent être ajoutés dans une version avancée.

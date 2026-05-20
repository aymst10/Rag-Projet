# Tests et démonstration LangGraph Studio

## Lancer LangGraph Studio

Depuis le dossier `backend`, installer les dépendances puis lancer LangGraph Studio selon l'environnement utilisé :

```bash
pip install -r requirements.txt
langgraph dev
```

Le fichier `langgraph.json` expose le graphe suivant :

```text
medical_workflow -> ./app/graph.py:app
```

Dans Studio, sélectionner `medical_workflow`, puis lancer une exécution avec un état initial.

## État initial conseillé

```json
{
  "thread_id": "demo-001",
  "initial_case": "Patient de 28 ans avec toux, fatigue et fièvre depuis 2 jours.",
  "status": "started",
  "question_count": 0,
  "patient_answers": [],
  "mcp_notice": "Outil MCP : les informations fournies servent uniquement à une orientation clinique préliminaire et doivent être validées par un professionnel de santé."
}
```

## Transitions à observer

Vérifier les transitions suivantes dans Studio :

```text
START
  -> supervisor
  -> diagnostic_agent
  -> supervisor
  -> END si le statut vaut waiting_patient
```

Après chaque réponse patient, relancer avec l'état mis à jour :

```json
{
  "status": "started",
  "question_count": 1,
  "patient_answers": ["Depuis deux jours."]
}
```

Répéter jusqu'à `question_count = 5`. À ce moment, le graphe doit produire :

- `diagnostic_summary`
- `interim_care`
- `status = started`
- `next = physician_review`

La transition suivante doit mener à `physician_review`, puis interrompre le workflow avec :

- `status = waiting_physician`
- un message demandant la validation du médecin ;
- la synthèse clinique et la recommandation intermédiaire visibles dans l'état.

Après saisie de `physician_treatment`, relancer avec :

```json
{
  "status": "started",
  "physician_treatment": "Repos, hydratation, paracétamol si besoin, surveillance et consultation rapide en cas d'aggravation."
}
```

Le graphe doit ensuite suivre :

```text
supervisor
  -> report_agent
  -> supervisor
  -> END
```

L'état final doit contenir :

- `status = completed`
- `final_report`
- la mention : `Ce système ne remplace pas une consultation médicale.`

## Jeux de tests attendus

### Cas 1 : syndrome respiratoire simple

Cas initial :

```text
Patient de 28 ans avec toux, fatigue et fièvre modérée depuis 2 jours.
```

Réponses patient :

```text
Depuis deux jours.
Fièvre modérée, pas de gêne respiratoire importante.
Aucun antécédent connu, aucun traitement régulier.
Les symptômes s'améliorent avec le repos.
Pas de malaise, confusion, saignement ou douleur thoracique.
```

Résultat attendu :

- 5 questions posées ;
- synthèse clinique préliminaire générée ;
- recommandation intermédiaire prudente avec repos, hydratation et surveillance ;
- revue médecin demandée ;
- rapport final généré après avis médecin.

### Cas 2 : cas avec red flags

Cas initial :

```text
Patient de 54 ans avec douleur thoracique et difficulté respiratoire depuis ce matin.
```

Réponses patient :

```text
Depuis ce matin.
Douleur thoracique et gêne respiratoire.
Hypertension connue, traitement régulier.
Les symptômes s'aggravent malgré le repos.
Malaise observé, sans saignement.
```

Résultat attendu :

- 5 questions posées ;
- red flags détectés dans la recommandation intermédiaire ;
- recommandation de consultation rapide ou prise en charge urgente en cas d'aggravation ;
- revue médecin obligatoire ;
- rapport final prudent, sans diagnostic définitif.

### Cas 3 : cas bénin

Cas initial :

```text
Patient de 20 ans avec fatigue légère après une journée d'effort.
```

Réponses patient :

```text
Depuis hier soir.
Pas de fièvre, pas de douleur importante, pas de gêne respiratoire.
Aucun antécédent, aucun traitement.
Amélioration nette avec le repos.
Aucun signe inhabituel.
```

Résultat attendu :

- 5 questions posées ;
- synthèse clinique préliminaire générée ;
- recommandation intermédiaire générale : repos, hydratation, surveillance ;
- validation médecin ;
- rapport final complet.

## Grille de vérification

Pour chaque scénario, cocher :

- [ ] Le `Supervisor` dirige correctement les étapes.
- [ ] Le `DiagnosticAgent` pose exactement 5 questions.
- [ ] Les réponses patient sont stockées dans `patient_answers`.
- [ ] `recommend_interim_care` génère une recommandation intermédiaire.
- [ ] L'étape `PhysicianReview` interrompt le workflow côté utilisateur.
- [ ] Le médecin saisit un traitement ou une conduite à tenir.
- [ ] Le `ReportAgent` génère un rapport final structuré.
- [ ] Le rapport contient la mention obligatoire.
- [ ] Les états intermédiaires sont observables dans LangGraph Studio.

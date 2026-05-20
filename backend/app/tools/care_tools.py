from langchain_core.tools import tool


RED_FLAG_TERMS = [
    "douleur thoracique",
    "difficulte respiratoire",
    "difficulté respiratoire",
    "gene respiratoire",
    "gêne respiratoire",
    "confusion",
    "malaise",
    "saignement",
    "perte de connaissance",
    "aggrave",
]


@tool
def recommend_interim_care(clinical_text: str) -> str:
    """Produit une recommandation intermédiaire prudente."""
    text = clinical_text.lower()
    has_red_flags = any(term in text for term in RED_FLAG_TERMS)

    if has_red_flags:
        return (
            "Recommandation intermédiaire : surveiller les symptômes et demander une "
            "consultation médicale rapide, voire une prise en charge urgente en cas "
            "d'aggravation ou de signe de gravité."
        )

    return (
        "Recommandation intermédiaire : repos, hydratation, surveillance de l'évolution "
        "et consultation médicale si les symptômes persistent ou s'aggravent."
    )

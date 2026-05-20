from langchain_core.tools import tool


PATIENT_QUESTIONS = [
    "Depuis quand les symptômes ont-ils commencé ?",
    "Avez-vous de la fièvre, des douleurs importantes ou une gêne respiratoire ?",
    "Avez-vous des antécédents médicaux ou prenez-vous un traitement régulier ?",
    "Les symptômes s'aggravent-ils ou s'améliorent-ils avec le repos ?",
    "Avez-vous observé un signe inhabituel comme malaise, confusion, saignement ou douleur thoracique ?",
]


@tool
def ask_patient(question_index: int) -> str:
    """Retourne la question patient correspondant à l'index donné."""
    if question_index < 0 or question_index >= len(PATIENT_QUESTIONS):
        return ""
    return PATIENT_QUESTIONS[question_index]

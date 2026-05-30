from app.models import DiagnosticState
from app.db.knowledge import extract_symptoms, retrieve_knowledge


def retrieve(state: DiagnosticState) -> dict:
    """Retrieve relevant K8s knowledge from Qdrant based on diagnostic data."""
    diagnostic_data = state.get("diagnostic_data", "")
    symptoms = extract_symptoms(diagnostic_data)
    context = retrieve_knowledge(diagnostic_data, symptoms=symptoms, top_k=5)
    return {"context": context}

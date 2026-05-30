from app.models import DiagnosticState


def router(state: DiagnosticState) -> str:
    """Route to the appropriate collector based on mode."""
    return state.get("mode", "pasted")

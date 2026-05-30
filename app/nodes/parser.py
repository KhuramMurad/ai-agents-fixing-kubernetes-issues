from app.models import DiagnosticState
from app.k8s.parsers import (
    parse_pods_table,
    parse_events,
    parse_describe_pod,
    detect_resource_type,
    extract_error_message,
)


def parse_pasted(state: DiagnosticState) -> dict:
    """Parse pasted kubectl output into structured diagnostic data."""
    text = state.get("pasted_output", "")

    if not text.strip():
        return {"diagnostic_data": "No pasted output provided."}

    resource_type = detect_resource_type(text)
    error = extract_error_message(text)
    data_parts = [f"Detected resource type: {resource_type}"]

    if error:
        data_parts.append(f"Detected error: {error}")

    pods = parse_pods_table(text)
    if pods:
        failing_pods = [p for p in pods if p["status"] not in ("Running", "Completed")]
        if failing_pods:
            data_parts.append("=== Pods with issues ===")
            for p in failing_pods:
                data_parts.append(f"  {p['pod']} - {p['status']} (restarts: {p['restarts']})")

    events = parse_events(text)
    if events:
        data_parts.append("=== Warning Events ===")
        for ev in events:
            data_parts.append(f"  {ev['reason']}: {ev['message']}")

    describe = parse_describe_pod(text)
    if describe:
        data_parts.append("=== Pod Description ===")
        for k, v in describe.items():
            data_parts.append(f"  {k}: {v}")

    return {"diagnostic_data": "\n".join(data_parts) if len(data_parts) > 1 else text}

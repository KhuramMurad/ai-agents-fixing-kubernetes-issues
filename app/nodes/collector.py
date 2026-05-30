from app.models import DiagnosticState
from app.k8s.client import KubernetesClient


def collect_live(state: DiagnosticState) -> dict:
    """Collect live diagnostic data from a Kubernetes cluster."""
    kubeconfig = state.get("kubeconfig")

    try:
        client = KubernetesClient(kubeconfig=kubeconfig)
    except Exception as e:
        return {"diagnostic_data": f"Could not connect to Kubernetes cluster: {e}"}

    namespace = "default"
    data_parts = []

    try:
        pods = client.get_pods(namespace)
        failing_pods = [p for p in pods if p["status"] != "Running"]
        if failing_pods:
            data_parts.append("=== Failing Pods ===")
            for p in failing_pods:
                data_parts.append(
                    f"Pod: {p['name']} | Status: {p['status']} | Restarts: {p['restarts']}"
                )
                for cs in p["container_statuses"]:
                    if cs["reason"]:
                        data_parts.append(f"  Container {cs['name']}: {cs['reason']} - {cs['message'] or 'no message'}")
    except Exception as e:
        data_parts.append(f"Error fetching pods: {e}")

    try:
        events = client.get_events(namespace)
        if events:
            data_parts.append("=== Warning Events ===")
            for ev in events[:10]:
                data_parts.append(f"{ev['reason']}: {ev['message']} (x{ev['count']})")
    except Exception as e:
        data_parts.append(f"Error fetching events: {e}")

    try:
        deps = client.get_deployments(namespace)
        unhealthy_deps = [d for d in deps if d["unavailable"] > 0]
        if unhealthy_deps:
            data_parts.append("=== Unhealthy Deployments ===")
            for d in unhealthy_deps:
                data_parts.append(f"Deployment: {d['name']} | Replicas: {d['replicas']} | Available: {d['available']}")
    except Exception as e:
        data_parts.append(f"Error fetching deployments: {e}")

    try:
        nodes = client.get_nodes()
        unhealthy_nodes = [n for n in nodes if n["status"] != "True"]
        if unhealthy_nodes:
            data_parts.append("=== Unhealthy Nodes ===")
            for n in unhealthy_nodes:
                data_parts.append(f"Node: {n['name']} | Status: {n['status']}")
    except Exception as e:
        data_parts.append(f"Error fetching nodes: {e}")

    return {"diagnostic_data": "\n".join(data_parts) if data_parts else "No issues detected in the cluster."}

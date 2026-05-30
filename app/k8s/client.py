from typing import Optional


class KubernetesClient:
    def __init__(self, kubeconfig: Optional[str] = None):
        self.kubeconfig = kubeconfig
        self._load()

    def _load(self):
        try:
            import kubernetes
            from kubernetes import config, client
        except ImportError:
            raise ImportError("kubernetes package not installed. Run: pip install kubernetes")

        if self.kubeconfig:
            config.load_kube_config(config_file=self.kubeconfig)
        else:
            try:
                config.load_incluster_config()
            except config.ConfigException:
                config.load_kube_config()

        self.core = client.CoreV1Api()
        self.apps = client.AppsV1Api()

    def get_pods(self, namespace: str = "default") -> list[dict]:
        pods = self.core.list_namespaced_pod(namespace)
        return [
            {
                "name": p.metadata.name,
                "status": p.status.phase,
                "restarts": sum(c.restart_count for c in (p.status.container_statuses or [])),
                "node": p.spec.node_name,
                "host_ip": p.status.host_ip,
                "pod_ip": p.status.pod_ip,
                "conditions": [
                    {"type": c.type, "status": c.status, "reason": c.reason, "message": c.message}
                    for c in (p.status.conditions or [])
                ],
                "container_statuses": [
                    {
                        "name": cs.name,
                        "ready": cs.ready,
                        "restart_count": cs.restart_count,
                        "state": str(cs.state),
                        "last_state": str(cs.last_state),
                        "reason": (cs.state.waiting.reason if cs.state.waiting else
                                   cs.state.terminated.reason if cs.state.terminated else None),
                        "message": (cs.state.waiting.message if cs.state.waiting else
                                    cs.state.terminated.message if cs.state.terminated else None),
                    }
                    for cs in (p.status.container_statuses or [])
                ],
            }
            for p in pods.items
        ]

    def get_events(self, namespace: str = "default") -> list[dict]:
        events = self.core.list_namespaced_event(namespace)
        return [
            {
                "type": e.type,
                "reason": e.reason,
                "message": e.message,
                "involved_object": {
                    "kind": e.involved_object.kind,
                    "name": e.involved_object.name,
                },
                "first_timestamp": str(e.first_timestamp) if e.first_timestamp else None,
                "last_timestamp": str(e.last_timestamp) if e.last_timestamp else None,
                "count": e.count,
            }
            for e in events.items
            if e.type == "Warning"
        ]

    def get_deployments(self, namespace: str = "default") -> list[dict]:
        deps = self.apps.list_namespaced_deployment(namespace)
        return [
            {
                "name": d.metadata.name,
                "replicas": d.spec.replicas,
                "available": d.status.available_replicas or 0,
                "unavailable": (d.spec.replicas - (d.status.available_replicas or 0)),
            }
            for d in deps.items
        ]

    def get_nodes(self) -> list[dict]:
        nodes = self.core.list_node()
        return [
            {
                "name": n.metadata.name,
                "status": next(
                    (c.status for c in (n.status.conditions or []) if c.type == "Ready"),
                    "Unknown",
                ),
                "capacity": {
                    "cpu": n.status.capacity.get("cpu"),
                    "memory": n.status.capacity.get("memory"),
                    "pods": n.status.capacity.get("pods"),
                },
                "allocatable": {
                    "cpu": n.status.allocatable.get("cpu"),
                    "memory": n.status.allocatable.get("memory"),
                    "pods": n.status.allocatable.get("pods"),
                },
            }
            for n in nodes.items
        ]

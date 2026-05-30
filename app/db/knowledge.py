from typing import Optional

from app.config import K8S_DIAGNOSTICS_COLLECTION
from app.db.qdrant import get_vectorstore


SYMPTOM_KEYWORDS = {
    "crashloopbackoff": ["CrashLoopBackOff", "crash loop", "restarting", "back-off"],
    "oomkilled": ["OOMKilled", "OOM", "out of memory", "memory limit"],
    "imagepullbackoff": ["ImagePullBackOff", "ErrImagePull", "image pull", "registry"],
    "pending": ["Pending", "pending pod", "unschedulable", "FailedScheduling"],
    "nodenotready": ["NodeNotReady", "NotReady", "node down", "node offline"],
    "evicted": ["Evicted", "eviction", "disk pressure"],
    "createcontainererror": ["CreateContainerError", "container creation", "runtime"],
    "livelinessprobe": ["liveness probe", "readiness probe", "probe failed"],
    "dns": ["DNS", "dns resolution", "CoreDNS", "coredns"],
    "rbac": ["RBAC", "Forbidden", "Unauthorized", "authorization", "permissions"],
}


def extract_symptoms(text: str) -> list[str]:
    """Extract K8s symptoms from raw text using keyword matching."""
    text_lower = text.lower()
    matched = []
    for symptom, keywords in SYMPTOM_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                matched.append(symptom)
                break
    return matched


class FilterBuilder:
    """Build Qdrant filter payloads for retrieval with metadata constraints."""

    @staticmethod
    def by_category(category: str) -> dict:
        return {
            "must": [{"key": "metadata.category", "match": {"value": category}}]
        }

    @staticmethod
    def by_severity(severity: str) -> dict:
        return {
            "must": [{"key": "metadata.severity", "match": {"value": severity}}]
        }

    @staticmethod
    def by_chunk_type(chunk_type: str) -> dict:
        return {
            "must": [{"key": "metadata.chunk_type", "match": {"value": chunk_type}}]
        }

    @staticmethod
    def by_symptoms(symptoms: list[str]) -> dict:
        return {
            "should": [{"key": "metadata.symptoms", "match": {"value": s}} for s in symptoms]
        }

    @staticmethod
    def by_resource_kind(kind: str) -> dict:
        return {
            "must": [{"key": "metadata.resource_kind", "match": {"value": kind}}]
        }


def retrieve_knowledge(
    query: str,
    symptoms: Optional[list[str]] = None,
    top_k: int = 5,
) -> str:
    """Retrieve relevant K8s knowledge from Qdrant."""
    vectorstore = get_vectorstore(K8S_DIAGNOSTICS_COLLECTION)

    docs = vectorstore.similarity_search(query, k=top_k)
    return "\n\n".join([d.page_content for d in docs])

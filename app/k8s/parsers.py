import re
from typing import Optional


POD_STATUS_PATTERN = re.compile(
    r"^(?P<namespace>\S+)\s+(?P<pod>\S+)\s+(?P<ready>\S+)\s+(?P<status>\S+)\s+(?P<restarts>\d+)",
    re.MULTILINE,
)

EVENT_PATTERN = re.compile(
    r"\d+[smh]\s+Warning\s+(?P<reason>\S+)\s+(?:pod|deployment|node)\s+(?P<name>\S+)\s+(?P<message>.+)$",
    re.MULTILINE,
)

DESCRIBE_POD_PATTERN = re.compile(
    r"(?P<section>State|Last State|Reason|Message):\s+(?P<value>.+)",
    re.MULTILINE,
)

CRASHLOOP_BACKOFF = re.compile(r"CrashLoopBackOff|Error|ImagePullBackOff|ErrImagePull|OOMKilled", re.MULTILINE)

NODE_CONDITION_PATTERN = re.compile(
    r"(?P<condition>MemoryPressure|DiskPressure|PIDPressure|Ready)\s+(?P<status>True|False|Unknown)",
    re.MULTILINE,
)


def parse_pods_table(text: str) -> list[dict]:
    """Parse `kubectl get pods` output into structured data."""
    pods = []
    for match in POD_STATUS_PATTERN.finditer(text):
        pods.append(match.groupdict())
    return pods


def parse_events(text: str) -> list[dict]:
    """Parse `kubectl get events --field-selector type=Warning` output."""
    events = []
    for match in EVENT_PATTERN.finditer(text):
        events.append(match.groupdict())
    return events


def parse_describe_pod(text: str) -> dict:
    """Parse `kubectl describe pod` output for container state info."""
    result = {}
    for match in DESCRIBE_POD_PATTERN.finditer(text):
        result[match.group("section")] = match.group("value").strip()
    return result


def extract_error_message(text: str) -> Optional[str]:
    """Extract the most informative error message from pasted output."""
    for match in CRASHLOOP_BACKOFF.finditer(text):
        return match.group(0)
    return None


def extract_conditions(text: str) -> list[dict]:
    """Extract node conditions from `kubectl describe node` output."""
    conditions = []
    for match in NODE_CONDITION_PATTERN.finditer(text):
        conditions.append(match.groupdict())
    return conditions


def detect_resource_type(text: str) -> str:
    """Detect what kind of K8s resource the pasted text describes."""
    if re.search(r"kubectl\s+get\s+pods", text):
        return "pods"
    if re.search(r"kubectl\s+describe\s+pod", text):
        return "describe_pod"
    if re.search(r"kubectl\s+get\s+events", text):
        return "events"
    if re.search(r"kubectl\s+get\s+nodes", text):
        return "nodes"
    if re.search(r"kubectl\s+get\s+deploy", text):
        return "deployments"
    return "unknown"

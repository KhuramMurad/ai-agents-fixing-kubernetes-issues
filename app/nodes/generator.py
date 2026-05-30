from app.models import DiagnosticState
from app.config import GROQ_API_KEY
from langchain_groq import ChatGroq


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=GROQ_API_KEY,
)


SYSTEM_PROMPT = """You are a Kubernetes diagnostics expert. Your job is to produce precise, actionable remediation steps with exact CLI commands.

Rules:
- Base your diagnosis ONLY on the provided diagnostic data and knowledge context
- If you cannot determine the root cause, say so
- Severity must be one of: critical, high, medium, low
- Be specific about which resource is affected and why

Remediation requirements:
- Each step MUST start with an exact, runnable shell command (kubectl, systemctl, ssh, etc.)
- Include the exact flags, resource names, namespaces, and arguments needed
- After each command, explain what to look for in the output
- Do NOT say generic things like "verify X" — give the command that verifies it
- Cover all angles: check logs, inspect config, test connectivity, fix, then verify

Output format:
Root Cause: <one clear sentence about what is wrong>
Remediation: <numbered steps with exact commands>
Severity: <critical|high|medium|low>"""


def generate_diagnosis(state: DiagnosticState) -> dict:
    """Generate a diagnosis using the LLM based on context and diagnostic data."""
    diagnostic_data = state.get("diagnostic_data", "No diagnostic data available.")
    context = state.get("context", "No knowledge context available.")

    user_prompt = f"""Diagnostic Data:
{diagnostic_data}

Retrieved Knowledge Context:
{context}

Based on the above, provide a diagnosis with exact commands the user can copy-paste to fix this."""

    response = llm.invoke([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ])

    content = response.content

    root_cause = ""
    remediation = ""
    severity = "medium"

    # Parse sections: Root Cause, Remediation, Severity
    import re
    rc_match = re.search(r"Root Cause:\s*(.*?)(?=\n\w+\s*:|\Z)", content, re.DOTALL)
    rem_match = re.search(r"Remediation:\s*(.*?)(?=\n\w+\s*:|\Z)", content, re.DOTALL)
    sev_match = re.search(r"Severity:\s*(\S+)", content)

    if rc_match:
        root_cause = rc_match.group(1).strip()
    if rem_match:
        remediation = rem_match.group(1).strip()
    if sev_match:
        severity = sev_match.group(1).strip().rstrip(".")

    return {
        "root_cause": root_cause or "Could not determine root cause from available data.",
        "remediation": remediation or "No specific remediation available.",
        "severity": severity,
    }

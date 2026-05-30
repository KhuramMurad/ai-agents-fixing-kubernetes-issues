from typing import TypedDict, Optional
from pydantic import BaseModel


class DiagnosticState(TypedDict):
    mode: str  # "live" | "pasted"
    kubeconfig: Optional[str]
    pasted_output: Optional[str]
    diagnostic_data: str
    context: str
    root_cause: str
    remediation: str
    severity: str


class DiagnoseRequest(BaseModel):
    mode: str  # "live" | "pasted"
    kubeconfig: Optional[str] = None
    pasted_output: Optional[str] = None


class DiagnoseResponse(BaseModel):
    root_cause: str
    remediation: str
    severity: str
    context_used: bool

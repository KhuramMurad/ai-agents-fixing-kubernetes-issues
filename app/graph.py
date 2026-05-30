from langgraph.graph import StateGraph, END

from app.models import DiagnosticState
from app.nodes.router import router
from app.nodes.collector import collect_live
from app.nodes.parser import parse_pasted
from app.nodes.retriever import retrieve
from app.nodes.generator import generate_diagnosis


workflow = StateGraph(DiagnosticState)

workflow.add_node("collect_live", collect_live)
workflow.add_node("parse_pasted", parse_pasted)
workflow.add_node("retrieve", retrieve)
workflow.add_node("generate_diagnosis", generate_diagnosis)

workflow.set_conditional_entry_point(
    router,
    {"live": "collect_live", "pasted": "parse_pasted"},
)

workflow.add_edge("collect_live", "retrieve")
workflow.add_edge("parse_pasted", "retrieve")
workflow.add_edge("retrieve", "generate_diagnosis")
workflow.add_edge("generate_diagnosis", END)

agent = workflow.compile()

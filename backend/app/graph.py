from pathlib import Path

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from app.nodes.diagnostic_agent import diagnostic_agent
from app.nodes.physician_review import physician_review
from app.nodes.report_agent import report_agent
from app.nodes.supervisor import route_next, supervisor
from app.state import MedicalState


load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def build_graph():
    graph = StateGraph(MedicalState)

    graph.add_node("supervisor", supervisor)
    graph.add_node("diagnostic_agent", diagnostic_agent)
    graph.add_node("physician_review", physician_review)
    graph.add_node("report_agent", report_agent)

    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route_next,
        {
            "diagnostic_agent": "diagnostic_agent",
            "physician_review": "physician_review",
            "report_agent": "report_agent",
            "FINISH": END,
        },
    )
    graph.add_edge("diagnostic_agent", "supervisor")
    graph.add_edge("physician_review", "supervisor")
    graph.add_edge("report_agent", "supervisor")

    return graph.compile()


app = build_graph()

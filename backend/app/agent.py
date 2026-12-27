from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt


class IncidentState(TypedDict, total=False):
    incident: dict
    analysis: str
    recommendation: str
    risk: str
    approval_required: bool
    status: str
    approved: bool
    operator_comment: str


def analyze(state: IncidentState):
    incident = state["incident"]
    incident_type = incident["incident_type"]

    analyses = {
        "OBSTACLE": "Robot movement is blocked by an obstacle.",
        "LOW_BATTERY": "Battery level is critically low.",
        "LINK_LOSS": "Robot heartbeat timeout detected.",
        "EMERGENCY_STOP": "Emergency stop has been activated.",
        "OFFLINE": "Robot is unavailable."
    }

    return {
        "analysis": analyses.get(
            incident_type,
            "Unknown incident requires investigation."
        ),
        "risk": incident["severity"]
    }


def recommend(state: IncidentState):
    incident_type = state["incident"]["incident_type"]

    recommendations = {
        "OBSTACLE": "Inspect and clear the robot path.",
        "LOW_BATTERY": "Arrange battery charging or replacement.",
        "LINK_LOSS": "Check network connectivity and robot status.",
        "EMERGENCY_STOP": "Perform a manual safety inspection.",
        "OFFLINE": "Investigate robot availability."
    }

    return {
        "recommendation": recommendations.get(
            incident_type,
            "Request manual investigation."
        ),
        "approval_required": True
    }


def request_approval(state: IncidentState):
    decision = interrupt({
        "recommendation": state["recommendation"],
        "risk": state["risk"]
    })

    return {
        "approved": decision["approved"],
        "operator_comment": decision.get("comment", ""),
        "status": (
            "APPROVED"
            if decision["approved"]
            else "REJECTED"
        )
    }


builder = StateGraph(IncidentState)

builder.add_node("analyze", analyze)
builder.add_node("recommend", recommend)
builder.add_node("request_approval", request_approval)

builder.add_edge(START, "analyze")
builder.add_edge("analyze", "recommend")
builder.add_edge("recommend", "request_approval")
builder.add_edge("request_approval", END)

incident_agent = builder.compile(
    checkpointer=InMemorySaver()
)
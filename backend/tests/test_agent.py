from uuid import uuid4

import pytest
from langgraph.types import Command

from app.agent import incident_agent


@pytest.fixture
def incident():
    return {
        "id": 1,
        "robot_id": "test-01",
        "incident_type": "LINK_LOSS",
        "severity": "CRITICAL",
        "details": {
            "connected": False,
            "state": "OFFLINE",
            "speed_mps": 0.0
        }
    }


@pytest.fixture
def config():
    return {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }


@pytest.mark.asyncio
async def test_incident_analysis(incident, config):
    await incident_agent.ainvoke(
        {"incident": incident},
        config=config
    )

    snapshot = await incident_agent.aget_state(config)

    assert snapshot.values["risk"] == "CRITICAL"
    assert snapshot.values["approval_required"] is True
    assert snapshot.values["analysis"]
    assert snapshot.values["recommendation"]
    assert "request_approval" in snapshot.next


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "approved, expected_status",
    [
        (True, "APPROVED"),
        (False, "REJECTED"),
    ]
)
async def test_operator_decision(
    incident, config, approved, expected_status
):
    await incident_agent.ainvoke(
        {"incident": incident},
        config=config
    )

    result = await incident_agent.ainvoke(
        Command(resume={
            "approved": approved,
            "comment": "Test operator decision"
        }),
        config=config
    )

    assert result["approved"] is approved
    assert result["status"] == expected_status
    assert result["operator_comment"] == "Test operator decision"

    snapshot = await incident_agent.aget_state(config)

    assert not snapshot.next
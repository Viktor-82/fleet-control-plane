import asyncio
import time
from unittest.mock import AsyncMock

import pytest

from app import watchdog
from app.models import Robot, RobotState
from app.storage import storage


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fault, expected_state, expected_incident",
    [
        ("OBSTACLE", RobotState.BLOCKED, "OBSTACLE"),
        ("LOW_BATTERY", RobotState.BLOCKED, "LOW_BATTERY"),
        ("LINK_LOSS", RobotState.OFFLINE, "LINK_LOSS"),
        ("ESTOP", RobotState.ESTOP, "EMERGENCY_STOP"),
    ]
)
async def test_watchdog_safety(
    monkeypatch, fault, expected_state, expected_incident
):
    robot = Robot(
        robot_id="test-01",
        lat=50.2839,
        lon=57.1670,
        state=RobotState.DELIVERING,
        speed_mps=1.5
    )

    if fault == "OBSTACLE":
        robot.state = RobotState.BLOCKED

    elif fault == "LOW_BATTERY":
        robot.battery_pct = 5.0

    elif fault == "LINK_LOSS":
        robot.connected = False
        robot.last_heartbeat = time.monotonic() - 10

    elif fault == "ESTOP":
        robot.state = RobotState.ESTOP

    monkeypatch.setattr(watchdog, "robots", [robot])

    save_incident = AsyncMock(return_value=1)

    monkeypatch.setattr(
        storage, "save_incident", save_incident
    )

    task = asyncio.create_task(watchdog.run_watchdog())

    try:
        await asyncio.sleep(1.1)

        assert robot.state == expected_state
        assert robot.speed_mps == 0.0
        assert save_incident.await_count == 1

        args = save_incident.call_args.args

        assert args[0] == robot.robot_id
        assert args[1] == expected_incident

    finally:
        task.cancel()

        with pytest.raises(asyncio.CancelledError):
            await task
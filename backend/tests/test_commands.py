from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.commands import CommandService
from app.models import Robot, RobotState
from app.storage import storage


@pytest.fixture
def robot():
    return Robot(
        robot_id="test-01",
        lat=50.2839,
        lon=57.1670,
        state=RobotState.DELIVERING,
        speed_mps=1.5
    )


@pytest.fixture
def command_storage(monkeypatch):
    records = {}

    async def get_command(command_id):
        return records.get(command_id)

    async def save_command(result):
        records[result["command_id"]] = result.copy()

    monkeypatch.setattr(
        storage,
        "get_command",
        AsyncMock(side_effect=get_command)
    )

    monkeypatch.setattr(
        storage,
        "save_command",
        AsyncMock(side_effect=save_command)
    )

    return records


@pytest.mark.asyncio
async def test_command_ack(robot, command_storage):
    service = CommandService()

    result = await service.execute(
        robot, str(uuid4()), "PAUSE"
    )

    assert result["status"] == "ACK"
    assert result["state"] == "PAUSED"
    assert robot.state == RobotState.PAUSED
    assert robot.speed_mps == 0.0


@pytest.mark.asyncio
async def test_command_idempotency(robot, command_storage):
    service = CommandService()
    command_id = str(uuid4())

    first = await service.execute(
        robot, command_id, "PAUSE"
    )

    second = await service.execute(
        robot, command_id, "PAUSE"
    )

    assert first == second
    assert len(command_storage) == 1
    assert storage.save_command.await_count == 1


@pytest.mark.asyncio
async def test_command_id_conflict(robot, command_storage):
    service = CommandService()
    command_id = str(uuid4())

    await service.execute(
        robot, command_id, "PAUSE"
    )

    with pytest.raises(ValueError):
        await service.execute(
            robot, command_id, "RESUME"
        )

    assert robot.state == RobotState.PAUSED


@pytest.mark.asyncio
async def test_invalid_command(robot, command_storage):
    service = CommandService()

    with pytest.raises(ValueError):
        await service.execute(
            robot, str(uuid4()), "UNKNOWN"
        )

    assert robot.state == RobotState.DELIVERING
    assert len(command_storage) == 0
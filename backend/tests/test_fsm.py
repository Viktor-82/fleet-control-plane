import pytest

from app.fsm import transition
from app.models import RobotState


@pytest.mark.parametrize(
    "state, command, expected",
    [
        (RobotState.IDLE, "START", RobotState.DELIVERING),
        (RobotState.DELIVERING, "PAUSE", RobotState.PAUSED),
        (RobotState.PAUSED, "RESUME", RobotState.DELIVERING),
        (RobotState.DELIVERING, "RETURN", RobotState.RETURNING),
        (RobotState.PAUSED, "RETURN", RobotState.RETURNING),
        (RobotState.RETURNING, "PAUSE", RobotState.PAUSED),
    ],
)
def test_valid_transitions(state, command, expected):
    assert transition(state, command) == expected


@pytest.mark.parametrize(
    "state",
    [
        RobotState.IDLE,
        RobotState.DELIVERING,
        RobotState.PAUSED,
        RobotState.RETURNING,
        RobotState.BLOCKED,
        RobotState.ESTOP,
    ],
)
def test_emergency_stop(state):
    assert transition(state, "ESTOP") == RobotState.ESTOP


@pytest.mark.parametrize(
    "state, command",
    [
        (RobotState.IDLE, "RESUME"),
        (RobotState.IDLE, "PAUSE"),
        (RobotState.BLOCKED, "RESUME"),
        (RobotState.OFFLINE, "START"),
        (RobotState.OFFLINE, "ESTOP"),
        (RobotState.ESTOP, "START"),
        (RobotState.ESTOP, "RESUME"),
        (RobotState.ESTOP, "RETURN"),
        (RobotState.DELIVERING, "UNKNOWN"),
    ],
)
def test_invalid_transitions(state, command):
    with pytest.raises(ValueError):
        transition(state, command)
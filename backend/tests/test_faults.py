import pytest

from app.models import Robot, RobotState
from app.faults import FaultType, inject_fault


@pytest.fixture
def robot():
    return Robot(
        robot_id="test-01",
        lat=50.2839,
        lon=57.1670,
        speed_mps=1.5,
        battery_pct=100.0,
        state=RobotState.DELIVERING
    )


def test_obstacle(robot):
    result = inject_fault(robot, FaultType.OBSTACLE)

    assert robot.state == RobotState.BLOCKED
    assert robot.speed_mps == 0.0
    assert result["fault"] == "OBSTACLE"


def test_low_battery(robot):
    inject_fault(robot, FaultType.LOW_BATTERY)

    assert robot.battery_pct <= 5.0


def test_link_loss(robot):
    inject_fault(robot, FaultType.LINK_LOSS)

    assert robot.connected is False


@pytest.mark.parametrize("fault", list(FaultType))
def test_estop_protection(robot, fault):
    robot.state = RobotState.ESTOP
    robot.speed_mps = 0.0

    with pytest.raises(ValueError):
        inject_fault(robot, fault)

    assert robot.state == RobotState.ESTOP
    assert robot.speed_mps == 0.0
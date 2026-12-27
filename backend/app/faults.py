from enum import Enum

from .models import Robot, RobotState


class FaultType(str, Enum):
    OBSTACLE = "OBSTACLE"
    LOW_BATTERY = "LOW_BATTERY"
    LINK_LOSS = "LINK_LOSS"


def inject_fault(robot: Robot, fault: FaultType):
    if robot.state == RobotState.ESTOP:
        raise ValueError("Robot is in emergency stop")

    if fault == FaultType.OBSTACLE:
        robot.state = RobotState.BLOCKED
        robot.speed_mps = 0.0

    elif fault == FaultType.LOW_BATTERY:
        robot.battery_pct = min(robot.battery_pct, 5.0)

    elif fault == FaultType.LINK_LOSS:
        robot.connected = False

    return {
        "robot_id": robot.robot_id,
        "fault": fault.value,
        "state": robot.state.value,
        "battery_pct": robot.battery_pct
    }
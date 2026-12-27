from .models import RobotState


TRANSITIONS = {
    RobotState.IDLE: {
        "START": RobotState.DELIVERING,
    },
    RobotState.DELIVERING: {
        "PAUSE": RobotState.PAUSED,
        "RETURN": RobotState.RETURNING,
    },
    RobotState.PAUSED: {
        "RESUME": RobotState.DELIVERING,
        "RETURN": RobotState.RETURNING,
    },
    RobotState.RETURNING: {
        "PAUSE": RobotState.PAUSED,
    },
    RobotState.BLOCKED: {},
    RobotState.OFFLINE: {},
    RobotState.ESTOP: {},
}


def transition(state: RobotState, command: str) -> RobotState:
    if command == "ESTOP" and state != RobotState.OFFLINE:
        return RobotState.ESTOP

    next_state = TRANSITIONS.get(state, {}).get(command)

    if next_state is None:
        raise ValueError(
            f"Command {command} is not allowed in state {state.value}"
        )

    return next_state
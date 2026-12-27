import asyncio
from datetime import datetime, timezone

from .fsm import transition
from .models import Robot, RobotState
from .storage import storage


class CommandService:
    def __init__(self):
        self.lock = asyncio.Lock()

    async def execute(
        self,
        robot: Robot,
        command_id: str,
        command: str
    ):
        async with self.lock:
            existing = await storage.get_command(command_id)

            if existing is not None:
                if (
                    existing["robot_id"] != robot.robot_id
                    or existing["command"] != command
                ):
                    raise ValueError("Command ID conflict")

                return existing

            previous_state = robot.state
            next_state = transition(previous_state, command)

            result = {
                "command_id": command_id,
                "robot_id": robot.robot_id,
                "command": command,
                "status": "ACK",
                "previous_state": previous_state.value,
                "state": next_state.value,
                "executed_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            robot.state = next_state

            if next_state not in (
                RobotState.DELIVERING,
                RobotState.RETURNING
            ):
                robot.speed_mps = 0.0

            await storage.save_command(result)

            return result


command_service = CommandService()
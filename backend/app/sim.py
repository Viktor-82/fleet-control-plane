import asyncio
import random
import math
from .models import Robot, RobotState
import time

robots = [
    Robot(
        robot_id=f"bot-{i:02d}",
        lat=50.2839,
        lon=57.1670
    )
    for i in range(1, 6)
]

async def move_robot(robot: Robot):
    robot.state = RobotState.DELIVERING
    robot.speed_mps = random.uniform(0.8, 1.8)

    heading = random.uniform(0, 2 * math.pi)
    dt = 0.2

    while True:
        if robot.connected:
            robot.last_heartbeat = time.monotonic()
        if robot.battery_pct <= 0:
            robot.speed_mps = 0.0
            robot.state = RobotState.OFFLINE
            return

        if robot.state not in (
                RobotState.DELIVERING,
                RobotState.RETURNING
        ):
            robot.speed_mps = 0.0
            await asyncio.sleep(dt)
            continue

        if robot.speed_mps == 0.0:
            robot.speed_mps = random.uniform(0.8, 1.8)

        distance = robot.speed_mps * dt

        robot.lat += distance * math.cos(heading) / 111320
        robot.lon += distance * math.sin(heading) / (
            111320 * math.cos(math.radians(robot.lat))
        )

        robot.battery_pct = max(0.0, robot.battery_pct - 0.01)

        print(robot)

        await asyncio.sleep(dt)

async def main():
    await asyncio.gather(
        *(move_robot(robot) for robot in robots)
    )


if __name__ == "__main__":
    asyncio.run(main())
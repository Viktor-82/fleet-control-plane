import asyncio
import logging
import time
from dataclasses import asdict

from .models import RobotState
from .sim import robots
from .storage import storage


logger = logging.getLogger(__name__)


async def run_watchdog():
    reported = set()

    while True:
        for robot in robots:
            incident_type = None
            severity = "HIGH"

            if robot.state == RobotState.ESTOP:
                robot.speed_mps = 0.0
                incident_type = "EMERGENCY_STOP"
                severity = "CRITICAL"

            elif time.monotonic() - robot.last_heartbeat > 3.0:
                robot.state = RobotState.OFFLINE
                robot.speed_mps = 0.0
                incident_type = "LINK_LOSS"
                severity = "CRITICAL"

            elif robot.battery_pct <= 5.0:
                robot.state = RobotState.BLOCKED
                robot.speed_mps = 0.0
                incident_type = "LOW_BATTERY"

            elif robot.state == RobotState.BLOCKED:
                robot.speed_mps = 0.0
                incident_type = "OBSTACLE"

            elif robot.state == RobotState.OFFLINE:
                robot.speed_mps = 0.0
                incident_type = "OFFLINE"

            if incident_type is None:
                reported = {
                    key for key in reported
                    if key[0] != robot.robot_id
                }
                continue

            key = (robot.robot_id, incident_type)

            if key not in reported:
                try:
                    await storage.save_incident(
                        robot.robot_id,
                        incident_type,
                        severity,
                        asdict(robot)
                    )

                    reported.add(key)

                    logger.warning(
                        "Incident: %s - %s",
                        robot.robot_id,
                        incident_type
                    )

                except Exception:
                    logger.exception("Failed to save incident")

        await asyncio.sleep(0.5)
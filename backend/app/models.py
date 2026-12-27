from enum import Enum
from dataclasses import dataclass
import time
from dataclasses import field

class RobotState(str, Enum):
    IDLE = "IDLE"
    DELIVERING = "DELIVERING"
    PAUSED = "PAUSED"
    RETURNING = "RETURNING"
    BLOCKED = "BLOCKED"
    OFFLINE = "OFFLINE"
    ESTOP = "ESTOP"

@dataclass
class Robot:
    robot_id: str
    lat: float
    lon: float
    speed_mps: float = 0.0
    battery_pct: float = 100.0
    state: RobotState = RobotState.IDLE
    last_heartbeat: float = field(default_factory=time.monotonic)
    connected: bool = True
export type RobotState =
    | "IDLE"
    | "DELIVERING"
    | "PAUSED"
    | "RETURNING"
    | "BLOCKED"
    | "OFFLINE"
    | "ESTOP";

export interface Robot {
    robot_id: string;
    lat: number;
    lon: number;
    speed_mps: number;
    battery_pct: number;
    state: RobotState;
    last_heartbeat: number;
    connected: boolean;
}

export interface Incident {
    id: number;
    robot_id: string;
    incident_type: string;
    severity: string;
    details: Robot;
    created_at: string;
}

export interface IncidentAnalysis {
    incident: Incident;
    analysis: string;
    recommendation: string;
    risk: string;
    approval_required: boolean;
    status: string;
    thread_id?: string;
    approved?: boolean;
    operator_comment?: string;
}

export interface CommandResult {
    command_id: string;
    robot_id: string;
    command: string;
    status: string;
    previous_state: RobotState;
    state: RobotState;
    executed_at: string;
}
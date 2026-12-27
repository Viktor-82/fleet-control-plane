"use client";

import {
    MapContainer,
    TileLayer,
    CircleMarker,
    Popup,
    Tooltip,
} from "react-leaflet";

import "leaflet/dist/leaflet.css";

import { Robot, RobotState } from "@/lib/types";

const stateColors: Record<RobotState, string> = {
    IDLE: "#94a3b8",
    DELIVERING: "#22c55e",
    PAUSED: "#eab308",
    RETURNING: "#3b82f6",
    BLOCKED: "#f97316",
    OFFLINE: "#64748b",
    ESTOP: "#ef4444",
};

interface FleetMapProps {
    robots: Robot[];
    selectedRobot: string | null;
    onSelectRobot: (robotId: string) => void;
}

export default function FleetMap({
    robots,
    selectedRobot,
    onSelectRobot,
}: FleetMapProps) {
    return (
        <MapContainer
            center={[50.2839, 57.167]}
            zoom={17}
            scrollWheelZoom={true}
            style={{
                height: "100%",
                width: "100%",
                background: "#0f172a",
            }}
        >
            <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />

            {robots.map((robot) => (
                <CircleMarker
                    key={robot.robot_id}
                    center={[robot.lat, robot.lon]}
                    radius={
                        selectedRobot === robot.robot_id ? 12 : 8
                    }
                    pathOptions={{
                        color: "#ffffff",
                        weight: 2,
                        fillColor: stateColors[robot.state],
                        fillOpacity: 1,
                    }}
                    eventHandlers={{
                        click: () =>
                            onSelectRobot(robot.robot_id),
                    }}
                >
                    <Tooltip
                        permanent
                        direction="top"
                        offset={[0, -10]}
                    >
                        {robot.robot_id}
                    </Tooltip>

                    <Popup>
                        <strong>{robot.robot_id}</strong>
                        <p>State: {robot.state}</p>
                        <p>
                            Battery: {robot.battery_pct.toFixed(1)}%
                        </p>
                        <p>
                            Speed: {robot.speed_mps.toFixed(2)} m/s
                        </p>
                    </Popup>
                </CircleMarker>
            ))}
        </MapContainer>
    );
}
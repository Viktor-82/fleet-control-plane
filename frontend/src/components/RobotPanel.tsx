"use client";

import { useState } from "react";
import { Robot, RobotState } from "@/lib/types";
import { api } from "@/lib/api";

const commands: Record<RobotState, string[]> = {
    IDLE: ["START", "ESTOP"],
    DELIVERING: ["PAUSE", "RETURN", "ESTOP"],
    PAUSED: ["RESUME", "RETURN", "ESTOP"],
    RETURNING: ["PAUSE", "ESTOP"],
    BLOCKED: ["ESTOP"],
    OFFLINE: [],
    ESTOP: [],
};

interface Props {
    robots: Robot[];
    selectedRobot: string | null;
    onSelectRobot: (id: string) => void;
}

export default function RobotPanel({
    robots,
    selectedRobot,
    onSelectRobot,
}: Props) {
    const [message, setMessage] = useState("");
    const [busy, setBusy] = useState(false);

    const robot = robots.find(
        (r) => r.robot_id === selectedRobot
    );

    async function execute(action: string, fault = false) {
        if (!robot || busy) return;

        setBusy(true);
        setMessage("");

        try {
            if (fault) {
                await api.injectFault(robot.robot_id, action);
                setMessage(`${action}: injected`);
            } else {
                const result = await api.sendCommand(
                    robot.robot_id,
                    action
                );
                setMessage(`${action}: ${result.status}`);
            }
        } catch (error) {
            setMessage(
                error instanceof Error
                    ? error.message
                    : "Request failed"
            );
        } finally {
            setBusy(false);
        }
    }

    return (
        <aside className="space-y-4 rounded-xl border border-slate-700 bg-slate-900 p-4">
            <h2 className="text-lg font-semibold">
                Fleet Management
            </h2>

            {robots.map((r) => (
                <button
                    key={r.robot_id}
                    onClick={() => onSelectRobot(r.robot_id)}
                    className={`w-full rounded-lg border p-3 text-left ${
                        selectedRobot === r.robot_id
                            ? "border-blue-500 bg-slate-800"
                            : "border-slate-700"
                    }`}
                >
                    <div className="flex justify-between">
                        <strong>{r.robot_id}</strong>
                        <span className="text-xs">
                            {r.state}
                        </span>
                    </div>

                    <div className="mt-2 h-1.5 rounded bg-slate-700">
                        <div
                            className={`h-full rounded ${
                                r.battery_pct <= 5
                                    ? "bg-red-500"
                                    : "bg-green-500"
                            }`}
                            style={{
                                width: `${r.battery_pct}%`,
                            }}
                        />
                    </div>

                    <div className="mt-2 text-xs text-slate-400">
                        Battery: {r.battery_pct.toFixed(1)}%
                        {" | "}
                        {r.speed_mps.toFixed(2)} m/s
                    </div>
                </button>
            ))}

            {robot && (
                <div className="space-y-3 border-t border-slate-700 pt-4">
                    <h3 className="font-semibold">
                        Control: {robot.robot_id}
                    </h3>

                    <div className="grid grid-cols-2 gap-2">
                        {commands[robot.state].map((command) => (
                            <button
                                key={command}
                                disabled={busy}
                                onClick={() => execute(command)}
                                className={`rounded p-2 text-xs font-semibold disabled:opacity-50 ${
                                    command === "ESTOP"
                                        ? "bg-red-700"
                                        : "bg-blue-700"
                                }`}
                            >
                                {command}
                            </button>
                        ))}
                    </div>

                    <h3 className="pt-2 text-sm text-orange-400">
                        Fault Injection
                    </h3>

                    {["OBSTACLE", "LOW_BATTERY", "LINK_LOSS"].map(
                        (fault) => (
                            <button
                                key={fault}
                                disabled={
                                    busy || robot.state === "ESTOP"
                                }
                                onClick={() => execute(fault, true)}
                                className="w-full rounded border border-orange-800 p-2 text-xs text-orange-400 hover:bg-orange-950 disabled:opacity-50"
                            >
                                {fault}
                            </button>
                        )
                    )}

                    {message && (
                        <p className="rounded bg-slate-800 p-2 text-xs">
                            {message}
                        </p>
                    )}
                </div>
            )}
        </aside>
    );
}
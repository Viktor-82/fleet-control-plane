"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import { useFleet } from "@/lib/useFleet";
import RobotPanel from "@/components/RobotPanel";
import IncidentPanel from "@/components/IncidentPanel";

const FleetMap = dynamic(
    () => import("@/components/FleetMap"),
    {
        ssr: false,
        loading: () => <p>Loading map...</p>,
    }
);

export default function Home() {
    const { robots, connected } = useFleet();

    const [selectedRobot, setSelectedRobot] =
        useState<string | null>(null);

    return (
        <main className="min-h-screen bg-slate-950 p-6 text-white">
            <header className="mb-6 flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold">
                        Fleet Control Plane
                    </h1>
                    <p className="text-sm text-slate-400">
                        Autonomous Robot Operations Center
                    </p>
                </div>

                <span
                    className={
                        connected
                            ? "text-green-400"
                            : "text-red-400"
                    }
                >
                    {connected ? "● LIVE" : "● DISCONNECTED"}
                </span>
            </header>

             <div className="grid grid-cols-1 gap-4 lg:grid-cols-[320px_1fr]">
                <RobotPanel
                    robots={robots}
                    selectedRobot={selectedRobot}
                    onSelectRobot={setSelectedRobot}
                />

                <div className="h-[80vh] overflow-hidden rounded-xl border border-slate-700">
                    <FleetMap
                        robots={robots}
                        selectedRobot={selectedRobot}
                        onSelectRobot={setSelectedRobot}
                    />
                </div>
            </div>
            <IncidentPanel />
        </main>
    );
}
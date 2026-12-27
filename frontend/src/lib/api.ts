import {
    Robot,
    Incident,
    IncidentAnalysis,
    CommandResult,
} from "./types";

const API_URL =
    process.env.NEXT_PUBLIC_API_URL ||
    "http://localhost:8000";

export const WS_URL =
    process.env.NEXT_PUBLIC_WS_URL ||
    "ws://localhost:8000/ws/telemetry";

async function request<T>(
    path: string,
    options?: RequestInit
): Promise<T> {
    const response = await fetch(`${API_URL}${path}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options?.headers,
        },
        cache: "no-store",
    });

    if (!response.ok) {
        const error = await response.json().catch(() => null);

        throw new Error(
            error?.detail || `HTTP ${response.status}`
        );
    }

    return response.json();
}

export const api = {
    getRobots: () =>
        request<Robot[]>("/robots"),

    getIncidents: () =>
        request<Incident[]>("/incidents"),

    sendCommand: (
        robotId: string,
        command: string,
        commandId: string = crypto.randomUUID()
    ) =>
        request<CommandResult>(
            `/robots/${robotId}/commands`,
            {
                method: "POST",
                body: JSON.stringify({
                    command,
                    command_id: commandId,
                }),
            }
        ),

    injectFault: (robotId: string, fault: string) =>
        request<unknown>(
            `/robots/${robotId}/faults`,
            {
                method: "POST",
                body: JSON.stringify({ fault }),
            }
        ),

    analyzeIncident: (incidentId: number) =>
        request<IncidentAnalysis>(
            `/incidents/${incidentId}/analyze`,
            { method: "POST" }
        ),

    approveAnalysis: (
        threadId: string,
        approved: boolean,
        comment: string
    ) =>
        request<IncidentAnalysis>(
            `/analysis/${threadId}/approve`,
            {
                method: "POST",
                body: JSON.stringify({
                    approved,
                    comment,
                }),
            }
        ),
};
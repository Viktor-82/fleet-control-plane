"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Incident, IncidentAnalysis } from "@/lib/types";

export default function IncidentPanel() {
    const [incidents, setIncidents] = useState<Incident[]>([]);
    const [analysis, setAnalysis] =
        useState<IncidentAnalysis | null>(null);

    const [comment, setComment] = useState("");
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
        let disposed = false;

        async function refresh() {
            try {
                const data = await api.getIncidents();

                if (!disposed) {
                    setIncidents(data);
                }
            } catch (error) {
                console.error(error);
            }
        }

        refresh();

        const timer = setInterval(refresh, 2000);

        return () => {
            disposed = true;
            clearInterval(timer);
        };
    }, []);

    async function analyze(id: number) {
        setBusy(true);
        setError("");
        setAnalysis(null);
        setComment("");

        try {
            setAnalysis(await api.analyzeIncident(id));
        } catch (error) {
            setError(
                error instanceof Error
                    ? error.message
                    : "Analysis failed"
            );
        } finally {
            setBusy(false);
        }
    }

    async function approve(approved: boolean) {
        if (!analysis?.thread_id) return;

        setBusy(true);
        setError("");

        try {
            const result = await api.approveAnalysis(
                analysis.thread_id,
                approved,
                comment
            );

            setAnalysis(result);
        } catch (error) {
            setError(
                error instanceof Error
                    ? error.message
                    : "Approval failed"
            );
        } finally {
            setBusy(false);
        }
    }

    return (
        <section className="mt-4 rounded-xl border border-slate-700 bg-slate-900 p-4">
            <h2 className="mb-4 text-lg font-semibold">
                Incident Management
            </h2>

            <div className="grid gap-4 lg:grid-cols-2">
                <div className="max-h-[450px] space-y-2 overflow-y-auto">
                    {incidents.length === 0 && (
                        <p className="text-slate-400">
                            No incidents recorded.
                        </p>
                    )}

                    {incidents.map((incident) => (
                        <div
                            key={incident.id}
                            className="rounded-lg border border-slate-700 bg-slate-800 p-3"
                        >
                            <div className="flex items-center justify-between">
                                <strong>
                                    #{incident.id} — {incident.robot_id}
                                </strong>

                                <span
                                    className={
                                        incident.severity === "CRITICAL"
                                            ? "text-red-400"
                                            : "text-orange-400"
                                    }
                                >
                                    {incident.severity}
                                </span>
                            </div>

                            <p className="mt-1 text-sm">
                                {incident.incident_type}
                            </p>

                            <p className="mt-1 text-xs text-slate-400">
                                {new Date(
                                    incident.created_at
                                ).toLocaleString()}
                            </p>

                            <button
                                disabled={busy}
                                onClick={() => analyze(incident.id)}
                                className="mt-3 rounded bg-blue-700 px-3 py-2 text-xs disabled:opacity-50"
                            >
                                Analyze Incident
                            </button>
                        </div>
                    ))}
                </div>

                <div className="rounded-lg border border-slate-700 p-4">
                    <h3 className="mb-4 font-semibold text-blue-400">
                        LangGraph Incident Analysis
                    </h3>

                    {!analysis && (
                        <p className="text-sm text-slate-400">
                            Select an incident to start analysis.
                        </p>
                    )}

                    {analysis && (
                        <div className="space-y-4 text-sm">
                            <p>
                                <strong>Robot:</strong>{" "}
                                {analysis.incident.robot_id}
                            </p>

                            <p>
                                <strong>Analysis:</strong>{" "}
                                {analysis.analysis}
                            </p>

                            <p>
                                <strong>Recommendation:</strong>{" "}
                                {analysis.recommendation}
                            </p>

                            <p>
                                <strong>Risk:</strong>{" "}
                                {analysis.risk}
                            </p>

                            <p>
                                <strong>Status:</strong>{" "}
                                <span className="text-blue-400">
                                    {analysis.status}
                                </span>
                            </p>

                            {analysis.status === "PENDING_APPROVAL" && (
                                <>
                                    <textarea
                                        value={comment}
                                        onChange={(event) =>
                                            setComment(event.target.value)
                                        }
                                        placeholder="Operator comment..."
                                        className="w-full rounded border border-slate-600 bg-slate-800 p-3"
                                    />

                                    <div className="flex gap-2">
                                        <button
                                            disabled={busy}
                                            onClick={() => approve(true)}
                                            className="rounded bg-green-700 px-4 py-2 disabled:opacity-50"
                                        >
                                            Approve
                                        </button>

                                        <button
                                            disabled={busy}
                                            onClick={() => approve(false)}
                                            className="rounded bg-red-700 px-4 py-2 disabled:opacity-50"
                                        >
                                            Reject
                                        </button>
                                    </div>
                                </>
                            )}

                            {analysis.operator_comment && (
                                <p>
                                    <strong>Operator comment:</strong>{" "}
                                    {analysis.operator_comment}
                                </p>
                            )}
                        </div>
                    )}

                    {busy && (
                        <p className="mt-3 text-blue-400">
                            Processing...
                        </p>
                    )}

                    {error && (
                        <p className="mt-3 text-red-400">
                            {error}
                        </p>
                    )}
                </div>
            </div>
        </section>
    );
}
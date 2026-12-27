"use client";

import { useEffect, useState } from "react";
import { api, WS_URL } from "./api";
import { Robot } from "./types";

export function useFleet() {
    const [robots, setRobots] = useState<Robot[]>([]);
    const [connected, setConnected] = useState(false);

    useEffect(() => {
        let socket: WebSocket | null = null;
        let reconnectTimer: ReturnType<typeof setTimeout>;
        let disposed = false;

        function connect() {
            if (disposed) return;

            socket = new WebSocket(WS_URL);

            socket.onopen = () => {
                setConnected(true);
            };

            socket.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);

                    if (data.type === "telemetry") {
                        setRobots(data.robots);
                    }
                } catch (error) {
                    console.error("Invalid telemetry", error);
                }
            };

            socket.onclose = () => {
                if (disposed) return;

                setConnected(false);

                reconnectTimer = setTimeout(connect, 2000);
            };

            socket.onerror = () => {
                socket?.close();
            };
        }

        api.getRobots()
            .then((data) => {
                if (!disposed) setRobots(data);
            })
            .catch(console.error)
            .finally(connect);

        return () => {
            disposed = true;
            clearTimeout(reconnectTimer);
            socket?.close();
        };
    }, []);

    return { robots, connected };
}
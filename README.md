# Fleet Control Plane

![CI](https://github.com/Viktor-82/fleet-control-plane/actions/workflows/ci.yml/badge.svg)

A real-time fleet management and incident response platform for simulated autonomous delivery robots.

The project demonstrates asynchronous Python services, real-time telemetry, safety-oriented state machines, persistent command tracking, and human-in-the-loop incident management using LangGraph.

## Features

- Asynchronous simulation of five autonomous delivery robots.
- Real-time telemetry over WebSocket at approximately 5 Hz.
- Interactive geographic dashboard with OpenStreetMap.
- Robot command execution with acknowledgment and idempotency.
- Finite State Machine (FSM) for robot lifecycle management.
- Emergency stop and heartbeat monitoring.
- Fault injection: obstacles, low battery, and communication loss.
- Persistent telemetry, command history, and incident logging.
- LangGraph incident analysis and recommendations.
- Human-in-the-loop approval and rejection workflow.
- Automatic WebSocket reconnection.
- Docker Compose deployment.
- 38 automated backend tests.
- GitHub Actions continuous integration.

## Fleet Dashboard

![Fleet Dashboard](docs/screenshots/fleet-dashboard.webp)

## Emergency Stop

![Emergency Stop](docs/screenshots/emergency-stop.webp)

## Incident Analysis

![Incident Analysis](docs/screenshots/incident-analysis.webp)

## Human-in-the-Loop Approval

![Operator Approval](docs/screenshots/operator-approval.webp)

## Architecture

```mermaid
flowchart TD
    UI[Next.js Operator Dashboard]
    API[FastAPI Control Plane]
    SIM[Asyncio Robot Simulator]
    FSM[Finite State Machine]
    WD[Safety Watchdog]
    REDIS[(Redis)]
    PG[(PostgreSQL)]
    LG[LangGraph Incident Workflow]
    OP[Human Operator]

    UI <-->|REST and WebSocket| API
    API --> FSM
    FSM --> SIM
    SIM --> WD
    API --> REDIS
    API --> PG
    WD --> PG
    API --> LG
    LG <-->|Approval or Rejection| OP
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.13, FastAPI, asyncio |
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Mapping | Leaflet, OpenStreetMap |
| Real-time communication | WebSocket |
| Hot state storage | Redis |
| Persistent storage | PostgreSQL, asyncpg |
| Incident orchestration | LangGraph |
| Testing | pytest, pytest-asyncio |
| Infrastructure | Docker, Docker Compose |
| CI | GitHub Actions |

## Quick Start

Requirements:

- Docker
- Docker Compose
- Git
- Internet connection for map tiles

```bash
git clone https://github.com/Viktor-82/fleet-control-plane.git
cd fleet-control-plane
docker compose up -d --build
```

### Services

| Service | URL |
|---|---|
| Operator Dashboard | http://localhost:3000 |
| REST API | http://localhost:8000 |
| Swagger Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |
| Telemetry WebSocket | ws://localhost:8000/ws/telemetry |

### Restart Robot Simulation

```bash
docker compose restart backend
```

### Stop Services

```bash
docker compose down
```

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Service health |
| GET | /robots | Fleet state |
| GET | /robots/{robot_id} | Robot state |
| GET | /robots/{robot_id}/latest | Latest stored telemetry |
| GET | /robots/{robot_id}/history | Telemetry history |
| POST | /robots/{robot_id}/commands | Execute robot command |
| POST | /robots/{robot_id}/faults | Inject simulated fault |
| GET | /incidents | Incident history |
| POST | /incidents/{incident_id}/analyze | Start incident analysis |
| POST | /analysis/{thread_id}/approve | Submit operator decision |
| WS | /ws/telemetry | Live fleet telemetry |

## Demonstration Scenario

1. Start the platform using Docker Compose.
2. Open the operator dashboard.
3. Select a moving robot.
4. Execute PAUSE and RESUME commands.
5. Inject an obstacle or communication failure.
6. Observe the safety stop and incident registration.
7. Start LangGraph incident analysis.
8. Review the recommendation.
9. Approve or reject the recommendation.

Operator approval does not automatically resume robot movement.

## Testing

```bash
cd backend
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m pytest -v
```

| Test suite | Tests |
|---|---:|
| State machine | 21 |
| Fault injection | 6 |
| Command execution and idempotency | 4 |
| LangGraph and operator approval | 3 |
| Safety watchdog | 4 |
| Total | 38 |

## Continuous Integration

GitHub Actions validates:

- Backend automated tests.
- TypeScript compilation.
- ESLint checks.
- Frontend production build.
- Docker Compose configuration.
- Docker image builds.

## Current Limitations

This project is a functional engineering MVP, not a production-certified robotic control system.

- Robots are simulated within the backend process.
- Movement does not use road-aware route planning.
- RETURN changes the robot state but does not implement navigation to a depot.
- Incident analysis uses deterministic rules within LangGraph rather than an LLM.
- LangGraph checkpoints are stored in memory.
- Robot state resets after a backend restart.
- Command execution is designed for a single backend process.
- Authentication and authorization are not implemented.
- Automated tests primarily cover individual backend components.

## Roadmap

- LLM-assisted incident analysis.
- Persistent LangGraph checkpoints.
- Durable event streaming.
- Independent robot-side safety controllers.
- Route planning and mission scheduling.
- Controlled fault recovery.
- Authentication and role-based access control.
- Integration and end-to-end testing.
- Distributed fleet management.

## Author

Viktor Sukhov

Software Engineering | Python | AI Systems | Full-Stack Development

## Copyright

Copyright © 2026 Viktor Sukhov. All rights reserved.

Published for portfolio and technical evaluation purposes.
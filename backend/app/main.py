import asyncio
from contextlib import asynccontextmanager, suppress
from dataclasses import asdict
from .storage import storage
from fastapi import Query
from uuid import UUID, uuid4
from pydantic import Field
from .commands import command_service
from .faults import FaultType, inject_fault
from .watchdog import run_watchdog
import time
from .agent import incident_agent
from langgraph.types import Command
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from .sim import robots, main as run_simulator

async def persist_telemetry():
    while True:
        for robot in robots:
            await storage.save_telemetry(asdict(robot))

        await asyncio.sleep(1)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await storage.connect()

        for robot in robots:
            robot.last_heartbeat = time.monotonic()

        tasks = [
            asyncio.create_task(run_simulator()),
            asyncio.create_task(persist_telemetry()),
            asyncio.create_task(run_watchdog())
        ]

        try:
            yield
        finally:
            for task in tasks:
                task.cancel()

            await asyncio.gather(
                *tasks,
                return_exceptions=True
            )
    finally:
        await storage.close()


app = FastAPI(
    title="Fleet Control Plane",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CommandRequest(BaseModel):
    command: str
    command_id: UUID = Field(default_factory=uuid4)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/robots")
async def get_robots():
    return [asdict(robot) for robot in robots]


@app.get("/robots/{robot_id}")
async def get_robot(robot_id: str):
    for robot in robots:
        if robot.robot_id == robot_id:
            return asdict(robot)

    raise HTTPException(
        status_code=404,
        detail="Robot not found"
    )


@app.post("/robots/{robot_id}/commands")
async def send_command(robot_id: str, request: CommandRequest):
    for robot in robots:
        if robot.robot_id == robot_id:
            try:
                return await command_service.execute(
                    robot,
                    str(request.command_id),
                    request.command
                )

            except ValueError as exc:
                raise HTTPException(
                    status_code=409,
                    detail=str(exc)
                ) from exc

    raise HTTPException(
        status_code=404,
        detail="Robot not found"
    )

@app.websocket("/ws/telemetry")
async def telemetry_stream(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            await websocket.send_json({
                "type": "telemetry",
                "robots": [asdict(robot) for robot in robots]
            })

            await asyncio.sleep(0.2)

    except WebSocketDisconnect:
        pass

@app.get("/robots/{robot_id}/latest")
async def get_latest(robot_id: str):
    data = await storage.get_latest(robot_id)

    if data is None:
        raise HTTPException(
            status_code=404,
            detail="Telemetry not found"
        )

    return data


@app.get("/robots/{robot_id}/history")
async def get_history(
    robot_id: str,
    limit: int = Query(default=100, ge=1, le=1000)
):
    return await storage.get_history(robot_id, limit)

class FaultRequest(BaseModel):
    fault: FaultType


@app.post("/robots/{robot_id}/faults")
async def simulate_fault(robot_id: str, request: FaultRequest):
    for robot in robots:
        if robot.robot_id == robot_id:
            try:
                return inject_fault(robot, request.fault)

            except ValueError as exc:
                raise HTTPException(
                    status_code=409,
                    detail=str(exc)
                ) from exc

    raise HTTPException(
        status_code=404,
        detail="Robot not found"
    )

@app.get("/incidents")
async def get_incidents():
    return await storage.get_incidents()

@app.post("/incidents/{incident_id}/analyze")
async def analyze_incident(incident_id: int):
    incidents = await storage.get_incidents()

    for incident in incidents:
        if incident["id"] == incident_id:
            thread_id = str(uuid4())

            config = {
                "configurable": {
                    "thread_id": thread_id
                }
            }

            await incident_agent.ainvoke(
                {"incident": incident},
                config=config
            )

            snapshot = await incident_agent.aget_state(config)

            return {
                **snapshot.values,
                "thread_id": thread_id,
                "status": "PENDING_APPROVAL"
            }

    raise HTTPException(
        status_code=404,
        detail="Incident not found"
    )

class ApprovalRequest(BaseModel):
    approved: bool
    comment: str = ""


@app.post("/analysis/{thread_id}/approve")
async def approve_analysis(
    thread_id: str,
    request: ApprovalRequest
):
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    snapshot = await incident_agent.aget_state(config)

    if not snapshot.values:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    if "request_approval" not in snapshot.next:
        raise HTTPException(
            status_code=409,
            detail="Analysis is not awaiting approval"
        )

    return await incident_agent.ainvoke(
        Command(resume=request.model_dump()),
        config=config
    )
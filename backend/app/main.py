import asyncio
from contextlib import asynccontextmanager, suppress
from dataclasses import asdict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .fsm import transition
from .sim import robots, main as run_simulator


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(run_simulator())

    try:
        yield
    finally:
        task.cancel()

        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(
    title="Fleet Control Plane",
    version="0.1.0",
    lifespan=lifespan
)


class CommandRequest(BaseModel):
    command: str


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
                robot.state = transition(
                    robot.state,
                    request.command
                )
            except ValueError as exc:
                raise HTTPException(
                    status_code=409,
                    detail=str(exc)
                )

            return {
                "status": "accepted",
                "robot_id": robot_id,
                "state": robot.state
            }

    raise HTTPException(
        status_code=404,
        detail="Robot not found"
    )
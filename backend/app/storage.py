import os
import json

import asyncpg
from redis.asyncio import Redis


REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://fleet:fleet_dev_password@localhost:5434/fleet"
)


class Storage:
    def __init__(self):
        self.redis = None
        self.pool = None

    async def connect(self):
        self.redis = Redis.from_url(
            REDIS_URL,
            decode_responses=True
        )

        await self.redis.ping()

        self.pool = await asyncpg.create_pool(
            DATABASE_URL,
            min_size=1,
            max_size=5
        )

        await self.pool.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id BIGSERIAL PRIMARY KEY,
                robot_id TEXT NOT NULL,
                incident_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                details JSONB NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
        """)

        await self.pool.execute("""
            CREATE TABLE IF NOT EXISTS telemetry (
                id BIGSERIAL PRIMARY KEY,
                robot_id TEXT NOT NULL,
                recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                lat DOUBLE PRECISION NOT NULL,
                lon DOUBLE PRECISION NOT NULL,
                speed_mps DOUBLE PRECISION NOT NULL,
                battery_pct DOUBLE PRECISION NOT NULL,
                state TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_telemetry_robot_time
            ON telemetry (robot_id, recorded_at DESC);
        """)

        await self.pool.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                command_id UUID PRIMARY KEY,
                robot_id TEXT NOT NULL,
                command TEXT NOT NULL,
                result JSONB NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
        """)

    async def save_telemetry(self, robot: dict):
        await self.redis.set(
            f"robot:{robot['robot_id']}",
            json.dumps(robot)
        )

        await self.pool.execute("""
            INSERT INTO telemetry (
                robot_id, lat, lon,
                speed_mps, battery_pct, state
            )
            VALUES ($1, $2, $3, $4, $5, $6)
        """,
            robot["robot_id"],
            robot["lat"],
            robot["lon"],
            robot["speed_mps"],
            robot["battery_pct"],
            robot["state"]
        )

    async def get_latest(self, robot_id: str):
        data = await self.redis.get(f"robot:{robot_id}")
        return json.loads(data) if data else None

    async def get_history(self, robot_id: str, limit: int):
        rows = await self.pool.fetch("""
            SELECT *
            FROM telemetry
            WHERE robot_id = $1
            ORDER BY recorded_at DESC
            LIMIT $2
        """, robot_id, limit)

        return [dict(row) for row in rows]

    async def get_command(self, command_id: str):
        result = await self.pool.fetchval("""
            SELECT result
            FROM commands
            WHERE command_id = $1::text::uuid
        """, command_id)

        return json.loads(result) if result else None

    async def save_command(self, result: dict):
        await self.pool.execute("""
            INSERT INTO commands (
                command_id, robot_id, command, result
            )
            VALUES ($1::text::uuid, $2, $3, $4::jsonb)
        """,
            result["command_id"],
            result["robot_id"],
            result["command"],
            json.dumps(result)
        )

    async def save_incident(
        self,
        robot_id: str,
        incident_type: str,
        severity: str,
        details: dict
    ):
        return await self.pool.fetchval("""
            INSERT INTO incidents (
                robot_id, incident_type, severity, details
            )
            VALUES ($1, $2, $3, $4::jsonb)
            RETURNING id
        """,
            robot_id,
            incident_type,
            severity,
            json.dumps(details)
        )

    async def get_incidents(self):
        rows = await self.pool.fetch("""
            SELECT *
            FROM incidents
            ORDER BY created_at DESC
            LIMIT 100
        """)

        return [
            {
                **dict(row),
                "details": json.loads(row["details"])
            }
            for row in rows
        ]

    async def close(self):
        if self.redis is not None:
            await self.redis.aclose()

        if self.pool is not None:
            await self.pool.close()


storage = Storage()
from uuid import UUID

from arq import create_pool
from arq.connections import RedisSettings, ArqRedis

from app.config import settings
from app.database import async_session
from app import crud

arq_pool: ArqRedis | None = None


async def get_arq_pool() -> ArqRedis:
    global arq_pool
    if arq_pool is None:
        arq_pool = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    return arq_pool


async def close_arq_pool():
    global arq_pool
    if arq_pool:
        await arq_pool.close()
        arq_pool = None


async def validate_address_task(ctx: dict, address_id: str):
    async with async_session() as db:
        await crud.mark_validated(db, UUID(address_id))
    return {"address_id": address_id, "validated": True}


class WorkerSettings:
    functions = [validate_address_task]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import router
from app.database import init_db
from app.worker import get_arq_pool, close_arq_pool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        raise
    try:
        await get_arq_pool()
        logger.info("Redis connected")
    except Exception as e:
        logger.warning(f"Redis not available: {e}")
    yield
    await close_arq_pool()


app = FastAPI(title="Address Service", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok"}

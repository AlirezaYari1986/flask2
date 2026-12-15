from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from app.core.config import settings


@asynccontextmanager
async def database(app: FastAPI):
    client = AsyncMongoClient(settings.mongo_url, connect=False)
    app.state.mongo = client
    try:
        yield
    finally:
        await client.close()

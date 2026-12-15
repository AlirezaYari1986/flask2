from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError

from app.api.routers import routers
from app.core.config import settings
from app.core.exceptions import server_error
from app.core.logging import configure_logging
from app.db.mongodb import database
from app.utils.files import prepare_directories


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    await prepare_directories()
    async with database(app):
        yield


def create_app() -> FastAPI:
    application = FastAPI(title="BackEdit", lifespan=lifespan)
    application.add_middleware(
        CORSMiddleware, allow_origins=settings.cors_origins,
        allow_methods=["*"], allow_headers=["*"]
    )
    application.add_exception_handler(PyMongoError, server_error)
    application.add_exception_handler(Exception, server_error)
    for router in routers:
        application.include_router(router)
    return application


app = create_app()

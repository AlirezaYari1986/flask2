import logging

from fastapi import Request
from fastapi.responses import Response

from app.core.config import serverErrorMsg

logger = logging.getLogger(__name__)


async def server_error(request: Request, exc: Exception):
    logger.error("%s %s failed (%s)", request.method, request.url.path, type(exc).__name__)
    return Response(serverErrorMsg, status_code=500, media_type="application/json")

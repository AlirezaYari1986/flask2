from app.schemas.common import Payload
from app.core.security import require_token
from app.services import log as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["log"])


@router.post("/exportLog", dependencies=[Depends(require_token)])
async def exportLog(request: Request, body: Payload):
    return await service.exportLog(request, body.model_dump(exclude_unset=True))

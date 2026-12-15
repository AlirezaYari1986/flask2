from app.schemas.common import Payload, ServiceBody
from app.core.security import require_role
from app.api.dependencies import DT_SCHEMA, dt_payload
from app.services import dashboard as service
from fastapi import APIRouter, Depends, Request
router = APIRouter(tags=["dashboard"])
@router.post("/dashboard/ltePs", dependencies=[Depends(require_role)])
async def ltePs(request: Request, body: ServiceBody):
    return await service.ltePs(request, body.model_dump(exclude_unset=True))
@router.post("/dashboard/nrShare", dependencies=[Depends(require_role)])
async def nrShare(request: Request, body: ServiceBody):
    return await service.nrShare(request, body.model_dump(exclude_unset=True))
@router.post("/dashboard/dt", dependencies=[Depends(require_role)], openapi_extra=DT_SCHEMA)
async def dt(request: Request, payload: tuple = Depends(dt_payload)):
    return await service.dt(request, *payload)
@router.post("/dashboard/loadBalancing", dependencies=[Depends(require_role)])
async def loadBalancing(request: Request, body: ServiceBody):
    return await service.loadBalancing(request, body.model_dump(exclude_unset=True))
@router.post("/modernization", dependencies=[Depends(require_role)])
async def modernization(request: Request, body: ServiceBody):
    return await service.modernization(request, body.model_dump(exclude_unset=True))
@router.post("/dashboard/ericssonLteHW", dependencies=[Depends(require_role)])
async def ericssonLteHW(request: Request, body: Payload):
    return await service.ericssonLteHW(request, body.model_dump(exclude_unset=True))

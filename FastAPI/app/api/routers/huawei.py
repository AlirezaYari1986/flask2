from app.schemas.common import ServiceBody
from app.core.security import require_role
from app.services import huawei as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["huawei"])


@router.post("/huawei/ps", dependencies=[Depends(require_role)])
async def huaweiPs(request: Request, body: ServiceBody):
    return await service.huaweiPs(request, body.model_dump(exclude_unset=True))


@router.post("/huawei/baseLineCheck", dependencies=[Depends(require_role)])
@router.post("/huawei/ltebaseLineCheck", dependencies=[Depends(require_role)], deprecated=True)
async def baseLineCheck(request: Request, body: ServiceBody):
    return await service.baseLineCheck(request, body.model_dump(exclude_unset=True))


@router.post("/huawei/huaweiNrBaseLine", dependencies=[Depends(require_role)])
@router.post("/huawei/nrBaseLine", dependencies=[Depends(require_role)], deprecated=True)
async def huaweiNrBaseLine(request: Request, body: ServiceBody):
    return await service.huaweiNrBaseLine(request, body.model_dump(exclude_unset=True))

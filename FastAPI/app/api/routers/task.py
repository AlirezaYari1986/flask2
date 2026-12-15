from app.schemas.task import EricssonRequest, HuaweiRequest, NokiaRequest
from app.core.security import require_role
from app.services import task as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["task"])


@router.post("/ericssonCmTaskSchedule", dependencies=[Depends(require_role)])
async def ericssonCmTaskSchedule(request: Request, body: EricssonRequest):
    return await service.ericssonCmTaskSchedule(request, body.model_dump(exclude_unset=True))


@router.post("/huaweiCmTaskSchedule", dependencies=[Depends(require_role)])
@router.post("/huawei/cs/CmTaskSchedule", dependencies=[Depends(require_role)], deprecated=True)
async def huaweiCmTaskSchedule(request: Request, body: HuaweiRequest):
    return await service.huaweiCmTaskSchedule(request, body.model_dump(exclude_unset=True))


@router.post("/nokiaCmTaskSchedule", dependencies=[Depends(require_role)])
async def nokiaCmTaskSchedule(request: Request, body: NokiaRequest):
    return await service.nokiaCmTaskSchedule(request, body.model_dump(exclude_unset=True))

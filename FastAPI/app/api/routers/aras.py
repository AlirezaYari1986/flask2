from app.schemas.aras import SiteImage, CategoryImage
from app.schemas.common import ProvinceBody, Payload
from app.core.security import require_role
from app.services import aras as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["aras"])


@router.post("/arasImageCategoryExport", dependencies=[Depends(require_role)])
async def arasImageCategoryExport(request: Request, body: SiteImage):
    return await service.arasImageCategoryExport(request, body.model_dump(exclude_unset=True))


@router.post("/arasImageExport", dependencies=[Depends(require_role)])
async def arasImageExport(request: Request, body: CategoryImage):
    return await service.arasImageExport(request, body.model_dump(exclude_unset=True))


@router.post("/arasImageDownloadAll", dependencies=[Depends(require_role)])
async def arasImageDownloadAll(request: Request, body: Payload):
    return await service.arasImageDownloadAll(request, body.model_dump(exclude_unset=True))


@router.post("/arasLocationFileExport", dependencies=[Depends(require_role)])
async def arasLocationFileExport(request: Request, body: ProvinceBody):
    return await service.arasLocationFileExport(request, body.model_dump(exclude_unset=True))

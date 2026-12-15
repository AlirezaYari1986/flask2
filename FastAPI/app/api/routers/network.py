from app.schemas.common import ProvinceBody
from app.core.security import require_role
from app.utils.files import checked_upload
from app.services import network as service
from fastapi import APIRouter, Depends, Request, UploadFile

router = APIRouter(tags=["network"])


@router.post("/siteToSiteDistance", dependencies=[Depends(require_role)])
async def siteToSiteDistance(request: Request, file: UploadFile):
    return await service.siteToSiteDistance(request, checked_upload(file))


@router.post("/niActivity", dependencies=[Depends(require_role)])
async def ericssonNiActivity(request: Request, body: ProvinceBody):
    return await service.ericssonNiActivity(request, body.model_dump(exclude_unset=True))


@router.post("/niActivityDateExport", dependencies=[Depends(require_role)])
async def niActivityDateExport(request: Request, body: ProvinceBody):
    return await service.niActivityDateExport(request, body.model_dump(exclude_unset=True))


@router.post("/pciMod3LayerExport", dependencies=[Depends(require_role)])
async def pciMod3LayerExport(request: Request, body: ProvinceBody):
    return await service.pciMod3LayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/psFreqBwCombinationLayerExport", dependencies=[Depends(require_role)])
async def psFreqBwCombinationLayerExport(request: Request, body: ProvinceBody):
    return await service.psFreqBwCombinationLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/networkUmtsPscConflict", dependencies=[Depends(require_role)])
async def networkUmtsPscConflict(request: Request, body: ProvinceBody):
    return await service.networkUmtsPscConflict(request, body.model_dump(exclude_unset=True))


@router.post("/networkGsmBcchConflict", dependencies=[Depends(require_role)])
async def networkGsmBcchConflict(request: Request, body: ProvinceBody):
    return await service.networkGsmBcchConflict(request, body.model_dump(exclude_unset=True))


@router.post("/networkGsmCoFreqConflict", dependencies=[Depends(require_role)])
async def networkGsmCoFreqConflict(request: Request, body: ProvinceBody):
    return await service.networkGsmCoFreqConflict(request, body.model_dump(exclude_unset=True))

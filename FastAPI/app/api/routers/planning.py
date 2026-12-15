from app.schemas.planning import LayerRequest, RemoveSite
from app.schemas.common import ProvinceBody, Payload
from app.core.security import require_token, require_role
from app.utils.files import checked_upload
from app.api.dependencies import unavailable
from app.services import planning as service
from fastapi import APIRouter, Depends, Request, UploadFile

router = APIRouter(tags=["planning"])


@router.post("/siteDataImport", dependencies=[Depends(require_token)])
async def siteDataImport(request: Request, file: UploadFile):
    return await service.siteDataImport(request, checked_upload(file))


@router.post("/siteDataModifi", dependencies=[Depends(require_token)])
async def siteDataModifi(request: Request, body: Payload):
    return await service.siteDataModifi(request, body.model_dump(exclude_unset=True))


@router.post("/siteDataExport", dependencies=[Depends(require_role)])
async def siteDataExport(request: Request, body: ProvinceBody):
    return await service.siteDataExport(request, body.model_dump(exclude_unset=True))


@router.post("/siteDataRemove", dependencies=[Depends(require_token)])
async def siteDataRemove(request: Request, body: RemoveSite):
    return await service.siteDataRemove(request, body.model_dump(exclude_unset=True))


@router.post("/siteDataLayerExport", dependencies=[Depends(require_role)])
async def siteDataLayerExport(request: Request, body: LayerRequest):
    return await service.siteDataLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/siteDataLayerExport1", dependencies=[Depends(require_role)])
async def siteDataLayerExport1(request: Request, body: LayerRequest):
    return await service.siteDataLayerExport1(request, body.model_dump(exclude_unset=True))


@router.post("/sectorDataExport", dependencies=[Depends(require_role)])
async def sectorDataExport(request: Request, body: ProvinceBody):
    return await service.sectorDataExport(request, body.model_dump(exclude_unset=True))


@router.post("/siteAllSectorDataExport", dependencies=[Depends(require_role)])
async def siteAllSectorDataExport(request: Request, body: ProvinceBody):
    return await service.siteAllSectorDataExport(request, body.model_dump(exclude_unset=True))


@router.post("/cellIdImport", dependencies=[Depends(require_token)])
async def cellIdImport(request: Request, file: UploadFile):
    return await service.cellIdImport(request, checked_upload(file))


@router.post("/cellIdExport", dependencies=[Depends(require_role)])
async def cellIdExport(request: Request, body: ProvinceBody):
    return await service.cellIdExport(request, body.model_dump(exclude_unset=True))


@router.post("/cellIdRemove", dependencies=[Depends(require_token)])
async def cellIdRemove(request: Request, body: RemoveSite):
    return await service.cellIdRemove(request, body.model_dump(exclude_unset=True))


@router.post("/neighbourDataRemove", dependencies=[Depends(require_token)])
async def neighbourDataRemove(request: Request, body: RemoveSite):
    return await service.neighbourDataRemove(request, body.model_dump(exclude_unset=True))


@router.post("/neighbourLayerExport", dependencies=[Depends(require_role)])
async def neighbourLayerExport(request: Request, body: ProvinceBody):
    return await service.neighbourLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/neighbourDataModifi", dependencies=[Depends(require_role)])
async def neighbourDataModifi(request: Request, body: Payload):
    return await service.neighbourDataModifi(request, body.model_dump(exclude_unset=True))


@router.post("/cddExport", dependencies=[Depends(require_role)])
async def cddExport(request: Request, body: ProvinceBody):
    return await service.cddExport(request, body.model_dump(exclude_unset=True))


@router.post("/borderLayerExport", dependencies=[Depends(require_role)])
async def borderLayerExport(request: Request, body: ProvinceBody):
    return await service.borderLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/borderKmlExport", dependencies=[Depends(require_role)])
async def borderKmlExport(request: Request, body: ProvinceBody):
    return await service.borderKmlExport(request, body.model_dump(exclude_unset=True))


@router.post("/epDataExport", dependencies=[Depends(require_role)])
async def epDataExport(request: Request, body: ProvinceBody):
    return await service.epDataExport(request, body.model_dump(exclude_unset=True))


@router.post("/cellFileDataExport", dependencies=[Depends(require_role)])
async def cellFileDataExport(request: Request, body: ProvinceBody):
    return await service.cellFileDataExport(request, body.model_dump(exclude_unset=True))


@router.post("/cellRefDataExport", dependencies=[Depends(require_role)])
async def cellRefDataExport(request: Request, body: ProvinceBody):
    return await service.cellRefDataExport(request, body.model_dump(exclude_unset=True))


@router.post("/kmlGenerate", dependencies=[Depends(require_role)])
async def kmlGenerate(request: Request, body: ProvinceBody):
    return await service.kmlGenerate(request, body.model_dump(exclude_unset=True))


@router.post("/PlanningIBSTrackerExport", dependencies=[Depends(require_role)])
async def PlanningIBSTrackerExport(request: Request, body: ProvinceBody):
    return await service.PlanningIBSTrackerExport(request, body.model_dump(exclude_unset=True))


@router.post("/planningEricssonSchima", dependencies=[Depends(require_role)])
@router.post("/EricssonSchima", dependencies=[Depends(require_role)], deprecated=True)
async def planningEricssonSchima(request: Request, body: Payload):
    return await service.planningEricssonSchima(request, body.model_dump(exclude_unset=True))


router.add_api_route("/lteTermpointToEnbDataExport", unavailable, methods=["POST"], status_code=501, name="lteTermpointToEnbDataExport")

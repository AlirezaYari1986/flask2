from app.schemas.common import ProvinceBody, Payload
from app.core.security import require_token, require_role
from app.api.dependencies import unavailable
from app.services import cm as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["cm"])


@router.post("/rawDumpDateExport", dependencies=[Depends(require_role)])
async def rawDumpDateExport(request: Request, body: ProvinceBody):
    return await service.rawDumpDateExport(request, body.model_dump(exclude_unset=True))


@router.post("/rawDumpMoNameExport", dependencies=[Depends(require_role)])
async def rawDumpMoNameExport(request: Request, body: ProvinceBody):
    return await service.rawDumpMoNameExport(request, body.model_dump(exclude_unset=True))


@router.post("/rawDumpExport", dependencies=[Depends(require_role)])
async def rawDumpExport(request: Request, body: ProvinceBody):
    return await service.rawDumpExport(request, body.model_dump(exclude_unset=True))


@router.post("/cmExportTable", dependencies=[Depends(require_role)])
async def cmExportTable(request: Request, body: ProvinceBody):
    return await service.cmExportTable(request, body.model_dump(exclude_unset=True))


@router.post("/cmDataDate", dependencies=[Depends(require_role)])
async def cmDataDate(request: Request, body: Payload):
    return await service.cmDataDate(request, body.model_dump(exclude_unset=True))


@router.post("/cmDataDelete", dependencies=[Depends(require_token)])
async def cmDataDelete(request: Request, body: Payload):
    return await service.cmDataDelete(request, body.model_dump(exclude_unset=True))


router.add_api_route("/cellToCellComparisonExport", unavailable, methods=["POST"], status_code=501, name="cellToCellComparisonExport")


router.add_api_route("/cellInDateComparisonExport", unavailable, methods=["POST"], status_code=501, name="cellInDateComparisonExport")

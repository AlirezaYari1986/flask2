from app.schemas.common import ProvinceBody, Payload, ServiceBody
from app.core.security import require_token, require_role
from app.utils.files import checked_upload
from app.services import opt as service
from fastapi import APIRouter, Depends, Request, UploadFile

router = APIRouter(tags=["opt"])


@router.post("/pscReuseLayerExport", dependencies=[Depends(require_role)])
async def pscReuseLayerExport(request: Request, body: ProvinceBody):
    return await service.pscReuseLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/pscAssignLayerExport", dependencies=[Depends(require_role)])
async def pscAssignLayerExport(request: Request, body: ProvinceBody):
    return await service.pscAssignLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/pciReuseLayerExport", dependencies=[Depends(require_role)])
async def pciReuseLayerExport(request: Request, body: ProvinceBody):
    return await service.pciReuseLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/pciAssignLayerExport", dependencies=[Depends(require_role)])
async def pciAssignLayerExport(request: Request, body: ProvinceBody):
    return await service.pciAssignLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/eiLayerExport", dependencies=[Depends(require_role)])
async def eiLayerExport(request: Request, body: Payload):
    return await service.eiLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/nrx2LayerExport", dependencies=[Depends(require_role)])
async def nrx2LayerExport(request: Request, body: ProvinceBody):
    return await service.nrx2LayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/nrx2DataExport", dependencies=[Depends(require_role)])
async def nrx2DataExport(request: Request, body: ProvinceBody):
    return await service.nrx2DataExport(request, body.model_dump(exclude_unset=True))


@router.post("/nrx2LinkMissingExport", dependencies=[Depends(require_role)])
async def nrx2LinkMissingExport(request: Request, body: ProvinceBody):
    return await service.nrx2LinkMissingExport(request, body.model_dump(exclude_unset=True))


@router.post("/x2DataImport", dependencies=[Depends(require_token)])
async def x2DataImport(request: Request, file: UploadFile):
    return await service.x2DataImport(request, checked_upload(file))


@router.post("/nrToNrRelationLayerExport", dependencies=[Depends(require_role)])
async def nrToNrRelationLayerExport(request: Request, body: ProvinceBody):
    return await service.nrToNrRelationLayerExport(request, body.model_dump(exclude_unset=True))


@router.post("/nrAncheringCommandExport", dependencies=[Depends(require_role)])
async def nrAncheringCommandExport(request: Request, body: ProvinceBody):
    return await service.nrAncheringCommandExport(request, body.model_dump(exclude_unset=True))


@router.post("/nrAncheringFileExport", dependencies=[Depends(require_role)])
async def nrAncheringFileExport(request: Request, body: Payload):
    return await service.nrAncheringFileExport(request, body.model_dump(exclude_unset=True))


@router.post("/kpiExportServices", dependencies=[Depends(require_role)])
@router.post("/kpi/kpiExportServices", dependencies=[Depends(require_role)], deprecated=True)
async def kpiExportServices(request: Request, body: ServiceBody):
    return await service.kpiExportServices(request, body.model_dump(exclude_unset=True))


@router.post("/handOverServices", dependencies=[Depends(require_role)])
async def handOverServices(request: Request, body: ServiceBody):
    return await service.handOverServices(request, body.model_dump(exclude_unset=True))


@router.post("/overShootServices", dependencies=[Depends(require_role)])
async def overShootServices(request: Request, body: ServiceBody):
    return await service.overShootServices(request, body.model_dump(exclude_unset=True))

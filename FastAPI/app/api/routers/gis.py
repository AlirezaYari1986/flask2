from app.schemas.common import Payload
from app.core.security import require_role
from app.schemas.gis import RouteBody, RouteKmlBody
from app.services import gis as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["gis"])


@router.post("/routeExport", dependencies=[Depends(require_role)])
@router.post("/gis/routeExport", dependencies=[Depends(require_role)], deprecated=True)
async def routeExport(request: Request, body: RouteBody):
    return await service.routeExport(request, body.model_dump(by_alias=True))


@router.post("/routeKmlExport", dependencies=[Depends(require_role)])
@router.post("/gis/routeKmlExport", dependencies=[Depends(require_role)], deprecated=True)
async def routeKmlExport(request: Request, body: RouteKmlBody):
    return await service.routeKmlExport(request, body.model_dump(exclude_unset=True))


@router.post("/demElevationProfile", dependencies=[Depends(require_role)])
async def demElevationProfile(request: Request, body: Payload):
    return await service.demElevationProfile(request, body.model_dump(exclude_unset=True))


@router.post("/getPointElevation", dependencies=[Depends(require_role)])
async def getPointElevation(request: Request, body: Payload):
    return await service.getPointElevation(request, body.model_dump(exclude_unset=True))

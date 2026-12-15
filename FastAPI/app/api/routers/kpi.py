from app.schemas.common import ProvinceBody
from app.core.security import require_role
from app.api.dependencies import unavailable
from app.services import kpi as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["kpi"])


@router.post("/pmRawDataExport", dependencies=[Depends(require_role)])
async def pmRawDataExport(request: Request, body: ProvinceBody):
    return await service.pmRawDataExport(request, body.model_dump(exclude_unset=True))


router.add_api_route("/psShareFileExport", unavailable, methods=["POST"], status_code=501, name="psShareFileExport")

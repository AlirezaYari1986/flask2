from app.api.dependencies import unavailable
from fastapi import APIRouter

router = APIRouter(tags=["pm"])


router.add_api_route("/legenData", unavailable, methods=["POST"], status_code=501, name="legenData")


router.add_api_route("/kpiListExport", unavailable, methods=["POST"], status_code=501, name="kpiListExport")


router.add_api_route("/parskpiListExport", unavailable, methods=["POST"], status_code=501, name="parskpiListExport")


router.add_api_route("/psShareExport", unavailable, methods=["POST"], status_code=501, name="psShareExport")

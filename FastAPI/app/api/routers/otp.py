from app.api.dependencies import unavailable
from fastapi import APIRouter

router = APIRouter(tags=["otp"])


router.add_api_route("/heatmapExport2", unavailable, methods=["POST"], status_code=501, name="heatmapExport2")

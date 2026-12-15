from app.schemas.common import ServiceBody
from app.core.security import require_role
from app.api.dependencies import unavailable
from app.services import ericsson as service
from fastapi import APIRouter, Depends, Request

router = APIRouter(tags=["ericsson"])


@router.post("/ericsson/ps", dependencies=[Depends(require_role)])
async def ericssonPs(request: Request, body: ServiceBody):
    return await service.ericssonPs(request, body.model_dump(exclude_unset=True))


@router.post("/ericsson/ericssonBaseLineCheck", dependencies=[Depends(require_role)])
@router.post("/ericsson/BaseLineCheck", dependencies=[Depends(require_role)], deprecated=True)
async def ericssonBaseLineCheck(request: Request, body: ServiceBody):
    return await service.ericssonBaseLineCheck(request, body.model_dump(exclude_unset=True))


router.add_api_route("/lteTermpointToGnbLayerExport", unavailable, methods=["POST"], status_code=501, name="lteTermpointToGnbLayerExport")


router.add_api_route("/lteTermpointToGnbDataExport", unavailable, methods=["POST"], status_code=501, name="lteTermpointToGnbDataExport")


router.add_api_route("/ericssonBoardCapabilityAudit", unavailable, methods=["POST"], status_code=501, name="ericssonBoardCapabilityAudit")


router.add_api_route("/ericssonLteCaAuditExport", unavailable, methods=["POST"], status_code=501, name="ericssonLteCaAuditExport")


router.add_api_route("/ericssonCsfbParameter", unavailable, methods=["POST"], status_code=501, name="ericssonCsfbParameter")


router.add_api_route("/ericssonEnodeBFunctionParameter", unavailable, methods=["POST"], status_code=501, name="ericssonEnodeBFunctionParameter")


router.add_api_route("/ericssonEutranCellParameter", unavailable, methods=["POST"], status_code=501, name="ericssonEutranCellParameter")


router.add_api_route("/ericssonLteToGeranRelationExport", unavailable, methods=["POST"], status_code=501, name="ericssonLteToGeranRelationExport")


router.add_api_route("/ericssonLteToGsmUmtsParameter", unavailable, methods=["POST"], status_code=501, name="ericssonLteToGsmUmtsParameter")


router.add_api_route("/ericssonLteToLteRelationExport", unavailable, methods=["POST"], status_code=501, name="ericssonLteToLteRelationExport")


router.add_api_route("/ericssonLteToUtranRelationExport", unavailable, methods=["POST"], status_code=501, name="ericssonLteToUtranRelationExport")


router.add_api_route("/ericssonMmeIpAudit", unavailable, methods=["POST"], status_code=501, name="ericssonMmeIpAudit")


router.add_api_route("/ericssonCellAudit", unavailable, methods=["POST"], status_code=501, name="ericssonCellAudit")


router.add_api_route("/ericssonFeatuerStateCheck", unavailable, methods=["POST"], status_code=501, name="ericssonFeatuerStateCheck")


router.add_api_route("/ericssonPciAuditExport", unavailable, methods=["POST"], status_code=501, name="ericssonPciAuditExport")


router.add_api_route("/ericssonSrvccParameterAudit", unavailable, methods=["POST"], status_code=501, name="ericssonSrvccParameterAudit")


router.add_api_route("/ericssonTddFrameAuditExport", unavailable, methods=["POST"], status_code=501, name="ericssonTddFrameAuditExport")


router.add_api_route("/ericssonVolteAudit", unavailable, methods=["POST"], status_code=501, name="ericssonVolteAudit")


router.add_api_route("/ericssonMissingAnchorExport", unavailable, methods=["POST"], status_code=501, name="ericssonMissingAnchorExport")


router.add_api_route("/ericssonRetAudit", unavailable, methods=["POST"], status_code=501, name="ericssonRetAudit")


router.add_api_route("/ericssonRimAudit", unavailable, methods=["POST"], status_code=501, name="ericssonRimAudit")


router.add_api_route("/ericssonAbnormalX2Audit", unavailable, methods=["POST"], status_code=501, name="ericssonAbnormalX2Audit")


router.add_api_route("/ericssonPsMasterDB", unavailable, methods=["POST"], status_code=501, name="ericssonPsMasterDB")


router.add_api_route("/lteTermpointToEnbLayerExport", unavailable, methods=["POST"], status_code=501, name="lteTermpointToEnbLayerExport")


router.add_api_route("/ericssonExternalMIMODiscrepancy", unavailable, methods=["POST"], status_code=501, name="ericssonExternalMIMODiscrepancy")


router.add_api_route("/ericssonNoOfTxAudit", unavailable, methods=["POST"], status_code=501, name="ericssonNoOfTxAudit")


router.add_api_route("/ericssonBscExternalCellAudit", unavailable, methods=["POST"], status_code=501, name="ericssonBscExternalCellAudit")


router.add_api_route("/ericssonGsmCellStatus", unavailable, methods=["POST"], status_code=501, name="ericssonGsmCellStatus")


router.add_api_route("/ericssonGsmMasterDb", unavailable, methods=["POST"], status_code=501, name="ericssonGsmMasterDb")


router.add_api_route("/ericssonUmtsToGsmRelationAudit", unavailable, methods=["POST"], status_code=501, name="ericssonUmtsToGsmRelationAudit")


router.add_api_route("/ericssonUmtsToUmtsRelationAudit", unavailable, methods=["POST"], status_code=501, name="ericssonUmtsToUmtsRelationAudit")


router.add_api_route("/ericssonUmtsCellStatus", unavailable, methods=["POST"], status_code=501, name="ericssonUmtsCellStatus")


router.add_api_route("/ericssonUmtsMasterDb", unavailable, methods=["POST"], status_code=501, name="ericssonUmtsMasterDb")


router.add_api_route("/ericssonMasterdbExport", unavailable, methods=["POST"], status_code=501, name="ericssonMasterdbExport")

from app.utils.files import exists, make_dirs
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.exportKPI import kpiDataExport
import os
import uuid

logger = logging.getLogger(__name__)


async def pmRawDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportKPIData',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/KPIData'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState=await kpiDataExport(folderAddress,mongoDbDataBaseUrl,reqBody,requestID)
    if (resState=='ResponceOK'):
        logger.info('Export KPI({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=kpiData&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export KPI({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export KPI({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export KPI({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')

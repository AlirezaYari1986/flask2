import logging
from app.core.config import serverErrorMsg
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import exportActionLog
from app.services.actionLog import updateActionLog
import os
import uuid

logger = logging.getLogger(__name__)


async def exportLog(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if ((userDbLoadDict['userName']=='M.Garshasbi')|(userDbLoadDict['userName']=='amini')|(userDbLoadDict['userName']=='mehdi.amirinasab')|(userDbLoadDict['userName']=='ghasem.yari')|(userDbLoadDict['userName']=='amirreza.bolandjah')):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportLog',userDbLoadDict['province'],requestID,clientIP)
        fileAddress=os.getcwd()+'/Export/Log/{}.csv'.format(requestID)
        resState=await exportActionLog(fileAddress,request.app.state.mongo,'Tehran',reqBody,requestID)
        if resState=='ResponceOK' :
            logger.info('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response('/download?fileType=logExport&fileName={}'.format(requestID),status_code=200,media_type='application/json')
        elif (resState=='NoData') :
            logger.info('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
            return Response(resState,status_code=404,media_type='application/json')
        elif resState=='ValueError':
            logger.info('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response('Error!...',status_code=415,media_type='application/json')
    else:return Response('Error!... Access denied1',status_code=403,media_type='application/json')

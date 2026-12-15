from app.utils.files import encode_json, make_dirs
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.cmEricssonBaseLineCreator import cmEricssonBaseLineCreate
from app.services.cmEricssonPsFunctions import cmEricssonPsFunction
import os
import uuid
async def ericssonPs(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    if reqBody['serviceName'] in ['EndcParaDicrepancy','OverDistanceLteToLteRelation','AntennaStudy','PZero','TacLacMapping','LteToUmtsPSCConflict','TermPointToGNB','TddSync']:
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await cmEricssonPsFunction(reqBody,mongoDbDataBaseUrl,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')
async def ericssonBaseLineCheck(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    if reqBody['serviceName']=='Create':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Ericsson','Temp',requestID)
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await cmEricssonBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if functionResStatusCode==200:return await send_from_directory(os.path.join(os.getcwd(),'Export','CM','Ericsson','Temp'),'{}.zip'.format(requestID))
        elif functionResStatusCode in [404,500]:return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        else:return Response(await encode_json({'msg':serverErrorMsg}),status_code=500,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')

from app.utils.files import encode_json, make_dirs
from app.utils.workers import offload
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.repositories.reports import reports
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.cmHuaweiLteBaseLineCreator import cmHuaweiFddBaseLineCreate
from app.services.cmHuaweiLteBaseLineCreator import cmHuaweiTddBaseLineCreate
from app.services.cmHuaweiNrBaseLineCreator import cmHuaweiBaseLineCreate
from app.services.cmHuaweiNrBaseLineCreator import cmHuaweiNrBaseLinePCIData
from app.services.cmHuaweiNrBaseLineCreator import cmHuaweiNrBaseLineTacData
from app.services.cmHuaweiNrBaseLineCreator import cmHuaweiOverLayerBaseLineCreate
from app.services.cmHuaweiPsFunctions import cmHuaweiPsFunction
import os
import pandas as pd
import uuid

logger = logging.getLogger(__name__)


async def huaweiPs(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    if reqBody['serviceName'] in ['CrsPortMap','PADicrepancy','OverlapIndicator','CellDiscrepancy','Ret','VolteFeature','OverDistanceLteToLteRelation','AntennaStudy','OverDistanceNrToNrRelation','OverDistanceLteToNrRelation']:
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await cmHuaweiPsFunction(reqBody,mongoDbDataBaseUrl,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def baseLineCheck(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    if reqBody['serviceName']=='moName':
        baseLineCMDate=reqBody['cmDate']
        moNameList=await reports(request).baseline_names()
        exportDict={}
        for item in moNameList:exportDict[item]=await reports(request).baseline_count(item, baseLineCMDate)
        return Response(await encode_json(exportDict),status_code=200,media_type='application/json')
    elif reqBody['serviceName']=='parameterCount':
        baseLineCMDate,moName=reqBody['cmDate'],reqBody['moName']
        rows = await reports(request).baseline(moName, baseLineCMDate)
        exportDict = await _discrepancies(rows)
        return Response(await encode_json(exportDict),status_code=200,media_type='application/json')
    elif reqBody['serviceName']=='discrepancyDataExport':
        baseLineCMDate,moName=reqBody['cmDate'],reqBody['moName']
        dataList=await reports(request).baseline(moName, baseLineCMDate)
        logger.info(len(dataList))
        return Response(await encode_json({'Data':dataList}),status_code=200,media_type='application/json')
    elif reqBody['serviceName']=='Create':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Huawei','Temp',requestID)
        await make_dirs(OutputFolderAddress,exist_ok=True)
        if reqBody['baseLineType']=='FDD':resState,fileName=await cmHuaweiFddBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        elif reqBody['baseLineType']=='TDD':resState,fileName=await cmHuaweiTddBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if resState=='ResponceOK':
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,fileName)
        else:
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def huaweiNrBaseLine(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # Huawei NR Baseline TAC
    if reqBody['serviceName']=='huaweiNrTacExport':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await cmHuaweiNrBaseLineTacData(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # Huawei NR Baseline PCI
    elif reqBody['serviceName']=='huaweiNrPciExport':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await cmHuaweiNrBaseLinePCIData(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # Huawei NR Baseline Create
    elif reqBody['serviceName']=='huaweiNrBaseLineCreate':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Huawei','Temp',requestID)
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await cmHuaweiBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        else:
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
    # Huawei Over Layer NR Baseline Create
    elif reqBody['serviceName']=='huaweiOverLayerNrBaseLineCreate':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Huawei','Temp',requestID)
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await cmHuaweiOverLayerBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        else:
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


@offload
def _discrepancies(rows):
    data_df = pd.DataFrame(rows)
    parameterNameList=data_df.columns.tolist()
    exportDict={}
    for item in parameterNameList:
        if (item+'Check' in parameterNameList)&(item+'DefaultValue' in parameterNameList):
            falseSize=len(data_df[data_df[item+'Check']==False])
            if falseSize>0:exportDict[item]=falseSize
    return exportDict

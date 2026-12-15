from app.utils.files import encode_json, exists, make_dirs, rename_file
from app.utils.files import read_json
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.files import save_upload
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.cmGsmBcchConflictDiscrepancy import cmNetworkGsmBcchConflict
from app.services.cmGsmCoFreqConflictDiscrepancy import cmNetworkGsmCoFreqConflict
from app.services.cmUmtsPscConflictDiscrepancy import cmNetworkUmtsPscConflict
from app.services.niActivityAddLayerAddSector import niActivityAddLayerSector
from app.services.niActivityAddLayerAddSector import niActivityDateListExport
from app.services.siteToSiteDistance import siteToSiteDistanceCalculator
import os
import pathlib
import uuid

logger = logging.getLogger(__name__)


async def siteToSiteDistance(request, importedFile):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    actionlogID=await createActionLog(request.app.state.mongo, date,userName,'siteToSiteDistance','Tehran',requestID,clientIP)

    fileFormat=pathlib.Path(importedFile.filename).suffix
    fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
    await save_upload(importedFile, fileAddress)
    if fileFormat!='.csv':return Response('Error! Incorrect file format(correct format .csv)',status_code=200,media_type='application/json')
    await rename_file(fileAddress,os.getcwd()+'/tempImport/{}.csv'.format(requestID))
    await make_dirs(os.getcwd()+'/Export/TempFolder/{}'.format(requestID),exist_ok=True)
    functionResStatusCode,functionResMsg=await siteToSiteDistanceCalculator({'sourceFilePath':os.getcwd()+'/tempImport/{}.csv'.format(requestID),'outputFolderPath':os.getcwd()+'/Export/TempFolder/{}'.format(requestID)})
    if functionResStatusCode==200:
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/TempFolder/{}'.format(requestID),functionResMsg)
    elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
    else:return Response(functionResMsg,status_code=400,media_type='application/json')


async def ericssonNiActivity(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportEricssonNiActivity',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/niActivity/{}'.format(requestID)
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState=await niActivityAddLayerSector(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK'):
        logger.info('Export NI Activity({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=ericssonNiActivity&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export NI Activity({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export NI Activity({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def niActivityDateExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportRawDumpDate',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await niActivityDateListExport(reqBody['provinceName'],mongoDbDataBaseUrl,reqBody,requestID)
    if (resState=='ResponceOK') :
        logger.info('Export NI Activity Date List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export NI Activity Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export NI Activity Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def pciMod3LayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPCIRMod3Layer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/CM/Network/MOD3/{}.json'.format(str(reqBody['provinceName']).lower())
    data = await read_json(fileAddress)
    logger.info('Export PCI MOD3 Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
    await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
    return Response(await encode_json(data),status_code=200,media_type='application/json')


async def psFreqBwCombinationLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPSFreqBwCombinationLayer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/CMServiceRipo/FreqBWCombination/LteFreqBWCombination.zip'
    if await exists(fileAddress):
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        logger.info('Export Freq BW Combination Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        return await send_from_directory(os.getcwd()+'/Export/CMServiceRipo/FreqBWCombination/','LteFreqBWCombination.zip')
    else:
        logger.info('Export Freq BW Combination Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')


async def networkUmtsPscConflict(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNetworkUmtsPscConflict',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/temp'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState,retMsg=await cmNetworkUmtsPscConflict(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK'):
        if (retMsg=='ResponceOK'):
            logger.info('Export Network UMTS PSC Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response('/download?fileType=networkUmtsPscConflict&folderName={}'.format(requestID),status_code=200,media_type='application/json')
        elif (retMsg=='notFoundDiscrepancy'):
            logger.info('Export Network UMTS PSC Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(retMsg,status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export Network UMTS PSC Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Network UMTS PSC Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Network UMTS PSC Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def networkGsmBcchConflict(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNetworkGsmBCCHConflict',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/temp'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState,retMsg=await cmNetworkGsmBcchConflict(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK'):
        if (retMsg=='ResponceOK'):
            logger.info('Export Network GSM BCCH Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response('/download?fileType=networkGsmBcchConflict&folderName={}'.format(requestID),status_code=200,media_type='application/json')
        elif (retMsg=='notFoundDiscrepancy'):
            logger.info('Export Network GSM BCCH Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(retMsg,status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export Network GSM BCCH Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Network GSM BCCH Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Network GSM BCCH Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def networkGsmCoFreqConflict(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNetworkGsmCoFreqConflict',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/temp'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState,retMsg=await cmNetworkGsmCoFreqConflict(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK'):
        if (retMsg=='ResponceOK'):
            logger.info('Export Network GSM CoFreq Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response('/download?fileType=networkGsmCoFreqConflict&folderName={}'.format(requestID),status_code=200,media_type='application/json')
        elif (retMsg=='notFoundDiscrepancy'):
            logger.info('Export Network GSM CoFreq Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(retMsg,status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export Network GSM CoFreq Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Network GSM CoFreq Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Network GSM CoFreq Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')

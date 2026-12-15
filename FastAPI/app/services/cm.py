from app.utils.files import encode_json, exists, is_file
from app.utils.files import read_json
import logging
from app.core.config import mongoDbDataBaseUrl, settings
from app.core.config import serverErrorMsg
from app.repositories.reports import reports
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.cmdbChange import dropMongoCmData
from app.services.rawDump import cmDateExport
from app.services.rawDump import cmMoExportTable
from app.services.rawDump import cmMoNameExport
import os
import uuid
logger = logging.getLogger(__name__)
async def rawDumpDateExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportRawDumpDate',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await cmDateExport(reqBody['provinceName'],reqBody['vendorName'],requestID)
    if (resState=='ResponceOK') :
        # logger.info('Export raw Dump Date List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export raw Dump Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export raw Dump Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')
async def rawDumpMoNameExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportRawDumpMoName',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await cmMoNameExport(reqBody['provinceName'],reqBody['vendorName'],reqBody['cmDate'],requestID)
    if (resState=='ResponceOK') :
        # logger.info('Export raw Dump MO Name List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (retMsg=='notFoundData'):
        # logger.info('Export raw Dump MO Name List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(retMsg,status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export raw Dump MO Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export raw Dump MO Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')
async def rawDumpExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportRawDump',userDbLoadDict['province'],requestID,clientIP)
    sourceFilePath=os.getcwd()+'/Export/RawDump/{}_{}/{}.zip'.format(reqBody['vendorName'],reqBody['cmDate'],reqBody['moName'])
    # logger.info(sourceFilePath)
    if await is_file(sourceFilePath):
        # logger.info('Export rawDump({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=rawDumpAudit&vendorName={}&cmDate={}&moName={}'.format(reqBody['vendorName'],reqBody['cmDate'],reqBody['moName']),status_code=200,media_type='application/json')
    else:
        # logger.info('Export rawDump({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('not Found File',status_code=200,media_type='application/json')
async def cmExportTable(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportCMTable',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CellIn2DateComparison/{}'.format(requestID)
    # if folderAddress:os.makedirs(folderAddress)
    resState,retMsg=await cmMoExportTable(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        # logger.info('Export CMTable({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'Data':retMsg}),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export CMTable({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export CMTable({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')
async def cmDataDate(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'cmDataDate',userDbLoadDict['province'],requestID,clientIP)
    mainDict={'Ericsson_ENM':'','Ericsson_GSM':'','Huawei':'','Nokia':'','Aras':''}
    if await exists(settings.cm_date_file):
        dumpDateKeyDict = await read_json(settings.cm_date_file)
        mainDict['Huawei']=dumpDateKeyDict.get('HuaweiCfgmmlDump','')
        mainDict['Ericsson_ENM']=dumpDateKeyDict.get('EricssonENMDump','')
        mainDict['Nokia']=dumpDateKeyDict.get('NokiaXmlDump','')
        mainDict['Ericsson_GSM']=dumpDateKeyDict.get('EricssonGsmDump','')
    collectionNameList=await reports(request).aras_collections()
    arasDate=''
    for item in collectionNameList:
        if str(item).startswith('TehranArasData_20'):
            if arasDate=='':
                try:arasDate=int(str(item)[-8:])
                except:continue
            else:
                try:
                    if int(str(item)[-8:])>arasDate:arasDate=int(str(item)[-8:])
                except:continue
    if arasDate!='':mainDict['Aras']=str(int(arasDate))
    return Response(await encode_json(mainDict),status_code=200,media_type='application/json')
async def cmDataDelete(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (userDbLoadDict['userName'] in ['ghasem.yari','mehdi.amirinasab']):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'CMDataDelete',userDbLoadDict['province'],requestID,clientIP)
        resState,retMsg=await dropMongoCmData(mongoDbDataBaseUrl,reqBody,requestID)
        if (resState=='ResponceOK'):
            # logger.info('CM Data Delete==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'retMsg':retMsg}),status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            # logger.info('CM Data Delete==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(await encode_json({'retMsg':retMsg}),status_code=500,media_type='application/json')
        else:
            # logger.info('CM Data Delete==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response(await encode_json({'retMsg':'Error!...'}),status_code=415,media_type='application/json')
    else:return Response(await encode_json({'retMsg':'Error!... Access denied'}),status_code=403,media_type='application/json')

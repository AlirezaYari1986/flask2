from app.utils.files import copy_file, copy_with_metadata, encode_json, exists, list_dir, make_archive, make_dirs, remove_file, remove_tree
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.files import save_upload
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.PLNNeighbour import planinngNeigbourJsonEdit
from app.services.PLNNeighbour import planinngNeigbourJsonExport
from app.services.PlanningIBSTrackerExport import PlanningIBSDumpTemplatePrepareData
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.cddEricssonOld import tehranEricssonCDD
from app.services.cddHuawei import tehranHuaweiCDD
from app.services.dt import cellFileExport
from app.services.dt import cellRefExport
from app.services.dt import epExport
from app.services.kml import kmlExport
from app.services.layerExport import siteNameListLayerExport
from app.services.siteData import cellDataModifi
from app.services.siteData import cellDataRemove
from app.services.siteData import cellIDDataRemove
from app.services.siteData import cellIdFileExport
from app.services.siteData import cellIdFileImport
from app.services.siteData import cellNeighbourDataRemove
from app.services.siteData import siteDataFileExport
from app.services.siteData import siteDataFileImport
from app.services.siteData import siteNameListExport
from app.services.siteDataLayerExport import planningSectorDataExport
from app.services.siteDataLayerExport import planningSiteAllSectorDataExport
from app.services.siteDataLayerExport import siteDataAllLayerExport
import os
import pathlib
import uuid
from app.utils.files import zip_folder

logger = logging.getLogger(__name__)


async def siteDataImport(request, importedFile):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ImportSiteData',userDbLoadDict['province'],requestID,clientIP)

        fileFormat=pathlib.Path(importedFile.filename).suffix
        fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
        await save_upload(importedFile, fileAddress)
        backupFileAddress=os.getcwd()+'/UploadedBackup/SiteData/{}({}){}'.format(userDbLoadDict['userName'],requestID,fileFormat)
        await copy_file(fileAddress,backupFileAddress)
        await remove_file(fileAddress)
        if fileFormat=='.xlsx':
            resState,resMsg=await siteDataFileImport(backupFileAddress,mongoDbDataBaseUrl,userDbLoadDict['userName'],userDbLoadDict['province'])
        else:
            resState,resMsg='Error','Error! Incorrect file format(correct format .xlsx)'
        if resState=='ResponceOK':
            logger.info('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response(resMsg,status_code=415,media_type='application/json')
    else:return Response('Error! Access denied',status_code=403,media_type='application/json')


async def siteDataModifi(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ModifiSiteData',userDbLoadDict['province'],requestID,clientIP)
        resState,resMsg=await cellDataModifi(mongoDbDataBaseUrl,userDbLoadDict['userName'],userDbLoadDict['province'],reqBody,requestID)
        if (resState=='ResponceOK')|(resState=='Error'):
            logger.info('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,resState)
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response(resMsg,status_code=415,media_type='application/json')
    else:return Response('Error! Access denied',status_code=403,media_type='application/json')


async def siteDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportSiteData',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/SiteData/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    fileAddress='{}/SiteData.xlsx'.format(folderAddress)
    siteListExportRes,siteNameDict=await siteNameListExport(mongoDbDataBaseUrl,reqBody)
    if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
        resState=await siteDataFileExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    else:resState='ValueError'
    if resState=='ResponceOK' :
        logger.info('Export Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=siteDataExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif resState=='ValueError':
        logger.info('Export Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def siteDataRemove(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'RemoveSiteData',userDbLoadDict['province'],requestID,clientIP)
        resState,resMsg=await cellDataRemove(mongoDbDataBaseUrl,reqBody['SiteName'],userDbLoadDict['province'])
        # resState,resMsg='ResponceOK','dataRemoved'
        if (resState=='ResponceOK') :
            logger.info('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response('Error!...',status_code=415,media_type='application/json')
    else:return Response('Error!... Access denied',status_code=403,media_type='application/json')


async def siteDataLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    # print(date)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportSiteDataLayer',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    if reqBody['initValue']==False:
        resState=await siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
        fileNameID=requestID
    else:
        if await exists(os.getcwd()+'/Export/Layer/initLayer.zip'):
            await remove_tree(folderAddress)
            fileNameID='initLayer'
            resState='ResponceOK'
        else:
            resState=await siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
            fileNameID=requestID
    # resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        # shutil.rmtree(folderAddress)
        logger.info('Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(datetime.now(),userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/Layer','{}.zip'.format(fileNameID))
    elif (resState=='NoData') :
        logger.info('Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def siteDataLayerExport1(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    # print(date)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportSiteDataLayer',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    if reqBody['initValue']==False:
        resState=await siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
        fileNameID=requestID
    else:
        if await exists(os.getcwd()+'/Export/Layer/initLayer.zip'):
            await remove_tree(folderAddress)
            fileNameID='initLayer'
            resState='ResponceOK'
        else:
            resState=await siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
            fileNameID=requestID
    # resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        # shutil.rmtree(folderAddress)
        logger.info('***************Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(datetime.now(),userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/Layer','{}.zip'.format(fileNameID))
    elif (resState=='NoData') :
        logger.info('Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def sectorDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportSectorData',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await planningSectorDataExport(mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        logger.info('Export Sector Data({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def siteAllSectorDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportAllSectorData',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await planningSiteAllSectorDataExport(mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        logger.info('Export Sector Data({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def cellIdImport(request, importedFile):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='PLN'))):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ImportCellID',userDbLoadDict['province'],requestID,clientIP)

        fileFormat=pathlib.Path(importedFile.filename).suffix
        fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
        await save_upload(importedFile, fileAddress)
        backupFileAddress=os.getcwd()+'/UploadedBackup/CellID/{}({}){}'.format(userDbLoadDict['userName'],requestID,fileFormat)
        await copy_file(fileAddress,backupFileAddress)
        await remove_file(fileAddress)
        if fileFormat=='.xlsx':
            resState,resMsg=await cellIdFileImport(backupFileAddress,mongoDbDataBaseUrl,userDbLoadDict['userName'],userDbLoadDict['province'])
        else:
            resState,resMsg='Error','Error! Incorrect file format(correct format .xlsx)'
        if resState=='ResponceOK':
            logger.info('Import Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Import Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Import Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response(resMsg,status_code=415,media_type='application/json')
    else:return Response('Error! Access denied',status_code=403,media_type='application/json')


async def cellIdExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportCellID',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CellID/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    fileAddress='{}/CellID.xlsx'.format(folderAddress)
    siteListExportRes,siteNameDict=await siteNameListExport(mongoDbDataBaseUrl,reqBody)
    if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
        resState=await cellIdFileExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    else:resState='ValueError'
    if resState=='ResponceOK' :
        logger.info('Export Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=cellIDExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif resState=='ValueError':
        logger.info('Export Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def cellIdRemove(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (userDbLoadDict['role']=='Developer')|((userDbLoadDict['role']=='SuperAdmin')&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'RemoveCellID',userDbLoadDict['province'],requestID,clientIP)
        resState,resMsg=await cellIDDataRemove(mongoDbDataBaseUrl,reqBody['SiteName'],userDbLoadDict['province'])
        if (resState=='ResponceOK') :
            logger.info('Remove Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Remove Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Remove Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response('Error!...',status_code=415,media_type='application/json')
    else:return Response('Error!... Access denied',status_code=403,media_type='application/json')


async def neighbourDataRemove(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'RemoveNeighbourData',userDbLoadDict['province'],requestID,clientIP)
        resState,resMsg=await cellNeighbourDataRemove(mongoDbDataBaseUrl,reqBody['SiteName'],userDbLoadDict['province'])
        # resState,resMsg='ResponceOK','dataRemoved'
        if (resState=='ResponceOK') :
            logger.info('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response('Error!...',status_code=415,media_type='application/json')
    else:return Response('Error!... Access denied',status_code=403,media_type='application/json')


async def neighbourLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNeighbourLayer',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    resState=await planinngNeigbourJsonExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        await remove_tree(folderAddress)
        logger.info('Export Neighbour Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(datetime.now(),userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/Layer','{}.zip'.format(requestID))
    elif (resState=='NoData') :
        logger.info('Export Neighbour Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Neighbour Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Neighbour Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def neighbourDataModifi(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ModifiNeighbourData',userDbLoadDict['province'],requestID,clientIP)
    # folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
    # if folderAddress:os.makedirs(folderAddress)
    resState,resMsg=await planinngNeigbourJsonEdit(mongoDbDataBaseUrl,reqBody,requestID)
    if (resState=='ResponceOK')|(resState=='Error'):
        logger.info('Neighbour Data Modifi({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,resState)
        return Response(resMsg,status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Neighbour Data Modifi({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Neighbour Data Modifi({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response(resMsg,status_code=415,media_type='application/json')


async def cddExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportCDD',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CDD/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    fileAddress='{}/SiteData.xlsx'.format(folderAddress)
    if reqBody['vendor']=='Ericsson':resState=await tehranEricssonCDD(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody['cddType'],reqBody['siteName'])
    if reqBody['vendor']=='Huawei':resState=await tehranHuaweiCDD(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody['cddType'],reqBody['siteName'])
    if (resState=='ResponceOK') :
        # shutil.make_archive(folderAddress,'zip',folderAddress)
        await zip_folder(folderAddress)
        # shutil.rmtree(folderAddress)
        logger.info('Export CDD Export({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=cddExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export CDD Export({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export CDD Export({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def borderLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportBorderLayer',userDbLoadDict['province'],requestID,clientIP)
    if 'provinceName' in list(reqBody.keys()):provinceName=reqBody['provinceName']
    else:provinceName='tehran'
    logger.info('Export Border({})==>UserName:{},BorderProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],provinceName,requestID))
    await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
    return await send_from_directory(os.getcwd()+'/Export/Border','{}.zip'.format(provinceName))


async def borderKmlExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportBorderKML',userDbLoadDict['province'],requestID,clientIP)
    if 'provinceName' in list(reqBody.keys()):provinceName=reqBody['provinceName']
    else:provinceName='tehran'
    fileName=reqBody['kmlType']
    logger.info('Export {} KML({})==>UserName:{},BorderProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(reqBody['kmlType'],date,userDbLoadDict['userName'],provinceName,requestID))
    await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
    return Response('/download?provinceName={}&fileType=borderKml&fileName={}'.format(provinceName,fileName),status_code=200,media_type='application/json')


async def epDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportEP',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/EP/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    fileAddress='{}/epData.csv'.format(folderAddress)
    siteListExportRes,siteNameDict=await siteNameListLayerExport(mongoDbDataBaseUrl,reqBody)
    if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
        resState=await epExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    else:resState='ValueError'
    if resState=='ResponceOK':
        logger.info('Export EP Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=epDataExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData'):
        logger.info('Export EP Data(reuse) Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(404)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif resState=='ValueError':
        logger.info('Export EP Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export EP Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def cellFileDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportCellFile',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CellFile/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    fileAddress='{}/cellFileData.xml'.format(folderAddress)
    siteListExportRes,siteNameDict=await siteNameListLayerExport(mongoDbDataBaseUrl,reqBody)
    if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
        resState=await cellFileExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    else:resState='ValueError'
    if resState=='ResponceOK':
        logger.info('Export CellFile Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=cellFileDataExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData'):
        logger.info('Export CellFile Data(reuse) Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(404)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif resState=='ValueError':
        logger.info('Export CellFile Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export CellFile Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def cellRefDataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportCellRef',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CellRef/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    fileAddress='{}/cellRefData.txt'.format(folderAddress)
    siteListExportRes,siteNameDict=await siteNameListLayerExport(mongoDbDataBaseUrl,reqBody)
    if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
        resState=await cellRefExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    else:resState='ValueError'
    if resState=='ResponceOK':
        logger.info('Export CellRef Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=cellRefDataExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData'):
        logger.info('Export CellRef Data(reuse) Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(404)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif resState=='ValueError':
        logger.info('Export CellRef Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export CellRef Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def kmlGenerate(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportSiteDataKML',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/KML/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    # siteListExportRes,siteNameDict=kmlSiteNameListExport(mongoDbDataBaseUrl,reqBody)
    siteListExportRes,siteNameDict=await siteNameListExport(mongoDbDataBaseUrl,reqBody)
    if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
        resState=await kmlExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    else:resState='ValueError'
    if resState=='ResponceOK' :
        logger.info('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        folder = os.path.join(os.getcwd(), 'Export', 'Kml', requestID)
        files = await list_dir(folder)
        await make_archive(folder, 'zip', folder, files[0])
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=kmlExport&kmlType=kmlGenerate&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif resState=='NoData':
        logger.info('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=NoData(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData.',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def PlanningIBSTrackerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPlanningIBSTracker',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/PlanningIBSTrackerExport/{}'.format(requestID)
    await make_dirs(fileAddress,exist_ok=True)
    resState,retMsg=await PlanningIBSDumpTemplatePrepareData(fileAddress,mongoDbDataBaseUrl,reqBody,reqBody['provinceName'],requestID)
    if (resState=='ResponceOK') :
        logger.info('Export IBS Tracker({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/PlanningIBSTrackerExport','{}.zip'.format(requestID))
    elif (resState=='NoData') :
        logger.info('Export PCI Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export PCI Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export PCI Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def planningEricssonSchima(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    actionlogID=await createActionLog(request.app.state.mongo, date,userName,'EricssonSchima','Tehran',requestID,clientIP)
    if not await exists('Export/CMServiceRipo/Schima/PlanningSchima'):return Response('Not found data.',status_code=404,media_type='application/json')
    folderAddress=os.path.join(os.getcwd(),'Export/TempFolder',requestID)
    await make_dirs(folderAddress,exist_ok=True)
    await copy_with_metadata('Export/CMServiceRipo/Schima/PlanningSchima',os.path.join(folderAddress,'PlanningSchima'))
    if len(await list_dir(folderAddress))>0:
        await zip_folder(folderAddress)
    await remove_tree(folderAddress)
    return Response('/download?fileType=ericssonPlanningSchima&folderName={}'.format(requestID),status_code=200,media_type='application/json')

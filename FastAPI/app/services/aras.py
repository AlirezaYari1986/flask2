from app.utils.files import encode_json, make_dirs, remove_tree
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.ArasData import arasImageExportFile
from app.services.ArasData import arasLocationExportFile
from app.services.ArasData import imageCategoryExport
from app.services.ArasData import imageExport
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
import os
import uuid
logger = logging.getLogger(__name__)
async def arasImageCategoryExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportArasImageCategory',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await imageCategoryExport(mongoDbDataBaseUrl,reqBody['siteName'],requestID)
    if (resState=='ResponceOK') :
        # logger.info('Export aras Image Category Name List({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (retMsg=='notFoundData'):
        # logger.info('Export aras Image Category Name List({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(retMsg,status_code=200,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export aras Image Category Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export aras Image Category Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')
async def arasImageExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportSiteDataLayer',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/temp/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    resState=await imageExport(folderAddress,mongoDbDataBaseUrl,reqBody['siteName'],reqBody['category'],requestID)
    if (resState=='ResponceOK') :
        await remove_tree(folderAddress)
        # logger.info('Export aras Image({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/temp','{}.zip'.format(requestID))
    elif (resState=='NoData') :
        # logger.info('Export aras Image({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export aras Image({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export aras Image({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')
async def arasImageDownloadAll(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'arasImageFileExport',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/temp/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    resState=await arasImageExportFile(folderAddress,mongoDbDataBaseUrl,'Tehran',reqBody,requestID)
    if (resState=='ResponceOK') :
        await remove_tree(folderAddress)
        # logger.info('Export aras Image File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/temp','{}.zip'.format(requestID))
    elif (resState=='NoData') :
        # logger.info('Export aras Image File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(resState,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export aras Image File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export aras Image File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')
async def arasLocationFileExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'araslocationFileExport',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await arasLocationExportFile(mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        # logger.info('Export aras Location File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/Aras/Location','{}.csv'.format(retMsg))
    elif (resState=='NoData') :
        # logger.info('Export aras Location File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        # logger.info('Export aras Location File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Export aras Location File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')

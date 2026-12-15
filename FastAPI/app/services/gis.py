from app.utils.files import encode_json
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.files import road_data
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.demElevation import demElevationProfileExport
from app.services.demElevation import getPointElevationData
from app.services.route import nonProvinceRouteExport
import os
import uuid

logger = logging.getLogger(__name__)


async def routeExport(request, reqBody: dict):
    coordinateList,classList=reqBody['coordinate'],reqBody['class']
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportRouteLayer',userDbLoadDict['province'],requestID,clientIP)
    jsonFileAddress=os.getcwd()+'/Export/Route/{}.json'.format(requestID)
    kmlFileAddress=os.getcwd()+'/Export/Route/{}.kml'.format(requestID)
    resState,retMsg=await nonProvinceRouteExport(jsonFileAddress,kmlFileAddress,await road_data(),coordinateList,[str(x).lower() for x in classList],requestID)
    if resState=='ResponceOK':
        logger.info('Export Route({})==>UserName:{},Role:{},ProvinceName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif resState=='NoData':
        logger.info('Export Route({})==>UserName:{},ProvinceName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Route({})==>UserName:{},ProvinceName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Route({})==>UserName:{},ProvinceName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def routeKmlExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportRouteKML',userDbLoadDict['province'],requestID,clientIP)
    logger.info('Export Route KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
    await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
    return Response('/download?fileType=routeKmlExport&fileName={}'.format(reqBody['requestID']),status_code=200,media_type='application/json')


async def demElevationProfile(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportDEMElevationProfile',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await demElevationProfileExport(mongoDbDataBaseUrl,reqBody,requestID)
    if (resState=='ResponceOK'):
        logger.info('Export DTM Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export DTM Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export DTM Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export DTM Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def getPointElevation(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPointElevation',userDbLoadDict['province'],requestID,clientIP)
    resState,retMsg=await getPointElevationData(mongoDbDataBaseUrl,reqBody,requestID)
    if (resState=='ResponceOK'):
        logger.info('Export Point Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export Point Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Point Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Point Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')

from app.utils.files import copy_file, encode_json, exists, make_dirs, remove_file, remove_tree
from app.utils.workers import offload
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.repositories.reports import reports
from app.utils.files import save_upload
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.cmHuaweiNrToLteAnchering import nrAnchoring
from app.services.cmHuaweiNrToLteAnchering import nrAnchoringFileExport
from app.services.cmHuaweiNrToNrRelation import nrToNrRelation
from app.services.kpiExport2 import exportCellNameForKpi
from app.services.kpiExport2 import exportKpiForGraph
from app.services.lteHandover import lteHandovercellToSectorJson
from app.services.overShootServices import timingAdvanceDateListExort
from app.services.overShootServices import timingAdvanceDateaLayerExort
from app.services.pscPciAfpPrach import pciCodeAssign
from app.services.pscPciAfpPrach import pciCodeReuse
from app.services.pscPciAfpPrach import pscCodeAssign
from app.services.pscPciAfpPrach import pscCodeReuse
from app.services.termPointAndX2 import nrX2FileExport
from app.services.termPointAndX2 import nrX2LayerExport
from app.services.termPointAndX2 import nrX2MissingAbnormalFileExport
from app.services.termPointAndX2 import x2DataFileImport
import os
import pandas as pd
import pathlib
import uuid

logger = logging.getLogger(__name__)


async def pscReuseLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPSCReuseLayer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/PscLayer/{}.json'.format(requestID)
    if ('provinceName' in list(reqBody.keys())):
        resState,retMsg=await pscCodeReuse(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],requestID)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    if (resState=='ResponceOK') :
        logger.info('Export PSC Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export PSC Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export PSC Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export PSC Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def pscAssignLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPSCAssignLayer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/PscLayer/{}.json'.format(requestID)
    if ('provinceName' in list(reqBody.keys())):
        resState,retMsg=await pscCodeAssign(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    if (resState=='ResponceOK') :
        logger.info('Export PSC Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export PSC Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export PSC Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export PSC Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def pciReuseLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPCIReuseLayer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/PciLayer/{}.json'.format(requestID)
    if ('provinceName' in list(reqBody.keys())):
        resState,retMsg=await pciCodeReuse(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],requestID)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    if (resState=='ResponceOK') :
        logger.info('Export PCI Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export PCI Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export PCI Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export PCI Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def pciAssignLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportPCIAssignLayer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/PciLayer/{}.json'.format(requestID)
    if ('provinceName' in list(reqBody.keys())):
        resState,retMsg=await pciCodeAssign(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
    if (resState=='ResponceOK') :
        logger.info('Export PCI Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json(retMsg),status_code=200,media_type='application/json')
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


async def eiLayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportInterferenceLayer',userDbLoadDict['province'],requestID,clientIP)
    fileAddress=os.getcwd()+'/Export/EILayer/EI.zip'
    if not await exists(fileAddress):resState,retMsg='NoData','Not found data'
    else:resState,retMsg='ResponceOK',''
    if (resState=='ResponceOK') :
        logger.info('Export EI Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/EILayer','EI.zip')
    elif (resState=='NoData') :
        logger.info('Export EI Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export EI Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export EI Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def nrx2LayerExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNR_X2LinkLayer',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState=await nrX2LayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        logger.info('Export NR X2 Interface Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(requestID))
    elif (resState=='NoData') :
        logger.info('Export NR X2 Interface Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export NR X2 Interface Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export NR X2 Interface Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def nrx2DataExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNR_X2LinkData',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState=await nrX2FileExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        logger.info('Export NR X2 X2 Link({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=nrx2&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export NR X2 X2 Link({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export NR X2 X2 Link({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export NR X2 X2 Link({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def nrx2LinkMissingExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ExportNR_X2LinkMissing&AbnormalDiscrepancy',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState=await nrX2MissingAbnormalFileExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    logger.info(resState)
    if (resState=='ResponceOK') :
        logger.info('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=nrx2MissingAbnormal&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def x2DataImport(request, importedFile):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User'))&(userDbLoadDict['userName'] in ['ghasem.yari','mehdi.amirinasab','amini','M.Garshasbi','mostafa.ghanavati','a.mohammadiraeisi','hamed.tahmasebi','mahmoudreza.safaei','rfallah']):
        actionlogID=await createActionLog(request.app.state.mongo, date,'Tehran','ImportX2Data',userDbLoadDict['userName'],requestID,clientIP)

        fileFormat=pathlib.Path(importedFile.filename).suffix
        fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
        await save_upload(importedFile, fileAddress)
        backupFileAddress=os.getcwd()+'/UploadedBackup/X2/{}({}){}'.format(userDbLoadDict['userName'],requestID,fileFormat)
        await copy_file(fileAddress,backupFileAddress)
        await remove_file(fileAddress)
        if fileFormat=='.csv':
            resState,resMsg=await x2DataFileImport(backupFileAddress,mongoDbDataBaseUrl,'Tehran',requestID)
        else:
            resState,resMsg='Error','Error! Incorrect file format(correct format .xlsx)'
        if resState=='ResponceOK':
            logger.info('Import X2 Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(resMsg,status_code=200,media_type='application/json')
        elif (resState=='ValueError'):
            logger.info('Import X2 Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
            return Response(serverErrorMsg,status_code=500,media_type='application/json')
        else:
            logger.info('Import X2 Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
            await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
            return Response(resMsg,status_code=415,media_type='application/json')
    else:return Response('Error! Access denied',status_code=403,media_type='application/json')


async def nrToNrRelationLayerExport(request, reqBody: dict):
    provinceName:str
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'Export5Gto5GRelationLayer',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/NrToNrRelation/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    resState,retMsg=await nrToNrRelation(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        await remove_tree(folderAddress)
        logger.info('Export NrToNrRelation({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/NrToNrRelation','{}.zip'.format(requestID))
    elif (resState=='NoData') :
        logger.info('Export NrToNrRelation({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response(retMsg,status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export NrToNrRelation({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export NrToNrRelation({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def nrAncheringCommandExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'Export5GAncheringCommand',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CM/Huawei/NrAnchoring/{}'.format(requestID)
    if folderAddress:await make_dirs(folderAddress)
    resState,resMsg=await nrAnchoring(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
    if (resState=='ResponceOK') :
        await remove_tree(folderAddress)
        logger.info('Export Anchering Layer({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return await send_from_directory(os.getcwd()+'/Export/CM/Huawei/NrAnchoring','{}.zip'.format(requestID))
        # return send_file(resMsg,as_attachment=True,download_name='Export.zip',status_code=200,media_type='application/zip')
    elif (resState=='NoData') :
        logger.info('Export Anchering Layer({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Anchering Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Anchering Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def nrAncheringFileExport(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'Export5GAncheringCommand',userDbLoadDict['province'],requestID,clientIP)
    folderAddress=os.getcwd()+'/Export/CM/Huawei/NrAnchoring/{}'.format(requestID)
    if not await exists(folderAddress):await make_dirs(folderAddress)
    resState=await nrAnchoringFileExport(folderAddress,mongoDbDataBaseUrl,reqBody,requestID)
    if (resState=='ResponceOK') :
        await remove_tree(folderAddress)
        logger.info('Export Anchering File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response('/download?fileType=NrAnchoringFileExport&folderName={}'.format(requestID),status_code=200,media_type='application/json')
    elif (resState=='NoData') :
        logger.info('Export Anchering File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'NoData')
        return Response('NoData',status_code=404,media_type='application/json')
    elif (resState=='ValueError'):
        logger.info('Export Anchering File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerError')
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        logger.info('Export Anchering File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ServerUnsupported')
        return Response('Error!...',status_code=415,media_type='application/json')


async def kpiExportServices(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # kpi Name List
    if reqBody['serviceName']=='kpiNameListExport':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        if not await exists('DependencyFiles/kpiName.csv'):return Response('Not found data.',status_code=404,media_type='application/json')
        kpiNameList = await _kpi_names(reqBody)
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'KPIName':kpiNameList}),status_code=200,media_type='application/json')
    elif reqBody['serviceName']=='exportCellName':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await exportCellNameForKpi(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [500]:return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        else:return Response(await encode_json({'msg':functionResMsg}),status_code=400,media_type='application/json')
    elif reqBody['serviceName']=='kpiGraphDataExport':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await exportKpiForGraph(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [500]:return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        else:return Response(await encode_json({'msg':functionResMsg}),status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def handOverServices(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    if reqBody['serviceName']=='hoDataDate':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        if reqBody['tec']=='4G':
            hoDataList=await reports(request).handover_dates(reqBody['vendor'], reqBody['tec'])
            if len(hoDataList)==0:return Response(await encode_json({'dateList':[]}),status_code=200,media_type='application/json')
            dateList=await _dates(hoDataList)
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dateList':dateList}),status_code=200,media_type='application/json')
        elif reqBody['tec']=='3G':
            hoDataList=await reports(request).handover_dates(reqBody['vendor'], reqBody['tec'])
            if len(hoDataList)==0:return Response(await encode_json({'dateList':[]}),status_code=200,media_type='application/json')
            dateList=await _dates(hoDataList)
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dateList':dateList}),status_code=200,media_type='application/json')
        elif reqBody['tec']=='2G':
            hoDataList=await reports(request).handover_dates(reqBody['vendor'], reqBody['tec'])
            if len(hoDataList)==0:return Response(await encode_json({'dateList':[]}),status_code=200,media_type='application/json')
            dateList=await _dates(hoDataList)
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dateList':dateList}),status_code=200,media_type='application/json')
        return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')
    elif reqBody['serviceName']=='layerDataExport':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        if reqBody['tec']=='4G':
            OutputFolderPath=os.path.join('Export','TempFolder',requestID)
            await make_dirs(OutputFolderPath,exist_ok=True)
            functionResStatusCode,functionResMsg=await lteHandovercellToSectorJson(OutputFolderPath,reqBody,requestID)
            if functionResStatusCode==200:
                await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
                return await send_from_directory(os.getcwd()+'/Export/TempFolder',functionResMsg)
            elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
            else:return Response(functionResMsg,status_code=400,media_type='application/json')
    return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def overShootServices(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    if reqBody['serviceName']=='timingAdvanceDateList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await timingAdvanceDateListExort(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dateList':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    elif reqBody['serviceName']=='timingAdvanceDataLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderPath=os.path.join('Export','Overshoot',requestID)
        await make_dirs(OutputFolderPath,exist_ok=True)
        functionResStatusCode,functionResMsg=await timingAdvanceDateaLayerExort(OutputFolderPath,reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(os.getcwd()+'/Export/Overshoot',functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


@offload
def _kpi_names(reqBody):
    kpiNameList_df=pd.read_csv('DependencyFiles/kpiName.csv')
    kpiNameList=[]
    if (reqBody['agg'].lower()=='hourly')&(reqBody['kpiLevel'].lower()=='cell'):kpiNameList=kpiNameList_df.loc[(kpiNameList_df['technology']==reqBody['technology'].upper())&(kpiNameList_df['vendor']==reqBody['vendor'].title()),'kpiName'].unique().tolist()
    else:kpiNameList=kpiNameList_df.loc[(kpiNameList_df['technology']==reqBody['technology'].upper())&(kpiNameList_df['vendor']==reqBody['vendor'].title())&(kpiNameList_df['is_derived']==True),'kpiName'].unique().tolist()
    return kpiNameList


@offload
def _dates(rows):
    return list(pd.DataFrame(rows)["DateKey"].unique())

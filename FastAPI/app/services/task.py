from app.utils.files import encode_json
import logging
from app.repositories.reports import reports
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
import uuid

logger = logging.getLogger(__name__)


async def ericssonCmTaskSchedule(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if reqBody['taskCheck']==False:
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'ericssonCmTaskSchedule',userDbLoadDict['province'],requestID,clientIP)
        # taskDict={'taskName':'Ericsson3GPPPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
        if reqBody['reqType']=='3gpp':taskDict={'taskName':'Ericsson3GPPPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
        elif reqBody['reqType']=='gsm':taskDict={'taskName':'EricssonGSMPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
        await reports(request).insert_task(taskDict)
        logger.info('CM Ericsson task schedule({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'requestID':requestID}),status_code=200,media_type='application/json')
    elif reqBody['taskCheck']==True:
        taskCheckList=await reports(request).tasks(reqBody['requestID'])
        if len(taskCheckList)>0:
            taskCheckDict=taskCheckList[0]
            return Response(await encode_json({'status':taskCheckDict['status'],'Msg':taskCheckDict['Msg']}),status_code=200,media_type='application/json')
        else:
            return Response(await encode_json({'Msg':'not found data.'}),status_code=200,media_type='application/json')


async def huaweiCmTaskSchedule(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if reqBody['taskCheck']==False:
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'huaweiCmTaskSchedule',userDbLoadDict['province'],requestID,clientIP)
        taskDict={'taskName':'HuaweiPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'lteBackupType':reqBody['lteBackupType'],'status':'Create','Msg':''}
        await reports(request).insert_task(taskDict)
        logger.info('CM Huawei task schedule({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'requestID':requestID}),status_code=200,media_type='application/json')
    elif reqBody['taskCheck']==True:
        taskCheckList=await reports(request).tasks(reqBody['requestID'])
        if len(taskCheckList)>0:
            taskCheckDict=taskCheckList[0]
            return Response(await encode_json({'status':taskCheckDict['status'],'Msg':taskCheckDict['Msg']}),status_code=200,media_type='application/json')
        else:
            return Response(await encode_json({'Msg':'not found data.'}),status_code=200,media_type='application/json')


async def nokiaCmTaskSchedule(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userDbLoadDict = request.state.user
    if reqBody['taskCheck']==False:
        actionlogID=await createActionLog(request.app.state.mongo, date,userDbLoadDict['userName'],'nokiaCmTaskSchedule',userDbLoadDict['province'],requestID,clientIP)
        taskDict={'taskName':'NokiaPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
        await reports(request).insert_task(taskDict)
        logger.info('CM Nokia task schedule({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'requestID':requestID}),status_code=200,media_type='application/json')
    elif reqBody['taskCheck']==True:
        taskCheckList=await reports(request).tasks(reqBody['requestID'])
        if len(taskCheckList)>0:
            taskCheckDict=taskCheckList[0]
            return Response(await encode_json({'status':taskCheckDict['status'],'Msg':taskCheckDict['Msg']}),status_code=200,media_type='application/json')
        else:
            return Response(await encode_json({'Msg':'not found data.'}),status_code=200,media_type='application/json')

from app.utils.files import encode_json
import logging
from app.core.config import mongoDbDataBaseUrl
from app.core.config import serverErrorMsg
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.login import loginRegister

logger = logging.getLogger(__name__)


async def login(request, reqBody: dict):
    userName,password=reqBody['userName'],reqBody['password']
    date,clientIP=datetime.now(),client_ip(request)
    resMsg=await loginRegister(userName,password,mongoDbDataBaseUrl,date,clientIP)
    if resMsg=='Login failed. Invalid user name/password. Please contact the administrator.':
        # logger.info('Login Error(Invalid user name/password)==>{}'.format(userName))
        return Response(resMsg,status_code=401,media_type='application/json')
    elif resMsg=='ValueError':
        # logger.info('Login Error(Server Error!...)==>{}'.format(userName))
        return Response(serverErrorMsg,status_code=500,media_type='application/json')
    else:
        # logger.info('Login==>{}'.format(userName))
        return Response(await encode_json({'token':resMsg}),status_code=200,media_type='application/json')

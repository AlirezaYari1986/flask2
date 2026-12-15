from app.utils.workers import offload
from datetime import datetime

import pandas as pd
from pymongo.errors import PyMongoError


async def createActionLog(client, date, user, requestType, provinceName, requestID, clientIP):
    try:
        result = await client["NPOUser"]["log"].insert_one({
            "date": date, "userName": user, "requestType": requestType,
            "provinceName": provinceName, "requestID": requestID,
            "clientIP": clientIP, "status": "Create",
        })
        return result.inserted_id
    except PyMongoError:
        return "ValueError"


async def updateActionLog(client, logID, resulte):
    try:
        await client["NPOUser"]["log"].update_one(
            {"_id": logID}, {"$set": {"status": resulte}}
        )
    except PyMongoError:
        return "ValueError"


async def exportActionLog(fileAddress, myclient, provinceName, datadict, requestID):
    try:
        cursor = myclient['NPOUser']['log'].find({'$and':[{'userName':{'$nin':['mehdi.amirinasab','ghasem.yari','maryam.sohrabi','tehrantest','Tehran']}},{'requestType':{'$nin':['ExportSiteDataLayer','ExportLog']}}]},{'_id':False,'requestID':False})
        rows = await cursor.to_list()
        return await _write_csv(fileAddress, datadict, rows)
    except PyMongoError:
        return "ValueError"


@offload
def _write_csv(fileAddress, datadict, rows):
    try:
        startTime = datetime.strptime(datadict["startTime"], "%Y%m%d_%H")
        endTime = datetime.strptime(datadict["endTime"], "%Y%m%d_%H")
        log_df = pd.DataFrame(rows)
        if log_df.empty:return('NoData')
        log_df['date']=pd.to_datetime(log_df['date'],errors='coerce')
        log_df=log_df.dropna(subset=['date'])
        log_df:pd.DataFrame=log_df[(log_df['date']<startTime)&(log_df['date']>endTime)].copy()
        log_df=log_df.drop_duplicates()
        log_df.reset_index(inplace=True,drop=True)
        if log_df.empty:return('NoData')
        log_df['date']=log_df['date'].dt.strftime('%Y-%m-%d %H:%M:%S')
        log_df=log_df[['date','userName','requestType']].copy()
        log_df['allActionCount']=log_df.groupby('userName')['requestType'].transform('size')
        log_df['requestActionCount']=log_df.groupby(['userName','requestType'])['requestType'].transform('size')
        log_df.to_csv(fileAddress,index=False,encoding='utf-8-sig')
        return('ResponceOK')
    except:return('ValueError')
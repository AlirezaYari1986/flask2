import os,sys,pymongo,random,math,time,random,json
import numpy as np
import pandas as pd
from datetime import datetime
def createActionLog(mongoDbDataBaseUrl:str,date:datetime,user:str,requestType:str,provinceName:str,requestID:str,clientIP:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        InsertResult=myclient['NPOUser']['log'].insert_one({'date':date,'userName':user,'requestType':requestType,'provinceName':provinceName,'requestID':requestID,'clientIP':clientIP,'status':'Create'})
        return InsertResult.inserted_id
    except:return('ValueError')
# actionlogID=createActionLog('mongodb://localhost:27017/',datetime.now(),'th.alireza.yari','import','Tehran','4e3bff96-3942-4f67-a24b-ce4929eef420','172.27.114.59')
# print(actionlogID)
def updateActionLog(mongoDbDataBaseUrl:str,logID,resulte:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        myclient['NPOUser']['log'].update_one({'_id':logID},{'$set':{'status':resulte}})
    except:return('ValueError')
# updateActionLog('mongodb://localhost:27017/',actionlogID,'OK')
# def exportActionLog(csvFileAddress:str,mongoDbDataBaseUrl:str,startDate:str,endDate:str,startHour:str,endHour:str):
    # try:
    #     myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
    #     startDateTime=datetime.strptime('{} {}'.format(startDate,startHour),'%Y%m%d %H')
    #     endDateTime=datetime.strptime('{} {}'.format(endDate,endHour),'%Y%m%d %H')
    #     actionLog_df=pd.DataFrame(list(myclient['NPOUser']['log'].find({},{'_id':False})))
    #     if len(actionLog_df)>0:
    #         actionLog_df=actionLog_df[actionLog_df['date'].apply(lambda x:isinstance(x,datetime))].copy()
    #         actionLog_df.reset_index(inplace=True,drop=True)
    #         actionLog_df=actionLog_df[(actionLog_df['date']>startDateTime)&(actionLog_df['date']<endDateTime)&(actionLog_df['userName'].str[-4:]!='yari')].copy()
    #         actionLog_df.reset_index(inplace=True,drop=True)
    #         actionLog_df['date']=actionLog_df['date'].apply(str)
    #         actionLog_df['date']=actionLog_df['date'].str[0:16]
    #         actionLog_df=actionLog_df.reindex(columns=['date','userName','requestType','status','provinceName','requestID','clientIP'])
    #         actionLog_df.to_csv(csvFileAddress,index=False)
    #         return('ResponceOK')
    #     else:return('NoData')
    # except:return('ValueError')
# exportActionLog('Export/log/4e3bff96-3942-4f67-a24b-ce4929eef420.csv','mongodb://localhost:27017/','20250519','20250601','0','23')

def exportActionLog(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,datadict:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        startTime,endTime=datadict['startTime'],datadict['endTime']
        startTime=datetime.strptime(startTime,'%Y%m%d_%H')
        endTime=datetime.strptime(endTime,'%Y%m%d_%H')
        # log_df=pd.DataFrame(list(myclient['NPOUser']['log'].find({'$and':[{'userName':{'$nin':['']}},{'requestType':{'$nin':['ExportLog']}}]},{'_id':False,'requestID':False})))
        log_df=pd.DataFrame(list(myclient['NPOUser']['log'].find({'$and':[{'userName':{'$nin':['mehdi.amirinasab','ghasem.yari','maryam.sohrabi','tehrantest','Tehran']}},{'requestType':{'$nin':['ExportSiteDataLayer','ExportLog']}}]},{'_id':False,'requestID':False})))
        # log_df=pd.DataFrame(list(myclient['NPOUser']['log'].find({'$and':[{'userName':{'$nin':['mehdi.amirinasab','ghasem.yari','maryam.sohrabi','tehrantest']}},{'requestType':{'$nin':['ExportSiteDataLayer','ExportInterferenceLayer','ExportBorderLayer','ExportLog']}}]},{'_id':False,'requestID':False})))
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
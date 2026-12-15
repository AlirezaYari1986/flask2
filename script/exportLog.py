import math,os,time,pymongo,zipfile
import pandas as pd
import numpy as np
from datetime import datetime
from decimal import Decimal


def isDecimal(s):
    try:
        Decimal(s)
        return True
    except:return False
def isInt(s):
    try:
        int(s)
        return True
    except:return False
def to_int(s):
    try:return(int(s))
    except:return(str(s))
def to_float(s):
    try:return(float(s))
    except:return(str(s))
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')

def rnpActionLog(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,datadict:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        startTime,endTime=datadict['startTime'],datadict['endTime']
        startTime=datetime.strptime(startTime,'%Y%m%d_%H')
        endTime=datetime.strptime(endTime,'%Y%m%d_%H')
        log_df=pd.DataFrame(list(myclient['NPOUser']['log'].find({'$and':[{'userName':{'$nin':['mehdi.amirinasab','ghasem.yari']}},{'requestType':{'$nin':['ExportSiteDataLayer','ExportInterferenceLayer','ExportBorderLayer']}}]},{'_id':False,'requestID':False})))
        if log_df.empty:return('NoData')
        log_df['date']=pd.to_datetime(log_df['date'],errors='coerce')
        log_df=log_df.dropna(subset=['date'])
        log_df:pd.DataFrame=log_df[(log_df['date']<startTime)&(log_df['date']>endTime)].copy()
        log_df=log_df.drop_duplicates()
        log_df.reset_index(inplace=True,drop=True)
        if log_df.empty:return('NoData')
        log_df['date']=log_df['date'].dt.strftime('%Y-%m-%d %H:%M:%S')
        log_df=log_df[['date','userName','requestType']].copy()
        log_df.to_csv(fileAddress,index=False,encoding='utf-8-sig')
        return('ResponceOK')
    except:return('ValueError')
# rnpActionLog('Export/Log/test.csv','mongodb://localhost:27017/','tehran',{'startTime':'20251125_12','endTime':'20251120_12'},'requestID')


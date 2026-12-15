from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
from datetime import datetime,timezone
from collections import defaultdict
import pandas as pd
import numpy as np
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

@offload
def dropMongoCmData(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dataFilter['dbName']
        mongodbNameList=myclient.list_database_names()
        # print(mongodbNameList)
        if dbName in mongodbNameList:
            print(dbName)
            myclient.drop_database(dbName)
            if dbName not in myclient.list_database_names():return('ResponceOK','Database deletion completed successfully.')
            else:return('ResponceOK','Database deletion was not successful.')
        else:
            return('ResponceOK','Database not found.')        
    except:return('ValueError','Error')
# for item in ['Ericsson_20251101', 'Ericsson_20251102', 'Ericsson_20251103', 'Ericsson_20251104', 'Ericsson_20251105', 'Ericsson_20251108', 'Ericsson_20251110', 'Ericsson_20251111', 'Ericsson_20251112', 'Ericsson_20251115', 'Ericsson_20251116', 'Ericsson_20251117', 'Ericsson_20251119', 'Ericsson_20251122', 'Ericsson_20251123', 'Ericsson_20251124', 'Ericsson_20251125', 'Ericsson_20251126', 'Ericsson_20251129', 'Ericsson_20251130', 'Huawei_20251101', 'Huawei_20251102', 'Huawei_20251103', 'Huawei_20251104', 'Huawei_20251109', 'Huawei_20251110', 'Huawei_20251112', 'Huawei_20251116', 'Huawei_20251118', 'Huawei_20251119', 'Huawei_20251122', 'Huawei_20251123', 'Huawei_20251125', 'Huawei_20251126', 'Huawei_20251129']:
#     print(dropMongoCmData('mongodb://localhost:27017/',{'dbName':item},'03e6151f-cf95-4999-afaf-be73c8f61440'))
#     # print()
#     time.sleep(2)
# print(dropMongoCmData('mongodb://localhost:27017/',{'dbName':''},'03e6151f-cf95-4999-afaf-be73c8f61440'))
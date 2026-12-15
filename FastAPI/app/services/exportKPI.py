from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
import pandas as pd
import numpy as np
from shapely.geometry import Polygon
import geopandas as gpd
from scipy.spatial import KDTree
from scipy.sparse import csc_matrix,save_npz,load_npz
from decimal import Decimal
from datetime import datetime,timedelta
from urllib.parse import quote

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
def kpiDataExport(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,kpiStartDate,kpiEndDate,kpiStartTime,kpiEndTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('endDate',''),dataFilter.get('startTime',''),dataFilter.get('endTime','')
        print(provinceName,kpiName,aggType,kpiStartDate,kpiEndDate,kpiStartTime,kpiEndTime)
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provincekey=='':return('NoData')
        dataList=[]
        apiUser,apiPass='a.azari','23we45ty'
        url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(quote(kpiName),aggType,provincekey,kpiStartDate,kpiEndDate,kpiStartTime,kpiEndTime)
        res=requests.get(url,auth=(apiUser,apiPass),verify=False)
        # print(res.status_code)
        if res.status_code==200:dataList=dataList+json.loads(res.content)
        print(len(dataList))
        if len(dataList)==0:return('NoData')
        csvFilePath='{}/{}.csv'.format(folderPath,requestID)
        kpiData_df=pd.DataFrame(dataList)
        kpiData_df.to_csv('csvFilePath.csv',index=False)
        # print(kpiData_df)
        kpiData_df.fillna('',inplace=True)
        kpiData_df['TransmitterName']=''
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df=kpiData_df[(kpiData_df['KPI_NAME']==str(kpiName))].copy()
        kpiData_df['CellName']=kpiData_df['NE_NAME']
        kpiData_df['KPIName']=kpiData_df['KPI_NAME']
        kpiData_df['Value']=kpiData_df['VALUE']
        kpiData_df['Date']=kpiData_df['DATE_KEY']
        if aggType=='HOURLY':
            kpiData_df['Hour']=kpiData_df['HOUR_KEY']
            kpiData_df=kpiData_df[['Date','Hour','CellName','KPIName','Value']].copy()
        elif aggType=='DAILY':kpiData_df=kpiData_df[['Date','CellName','KPIName','Value']].copy()
        elif aggType=='BUSYHOUR':kpiData_df=kpiData_df[['Date','CellName','KPIName','Value']].copy()
        kpiData_df=kpiData_df.drop_duplicates()
        kpiData_df.reset_index(inplace=True,drop=True)
        if kpiData_df.empty:return('NoData')
        kpiData_df.to_csv(csvFilePath,index=False)
        return('ResponceOK')
    # except:return('ValueError')

# dataFilter={'provinceName':'tehran','kpiName':'Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Tec':'4G','agg':'daily','Vendor':'Ericsson','startDate':'20261121','startTime':'00','endDate':'20261121','endTime':'00'}
# print(kpiDataExport('Export/KPIData','mongodb://localhost:27017/',dataFilter,'requestID'))

# dataFilter={'provinceName':'tehran','kpiName':'VoLTE_Drop-QCI1(Eric_Ucell)','agg':'DAILY','startDate':'20251130','endDate':'20251130','startTime':'12','endTime':'12'}
# # dataFilter={'provinceName':'tehran','kpiName':'DL_CCE_Allocation_Failure_Rate%25%28Huawei5G_NRCell%29','agg':'HOURLY','startDate':'20251110','endDate':'20251124','startTime':'12','endTime':'12'}
# # dataFilter={'provinceName':'tehran','kpiName':'L_RA_TA_UE_Index0(Hu_Cell)','agg':'daily','startDate':'20251107','endDate':'20251107','startTime':'12','endTime':'12'}
# # print(kpiDataExport('Export/KPIData','mongodb://localhost:27017/',dataFilter,'requestID'))
# dateTime=datetime.strptime('20260901','%Y%m%d')
# final_df=pd.DataFrame()
# while dateTime<datetime.now().replace(hour=0,minute=0,second=0,microsecond=0):
#     # dataFilter={'provinceName':'tehran','kpiName':'VOLTE_TRAFFIC_ERLANG_V1(Hu_Cell)','agg':'DAILY','startDate':dateTime.strftime("%Y%m%d"),'endDate':dateTime.strftime("%Y%m%d"),'startTime':'00','endTime':'00'}
#     # kpiDataExport('amini1','mongodb://localhost:27017/',dataFilter,dateTime.strftime("%Y%m%d"))
#     # time.sleep(5)
#     print(dateTime.strftime("%Y%m%d"))
#     if os.path.exists(f'amini1/{dateTime.strftime("%Y%m%d")}.csv'):
#         df=pd.read_csv(f'amini1/{dateTime.strftime("%Y%m%d")}.csv')
#         final_df=pd.concat([final_df,df])
#     dateTime+=timedelta(days=1)
#     if dateTime.strftime("%Y%m%d")=='20261001':break
# final_df=final_df[['Date','CellName','Value']].copy()
# final_df.to_csv('amini1/202609.csv',index=False,encoding='utf-8-sig')
# # print(dateTime.strftime("%Y%m%d"))

from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import math,os,time,pymongo,zipfile,json,io
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
from calendar import monthrange
from scipy.spatial import KDTree
from scipy.sparse import csc_matrix
import geopandas as gpd
import numpy as np
import pandas as pd
from calendar import monthrange
from decimal import Decimal
from datetime import datetime,timedelta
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
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir,09907616282) for support.'
selectedKpiNameDict={
    'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_':'N_GAP',
    'Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)':'RRC_User',
    'N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)':'Symbol6',
    'N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)':'Symbol13',
    'N_NsaDc_SgNB_Add_Fail_Radio_License':'License',
    'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)':'DL_THR',
    'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)':'UL_THR',
    'Total_Traffic_GB_RLC_Layer':'Total_Pay',
}
def sectorPolygonGenerator(SiteName:str,Lat:float,Long:float,Azimuth:float):
    earthRadius=6371000
    if ((SiteName[2]=='0')|(SiteName[2]=='1')|(SiteName[2]=='2')|(SiteName[2]=='3')|(SiteName[2]=='8')|(SiteName[2]=='9')):ringRadius=100
    elif (SiteName[2]=='4')|(SiteName[2]=='7'):ringRadius=80                   
    elif (str(SiteName)[2]=='5'):ringRadius=60
    elif (str(SiteName)[2]=='6'):ringRadius=60
    else:ringRadius=100
    coordinateList=[]
    coordinateList.append([float(Long),float(Lat)])
    az=float(Azimuth)+20
    for q in range(1,6,1):coordinateList.append([(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(coordinateList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)),(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))])
    coordinateList.append([float(Long),float(Lat)])
    return([coordinateList])
def arasDbRead(mongoDbDataBaseUrl:str='mongodb://localhost:27017/',provinceName:str='Tehran'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        collectionNameList=myclient['ArasData'].list_collection_names()
        arasDate,arasCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('{}ArasData_20'.format(provinceName.title())):
                if arasDate=='':
                    try:arasDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>arasDate:arasDate=int(str(item)[-8:])
                    except:continue
        arasCollectionName='{}ArasData_{}'.format(provinceName.title(),arasDate)
        # print(arasCollectionName)
        # arasCollectionName='TehranArasData_20251222'
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        arasData_df['city_on_country_divisions']=np.where(arasData_df['city_on_country_divisions'].str.strip()=='تهران','City','NonCity')        
        arasData_df.loc[arasData_df['cella_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cella_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['cellb_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cellb_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['cellc_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cellc_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['celld_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'celld_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['celle_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'celle_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['cellf_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cellf_first_antenna_azimuth']='0'
        arasSectorAData_df=arasData_df[['node_code','cella_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorAData_df['SectorName']=arasSectorAData_df['node_code']+'A'
        arasSectorAData_df['AZIMUTH']=arasSectorAData_df['cella_first_antenna_azimuth']
        arasSectorAData_df.loc[arasSectorAData_df['cella_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorAData_df['cella_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorAData_df['AZIMUTH']=arasSectorAData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorAData_df['LATITUDE']=arasSectorAData_df['latitude']
        arasSectorAData_df['LATITUDE']=arasSectorAData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorAData_df['LONGITUDE']=arasSectorAData_df['longitude']
        arasSectorAData_df['LONGITUDE']=arasSectorAData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorAData_df=arasSectorAData_df.drop_duplicates()
        arasSectorAData_df.reset_index(inplace=True,drop=True)
        arasSectorBData_df=arasData_df[['node_code','cellb_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorBData_df['SectorName']=arasSectorBData_df['node_code']+'B'
        arasSectorBData_df['AZIMUTH']=arasSectorBData_df['cellb_first_antenna_azimuth']
        arasSectorBData_df.loc[arasSectorBData_df['cellb_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorBData_df['cellb_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorBData_df['AZIMUTH']=arasSectorBData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorBData_df['LATITUDE']=arasSectorBData_df['latitude']
        arasSectorBData_df['LATITUDE']=arasSectorBData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorBData_df['LONGITUDE']=arasSectorBData_df['longitude']
        arasSectorBData_df['LONGITUDE']=arasSectorBData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorBData_df=arasSectorBData_df.drop_duplicates()
        arasSectorBData_df.reset_index(inplace=True,drop=True)
        arasSectorCData_df=arasData_df[['node_code','cellc_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorCData_df['SectorName']=arasSectorCData_df['node_code']+'C'
        arasSectorCData_df['AZIMUTH']=arasSectorCData_df['cellc_first_antenna_azimuth']
        arasSectorCData_df.loc[arasSectorCData_df['cellc_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorCData_df['cellc_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorCData_df['AZIMUTH']=arasSectorCData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorCData_df['LATITUDE']=arasSectorCData_df['latitude']
        arasSectorCData_df['LATITUDE']=arasSectorCData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorCData_df['LONGITUDE']=arasSectorCData_df['longitude']
        arasSectorCData_df['LONGITUDE']=arasSectorCData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorCData_df=arasSectorCData_df.drop_duplicates()
        arasSectorCData_df.reset_index(inplace=True,drop=True)
        arasSectorDData_df=arasData_df[['node_code','celld_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorDData_df['SectorName']=arasSectorDData_df['node_code']+'D'
        arasSectorDData_df['AZIMUTH']=arasSectorDData_df['celld_first_antenna_azimuth']
        arasSectorDData_df.loc[arasSectorDData_df['celld_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorDData_df['celld_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorDData_df['AZIMUTH']=arasSectorDData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorDData_df['LATITUDE']=arasSectorDData_df['latitude']
        arasSectorDData_df['LATITUDE']=arasSectorDData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorDData_df['LONGITUDE']=arasSectorDData_df['longitude']
        arasSectorDData_df['LONGITUDE']=arasSectorDData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorDData_df=arasSectorDData_df.drop_duplicates()
        arasSectorDData_df.reset_index(inplace=True,drop=True)
        arasSectorEData_df=arasData_df[['node_code','celle_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorEData_df['SectorName']=arasSectorEData_df['node_code']+'C'
        arasSectorEData_df['AZIMUTH']=arasSectorEData_df['celle_first_antenna_azimuth']
        arasSectorEData_df.loc[arasSectorEData_df['celle_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorEData_df['celle_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorEData_df['AZIMUTH']=arasSectorEData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorEData_df['LATITUDE']=arasSectorEData_df['latitude']
        arasSectorEData_df['LATITUDE']=arasSectorEData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorEData_df['LONGITUDE']=arasSectorEData_df['longitude']
        arasSectorEData_df['LONGITUDE']=arasSectorEData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorEData_df=arasSectorEData_df.drop_duplicates()
        arasSectorEData_df.reset_index(inplace=True,drop=True)
        arasSectorFData_df=arasData_df[['node_code','cellf_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorFData_df['SectorName']=arasSectorFData_df['node_code']+'C'
        arasSectorFData_df['AZIMUTH']=arasSectorFData_df['cellf_first_antenna_azimuth']
        arasSectorFData_df.loc[arasSectorFData_df['cellf_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorFData_df['cellf_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorFData_df['AZIMUTH']=arasSectorFData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorFData_df['LATITUDE']=arasSectorFData_df['latitude']
        arasSectorFData_df['LATITUDE']=arasSectorFData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorFData_df['LONGITUDE']=arasSectorFData_df['longitude']
        arasSectorFData_df['LONGITUDE']=arasSectorFData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorFData_df=arasSectorFData_df.drop_duplicates()
        arasSectorFData_df.reset_index(inplace=True,drop=True)
        arasSectorData_df=pd.concat([arasSectorAData_df,arasSectorBData_df,arasSectorCData_df,arasSectorDData_df,arasSectorEData_df,arasSectorFData_df],axis=0)
        arasSectorData_df=pd.merge(arasSectorData_df,arasData_df[['node_code','city_on_country_divisions']],how='inner',on='node_code')
        arasSectorData_df.rename(columns={'city_on_country_divisions':'City'},inplace=True)
        arasSectorData_df=arasSectorData_df[['SectorName','City','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        arasSectorData_df.fillna('',inplace=True)
        arasSectorData_df=arasSectorData_df[(arasSectorData_df['LONGITUDE']!='')&(arasSectorData_df['LATITUDE']!='')&(arasSectorData_df['AZIMUTH']!='')].copy()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        # arasSectorData_df.to_csv('aras.csv',index=False,encoding='utf-8-sig')
        return(arasSectorData_df)
    except:return(pd.DataFrame(columns=['SectorName','City','LONGITUDE','LATITUDE','AZIMUTH']))
# print(arasDbRead())
def masterData(mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        masterDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'RNC':True,'Tac':True,'SectorName':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['siteName','RNC','Tac','SectorName'])
        masterDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('EricssonLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SiteName':True,'RNC':True,'tac':True,'SectorName':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['SiteName','RNC','Tac','SectorName'])
        ericssonMaster_df.rename(columns={'tac':'Tac','SiteName':'siteName'},inplace=True)
        master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df.reset_index(inplace=True,drop=True)
        if not master_df.empty:master_df=master_df.dropna(subset=['Tac'])
        master_df=master_df.drop_duplicates(subset='SectorName',keep='first')
        master_df.reset_index(inplace=True,drop=True)
        return master_df
    except:return(pd.DataFrame(columns=['siteName','RNC','Tac','SectorName']))
# print(masterData())
# def kpiTsExport(dateKey:str,aggtype:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
#     kpi_ts=(datetime.now()-timedelta(hours=3)).replace(minute=0,second=0,microsecond=0)
#     try:
#         myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
#         if dateKey=='lastUpdate':
#             kpi_ts_list=list(map(lambda x:x['kpi_ts'],myclient['kpi_log_data']['ParsKPIDownloader'].find({'agg':aggtype,'kpi_name':'5G_Share'},{'_id':False,'kpi_ts':True}).sort('kpi_ts',-1).limit(100)))
#             if len(kpi_ts_list):kpi_ts=kpi_ts_list[0]
#         else:
#             if aggtype=='Daily':kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),0,0,0)
#             else:kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(dateKey[-2:]),0,0)    
#         return(kpi_ts)
#     except:return(kpi_ts)
# # print(kpiTsExport('lastUpdate','Daily'))
# # print(kpiTsExport('20260723','Daily'))
# # print(kpiTsExport('lastUpdate','Hourly'))
# # print(kpiTsExport('20260723_20','Hourly'))
def kpiTsExport(dateKey:str,aggtype:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    if aggtype=='Hourly':return(datetime(2026,11,22,23,0,0,0))
    if aggtype=='Daily':return(datetime(2026,11,22,0,0,0,0))
    # return(datetime(2026,9,12,23,0,0,0))
def getDbList(start_ts,end_ts):
    result=[]
    y,m=start_ts.year,start_ts.month
    end_y,end_m=end_ts.year,end_ts.month
    while (y < end_y) or (y==end_y and m <= end_m):
        prefix=f'{y}{m:02d}'
        if y==start_ts.year and m==start_ts.month:start_shard=start_ts.day//10
        else:start_shard=0
        if y==end_y and m==end_m:end_shard=end_ts.day//10
        else:end_shard=monthrange(y,m)[1]//10
        for i in range(start_shard,end_shard+1):result.append(f'{prefix}{i}')
        m += 1
        if m > 12:
            m=1
            y += 1
    return result
@offload
def ltePsTrafficLastDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','Daily').title()
        vendor=dataDict.get('vendor','Huawei').title()
        dateKey=dataDict.get('date','lastUpdate')
        if vendor=='Huawei':collectionName='Total_Traffic(GB)(Hu_Cell)_VendorLevel'
        else:collectionName=''
        # elif vendor=='Ericsson':collectionName='Total_Traffic(GB)(Hu_Cell)_VendorLevel'
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(days=10)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardLtePsData_{}_{}'.format(aggtype,item))
        # print(startDateTime,endDateTime)
        # print(kpiDbList)
        pipeline=[{'$match':{'ne_name':vendor,'carrier':float('nan'),'DlBandWidth':float('nan'),'MIMO':float('nan'),'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','layer':'$layer','value':'$value','carrier':'$carrier','DlBandWidth':'$DlBandWidth','MIMO':'$MIMO'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        result=[]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df:pd.DataFrame=df.drop_duplicates(subset=['name','layer','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            df.sort_values(['name','layer','ts'],inplace=True,ascending=True)
            df['value']=pd.to_numeric(df['value'],errors='coerce')
            df['value']=df['value'].round(2)
            df.reset_index(drop=True,inplace=True)
            date_timeList:list=df['ts'].unique().tolist()
            date_timeList.sort(reverse=True)
            # date_timeList=date_timeList[:1]
            if len(date_timeList)>1:
                df['value']=pd.to_numeric(df['value'],errors='coerce')
                ts_pre=date_timeList[1]
                ts_post=date_timeList[0]
                pre_df:pd.DataFrame=df.loc[df['ts']==ts_pre,['layer','value','name']].copy()
                pre_df.reset_index(drop=True,inplace=True)
                pre_df.rename(columns={'value':'pre_value'},inplace=True)
                post_df:pd.DataFrame=df.loc[df['ts']==ts_post,['layer','value','name']].copy()
                post_df.reset_index(drop=True,inplace=True)
                post_df.rename(columns={'value':'post_value'},inplace=True)
                post_df['tarffic_percentage']=(100*post_df['post_value'].div(post_df['post_value'].sum()).replace([np.inf,-np.inf],np.nan)).round(4)
                post_df=pd.merge(post_df,pre_df,how='left',on=['layer','name'])
                post_df['traffic_diff']=(post_df['post_value']-post_df['pre_value']).round(2)
                post_df.rename(columns={'post_value':'value'},inplace=True)
                del post_df['pre_value']
                result=post_df[post_df['layer'].notna()].to_dict('records')
                post_df.rename(columns={'value':'total_traffic'},inplace=True)
                post_df['ts']=ts_post
                result+=post_df[post_df['layer'].isna()][['ts','total_traffic']].to_dict('records')
            elif len(date_timeList)==1:
                ts_post=date_timeList[0]
                post_df:pd.DataFrame=df.loc[df['ts']==ts_post,['layer','value','name']].copy()
                post_df.reset_index(drop=True,inplace=True)
                post_df.rename(columns={'value':'post_value'},inplace=True)
                post_df['tarffic_percentage']=(100*post_df['post_value'].div(post_df['post_value'].sum()).replace([np.inf,-np.inf],np.nan)).round(4)
                post_df['traffic_diff']=np.nan
                post_df.rename(columns={'post_value':'value'},inplace=True)
                result=post_df[post_df['layer'].notna()].to_dict('records')
                post_df.rename(columns={'value':'total_traffic'},inplace=True)
                post_df['ts']=ts_post
                result+=post_df[post_df['layer'].isna()][['ts','total_traffic']].to_dict('records')
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsTrafficLastDataExport2({'agg':'Hourly','vendor':'huawei'}))
@offload
def ltePsThroughputLastDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','Daily').title()
        vendor=dataDict.get('vendor','Huawei').title()
        dateKey=dataDict.get('date','lastUpdate')
        if vendor=='Huawei':collectionName='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)_VendorLevel'
        # elif vendor=='Ericsson':collectionName='Total_Traffic(GB)(Hu_Cell)_VendorLevel'
        else:collectionName=''
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(days=1)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardLtePsData_{}_{}'.format(aggtype,item))
        # print(startDateTime,endDateTime)
        # print(kpiDbList)
        pipeline=[{'$match':{'ne_name':vendor,'carrier':float('nan'),'DlBandWidth':float('nan'),'MIMO':float('nan'),'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','layer':'$layer','value':'$value','carrier':'$carrier','DlBandWidth':'$DlBandWidth','MIMO':'$MIMO'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        result=[]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df:pd.DataFrame=df.drop_duplicates(subset=['name','layer','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            df.sort_values(['name','layer','ts'],inplace=True,ascending=True)
            df.reset_index(drop=True,inplace=True)
            df['value']=pd.to_numeric(df['value'],errors='coerce')
            df['value']=df['value'].round(2)
            date_timeList:list=df['ts'].unique().tolist()
            date_timeList.sort(reverse=True)
            # date_timeList=date_timeList[:1]
            if len(date_timeList)>1:
                ts_pre=date_timeList[1]
                ts_post=date_timeList[0]
                pre_df:pd.DataFrame=df.loc[df['ts']==ts_pre,['layer','value','name']].copy()
                pre_df.reset_index(drop=True,inplace=True)
                pre_df.rename(columns={'value':'pre_value'},inplace=True)
                post_df:pd.DataFrame=df.loc[df['ts']==ts_post,['layer','value','name']].copy()
                post_df.reset_index(drop=True,inplace=True)
                post_df.rename(columns={'value':'post_value'},inplace=True)
                post_df=pd.merge(post_df,pre_df,how='left',on=['layer','name'])
                post_df['Throughput_diff']=(post_df['post_value']-post_df['pre_value']).round(2)
                post_df.rename(columns={'post_value':'value'},inplace=True)
                result=post_df[post_df['layer'].notna()].to_dict('records')
                post_df.rename(columns={'value':'totalThroughput'},inplace=True)
                post_df['ts']=ts_post
                result+=post_df[post_df['layer'].isna()][['ts','totalThroughput']].to_dict('records')
            elif len(date_timeList)==1:
                ts_post=date_timeList[0]
                post_df:pd.DataFrame=df.loc[df['ts']==ts_post,['layer','value','name']].copy()
                post_df.reset_index(drop=True,inplace=True)
                post_df.rename(columns={'value':'post_value'},inplace=True)
                post_df['Throughput_diff']=np.nan
                post_df.rename(columns={'post_value':'value'},inplace=True)
                result=post_df[post_df['layer'].notna()].to_dict('records')
                post_df.rename(columns={'value':'totalThroughput'},inplace=True)
                post_df['ts']=ts_post
                result+=post_df[post_df['layer'].isna()][['ts','totalThroughput']].to_dict('records')
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsThroughputLastDataExport2({'agg':'Hourly','vendor':'huawei'}))
@offload
def ltePsKpiDataGraph(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=dataDict.get('kpiName','Total_Traffic(GB)(Hu_Cell)')
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neInitList=dataDict.get('ne_name',['Huawei'])
        neType:str=dataDict.get('neType','Vendor').upper()
        layer:list=dataDict.get('layer',[float('nan')])
        mimo:list=dataDict.get('MIMO',[float('nan')])
        DlBandWidth:list=dataDict.get('DlBandWidth',[float('nan')])
        carrier:list=dataDict.get('carrier',[float('nan')])
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            collectionName=f'{kpiName}_VendorLevel'
        elif neType=='CITY':
            neList=neInitList
            collectionName=f'{kpiName}_CityLevel'
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_RNCBSCLevel'
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList]
            collectionName=f'{kpiName}_TACLACLevel'
        elif neType=='SECTOR':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_SectorLevel'
        elif neType=='SITE':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_SiteLevel'
        else:
            neList=[]
            collectionName=''
        kpi_ts=kpiTsExport(dateKey,aggtype)
        if aggtype=='Daily':startDateTime=kpi_ts-timedelta(days=30)
        else:startDateTime=kpi_ts-timedelta(days=10)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardLtePsData_{}_{}'.format(aggtype,item))
        pipeline=[{'$match':{'ne_name':{'$in':neList},'layer':{'$in':layer},'MIMO':{'$in':mimo},'DlBandWidth':{'$in':DlBandWidth},'carrier':{'$in':carrier},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','layer':'$layer','value':'$value','carrier':'$carrier','DlBandWidth':'$DlBandWidth','MIMO':'$MIMO'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        result=[]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df:pd.DataFrame=df.drop_duplicates()
            df.reset_index(drop=True,inplace=True)
            df.sort_values(['name','layer','ts','carrier'],inplace=True,ascending=True)
            df.reset_index(drop=True,inplace=True)
            df['value']=pd.to_numeric(df['value'],errors='coerce')
            df['value']=df['value'].round(2)
            df['graphName']=df[['name','layer','carrier','MIMO','DlBandWidth']].apply(lambda row:'_'.join(str(x) for x in row if pd.notna(x)),axis=1)
            df=df[['ts','graphName','value']].copy()
            date_timeList:list=df['ts'].unique().tolist()
            date_timeList.sort(reverse=True)
            result=[{'name':name,'data':group[['ts','value']].to_dict('records')} for name, group in df.groupby('graphName',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City','NonCity'],'agg':'hourly','date':'20260726_02'}))
# print(ltePsKpiDataGraph({'neType':'vendor','ne_name':['huawei'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Total_Traffic(GB)(Hu_Cell)','agg':'hourly'}))
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Total_Traffic(GB)(Hu_Cell)','agg':'hourly'}))
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)','agg':'hourly'}))
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','agg':'hourly'}))
@offload
def ltePsPPMDataGraph(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=dataDict.get('vendor','Huawei').title()
        if vendor=='Huawei': kpiName='4GHPPM'
        elif vendor=='Ericsson':kpiName='4GEPPM'
        else:kpiName=''
        neInitList=dataDict.get('ne_name',['Huawei'])
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neType:str=dataDict.get('neType','Vendor').upper()
        layer:list=dataDict.get('layer',[float('nan')])
        mimo:list=dataDict.get('MIMO',[float('nan')])
        DlBandWidth:list=dataDict.get('DlBandWidth',[float('nan')])
        carrier:list=dataDict.get('carrier',[float('nan')])
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            collectionName=f'{kpiName}_VendorLevel'
        elif neType=='CITY':
            neList=neInitList
            collectionName=f'{kpiName}_CityLevel'
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_RNCBSCLevel'
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList]
            collectionName=f'{kpiName}_TACLACLevel'
        elif neType=='SECTOR':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_SectorLevel'
        elif neType=='SITE':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_SiteLevel'
        else:
            neList=[]
            collectionName=''
        kpi_ts=kpiTsExport(dateKey,aggtype)
        if aggtype=='Daily':startDateTime=kpi_ts-timedelta(days=30)
        else:startDateTime=kpi_ts-timedelta(days=10)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardLtePsData_{}_{}'.format(aggtype,item))
        pipeline=[{'$match':{'ne_name':{'$in':neList},'layer':{'$in':layer},'MIMO':{'$in':mimo},'DlBandWidth':{'$in':DlBandWidth},'carrier':{'$in':carrier},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','layer':'$layer','value':'$value','carrier':'$carrier','DlBandWidth':'$DlBandWidth','MIMO':'$MIMO'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        result=[]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df:pd.DataFrame=df.drop_duplicates()
            df.reset_index(drop=True,inplace=True)
            df.sort_values(['name','layer','ts','carrier'],inplace=True,ascending=True)
            df.reset_index(drop=True,inplace=True)
            df['value']=pd.to_numeric(df['value'],errors='coerce')
            df['value']=df['value'].round(3)
            df['graphName']=df[['name','layer','carrier','MIMO','DlBandWidth']].apply(lambda row:'_'.join(str(x) for x in row if pd.notna(x)),axis=1)
            df=df[['ts','graphName','value']].copy()
            date_timeList:list=df['ts'].unique().tolist()
            date_timeList.sort(reverse=True)
            result=[{'name':name,'data':group[['ts','value']].to_dict('records')} for name, group in df.groupby('graphName',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City','NonCity'],'agg':'hourly','date':'20260726_02'}))
# print(ltePsPPMDataGraph({'neType':'vendor','vendor':'huawei','layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'DlBandWidth':['20M'],'agg':'hourly'}))
# print(ltePsPPMDataGraph({'neType':'vendor','vendor':'huawei','agg':'hourly'}))
# print(ltePsPPMDataGraph({'neType':'City','ne_name':['City','NonCity'],'vendor':'huawei','agg':'hourly'}))
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Total_Traffic(GB)(Hu_Cell)','agg':'hourly'}))
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)','agg':'hourly'}))
# print(ltePsKpiDataGraph({'neType':'City','ne_name':['City'],'layer':['1L','2L'],'carrier':['1','2'],'MIMO':['4T4R'],'kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','agg':'hourly'}))
@offload
def ltePsMimoDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dateKey=dataDict.get('date','lastUpdate')
        vendor:str=dataDict.get('vendor','Huawei').title()
        neInitList=dataDict.get('ne_name',['Huawei'])
        neType:str=dataDict.get('neType','Vendor').upper()
        layer:list=dataDict.get('layer',['1L','2L','3L','4L','5L'])
        DlBandWidth:list=dataDict.get('DlBandWidth',['20M','15M','10M'])
        carrier:list=dataDict.get('carrier',['1','2','3'])
        masterLastDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiLteMasterDB'):
                if masterLastDate=='':
                    try:masterLastDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterLastDate:masterLastDate=int(str(item)[-8:])
                    except:continue
        if dateKey=='lastUpdate':masterDate=masterLastDate
        else:
            # masterLastDT=datetime.strptime(str(masterLastDate),"%Y%m%d")
            dt=datetime.strptime(dateKey,"%Y%m%d")
            masterDate,masterCollectionName='',''
            dateList=[]
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('HuaweiLteMasterDB'):
                    try:
                        if datetime.strptime(str(item)[-8:],"%Y%m%d")<dt:dateList.append(datetime.strptime(str(item)[-8:],"%Y%m%d"))
                    except:continue
            if len(dateList):
                dateList.sort()
                masterDate=dateList[-1]
                masterDate=masterDate.strftime("%Y%m%d")
            else:masterDate=masterLastDate
        masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'DumpLastUpdate':True,'RNC':True,'Tac':True,'LocalCellId':True,'DlBandWidth':True,'TxRxMode':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['DumpLastUpdate','Vendor','siteName','SectorName','CellName','RNC','Tac','LocalCellId','DlBandWidth','MIMO'])
        else:
            huaweiMaster_df['Vendor']='Huawei'
            huaweiMaster_df.rename(columns={'TxRxMode':'MIMO'},inplace=True)
            huaweiMaster_df=huaweiMaster_df.drop_duplicates(subset='CellName',keep='first')
            huaweiMaster_df.reset_index(drop=True,inplace=True)
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('EricssonLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SiteName':True,'SectorName':True,'CellName':True,'DumpLastUpdate':True,'RNC':True,'tac':True,'cellId':True,'dlChannelBandwidth':True,'noOfCrsPorts':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['DumpLastUpdate','Vendor','SiteName','SectorName','CellName','RNC','tac','LocalCellId','DlBandWidth','MIMO'])
        else:
            ericssonMaster_df['Vendor']='Ericsson'
            ericssonMaster_df.rename(columns={'noOfCrsPorts':'MIMO','tac':'Tac','SiteName':'siteName','cellId':'LocalCellId','dlChannelBandwidth':'DlBandWidth'},inplace=True)
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='10000','DlBandWidth']='10M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='15000','DlBandWidth']='15M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='20000','DlBandWidth']='20M'
            ericssonMaster_df['MIMO']=ericssonMaster_df['MIMO']+'T'+ericssonMaster_df['MIMO']+'R'
            ericssonMaster_df=ericssonMaster_df.drop_duplicates(subset='CellName',keep='first')
            ericssonMaster_df.reset_index(drop=True,inplace=True)
        masterRawData_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df:pd.DataFrame=masterRawData_df[(masterRawData_df['Vendor']==vendor)&(masterRawData_df['RNC'].str.endswith('H'))].copy()
        master_df.reset_index(drop=True,inplace=True)
        if master_df.empty:return({})
        master_df['layer']=master_df['CellName'].str[2:4]
        master_df['carrier']=master_df['CellName'].str[-1]
        master_df['layer']=master_df['layer'].str.replace('6L','3L').str.replace('9L','3L')
        master_df['layer']=master_df['layer'].str.replace('8L','2L')
        result={}
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))
            if layer!=[]:mask=mask&(master_df['layer'].isin(layer))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'Vendor':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','MIMO','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['MIMO','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='CITY':
            neList=neInitList
            master_df=pd.merge(master_df,arasDbRead()[['SectorName','City']].copy(),how='left',on='SectorName')
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))&(master_df['City'].isin(neList))
            if layer!=[]:mask=mask&(master_df['layer'].isin(layer))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'City':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','MIMO','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['MIMO','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].isin(neList))
            if layer!=[]:mask=mask&(master_df['layer'].isin(layer))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'RNC':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','MIMO','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['MIMO','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))&(master_df['Tac'].isin(neList))
            if layer!=[]:mask=mask&(master_df['layer'].isin(layer))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'Tac':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','MIMO'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','MIMO','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['MIMO','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsMimoDataExport({},'ukjlhedsfanjh;oi'))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','carrier':['1','2','3']}))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','neType':'RNC','ne_name':['R044H','R054H'],'carrier':['1','2','3']}))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','neType':'TAC','ne_name':['41211','41212','41213','41214','44220','45212','45213'],'carrier':['1','2','3']}))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','neType':'CITY','ne_name':['NonCity'],'carrier':['1','2','3']}))
@offload
def ltePsFreqDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dateKey=dataDict.get('date','lastUpdate')
        vendor:str=dataDict.get('vendor','Huawei').title()
        neInitList=dataDict.get('ne_name',['Huawei'])
        neType:str=dataDict.get('neType','Vendor').upper()
        # layer:list=dataDict.get('layer',['1L','2L','3L','4L','5L'])
        mimo:list=dataDict.get('MIMO',['64T64R','8T8R','4T4R','2T4R','2T2R','1T2R','1T1R'])
        DlBandWidth:list=dataDict.get('DlBandWidth',['20M','15M','10M'])
        carrier:list=dataDict.get('carrier',['1','2','3'])
        masterLastDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiLteMasterDB'):
                if masterLastDate=='':
                    try:masterLastDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterLastDate:masterLastDate=int(str(item)[-8:])
                    except:continue
        if dateKey=='lastUpdate':masterDate=masterLastDate
        else:
            # masterLastDT=datetime.strptime(str(masterLastDate),"%Y%m%d")
            dt=datetime.strptime(dateKey,"%Y%m%d")
            masterDate,masterCollectionName='',''
            dateList=[]
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('HuaweiLteMasterDB'):
                    try:
                        if datetime.strptime(str(item)[-8:],"%Y%m%d")<dt:dateList.append(datetime.strptime(str(item)[-8:],"%Y%m%d"))
                    except:continue
            if len(dateList):
                dateList.sort()
                masterDate=dateList[-1]
                masterDate=masterDate.strftime("%Y%m%d")
            else:masterDate=masterLastDate
        masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'DumpLastUpdate':True,'RNC':True,'Tac':True,'LocalCellId':True,'DlBandWidth':True,'TxRxMode':True,'DlEarfcn':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['DumpLastUpdate','Vendor','siteName','SectorName','CellName','RNC','Tac','LocalCellId','DlBandWidth','MIMO','DlEarfcn'])
        else:
            huaweiMaster_df['Vendor']='Huawei'
            huaweiMaster_df.rename(columns={'TxRxMode':'MIMO'},inplace=True)
            huaweiMaster_df=huaweiMaster_df.drop_duplicates(subset='CellName',keep='first')
            huaweiMaster_df.reset_index(drop=True,inplace=True)
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('EricssonLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SiteName':True,'SectorName':True,'CellName':True,'DumpLastUpdate':True,'RNC':True,'tac':True,'cellId':True,'dlChannelBandwidth':True,'noOfCrsPorts':True,'earfcndl':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['DumpLastUpdate','Vendor','SiteName','SectorName','CellName','RNC','tac','LocalCellId','DlBandWidth','MIMO','earfcndl'])
        else:
            ericssonMaster_df['Vendor']='Ericsson'
            ericssonMaster_df.rename(columns={'noOfCrsPorts':'MIMO','tac':'Tac','SiteName':'siteName','cellId':'LocalCellId','dlChannelBandwidth':'DlBandWidth','earfcndl':'DlEarfcn'},inplace=True)
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='10000','DlBandWidth']='10M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='15000','DlBandWidth']='15M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='20000','DlBandWidth']='20M'
            ericssonMaster_df['MIMO']=ericssonMaster_df['MIMO']+'T'+ericssonMaster_df['MIMO']+'R'
            ericssonMaster_df=ericssonMaster_df.drop_duplicates(subset='CellName',keep='first')
            ericssonMaster_df.reset_index(drop=True,inplace=True)
        masterRawData_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df:pd.DataFrame=masterRawData_df[(masterRawData_df['Vendor']==vendor)&(masterRawData_df['RNC'].str.endswith('H'))].copy()
        master_df.reset_index(drop=True,inplace=True)
        if master_df.empty:return({})
        master_df['layer']=master_df['CellName'].str[2:4]
        master_df['carrier']=master_df['CellName'].str[-1]
        master_df['layer']=master_df['layer'].str.replace('6L','3L').str.replace('9L','3L')
        master_df['layer']=master_df['layer'].str.replace('8L','2L')
        result={}
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'Vendor':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='CITY':
            neList=neInitList
            master_df=pd.merge(master_df,arasDbRead()[['SectorName','City']].copy(),how='left',on='SectorName')
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))&(master_df['City'].isin(neList))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'City':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].isin(neList))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'RNC':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))&(master_df['Tac'].isin(neList))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            if carrier!=[]:mask=mask&(master_df['carrier'].isin(carrier))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'Tac':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','DlEarfcn'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['DlEarfcn','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsMimoDataExport({},'ukjlhedsfanjh;oi'))
# print(ltePsFreqDataExport({'date':'20260916','vendor':'huawei'}))
# print(ltePsFreqDataExport({'date':'20260916','vendor':'huawei','carrier':['1','2','3']}))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','neType':'RNC','ne_name':['R044H','R054H'],'carrier':['1','2','3']}))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','neType':'TAC','ne_name':['41211','41212','41213','41214','44220','45212','45213'],'carrier':['1','2','3']}))
# print(ltePsMimoDataExport({'date':'20260916','vendor':'huawei','neType':'CITY','ne_name':['NonCity'],'carrier':['1','2','3']}))
@offload
def ltePsCellFddTddTypeDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dateKey=dataDict.get('date','lastUpdate')
        vendor:str=dataDict.get('vendor','Huawei').title()
        neInitList=dataDict.get('ne_name',['Huawei'])
        neType:str=dataDict.get('neType','Vendor').upper()
        # layer:list=dataDict.get('layer',['1L','2L','3L','4L','5L'])
        mimo:list=dataDict.get('MIMO',['64T64R','8T8R','4T4R','2T4R','2T2R','1T2R','1T1R'])
        DlBandWidth:list=dataDict.get('DlBandWidth',['20M','15M','10M'])
        masterLastDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiLteMasterDB'):
                if masterLastDate=='':
                    try:masterLastDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterLastDate:masterLastDate=int(str(item)[-8:])
                    except:continue
        if dateKey=='lastUpdate':masterDate=masterLastDate
        else:
            # masterLastDT=datetime.strptime(str(masterLastDate),"%Y%m%d")
            dt=datetime.strptime(dateKey,"%Y%m%d")
            masterDate,masterCollectionName='',''
            dateList=[]
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('HuaweiLteMasterDB'):
                    try:
                        if datetime.strptime(str(item)[-8:],"%Y%m%d")<dt:dateList.append(datetime.strptime(str(item)[-8:],"%Y%m%d"))
                    except:continue
            if len(dateList):
                dateList.sort()
                masterDate=dateList[-1]
                masterDate=masterDate.strftime("%Y%m%d")
            else:masterDate=masterLastDate
        masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'DumpLastUpdate':True,'RNC':True,'Tac':True,'LocalCellId':True,'DlBandWidth':True,'TxRxMode':True,'FddTddInd':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['DumpLastUpdate','Vendor','siteName','SectorName','CellName','RNC','Tac','LocalCellId','DlBandWidth','MIMO','FddTddInd'])
        else:
            huaweiMaster_df['Vendor']='Huawei'
            huaweiMaster_df.rename(columns={'TxRxMode':'MIMO'},inplace=True)
            huaweiMaster_df=huaweiMaster_df.drop_duplicates(subset='CellName',keep='first')
            huaweiMaster_df.reset_index(drop=True,inplace=True)
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('EricssonLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SiteName':True,'SectorName':True,'CellName':True,'DumpLastUpdate':True,'RNC':True,'tac':True,'cellId':True,'dlChannelBandwidth':True,'noOfCrsPorts':True,'TDD/FDD':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['DumpLastUpdate','Vendor','SiteName','SectorName','CellName','RNC','tac','LocalCellId','DlBandWidth','MIMO','FddTddInd'])
        else:
            ericssonMaster_df['Vendor']='Ericsson'
            ericssonMaster_df.rename(columns={'noOfCrsPorts':'MIMO','tac':'Tac','SiteName':'siteName','cellId':'LocalCellId','dlChannelBandwidth':'DlBandWidth','TDD/FDD':'FddTddInd'},inplace=True)
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='10000','DlBandWidth']='10M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='15000','DlBandWidth']='15M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='20000','DlBandWidth']='20M'
            ericssonMaster_df['MIMO']=ericssonMaster_df['MIMO']+'T'+ericssonMaster_df['MIMO']+'R'
            ericssonMaster_df=ericssonMaster_df.drop_duplicates(subset='CellName',keep='first')
            ericssonMaster_df.reset_index(drop=True,inplace=True)
        masterRawData_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df:pd.DataFrame=masterRawData_df[(masterRawData_df['Vendor']==vendor)&(masterRawData_df['RNC'].str.endswith('H'))].copy()
        master_df.reset_index(drop=True,inplace=True)
        if master_df.empty:return({})
        master_df['layer']=master_df['CellName'].str[2:4]
        master_df['carrier']=master_df['CellName'].str[-1]
        master_df['layer']=master_df['layer'].str.replace('6L','3L').str.replace('9L','3L')
        master_df['layer']=master_df['layer'].str.replace('8L','2L')
        result={}
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'Vendor':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='CITY':
            neList=neInitList
            master_df=pd.merge(master_df,arasDbRead()[['SectorName','City']].copy(),how='left',on='SectorName')
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))&(master_df['City'].isin(neList))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'City':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].isin(neList))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'RNC':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList] 
            mask=pd.Series([True]*len(master_df))
            mask=mask&(master_df['Vendor']==vendor)&(master_df['RNC'].str.endswith(vendor[0]))&(master_df['Tac'].isin(neList))
            if mimo!=[]:mask=mask&(master_df['MIMO'].isin(mimo))
            if DlBandWidth!=[]:mask=mask&(master_df['DlBandWidth'].isin(DlBandWidth))
            master_df=master_df[mask].copy()
            master_df.reset_index(drop=True,inplace=True)
            if master_df.empty:return({})
            master_df.rename(columns={'Tac':'ne_name'},inplace=True)
            master_df['CellNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['CellName'].transform('nunique').fillna(0)
            master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
            master_df['SectorNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['SectorName'].transform('nunique').fillna(0)
            master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
            master_df['SiteNameCount']=master_df.groupby(['ne_name','FddTddInd'],dropna=True)['siteName'].transform('nunique').fillna(0)
            master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
            master_df=master_df[['ne_name','FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].copy()
            master_df.sort_values('CellNameCount',inplace=True,ascending=False)
            master_df.drop_duplicates(inplace=True)
            master_df.reset_index(drop=True,inplace=True)
            result=[{'name':name,'data':group[['FddTddInd','CellNameCount','SectorNameCount','SiteNameCount']].to_dict('records')} for name, group in master_df.groupby('ne_name',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsMimoDataExport({},'ukjlhedsfanjh;oi'))
# print(ltePsCellFddTddTypeDataExport({'date':'20260916','vendor':'huawei'}))
# print(ltePsCellFddTddTypeDataExport({'date':'20260916','vendor':'huawei','neType':'RNC','ne_name':['R044H','R054H','R055H','R064H','R065H']}))
# print(ltePsCellFddTddTypeDataExport({'date':'20260916','vendor':'huawei','neType':'TAC','ne_name':['41211','41212','41213','41214','44220','45212','45213']}))
# print(ltePsCellFddTddTypeDataExport({'date':'20260916','vendor':'huawei','neType':'CITY','ne_name':['NonCity']}))
@offload
def ltePsAvailableSiteDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=dataDict.get('kpiName','HuaweiLtePsSiteData')
        kpiKey=dataDict.get('kpiKey','PsSiteData')
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        vendor:str=dataDict.get('vendor','Huawei').title()
        neInitList=dataDict.get('ne_name',['Huawei'])
        neType:str=dataDict.get('neType','Vendor').upper()
        layer:list=dataDict.get('layer',[float('nan')])
        mimo:list=dataDict.get('MIMO',[float('nan')])
        DlBandWidth:list=dataDict.get('DlBandWidth',[float('nan')])
        carrier:list=dataDict.get('carrier',[float('nan')])
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            collectionName=f'{kpiName}_VendorLevel'
        elif neType=='CITY':
            neList=neInitList
            collectionName=f'{kpiName}_CityLevel'
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_RNCBSCLevel'
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList]
            collectionName=f'{kpiName}_TACLACLevel'
        else:
            neList=[]
            collectionName='' 
        data_df=pd.DataFrame(list(myclient[f'DashboardLtePsData_{aggtype}_{dateKey[:-1]}'][collectionName].find({'ts':kpi_ts,'ne_name':{'$in':neList},'layer':{'$in':layer},'carrier':{'$in':carrier},'DlBandWidth':{'$in':DlBandWidth},'MIMO':{'$in':mimo}},{'_id':False,'ne_name':True,'cell_count':True,'sector_count':True,'site_count':True})))
        if data_df.empty:return(404,'Not found data.')
        data_df=data_df.dropna()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return(404,'Not found data.')
        data_df['ts']=kpi_ts
        data_df['ts']=pd.to_datetime(data_df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
        result=[{'name':name,'data':group[['ts','cell_count','sector_count','site_count']].to_dict('records')} for name, group in data_df.groupby('ne_name',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsAvailableSiteDataExport({'agg':'hourly'}))  
# print(ltePsAvailableSiteDataExport({'agg':'hourly','neType':'RNC','ne_name':['R044H','R054H','R064H']}))  
@offload
def ltePsAvailableSiteDataGraph(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=dataDict.get('kpiName','HuaweiLtePsSiteData')
        kpiKey=dataDict.get('kpiKey','PsSiteData')
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        vendor:str=dataDict.get('vendor','Huawei').title()
        neInitList=dataDict.get('ne_name',['Huawei'])
        neType:str=dataDict.get('neType','Vendor').upper()
        layer:list=dataDict.get('layer',[float('nan')])
        mimo:list=dataDict.get('MIMO',[float('nan')])
        DlBandWidth:list=dataDict.get('DlBandWidth',[float('nan')])
        carrier:list=dataDict.get('carrier',[float('nan')])
        kpi_ts=kpiTsExport(dateKey,aggtype)
        if aggtype=='Daily':startDateTime=kpi_ts-timedelta(days=30)
        else:startDateTime=kpi_ts-timedelta(days=10)
        endDateTime=kpi_ts
        kpiDbList=[]
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        if neType=='VENDOR':
            neList=[item.title() for item in neInitList] 
            collectionName=f'{kpiName}_VendorLevel'
        elif neType=='CITY':
            neList=neInitList
            collectionName=f'{kpiName}_CityLevel'
        elif neType=='RNC':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_RNCBSCLevel'
        elif neType=='TAC':
            neList=[item.upper() for item in neInitList]
            collectionName=f'{kpiName}_TACLACLevel'
        else:
            neList=[]
            collectionName='' 
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardLtePsData_{}_{}'.format(aggtype,item))
        pipeline=[{'$match':{'ne_name':{'$in':neList},'layer':{'$in':layer},'MIMO':{'$in':mimo},'DlBandWidth':{'$in':DlBandWidth},'carrier':{'$in':carrier},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','cell_count':'$cell_count','sector_count':'$sector_count','site_count':'$site_count','layer':'$layer','value':'$value','carrier':'$carrier','DlBandWidth':'$DlBandWidth','MIMO':'$MIMO'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        result=[]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df:pd.DataFrame=df.drop_duplicates()
            df.reset_index(drop=True,inplace=True)
            df.sort_values(['name','layer','ts','carrier'],inplace=True,ascending=True)
            df.reset_index(drop=True,inplace=True)
            df['cell_count']=pd.to_numeric(df['cell_count'],errors='coerce').round(0)
            df['sector_count']=pd.to_numeric(df['sector_count'],errors='coerce').round(0)
            df['site_count']=pd.to_numeric(df['site_count'],errors='coerce').round(0)
            df['graphName']=df[['name','layer','carrier','MIMO','DlBandWidth']].apply(lambda row:'_'.join(str(x) for x in row if pd.notna(x)),axis=1)
            df=df[['ts','graphName','site_count','sector_count','cell_count']].copy()
            date_timeList:list=df['ts'].unique().tolist()
            date_timeList.sort(reverse=True)
            result=[{'name':name,'data':group[['ts','site_count','sector_count','cell_count']].to_dict('records')} for name, group in df.groupby('graphName',sort=False)]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsAvailableSiteDataExport({'agg':'hourly'}))  
# print(ltePsAvailableSiteDataGraph({'agg':'hourly','neType':'RNC','ne_name':['R044H','R054H','R064H'],'layer':['1L','2L'],'carrier':['1','2']})) 
@offload
def ltePsTopSectorDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','Daily').title()
        vendor=dataDict.get('vendor','Huawei').title()
        kpiName=dataDict.get('kpiName','T')
        kpiKey=dataDict.get('kpiKey','')
        tableType=dataDict.get('tableType','top')
        dateKey=dataDict.get('date','lastUpdate')
        dateLevel=dataDict.get('dateLevel','Sector')
        sortType=dataDict.get('sortType','CHValue')
        collectionName=f'{kpiName}_{dateLevel.title()}Level'
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(hours=10)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardLtePsData_{}_{}'.format(aggtype,item))
        pipeline=[{'$match':{'layer':float('nan'),'carrier':float('nan'),'DlBandWidth':float('nan'),'MIMO':float('nan'),'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','layer':'$layer','value':'$value','carrier':'$carrier','DlBandWidth':'$DlBandWidth','MIMO':'$MIMO'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        result=[]
        if kpiName in ['Total_Traffic(GB)(Hu_Cell)','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)','DL_Traffic(GB)(HUAWEI_CELL_4G)','UL_Traffic(GB)(HUAWEI_CELL_4G)','Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)']:
            if all_docs:
                df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
                df=df.rename(columns={'_id':'name'})
                df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                df=df[['ts','name','value']].copy()
                df=df.drop_duplicates(subset=['name','ts'],keep='first')
                df.reset_index(drop=True,inplace=True)
                df.sort_values(['name','ts'],inplace=True,ascending=True)
                df.reset_index(drop=True,inplace=True)
                df['ts']=pd.to_datetime(df['ts'])
                ts_list=df['ts'].unique().tolist()
                ts_list=sorted(ts_list)
                # ts_list=[ts_list[-1]]
                last_data_ts=[]
                if len(ts_list)>1:
                    if aggtype=='Daily':
                        last_data_ts=sorted(df['ts'].dt.normalize().unique())[-2:]
                        pre_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_data_ts[0]]
                        pre_df.reset_index(drop=True,inplace=True)
                        post_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_data_ts[1]]
                        post_df.reset_index(drop=True,inplace=True)
                    else:
                        last_data_ts=sorted(df['ts'].unique())[-2:]
                        pre_df:pd.DataFrame=df[df['ts']==last_data_ts[0]]
                        pre_df.reset_index(drop=True,inplace=True)
                        post_df:pd.DataFrame=df[df['ts']==last_data_ts[1]]
                        post_df.reset_index(drop=True,inplace=True)
                    compare_df=pd.merge(post_df,pre_df,on='name',suffixes=('_post','_pre'))
                    compare_df['ch_value']=compare_df['value_post']-compare_df['value_pre']
                    compare_df['ch_value']=compare_df['ch_value'].round(2)
                    compare_df=compare_df.dropna(subset=['ch_value'])
                    if sortType=='CHValue':compare_df.sort_values('ch_value',inplace=True,ascending=False)
                    else:compare_df.sort_values('value_post',inplace=True,ascending=False)
                    # compare_df.sort_values('ch_value',inplace=True,ascending=False)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    topSector_df=compare_df.head(100).copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    if sortType=='CHValue':compare_df.sort_values('ch_value',inplace=True,ascending=True)
                    else:compare_df.sort_values('value_post',inplace=True,ascending=True)
                    # compare_df.sort_values('ch_value',inplace=True,ascending=True)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    worstSector_df=compare_df.head(100).copy()
                    worstSector_df.reset_index(drop=True,inplace=True)
                    
                    if sortType=='CHValue':topSector_df=topSector_df[topSector_df['ch_value']!=0].copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    if sortType=='CHValue':worstSector_df=worstSector_df[worstSector_df['ch_value']!=0].copy()
                    worstSector_df.reset_index(drop=True,inplace=True)
                    if tableType=='worst':result=worstSector_df.to_dict(orient='records')
                    elif tableType=='top':result=topSector_df.to_dict(orient='records')
                elif len(ts_list)==1:
                    if aggtype=='Daily':
                        last_data_ts=sorted(df['ts'].dt.normalize().unique())[-1:]
                        pre_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_data_ts[0]]
                        pre_df.reset_index(drop=True,inplace=True)
                        ts_pre=last_data_ts[0]-timedelta(days=1)
                    else:
                        last_data_ts=sorted(df['ts'].unique())[-1:]
                        pre_df:pd.DataFrame=df[df['ts']==last_data_ts[0]]
                        pre_df.reset_index(drop=True,inplace=True)
                        ts_pre=last_data_ts[0]-timedelta(hours=1)
                    compare_df=pre_df.copy()
                    compare_df.rename(columns={'ts':'ts_post','value':'value_post'},inplace=True)
                    compare_df['ts_pre']=ts_pre
                    compare_df['value_pre']=''
                    compare_df['ch_value']=''
                    compare_df=compare_df.dropna(subset=['value_post'])
                    compare_df.sort_values('value_post',inplace=True,ascending=False)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    topSector_df=compare_df.head(100).copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    compare_df.sort_values('value_post',inplace=True,ascending=True)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    # compare_df=compare_df[compare_df['value_post']!=0].copy()
                    compare_df.reset_index(drop=True,inplace=True)
                    worstSector_df=compare_df.head(100).copy()
                    worstSector_df.reset_index(drop=True,inplace=True)
                    if tableType=='worst':result=worstSector_df.to_dict(orient='records')
                    elif tableType=='top':result=topSector_df.to_dict(orient='records')
                else:return(404,[])
        return(200,result)
    except:return(500,serverErrorMsg)
# kpi_namesss='Total_Traffic(GB)(Hu_Cell)'
# kpi_namesss='Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)'
# kpi_namesss='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)'
# (ltePsTopSectorDataExport({'vendor':'huawei','kpiName':kpi_namesss,'kpiKey':'License','agg':'hourly','tableType':'top','dateLevel':'sector','sortType':'CHValue'}))

@offload
def ltePsSiteKmlJsonCreate(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=dataDict.get('vendor','Huawei').title()
        os.makedirs(folderPath,exist_ok=True)
        fileName=f'SiteLayer.json'
        data_df=masterData()
        if vendor=='Huawei':
            data_df=data_df[(data_df['RNC'].str.startswith('R'))&(data_df['RNC'].str.endswith('H'))].copy()
            data_df.drop_duplicates(subset='siteName',keep='first',inplace=True)
            data_df.reset_index(drop=True,inplace=True)
        elif vendor=='Ericsson':
            data_df=data_df[(data_df['RNC'].str.startswith('R'))&(data_df['RNC'].str.endswith('E'))].copy()
            data_df.drop_duplicates(subset='siteName',keep='first',inplace=True)
            data_df.reset_index(drop=True,inplace=True)
        else:data_df=pd.DataFrame(columns=['siteName','SectorName'])
        data_df=data_df[['siteName','SectorName']].copy()
        if data_df.empty:return(404,'Not found data.')
        aras_df=arasDbRead()
        data_df=pd.merge(data_df,aras_df,how='left',on='SectorName')
        data_df=data_df[['siteName','LATITUDE','LONGITUDE']]
        data_df.drop_duplicates(subset='siteName',keep='first',inplace=True)
        data_df.reset_index(inplace=True,drop=True)
        data_df['fill']="#ff00ff"
        dataDict=data_df.to_dict(orient='records')
        sectorNameList=[]
        featuresDictList=[]
        for element in dataDict:
            if element['siteName'] in sectorNameList:continue
            featuresDict={
                'type':'Feature',
                'properties':{
                    'siteName':element['siteName'],
                    'fill':element['fill']
                },
                'geometry':{
                    'type':'Point',
                    'coordinates':[element['LONGITUDE'],element['LATITUDE']]
                }
            }
            featuresDictList.append(featuresDict)
        with open(f'{folderPath}/{fileName}','w') as outfile:json.dump({
            'type':'FeatureCollection',
            'fileName':fileName.replace('.json',''),
            'features':featuresDictList
            },outfile)
        return(200,fileName)
    except:return(500,serverErrorMsg)
# print(ltePsSiteKmlJsonCreate('Export/Dashboard/4GPS/Layer',{'vendor':'huawei'}))
@offload
def ltePsTrafficKmlJsonCreate(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        kpiName=dataDict.get('kpiName','Total_Traffic(GB)(Hu_Cell)')
        kpiKey=dataDict.get('kpiKey','Total_Traffic')
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        layer:list=dataDict.get('layer',float('nan'))
        carrier:list=dataDict.get('carrier',float('nan'))

        layerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        if kpiName=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)':layerThresholdList=[[5,-np.inf],[7,5],[10,7],[12,10],[15,12],[np.inf,15]]
        elif kpiName=='Total_Traffic(GB)(Hu_Cell)':layerThresholdList=[[np.inf,65],[65,55],[55,40],[40,27],[27,15],[15,-np.inf]]
        elif kpiName=='Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)':layerThresholdList=[[90,-np.inf],[98,90],[98.5,98],[99,98.5],[99.5,99],[np.inf,99.5]]

        aras_df=arasDbRead()
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'{kpiKey}_KmlLayer_{dateKey}_{timeKey}.json'
        # if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardLtePsData_{aggtype}_{dateKey[:-1]}'][f'{kpiName}_SectorLevel'].find({'ts':kpi_ts,'layer':layer,'carrier':carrier,'DlBandWidth':float('nan'),'MIMO':float('nan')},{'_id':False,'ne_name':True,'value':True})))
        if data_df.empty:return(404,'Not found data.')
        data_df=data_df.dropna()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return(404,'Not found data.')
        data_df=pd.merge(data_df,aras_df,how='left',left_on='ne_name',right_on='SectorName')
        data_df.drop_duplicates(subset='ne_name',keep='first',inplace=True)
        data_df.reset_index(inplace=True,drop=True)
        data_df['LATITUDE']=pd.to_numeric(data_df['LATITUDE'],errors='coerce')
        data_df['LONGITUDE']=pd.to_numeric(data_df['LONGITUDE'],errors='coerce')
        data_df['AZIMUTH']=pd.to_numeric(data_df['AZIMUTH'],errors='coerce')
        data_df=data_df[(data_df['LATITUDE'].notna())&(data_df['LONGITUDE'].notna())&(data_df['AZIMUTH'].notna())].copy()
        data_df.reset_index(inplace=True,drop=True)
        data_df['fill']='#ffffff'
        for i in range(len(layerColorList)):data_df.loc[((data_df['value']<=layerThresholdList[i][0])&(data_df['value']>layerThresholdList[i][1])),'fill']=layerColorList[i]
        temp_df=data_df[['ne_name','AZIMUTH']].copy()
        temp_df['siteName']=temp_df['ne_name'].str[:-1]
        specificSiteList:list[str]=temp_df.loc[(temp_df['siteName'].str[2]=='5')|(temp_df['siteName'].str[2]=='6'),'siteName'].unique().tolist()
        for siteName in specificSiteList:
            lenSector=len(temp_df.loc[temp_df['siteName']==siteName,'ne_name'].unique().tolist())
            temp_df.loc[((temp_df['siteName']==siteName)&(temp_df['ne_name'].str[-1]=='A')),'AZIMUTH']=0*(360/lenSector)
            temp_df.loc[((temp_df['siteName']==siteName)&(temp_df['ne_name'].str[-1]=='B')),'AZIMUTH']=1*(360/lenSector)
            temp_df.loc[((temp_df['siteName']==siteName)&(temp_df['ne_name'].str[-1]=='C')),'AZIMUTH']=2*(360/lenSector)
            temp_df.loc[((temp_df['siteName']==siteName)&(temp_df['ne_name'].str[-1]=='D')),'AZIMUTH']=3*(360/lenSector)
            temp_df.loc[((temp_df['siteName']==siteName)&(temp_df['ne_name'].str[-1]=='E')),'AZIMUTH']=4*(360/lenSector)
            temp_df.loc[((temp_df['siteName']==siteName)&(temp_df['ne_name'].str[-1]=='F')),'AZIMUTH']=5*(360/lenSector)
        if len(specificSiteList):data_df=pd.merge(data_df[['ne_name','value','SectorName','City','LONGITUDE','LATITUDE','fill']].copy(),temp_df[['ne_name','AZIMUTH']].copy(),how='left',on='ne_name')
        dataDict=data_df.to_dict(orient='records')
        sectorNameList=[]
        featuresDictList=[]
        for element in dataDict:
            if element['ne_name'] in sectorNameList:continue
            featuresDict={
                'type':'Feature',
                'properties':{
                    'SectorName':element['ne_name'],
                    'value':element['value'],
                    'fill':element['fill']
                },
                'geometry':{
                    'type':'Polygon',
                    'coordinates':sectorPolygonGenerator(element['ne_name'],element['LATITUDE'],element['LONGITUDE'],element['AZIMUTH'])
                }
            }
            featuresDictList.append(featuresDict)
        with open(f'{folderPath}/{fileName}','w') as outfile:json.dump({
            'type':'FeatureCollection',
            'fileName':fileName.replace('.json',''),
            'features':featuresDictList
            },outfile,indent=4)
        return(200,fileName)
    except:return(500,serverErrorMsg)
# print(ltePsTrafficKmlJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','kpiKey':'DL_THR','agg':'hourly'}))
# print(ltePsTrafficKmlJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Total_Traffic(GB)(Hu_Cell)','kpiKey':'Total_Traffic','agg':'hourly'}))
# print(ltePsTrafficKmlJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)','kpiKey':'Cell_Availability','agg':'hourly'}))
# print(ltePsTrafficKmlJsonCreate('Export/Dashboard/4GPS/Layer',{'serviceName':'kmlLayer','provinceName':'tehran','agg':'daily','kpiKey':'4G_traffic','kpiName':'Total_Traffic(GB)(Hu_Cell)','date':'20261121','vendor':'huawei'}))
@offload
def ltePsTrafficHeatmapJsonCreate(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    # try:
        print(dataDict)
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        kpiName=dataDict.get('kpiName','Total_Traffic(GB)(Hu_Cell)')
        kpiKey=dataDict.get('kpiKey','Total_Traffic')
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        layer=dataDict.get('layer',float('nan'))
        carrier=dataDict.get('carrier',float('nan'))
        # carrier=float('nan')
        # layer='5L'
        layerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        if kpiName=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)':layerThresholdList=[[5,-np.inf],[7,5],[10,7],[12,10],[15,12],[np.inf,15]]
        elif kpiName=='Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)':layerThresholdList=[[90,-np.inf],[98,90],[98.5,98],[99,98.5],[99.5,99],[np.inf,99.5]]
        elif kpiName=='Total_Traffic(GB)(Hu_Cell)':
            if aggtype=='Hourly':
                if pd.isna(layer):layerThresholdList=[[np.inf,65],[65,55],[55,40],[40,27],[27,15],[15,-np.inf]]
                elif pd.isna(carrier):layerThresholdList=[[np.inf,23],[23,19],[19,14],[14,10],[10,5],[5,-np.inf]]
                # elif pd.isna(carrier):layerThresholdList=[[np.inf,25],[25,20],[20,15],[15,10],[10,5],[5,-np.inf]]
                # elif pd.isna(carrier):layerThresholdList=[[np.inf,15],[15,12],[12,9],[9,5],[5,3],[3,-np.inf]]
                else:layerThresholdList=[[np.inf,6.5],[6.5,5.5],[5.5,4],[4,2.7],[2.7,1.5],[1.5,-np.inf]]
            else:layerThresholdList=[[np.inf,1000],[1000,800],[800,550],[550,350],[350,150],[150,-np.inf]]
                
                # if pd.isna(layer):layerThresholdList=[[np.inf,1000],[1000,800],[800,550],[550,350],[350,150],[150,-np.inf]]
                # elif pd.isna(carrier):layerThresholdList=[[np.inf,13],[13,11],[11,8],[8,5.4],[5.4,3],[3,-np.inf]]
                # # elif pd.isna(carrier):layerThresholdList=[[np.inf,15],[15,12],[12,9],[9,5],[5,3],[3,-np.inf]]
                # else:layerThresholdList=[[np.inf,6.5],[6.5,5.5],[5.5,4],[4,2.7],[2.7,1.5],[1.5,-np.inf]]
        else:layerThresholdList=[]
        # print(layerThresholdList)
        # return(1)
        aras_df=arasDbRead()
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'{kpiKey}_HeatmapLayer_{dateKey}_{timeKey}.json'
        # if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardLtePsData_{aggtype}_{dateKey[:-1]}'][f'{kpiName}_SectorLevel'].find({'ts':kpi_ts,'layer':layer,'carrier':carrier,'DlBandWidth':float('nan'),'MIMO':float('nan')},{'_id':False,'ne_name':True,'value':True})))
        if data_df.empty:return(404,'Not found data.')
        data_df=data_df.dropna()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return(404,'Not found data.')
        angularDistance,earthRadius,oneKm,pixelSize,searchArea=50*1.E-3,6371,1/111194.9*1.E3,1.5E-3,1.5
        def calculate_bounds(newLat,newLon,searchArea):
            bounds=[]
            for i,value in enumerate([newLat.min(),newLat.max(),newLon.min(),newLon.max()]):
                if i%2==0:bounds.append(value-oneKm*searchArea)
                else:bounds.append(value+oneKm*searchArea)
            return bounds
        def create_grid(newLat,newLon):
            Yleft,Yright,Xleft,Xright=calculate_bounds(newLat,newLon,searchArea)
            xi,yi=np.meshgrid(np.arange(Xleft,Xright,pixelSize),np.arange(Yleft,Yright,pixelSize))
            return xi.reshape(-1),yi.reshape(-1)
        aras_df=arasDbRead()
        data_df=pd.merge(data_df,aras_df,how='left',left_on='ne_name',right_on='SectorName')
        data_df.drop_duplicates(subset='ne_name',keep='first',inplace=True)
        data_df.reset_index(inplace=True,drop=True)
        data_df['LATITUDE']=pd.to_numeric(data_df['LATITUDE'],errors='coerce')
        data_df['LONGITUDE']=pd.to_numeric(data_df['LONGITUDE'],errors='coerce')
        data_df['AZIMUTH']=pd.to_numeric(data_df['AZIMUTH'],errors='coerce')
        data_df=data_df[(data_df['LATITUDE'].notna())&(data_df['LONGITUDE'].notna())&(data_df['AZIMUTH'].notna())].copy()
        data_df.reset_index(inplace=True,drop=True)
        initLat=np.deg2rad(data_df['LATITUDE'])
        initLon=np.deg2rad(data_df['LONGITUDE'])
        azimuth=np.deg2rad(data_df['AZIMUTH'].astype(float).astype(int))
        kpi=data_df['value'].astype(float)
        newLat=np.rad2deg(np.arcsin(np.sin(initLat)*np.cos(angularDistance/earthRadius)+np.cos(initLat)*np.sin(angularDistance/earthRadius)*np.cos(azimuth)))
        newLon=np.rad2deg(initLon+np.arctan((np.sin(azimuth)*np.sin(angularDistance/earthRadius)*np.cos(initLat))/(np.cos(angularDistance/earthRadius)- np.sin(initLat)*np.sin(np.deg2rad(newLat)))))
        xi,yi=create_grid(newLat,newLon)
        KD_Tree_Grid=KDTree(np.vstack((xi,yi)).T)
        KD_Tree_Ant=KDTree(np.vstack((newLon,newLat)).T)
        distance=oneKm*searchArea
        Distance_Matrix=KD_Tree_Grid.sparse_distance_matrix(KD_Tree_Ant,distance)
        Distance_Boolean=Distance_Matrix.astype(np.bool8)
        row,column=Distance_Boolean.nonzero()
        clip_distance=distance-pixelSize
        Index_clip=KD_Tree_Grid.sparse_distance_matrix(KD_Tree_Ant,clip_distance).sum(axis=1).flatten().astype(np.bool_).A[0]
        Sparce_First =csc_matrix((kpi[column]/Distance_Matrix.power(2)[Distance_Boolean].A[0],(row,column)),shape=Distance_Matrix.shape).sum(axis=1).flatten()
        Sparce_Second=csc_matrix((1/Distance_Matrix.power(2)[Distance_Boolean].A[0],(row,column)),shape=Distance_Matrix.shape).sum(axis=1).flatten()
        iResults=(Sparce_First/Sparce_Second)
        Results=iResults.A[0][Index_clip]
        featuresList=[]
        for val,lon,lat in zip(Results,xi[Index_clip],yi[Index_clip]):featuresList.append({'type':'Feature','properties':{'pointValue':float(val)},'geometry':{'type':'Point','coordinates':[float(lon),float(lat)]}})
        geoJsonData_gdf=gpd.GeoDataFrame.from_features(featuresList)
        geoJsonData_gdf['pointValue']=geoJsonData_gdf['pointValue'].round(3)
        # geoJsonData_gdf['marker-color']='#ffffff'
        # for i in range(len(layerThresholdList)):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<=layerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>layerThresholdList[i][1])),'marker-color']=layerColorList[i]
        # geoJsonData_gdf=geoJsonData_gdf[['geometry','marker-color']].copy()
        geoJsonData_gdf['color']='#ffffff'
        for i in range(len(layerThresholdList)):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<=layerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>layerThresholdList[i][1])),'color']=layerColorList[i]
        geoJsonData_gdf=geoJsonData_gdf[['geometry','color']].copy()
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileName.replace('.json','')
        with open(f'{folderPath}/{fileName}','w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        return(200,fileName)
    # except:return(500,serverErrorMsg)
# print(ltePsTrafficHeatmapJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','kpiKey':'DL_THR','agg':'hourly'}))
# print(ltePsTrafficHeatmapJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Total_Traffic(GB)(Hu_Cell)','kpiKey':'Total_Traffic','agg':'hourly'}))
# print(ltePsTrafficHeatmapJsonCreate('Export/Dashboard/4GPS/Layer',{'serviceName': 'heatmapLayer', 'provinceName': 'tehran', 'agg': 'daily', 'kpiKey': '4G_traffic', 'kpiName': 'Total_Traffic(GB)(Hu_Cell)', 'date': '20261123', 'vendor': 'huawei'}))
# print(ltePsTrafficHeatmapJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Total_Traffic(GB)(Hu_Cell)','kpiKey':'Total_Traffic','layer':'5L','agg':'hourly'}))
# print(ltePsTrafficHeatmapJsonCreate('Export/Dashboard/4GPS/Layer',{'kpiName':'Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)','kpiKey':'Cell_Availability','agg':'hourly'}))
@offload
def ltePsLegendDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        kpiName=dataDict.get('kpiName','')
        aggtype=dataDict.get('agg','Daily').title()
        layerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        layerThresholdList=[]
        if kpiName=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)':layerThresholdList=[[5,-np.inf],[7,5],[10,7],[12,10],[15,12],[np.inf,15]]
        elif kpiName=='Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)':layerThresholdList=[[90,-np.inf],[98,90],[98.5,98],[99,98.5],[99.5,99],[np.inf,99.5]]
        elif kpiName=='Total_Traffic(GB)(Hu_Cell)':layerThresholdList=[[np.inf,65],[65,55],[55,40],[40,27],[27,15],[15,-np.inf]]
        layerThresholdList=[[None if np.isinf(x) else x for x in row] for row in layerThresholdList]
        mainReturnList=[]
        for i in range(0,len(layerColorList),1):
            tempDict={'colorCode':layerColorList[i],'thrRange':layerThresholdList[i]}
            mainReturnList.append(tempDict)
        return(200,mainReturnList)
    except:return(500,serverErrorMsg)
# print(ltePsLegendDataExport({"kpiName":"Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)","agg":"hourly"}))
@offload
def ltePsNeNameListExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        neType:str=dataDict.get('neType','Vendor').upper()
        master_df=masterData()
        if neType=='CITY':result=['City','NonCity']
        elif neType=='VENDOR':result=['Huawei']
        elif neType=='RNC':result=master_df.loc[(master_df['RNC'].str.startswith('R',na=False))&(master_df['RNC'].str.endswith('H',na=False)),'RNC'].unique().tolist()
        elif neType=='TAC':result=master_df.loc[(master_df['RNC'].str.startswith('R',na=False))&(master_df['RNC'].str.endswith('H',na=False)),'Tac'].unique().tolist()
        else:result=[]
        result.sort()
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsNeNameListExport({'neType':'TAC'}))
@offload
def ltePsMiMoListExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=dataDict.get('vendor','Huawei').title()
        masterDate,masterCollectionName='',''
        dbList=myclient['TH_MasterDB'].list_collection_names()
        dbList.sort()
        for item in dbList:
            if item.startswith('HuaweiLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'RNC':True,'DlBandWidth':True,'TxRxMode':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['RNC','DlBandWidth','MIMO'])
        else:
            huaweiMaster_df.rename(columns={'TxRxMode':'MIMO'},inplace=True)
            huaweiMaster_df=huaweiMaster_df.drop_duplicates()
            huaweiMaster_df.reset_index(drop=True,inplace=True)
        for item in dbList:
            if item.startswith('EricssonLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'RNC':True,'dlChannelBandwidth':True,'noOfCrsPorts':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['RNC','DlBandWidth','MIMO'])
        else:
            ericssonMaster_df.rename(columns={'noOfCrsPorts':'MIMO','dlChannelBandwidth':'DlBandWidth'},inplace=True)
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='10000','DlBandWidth']='10M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='15000','DlBandWidth']='15M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='20000','DlBandWidth']='20M'
            ericssonMaster_df['MIMO']=ericssonMaster_df['MIMO']+'T'+ericssonMaster_df['MIMO']+'R'
            ericssonMaster_df=ericssonMaster_df.drop_duplicates()
            ericssonMaster_df.reset_index(drop=True,inplace=True)
        master_df=pd.concat([huaweiMaster_df,ericssonMaster_df])
        master_df=master_df.drop_duplicates()
        master_df.reset_index(drop=True,inplace=True)
        result:list=master_df.loc[(master_df['RNC'].str.startswith('R',na=False))&(master_df['RNC'].str.endswith(vendor[0],na=False)),'MIMO'].unique().tolist()
        result.sort(reverse=True)
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsMiMoListExport({}))
@offload
def ltePsDlBandWidthListExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=dataDict.get('vendor','Huawei').title()
        masterDate,masterCollectionName='',''
        dbList=myclient['TH_MasterDB'].list_collection_names()
        dbList.sort()
        for item in dbList:
            if item.startswith('HuaweiLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'RNC':True,'DlBandWidth':True,'TxRxMode':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['RNC','DlBandWidth','MIMO'])
        else:
            huaweiMaster_df.rename(columns={'TxRxMode':'MIMO'},inplace=True)
            huaweiMaster_df=huaweiMaster_df.drop_duplicates()
            huaweiMaster_df.reset_index(drop=True,inplace=True)
        for item in dbList:
            if item.startswith('EricssonLteMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'RNC':True,'dlChannelBandwidth':True,'noOfCrsPorts':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['RNC','DlBandWidth','MIMO'])
        else:
            ericssonMaster_df.rename(columns={'noOfCrsPorts':'MIMO','dlChannelBandwidth':'DlBandWidth'},inplace=True)
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='10000','DlBandWidth']='10M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='15000','DlBandWidth']='15M'
            ericssonMaster_df.loc[ericssonMaster_df['DlBandWidth']=='20000','DlBandWidth']='20M'
            ericssonMaster_df['MIMO']=ericssonMaster_df['MIMO']+'T'+ericssonMaster_df['MIMO']+'R'
            ericssonMaster_df=ericssonMaster_df.drop_duplicates()
            ericssonMaster_df.reset_index(drop=True,inplace=True)
        master_df=pd.concat([huaweiMaster_df,ericssonMaster_df])
        master_df=master_df.drop_duplicates()
        master_df.reset_index(drop=True,inplace=True)
        result:list=master_df.loc[(master_df['RNC'].str.startswith('R',na=False))&(master_df['RNC'].str.endswith(vendor[0],na=False)),'DlBandWidth'].unique().tolist()
        result.sort(reverse=True)
        return(200,result)
    except:return(500,serverErrorMsg)
# print(ltePsDlBandWidthListExport({}))
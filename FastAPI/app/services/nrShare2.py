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
            if item.startswith('HuaweiNrMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='HuaweiNrMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'RNC':True,'Tac':True,'SectorName':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['siteName','RNC','Tac','SectorName'])
        masterDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('EricssonNrMasterDB'):
                if masterDate=='':
                    try:masterDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                    except:continue
        masterCollectionName='EricssonNrMasterDB-{}'.format(masterDate)
        ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SiteName':True,'RNC':True,'nRTAC':True,'SectorName':True})))
        if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['SiteName','RNC','Tac','SectorName'])
        ericssonMaster_df.rename(columns={'nRTAC':'Tac','SiteName':'siteName'},inplace=True)
        master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df.reset_index(inplace=True,drop=True)
        if not master_df.empty:master_df=master_df.dropna(subset=['Tac'])
        master_df=master_df.drop_duplicates(subset='SectorName',keep='first')
        master_df.reset_index(inplace=True,drop=True)
        return master_df
    except:return(pd.DataFrame(columns=['siteName','RNC','Tac','SectorName']))
# print(masterData())
# def kpiTsExport(dateKey:str,aggtype:str):
#     kpi_ts=(datetime.now()-timedelta(hours=3)).replace(minute=0,second=0,microsecond=0)
#     try:
#         if dateKey=='lastUpdate':
#             if os.path.exists('DependencyFiles/nrShareDateData1.json'):
#                 with open('DependencyFiles/nrShareDateData1.json','r',encoding='utf-8') as outfile:neShareDateKeyDict=json.load(outfile)
#                 LastDate=neShareDateKeyDict.get(aggtype,'')
#                 if aggtype=='Daily':kpi_ts:datetime=datetime(int(LastDate[0:4]),int(LastDate[4:6]),int(LastDate[6:8]),0,0,0)
#                 else:kpi_ts:datetime=datetime(int(LastDate[0:4]),int(LastDate[4:6]),int(LastDate[6:8]),int(LastDate[-2:]),0,0)
#         else:
#             if aggtype=='Daily':kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),0,0,0)
#             else:kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(dateKey[-2:]),0,0)
#         return(kpi_ts)
#     except:return(kpi_ts)
# kpi_ts_list=list(map(lambda x:x['kpi_ts'].strftime('%Y%m%d'),myclient['kpi_log_data']['ParsKPIDownloader'].find({'agg':'Daily','kpi_name':'L_RA_TA_UE_Index0(Hu_Cell)'},{'_id':False,'kpi_ts':True}).sort('kpi_ts',-1).limit(100)))
def kpiTsExport(dateKey:str,aggtype:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    kpi_ts=(datetime.now()-timedelta(hours=3)).replace(minute=0,second=0,microsecond=0)
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        if dateKey=='lastUpdate':
            kpi_ts_list=list(map(lambda x:x['kpi_ts'],myclient['kpi_log_data']['ParsKPIDownloader'].find({'agg':aggtype,'kpi_name':'5G_Share'},{'_id':False,'kpi_ts':True}).sort('kpi_ts',-1).limit(100)))
            if len(kpi_ts_list):kpi_ts=kpi_ts_list[0]
        else:
            if aggtype=='Daily':kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),0,0,0)
            else:kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(dateKey[-2:]),0,0)    
        return(kpi_ts)
    except:return(kpi_ts)
# print(kpiTsExport('lastUpdate','Daily'))
# print(kpiTsExport('20260723','Daily'))
# print(kpiTsExport('lastUpdate','Hourly'))
# print(kpiTsExport('20260723_20','Hourly'))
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
def nrShare5GShareKmlJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        shareLayerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        # shareLayerThresholdList=[[np.inf,45],[45,33],[33,30],[30,27],[27,15],[15,-np.inf]]
        shareLayerThresholdList=[[np.inf,45],[45,35],[35,27],[27,20],[20,15],[15,-np.inf]]
        aras_df=arasDbRead()
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'5G_ShareKmlLayer_{dateKey}_{timeKey}.json'
        if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardData_{aggtype}_{dateKey[:-1]}']['5G_Share_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'5G_value':True,'5G_share':True,'4G_value':True})))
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
        for i in range(len(shareLayerColorList)):data_df.loc[((data_df['5G_share']<=shareLayerThresholdList[i][0])&(data_df['5G_share']>shareLayerThresholdList[i][1])),'fill']=shareLayerColorList[i]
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
        if len(specificSiteList):data_df=pd.merge(data_df[['ne_name','5G_value','5G_share','4G_value','SectorName','City','LONGITUDE','LATITUDE','fill']].copy(),temp_df[['ne_name','AZIMUTH']].copy(),how='left',on='ne_name')
        dataDict=data_df.to_dict(orient='records')
        sectorNameList=[]
        featuresDictList=[]
        for element in dataDict:
            if element['ne_name'] in sectorNameList:continue
            featuresDict={
                'type':'Feature',
                'properties':{
                    'SectorName':element['ne_name'],
                    '4G_value':element['4G_value'],
                    '5G_value':element['5G_value'],
                    '5G_share':element['5G_share'],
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
def nrShare5GPayKmlJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        shareLayerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        aggtype=dataDict.get('agg','daily').title()
        if aggtype=='Hourly':layerThresholdList=[[np.inf,40],[40,28],[28,23],[23,16],[16,10],[10,-np.inf]]
        else:layerThresholdList=[[np.inf,678],[678,571],[571,531],[531,493],[493,345],[345,-np.inf]]
        aras_df=arasDbRead()
        dateKey=dataDict.get('date','lastUpdate')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'Total_PayloadKmlLayer_{dateKey}_{timeKey}.json'
        if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardData_{aggtype}_{dateKey[:-1]}']['5G_Share_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'5G_value':True,'5G_share':True,'4G_value':True})))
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
        for i in range(len(shareLayerColorList)):data_df.loc[((data_df['5G_value']<=layerThresholdList[i][0])&(data_df['5G_value']>layerThresholdList[i][1])),'fill']=shareLayerColorList[i]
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
        if len(specificSiteList):data_df=pd.merge(data_df[['ne_name','5G_value','5G_share','4G_value','SectorName','City','LONGITUDE','LATITUDE','fill']].copy(),temp_df[['ne_name','AZIMUTH']].copy(),how='left',on='ne_name')
        dataDict=data_df.to_dict(orient='records')
        sectorNameList=[]
        featuresDictList=[]
        for element in dataDict:
            if element['ne_name'] in sectorNameList:continue
            featuresDict={
                'type':'Feature',
                'properties':{
                    'SectorName':element['ne_name'],
                    '4G_value':element['4G_value'],
                    '5G_value':element['5G_value'],
                    '5G_share':element['5G_share'],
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
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00'}))
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'hourly','date':'20260719_00'}))
def nrShareSelectedKpiKmlJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        kpiKey=dataDict.get('kpiKey','')
        kpiKeyDict=dict(zip(selectedKpiNameDict.values(),selectedKpiNameDict.keys()))
        kpiName=kpiKeyDict.get(kpiKey,'')
        layerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        if kpiKey in ['N_GAP','Symbol6','Symbol13']:layerThresholdList=[[np.inf,-95],[-95,-100],[-100,-103],[-103,-107],[-107,-109],[-109,-np.inf]]
        elif kpiKey in ['DL_THR']:layerThresholdList=[[35,-np.inf],[50,35],[70,50],[90,70],[150,90],[np.inf,150]]
        elif kpiKey in ['License']:
            if aggtype=='Hourly':layerThresholdList=[[np.inf,300],[300,100],[100,50],[50,10],[10,1],[1,-np.inf]]
            else:layerThresholdList=[[np.inf,3600],[3600,1200],[1200,600],[600,120],[120,12],[12,-np.inf]]
        elif kpiKey in ['RRC_User']:
            if aggtype=='Hourly':layerThresholdList=[[np.inf,200],[200,130],[130,100],[100,70],[70,50],[50,-np.inf]]
            else:layerThresholdList=[[np.inf,2400],[2400,1560],[1560,1200],[1200,840],[840,600],[600,-np.inf]]
        elif kpiKey in ['Total_Pay']:
            if aggtype=='Hourly':layerThresholdList=[[np.inf,40],[40,28],[28,23],[23,16],[16,10],[10,-np.inf]]
            else:layerThresholdList=[[np.inf,678],[678,571],[571,531],[531,493],[493,345],[345,-np.inf]]
        aras_df=arasDbRead()
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'{kpiKey}KmlLayer_{dateKey}_{timeKey}.json'
        if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardData_{aggtype}_{dateKey[:-1]}'][f'{kpiName}_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'value':True})))
        if data_df.empty:return(404,'Not found data.')
        # data_df=data_df[data_df['value'].notna()].copy()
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
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00'}))
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'hourly','date':'20260719_00'}))
@offload
def nrShareKmlJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    if dataDict.get('kpiKey','5G_Share')=='5G_Share':return(nrShare5GShareKmlJsonCreate2(folderPath,dataDict))
    elif dataDict.get('kpiKey','5G_Share')=='Total_Pay':return(nrShare5GPayKmlJsonCreate2(folderPath,dataDict))
    else:return(nrShareSelectedKpiKmlJsonCreate2(folderPath,dataDict))
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00','kpiKey':'N_GAP'}))
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00','kpiKey':'Symbol6'}))
# print(nrShareKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00','kpiKey':'Symbol13'}))
@offload
def legendDataExport(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        layerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        layerThresholdList=[]
        if dataDict.get('kpiKey','')=='5G_Share':layerThresholdList=[[np.inf,45],[45,35],[35,27],[27,20],[20,15],[15,-np.inf]]
        elif dataDict.get('kpiKey','') in ['N_GAP','Symbol6','Symbol13']:layerThresholdList=[[np.inf,-95],[-95,-100],[-100,-103],[-103,-107],[-107,-109],[-109,-np.inf]]
        elif dataDict.get('kpiKey','') in ['DL_THR']:layerThresholdList=[[35,-np.inf],[50,35],[70,50],[90,70],[150,90],[np.inf,150]]
        elif dataDict.get('kpiKey','') in ['License']:
            if dataDict.get('agg','daily').title()=='Hourly':layerThresholdList=[[np.inf,300],[300,100],[100,50],[50,10],[10,1],[1,-np.inf]]
            else:layerThresholdList=[[np.inf,3600],[3600,1200],[1200,600],[600,120],[120,12],[12,-np.inf]]
        elif dataDict.get('kpiKey','') in ['RRC_User']:
            if dataDict.get('agg','daily').title()=='Hourly':layerThresholdList=[[np.inf,200],[200,130],[130,100],[100,70],[70,50],[50,-np.inf]]
            else:layerThresholdList=[[np.inf,2400],[2400,1560],[1560,1200],[1200,840],[840,600],[600,-np.inf]]
        elif dataDict.get('kpiKey','') in ['Total_Pay']:
            if dataDict.get('agg','daily').title()=='Hourly':layerThresholdList=[[np.inf,40],[40,28],[28,23],[23,16],[16,10],[10,-np.inf]]
            else:layerThresholdList=[[np.inf,678],[678,571],[571,531],[531,493],[493,345],[345,-np.inf]]        
        layerThresholdList=[[None if np.isinf(x) else x for x in row] for row in layerThresholdList]
        mainReturnList=[]
        for i in range(0,len(layerColorList),1):
            tempDict={'colorCode':layerColorList[i],'thrRange':layerThresholdList[i]}
            mainReturnList.append(tempDict)
        return(200,mainReturnList)
    except:return(500,serverErrorMsg)
# legendDataExport({"kpiKey":"5G_Share","agg":"hourly"})
@offload
def nrShareNrSiteKmlJsonCreate2(folderPath:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        fileName=f'SiteLayer.json'
        data_df=masterData()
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
            },outfile,indent=4)
        return(200,fileName)
    except:return(500,serverErrorMsg)
# print(nrShareNrSiteKmlJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00'}))
def nrShare5GShareHeatmapJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        shareLayerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        shareLayerThresholdList=[[np.inf,45],[45,35],[35,27],[27,20],[20,15],[15,-np.inf]]
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'5G_ShareHeatmapLayer_{dateKey}_{timeKey}.json'
        if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardData_{aggtype}_{dateKey[:-1]}']['5G_Share_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'5G_value':True,'5G_share':True,'4G_value':True})))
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
        kpi=data_df['5G_share'].astype(float)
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
        geoJsonData_gdf['color']='#ffffff'
        for i in range(len(shareLayerColorList)):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<=shareLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>shareLayerThresholdList[i][1])),'color']=shareLayerColorList[i]
        geoJsonData_gdf=geoJsonData_gdf[['geometry','color']].copy()
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileName.replace('.json','')
        with open(f'{folderPath}/{fileName}','w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        return(200,fileName)
    except:return(500,serverErrorMsg)
def nrShare5GPayHeatmapJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        shareLayerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        aggtype=dataDict.get('agg','daily').title()
        if aggtype=='Hourly':layerThresholdList=[[np.inf,40],[40,28],[28,23],[23,16],[16,10],[10,-np.inf]]
        else:layerThresholdList=[[np.inf,678],[678,571],[571,531],[531,493],[493,345],[345,-np.inf]]
        dateKey=dataDict.get('date','lastUpdate')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'Total_PayloadHeatmapLayer_{dateKey}_{timeKey}.json'
        if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardData_{aggtype}_{dateKey[:-1]}']['5G_Share_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'5G_value':True,'5G_share':True,'4G_value':True})))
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
        kpi=data_df['5G_value'].astype(float)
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
        geoJsonData_gdf['color']='#ffffff'
        for i in range(len(shareLayerColorList)):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<=layerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>layerThresholdList[i][1])),'color']=shareLayerColorList[i]
        geoJsonData_gdf=geoJsonData_gdf[['geometry','color']].copy()
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileName.replace('.json','')
        with open(f'{folderPath}/{fileName}','w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        return(200,fileName)
    except:return(500,serverErrorMsg)
def nrShareSelectedKpiHeatmapJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        os.makedirs(folderPath,exist_ok=True)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        kpiKey=dataDict.get('kpiKey','')
        kpiKeyDict=dict(zip(selectedKpiNameDict.values(),selectedKpiNameDict.keys()))
        kpiName=kpiKeyDict.get(kpiKey,'')
        layerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        if kpiKey in ['N_GAP','Symbol6','Symbol13']:layerThresholdList=[[np.inf,-95],[-95,-100],[-100,-103],[-103,-107],[-107,-109],[-109,-np.inf]]
        elif kpiKey in ['DL_THR']:layerThresholdList=[[35,-np.inf],[50,35],[70,50],[90,70],[150,90],[np.inf,150]]
        elif kpiKey in ['License']:
            if aggtype=='Hourly':layerThresholdList=[[np.inf,300],[300,100],[100,50],[50,10],[10,1],[1,-np.inf]]
            else:layerThresholdList=[[np.inf,3600],[3600,1200],[1200,600],[600,120],[120,12],[12,-np.inf]]
        elif kpiKey in ['RRC_User']:
            if aggtype=='Hourly':layerThresholdList=[[np.inf,200],[200,130],[130,100],[100,70],[70,50],[50,-np.inf]]
            else:layerThresholdList=[[np.inf,2400],[2400,1560],[1560,1200],[1200,840],[840,600],[600,-np.inf]]
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        timeKey=kpi_ts.strftime('%H')
        fileName=f'{kpiKey}HeatmapLayer_{dateKey}_{timeKey}.json'
        if fileName in os.listdir(folderPath):return(200,fileName)
        data_df=pd.DataFrame(list(myclient[f'DashboardData_{aggtype}_{dateKey[:-1]}'][f'{kpiName}_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'value':True})))
        if data_df.empty:return(404,'Not found data.')
        # data_df=data_df[data_df['value'].notna()].copy()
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
        geoJsonData_gdf['color']='#ffffff'
        for i in range(len(layerColorList)):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<=layerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>layerThresholdList[i][1])),'color']=layerColorList[i]
        geoJsonData_gdf=geoJsonData_gdf[['geometry','color']].copy()
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileName.replace('.json','')
        with open(f'{folderPath}/{fileName}','w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        return(200,fileName)
    except:return(500,serverErrorMsg)
# print(nrShareHeatmapJsonCreate('Export/Dashboard/5GShare/Layer',{'agg':'daily'}))
# print(nrShareHeatmapJsonCreate('Export/Dashboard/5GShare/Layer',{'agg':'hourly','date':'20260719_10'}))
@offload
def nrShareHeatmapJsonCreate2(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    if dataDict.get('kpiKey','5G_Share')=='5G_Share':return(nrShare5GShareHeatmapJsonCreate2(folderPath,dataDict))
    elif dataDict.get('kpiKey','5G_Share')=='Total_Pay':return(nrShare5GPayHeatmapJsonCreate2(folderPath,dataDict))
    else:return(nrShareSelectedKpiHeatmapJsonCreate2(folderPath,dataDict))
# print(nrShareHeatmapJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00','kpiKey':'N_GAP'}))
# print(nrShareHeatmapJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00','kpiKey':'Symbol6'}))
# print(nrShareHeatmapJsonCreate2('Export/Dashboard/5GShare/Layer',{'agg':'daily','date':'20260727_00','kpiKey':'Symbol13'}))
@offload
def nrShareNeNameListExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        neType:str=dataDict.get('neType','Province').upper()
        master_df=masterData()
        if neType=='PROVINCE':result=['Tehran']
        elif neType=='CITY':result=['City','NonCity']
        # elif neType=='VENDOR':result=['Huawei','HuaweiOverLayer','Ericsson','EricssonOverLayer']
        elif neType=='VENDOR':result=['Huawei','HuaweiOverLayer']
        elif neType=='DISTRICTS':result=[str(i) for i in range(1,23)]
        elif neType=='RNC':result=master_df.loc[master_df['RNC'].str.startswith('R',na=False),'RNC'].unique().tolist()
        elif neType=='TAC':result=master_df.loc[master_df['Tac'].str.startswith('5',na=False),'Tac'].unique().tolist()
        elif neType=='SITE':result=master_df.loc[(master_df['siteName'].str.startswith('TH',na=False)),'siteName'].unique().tolist()
        elif neType=='SECTOR':result=master_df.loc[(master_df['SectorName'].str.startswith('TH',na=False)),'SectorName'].unique().tolist()
        else:result=[]
        result.sort()
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareNeNameListExport2({'neType':'sector'}))
@offload
def nrshareDataGraph2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neInitList=dataDict.get('ne_name',['Tehran'])
        neType:str=dataDict.get('neType','Province').upper()
        if neType=='PROVINCE':
            collectionName='5G_Share_ProvinceLevel'
            neList=[item.title() for item in neInitList] 
        elif neType=='CITY':
            collectionName='5G_Share_CityLevel'
            neList=neInitList
        elif neType=='VENDOR':
            collectionName='5G_Share_VendorLevel'
            neList=neInitList
        elif neType=='DISTRICTS':
            collectionName='5G_Share_DistrictsLevel'
            neList=[item.upper() for item in neInitList] 
        elif neType=='RNC':
            collectionName='5G_Share_RNCLevel'
            neList=[item.upper() for item in neInitList] 
        elif neType=='TAC':
            collectionName='5G_Share_TacLevel'
            neList=[item.upper() for item in neInitList]            
        elif neType=='SITE':
            collectionName='5G_Share_SiteLevel'
            neList=[item.upper() for item in neInitList]
        elif neType=='SECTOR':
            collectionName='5G_Share_SectorLevel'
            neList=[item.upper() for item in neInitList]
        else:neList=[]
        kpi_ts=kpiTsExport(dateKey,aggtype)
        if aggtype=='Daily':startDateTime=kpi_ts-timedelta(days=30)
        else:startDateTime=kpi_ts-timedelta(days=10)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append(f'DashboardData_{aggtype}_{item}')
        pipeline=[{'$match':{'ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','5G_share':'$5G_share','5G_traffic':'$5G_value','4G_traffic':'$4G_value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df['5G_share']=pd.to_numeric(df['5G_share'],errors='coerce')
            df=df[df['5G_share'].notna()].copy()
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','ts']).groupby('name')[['ts','5G_share','5G_traffic','4G_traffic']].apply(lambda g:g.to_dict('records')).reset_index(name='data').to_dict('records'))
        else:result=[]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrshareDataGraph({'kpi_ts':current_ts},))
# print(nrshareDataGraph({'date':'20260620','time':'0','agg':'daily','ne_name':[]})) 
# print(nrshareDataGraph({'date':'20260620','time':'0','agg':'daily'}))
# print(nrshareDataGraph({}))
# print(nrshareDataGraph({'neType':'site','ne_name':['TH0004']}))
@offload
def nrShareSiteCountListExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        neType:str=dataDict.get('neType','Province').upper()
        master_df=masterData()
        if neType=='PROVINCE':result=['Tehran']
        elif neType=='CITY':result=['City','NonCity']
        # elif neType=='VENDOR':result=['Huawei','HuaweiOverLayer','Ericsson','EricssonOverLayer']
        elif neType=='VENDOR':result=['Huawei','HuaweiOverLayer']
        elif neType=='DISTRICTS':result=[str(i) for i in range(1,23)]
        elif neType=='RNC':result=master_df.loc[master_df['RNC'].str.startswith('R',na=False),'RNC'].unique().tolist()
        elif neType=='TAC':result=master_df.loc[master_df['Tac'].str.startswith('5',na=False),'Tac'].unique().tolist()
        else:result=[]
        result.sort()
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSiteCountListExport2({'neType':'tac'}))
@offload
def nrShareSiteDataGraph2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','Hourly').title()
        dateKey=dataDict.get('date','lastUpdate')
        neInitList=dataDict.get('ne_name',['Tehran'])
        neType:str=dataDict.get('neType','Province').upper()
        collectionName='5G_SiteData'
        if neType=='PROVINCE':neList=[item.title() for item in neInitList] 
        elif neType=='CITY':neList=neInitList
        elif neType=='VENDOR':neList=neInitList
        elif neType=='DISTRICTS':neList=[item.upper() for item in neInitList] 
        elif neType=='RNC':neList=[item.upper() for item in neInitList] 
        elif neType=='TAC':neList=[item.upper() for item in neInitList]
        else:neList=[]
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append(f'DashboardData_{aggtype}_{item}')
        pipeline=[{'$match':{'tec':'4G','ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','site':'$site_count','sector':'$sector_count','4G_cell':'$cell_count'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            for col in ['site','sector','4G_cell']:
                df[col]=pd.to_numeric(df[col],errors='coerce')
                df=df[df[col].notna()].copy()
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            lte_df=df.copy()
        else:lte_df=pd.DataFrame(columns=['ts','site','sector','4G_cell','name'])
        pipeline=[{'$match':{'tec':'5G','ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','site':'$site_count','sector':'$sector_count','5G_cell':'$cell_count'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            for col in ['site','sector','5G_cell']:
                df[col]=pd.to_numeric(df[col],errors='coerce')
                df=df[df[col].notna()].copy()
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            nr_df=df.copy()
        else:nr_df=pd.DataFrame(columns=['ts','site','sector','5G_cell','name'])
        df=pd.merge(nr_df,lte_df,how='inner',on=['ts','site','sector','name'])
        if df.empty:result=[]
        else:result=(df.sort_values(['name','ts']).groupby('name')[['ts','site','sector','4G_cell','5G_cell']].apply(lambda g:g.to_dict('records')).reset_index(name='data').to_dict('records'))
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSiteDataGraph2({'neType':'City','ne_name':['City','NonCity'],"agg":"hourly","date":"20260725_20"}))
# print(nrShareSiteDataGraph2({"agg":"daily","date":"20260725_13"}))
@offload
def nrShareLastDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neList=['Tehran']
        collectionName='5G_Share_ProvinceLevel'
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
        # print(kpiDbList)
        pipeline=[{'$match':{'ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','5G_share':'$5G_share','5G_traffic':'$5G_value','4G_traffic':'$4G_value'}}}}]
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
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            df.sort_values(['name','ts'],inplace=True,ascending=True)
            df.reset_index(drop=True,inplace=True)
            dataDictList=df.to_dict('records')
            if len(dataDictList)>1:
                postData=dataDictList[-1]
                preData=dataDictList[-2]
                mainDict={'ts':postData['ts'],'name':'Tehran','5G_share':postData['5G_share'],'5G_traffic':postData['5G_traffic'],'4G_traffic':postData['4G_traffic']}
                mainDict['5G_share_diff']=round(postData['5G_share']-preData['5G_share'],3)
                mainDict['5G_traffic_diff']=round(postData['5G_traffic']-preData['5G_traffic'],3)
                mainDict['4G_traffic_diff']=round(postData['4G_traffic']-preData['4G_traffic'],3)
            elif len(dataDictList)==1:
                postData=dataDictList[-1]
                mainDict={'ts':postData['ts'],'name':'Tehran','5G_share':postData['5G_share'],'5G_traffic':postData['5G_traffic'],'4G_traffic':postData['4G_traffic'],'5G_share_diff':np.nan,'5G_traffic_diff':np.nan,'4G_traffic_diff':np.nan}
            else:mainDict={'ts':datetime.now().replace(minute=0,second=0,microsecond=0),'name':'Tehran','5G_share':np.nan,'5G_traffic':np.nan,'4G_traffic':np.nan,'5G_share_diff':np.nan,'5G_traffic_diff':np.nan,'4G_traffic_diff':np.nan}
            result.append(mainDict)
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareLastDataExport2({'agg':'hourly','date':'20260719_20'}))
@offload
def nrShareLastSiteDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        dataDict={'agg':aggtype}   # plz delete
        dateKey=dataDict.get('date','lastUpdate')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
        if len(kpiDbList)>0:kpiDbList=kpiDbList[0]
        else:kpiDbList=''
        dataList=list(myclient[kpiDbList]['5G_SiteData'].find({'type':'Province','tec':'5G','ts':{'$gte':startDateTime,'$lte':endDateTime}},{'_id':False,'ts':False}))
        result=dataList
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareLastSiteDataExport2({'agg':'hourly','date':'20260725_15'}))
# print(nrShareLastSiteDataExport2({}))
@offload
def nrbestWorstSectorTableDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        # print(dataDict)
        aggtype=dataDict.get('agg','daily').title()
        tableType=dataDict.get('tableType','worst')
        dateKey=dataDict.get('date','lastUpdate')
        kpiName=dataDict.get('kpiName','5G_Share')
        # kpiKey=dataDict.get('kpiKey','')
        # kpiKeyDict=dict(zip(selectedKpiNameDict.values(),selectedKpiNameDict.keys()))
        # kpiName=kpiKeyDict.get(kpiKey,'')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        if aggtype=='Daily':startDateTime=kpi_ts-timedelta(days=5)
        else:startDateTime=kpi_ts-timedelta(days=2)
        endDateTime=kpi_ts
        kpiDbList=[]
        result=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
        if kpiName=='5G_Share':
            collectionName='5G_Share_SectorLevel'
            pipeline=[{'$match':{'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','5G_share':'$5G_share','5G_traffic':'$5G_value','4G_traffic':'$4G_value'}}}}]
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
                df=df.drop_duplicates(subset=['name','ts'],keep='first')
                df.reset_index(drop=True,inplace=True)
                df.sort_values(['name','ts'],inplace=True,ascending=True)
                df.reset_index(drop=True,inplace=True)
                df:pd.DataFrame=df[(df['5G_share']!=100)&(df['5G_share']!=0)].copy()
                df.reset_index(drop=True,inplace=True)
                df['ts']=pd.to_datetime(df['ts'])
                ts_list=df['ts'].unique().tolist()
                ts_list=sorted(ts_list)
                # ts_list=[ts_list[-1]]
                # print(df)
                last_data_ts=[]
                if len(ts_list)>1:
                    if aggtype=='Daily':
                        last_data_ts=sorted(df['ts'].dt.normalize().unique())[-2:]
                        # print(last_data_ts)
                        pre_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_data_ts[0]]
                        pre_df.reset_index(drop=True,inplace=True)
                        post_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_data_ts[1]]
                        post_df.reset_index(drop=True,inplace=True)
                    else:
                        last_data_ts=sorted(df['ts'].unique())[-2:]
                        # print(last_data_ts)
                        pre_df:pd.DataFrame=df[df['ts']==last_data_ts[0]]
                        pre_df.reset_index(drop=True,inplace=True)
                        post_df:pd.DataFrame=df[df['ts']==last_data_ts[1]]
                        post_df.reset_index(drop=True,inplace=True)
                    compare_df=pd.merge(post_df,pre_df,on='name',suffixes=('_post','_pre'))
                    compare_df['ch_value']=compare_df['5G_share_post']-compare_df['5G_share_pre']
                    compare_df['ch_value']=compare_df['ch_value'].round(2)
                    compare_df=compare_df.dropna(subset=['ch_value'])
                    compare_df.sort_values('5G_share_post',inplace=True,ascending=False)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    topSector_df=compare_df.head(30).copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    compare_df.sort_values('5G_share_post',inplace=True,ascending=True)
                    compare_df.reset_index(drop=True,inplace=True)
                    worstSector_df=compare_df.head(30).copy()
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
                    compare_df.rename(columns={'ts':'ts_post','5G_share':'5G_share_post','5G_traffic':'5G_traffic_post','4G_traffic':'4G_traffic_post'},inplace=True)
                    compare_df['ts_pre']=ts_pre
                    compare_df['5G_share_pre']=''
                    compare_df['5G_traffic_pre']=''
                    compare_df['4G_traffic_pre']=''
                    compare_df['ch_value']=''
                    compare_df=compare_df.dropna(subset=['5G_share_post'])
                    compare_df.sort_values('5G_share_post',inplace=True,ascending=False)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    topSector_df=compare_df.head(30).copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    compare_df.sort_values('5G_share_post',inplace=True,ascending=True)
                    compare_df.reset_index(drop=True,inplace=True)
                    worstSector_df=compare_df.head(30).copy()
                    worstSector_df.reset_index(drop=True,inplace=True)
                    if tableType=='worst':result=worstSector_df.to_dict(orient='records')
                    elif tableType=='top':result=topSector_df.to_dict(orient='records')
                else:return(404,[])
        else:
            collectionName=f'{kpiName}_SectorLevel'
            pipeline=[{'$match':{'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','value':'$value'}}}}]
            all_docs=[
                doc
                for db in kpiDbList
                for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
                ]
            if all_docs:
                df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
                df=df.rename(columns={'_id':'name'})
                df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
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
                    if kpiName in ['N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','N_NsaDc_SgNB_Add_Fail_Radio_License']:compare_df['ch_value']=compare_df['value_pre']-compare_df['value_post']
                    else:compare_df['ch_value']=compare_df['value_post']-compare_df['value_pre']
                    compare_df['ch_value']=compare_df['ch_value'].round(2)
                    compare_df=compare_df.dropna(subset=['ch_value'])
                    if kpiName in ['N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','N_NsaDc_SgNB_Add_Fail_Radio_License']:compare_df.sort_values('value_post',inplace=True,ascending=True)
                    else:compare_df.sort_values('value_post',inplace=True,ascending=False)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    topSector_df=compare_df.head(30).copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    if kpiName in ['N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','N_NsaDc_SgNB_Add_Fail_Radio_License']:compare_df.sort_values('value_post',inplace=True,ascending=False)
                    else:compare_df.sort_values('value_post',inplace=True,ascending=True)
                    compare_df.reset_index(drop=True,inplace=True)
                    worstSector_df=compare_df.head(30).copy()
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
                    if kpiName in ['N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','N_NsaDc_SgNB_Add_Fail_Radio_License']:compare_df.sort_values('value_post',inplace=True,ascending=True)
                    else:compare_df.sort_values('value_post',inplace=True,ascending=False)
                    compare_df.reset_index(drop=True,inplace=True)
                    compare_df['ts_post']=pd.to_datetime(compare_df['ts_post']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    compare_df['ts_pre']=pd.to_datetime(compare_df['ts_pre']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                    topSector_df=compare_df.head(30).copy()
                    topSector_df.reset_index(drop=True,inplace=True)
                    if kpiName in ['N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','N_NsaDc_SgNB_Add_Fail_Radio_License']:compare_df.sort_values('value_post',inplace=True,ascending=False)
                    else:compare_df.sort_values('value_post',inplace=True,ascending=True)
                    compare_df.reset_index(drop=True,inplace=True)
                    worstSector_df=compare_df.head(30).copy()
                    worstSector_df.reset_index(drop=True,inplace=True)
                    if tableType=='worst':result=worstSector_df.to_dict(orient='records')
                    elif tableType=='top':result=topSector_df.to_dict(orient='records')
                else:return(404,[])
            #     print(kpiName)
                # print(topSector_df)
                # print(worstSector_df)
            # # if kpiName in ['N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_']:
            # #     print(all_docs)
        return(200,result)
    except:return(500,serverErrorMsg)
# print((nrbestWorstSectorTableDataExport2({'tableType':'top','date':'20260726','kpiName':'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_'})))
# for a in ['N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','N_NsaDc_SgNB_Add_Fail_Radio_License','Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)']:
# print(nrbestWorstSectorTableDataExport2({'tableType':'top','agg':'hourly','date':'20260726_17','kpiName':'5G_Share'}))
# print(nrbestWorstSectorTableDataExport2({'tableType':'worst','date':'20260520','agg':'daily'}))
@offload
def nrShareSelectedKpiLastDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neList=['Tehran']
        kpiList=[
            'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_',
            'Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)',
            'N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)',
            'N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)',
            'N_NsaDc_SgNB_Add_Fail_Radio_License',
            'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
            'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
            ]
        kpiNameDict={
            'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_':'N_GAP',
            'Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)':'RRC_User',
            'N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)':'Symbol6',
            'N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)':'Symbol13',
            'N_NsaDc_SgNB_Add_Fail_Radio_License':'License',
            'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)':'DL_THR',
            'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)':'UL_THR',
        }
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
        result=[]
        for kpi in kpiList:
            collectionName=f'{kpi}_ProvinceLevel'
            pipeline=[{'$match':{'ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','value':'$value'}}}}]
            all_docs=[
                doc
                for db in kpiDbList
                for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
                ]
            dataDictList=[]
            if all_docs:
                df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
                df=df.rename(columns={'_id':'ne_name'})
                df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                df=df.drop_duplicates(subset=['ne_name','ts'],keep='first')
                df.reset_index(drop=True,inplace=True)
                df.sort_values(['ne_name','ts'],inplace=True,ascending=True)
                df.reset_index(drop=True,inplace=True)
                dataDictList=df.to_dict('records')
            if len(dataDictList)>1:
                postData=dataDictList[-1]
                preData=dataDictList[-2]
                mainDict={'ts':postData['ts'],'ne_name':'Tehran','value':postData['value'],'kpi_name':kpiNameDict.get(kpi,'')}
                if kpi in [
                    'Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)',
                    'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
                    'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
                    ]:
                    mainDict['value_diff']=round(postData['value']-preData['value'],3)
                else:mainDict['value_diff']=round(preData['value']-postData['value'],3)
            elif len(dataDictList)==1:
                postData=dataDictList[-1]
                mainDict={'ts':postData['ts'],'ne_name':'Tehran','value':postData['value'],'kpi_name':kpiNameDict.get(kpi,''),'value_diff':np.nan}
            else:
                mainDict={'ts':'','ne_name':'Tehran','value':np.nan,'kpi_name':kpiNameDict.get(kpi,''),'value_diff':np.nan}
            result.append(mainDict)            
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSelectedKpiLastDataExport2({}))
# print(nrShareSelectedKpiLastDataExport2({'agg':'daily','date':'20260721'}))
# print(nrShareSelectedKpiLastDataExport2({'agg':'hourly','date':'20260727_15'}))
@offload
def nrShareSelectedKpiNeNameListExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        neType:str=dataDict.get('neType','Province').upper()
        master_df=masterData()
        if neType=='PROVINCE':result=['Tehran']
        elif neType=='CITY':result=['City','NonCity']
        elif neType=='VENDOR':result=['Huawei','HuaweiOverLayer','Ericsson','EricssonOverLayer']
        elif neType=='DISTRICTS':result=[str(i) for i in range(23)]
        elif neType=='RNC':result=master_df.loc[master_df['RNC'].str.startswith('R',na=False),'RNC'].unique().tolist()
        elif neType=='TAC':result=master_df.loc[master_df['Tac'].str.startswith('5',na=False),'Tac'].unique().tolist()
        elif neType=='SITE':result=master_df.loc[(master_df['siteName'].str.startswith('TH',na=False)),'siteName'].unique().tolist()
        elif neType=='SECTOR':result=master_df.loc[(master_df['SectorName'].str.startswith('TH',na=False)),'SectorName'].unique().tolist()
        else:result=[]
        result.sort()
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSelectedKpiNeNameListExport2({'neType':'RNC'}))
@offload
def nrShareSelectedKpiDataGraph2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=dataDict.get('kpiName','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_')
        aggtype=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neInitList=dataDict.get('ne_name',['Tehran'])
        neType:str=dataDict.get('neType','Province').upper()
        if neType=='PROVINCE':
            neList=[item.title() for item in neInitList] 
            collectionName=f'{kpiName}_ProvinceLevel'
        elif neType=='CITY':
            neList=neInitList
            collectionName=f'{kpiName}_CityLevel'
        elif neType=='VENDOR':
            neList=neInitList
            collectionName=f'{kpiName}_VendorLevel'
        elif neType=='DISTRICTS':
            neList=[item.upper() for item in neInitList] 
            collectionName=f'{kpiName}_DistrictsLevel'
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
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
        pipeline=[{'$match':{'ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','value':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df['value']=pd.to_numeric(df['value'],errors='coerce')
            df=df[df['value'].notna()].copy()
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','ts']).groupby('name')[['ts','value']].apply(lambda g:g.to_dict('records')).reset_index(name='data').to_dict('records'))
        else:result=[]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSelectedKpiDataGraph2({'neType':'City','ne_name':['City','NonCity'],'agg':'hourly','date':'20260726_02'}))
# print(nrShareSelectedKpiDataGraph2({'neType':'vendor','ne_name':['Huawei'],"kpiName":"N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_",'agg':'hourly'}))
@offload
def nrShareThroughputLastDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neList=['Tehran']
        kpiList=[
            'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
            'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
            ]
        kpiNameDict={
            'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)':'DL_THR',
            'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)':'UL_THR',
        }
        kpi_ts=kpiTsExport(dateKey,aggtype)
        if aggtype=='Daily':startDateTime=kpi_ts-timedelta(days=30)
        else:startDateTime=kpi_ts-timedelta(days=2)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
        result1=[]
        postData={}
        for kpi in kpiList:
            collectionName=f'{kpi}_ProvinceLevel'
            pipeline=[{'$match':{'ne_name':{'$in':neList},'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','value':'$value'}}}}]
            all_docs=[
                doc
                for db in kpiDbList
                for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
                ]
            dataDictList=[]
            if all_docs:
                df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
                df=df.rename(columns={'_id':'ne_name'})
                df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                df=df.drop_duplicates(subset=['ne_name','ts'],keep='first')
                df.reset_index(drop=True,inplace=True)
                df.sort_values(['ne_name','ts'],inplace=True,ascending=True)
                df.reset_index(drop=True,inplace=True)
                dataDictList=df.to_dict('records')
            if len(dataDictList)>1:
                postData=dataDictList[-1]
                preData=dataDictList[-2]
                mainDict={'ts':postData['ts'],'ne_name':'Tehran','value':postData['value'],'kpi_name':kpiNameDict.get(kpi,'')}
                if kpi in [
                    'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
                    'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
                    ]:
                    mainDict['value_diff']=round(postData['value']-preData['value'],3)
                else:mainDict['value_diff']=round(preData['value']-postData['value'],3)
            elif len(dataDictList)==1:
                postData=dataDictList[-1]
                mainDict={'ts':postData['ts'],'ne_name':'Tehran','value':postData['value'],'kpi_name':kpiNameDict.get(kpi,''),'value_diff':np.nan}
            else:
                mainDict={'ts':'','ne_name':'Tehran','value':np.nan,'kpi_name':kpiNameDict.get(kpi,''),'value_diff':np.nan}
            result1.append(mainDict)            
        result2=[]
        for kpi in kpiList:
            collectionName=f'{kpi}_SectorLevel'
            pipeline=[{'$match':{'ts':{'$gte':startDateTime,'$lte':endDateTime}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'ts':'$ts','value':'$value'}}}}]
            all_docs=[
                doc
                for db in kpiDbList
                for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
                ]
            dataDictList=[]
            if all_docs:
                df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
                df=df.rename(columns={'_id':'ne_name'})
                df['ts']=pd.to_datetime(df['ts']).dt.strftime('%Y-%m-%dT%H:%M:%S')
                df=df[df['ts']==postData.get('ts','')].copy()
                df=df.drop_duplicates(subset=['ne_name','ts'],keep='first')
                df.reset_index(drop=True,inplace=True)
                df.sort_values(['ne_name','ts'],inplace=True,ascending=True)
                df.reset_index(drop=True,inplace=True)
                if not df.empty:
                    if kpiNameDict.get(kpi,'')=='DL_THR':
                        THR_Threshold1,THR_Threshold2=100,200
                        mainDict={
                            'ts':postData.get('ts',''),
                            'kpi_name':kpiNameDict.get(kpi,''),
                            'cat1':100*len(df.loc[df['value']<=THR_Threshold1,'ne_name'].unique().tolist())/len(df),
                            'cat2':100*len(df.loc[(df['value']>THR_Threshold1)&(df['value']<=THR_Threshold2),'ne_name'].unique().tolist())/len(df),
                            'cat3':100*len(df.loc[df['value']>THR_Threshold2,'ne_name'].unique().tolist())/len(df)
                            }
                    else:
                        THR_Threshold1,THR_Threshold2=2,4
                        mainDict={
                            'ts':postData.get('ts',''),
                            'kpi_name':kpiNameDict.get(kpi,''),
                            'cat1':100*len(df.loc[df['value']<=THR_Threshold1,'ne_name'].unique().tolist())/len(df),
                            'cat2':100*len(df.loc[(df['value']>THR_Threshold1)&(df['value']<=THR_Threshold2),'ne_name'].unique().tolist())/len(df),
                            'cat3':100*len(df.loc[df['value']>THR_Threshold2,'ne_name'].unique().tolist())/len(df)
                            }
                    result2.append(mainDict)
        return(200,result1+result2)
    except:return(500,serverErrorMsg)
# print(nrShareSelectedKpiLastDataExport0002({}))
# print(nrShareThroughputLastDataExport2({'agg':'hourly','date':'20260726_01'}))
@offload
def nrShareSyncDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        result=[]
        mainDict={}
        data_df=pd.read_csv('DependencyFiles/nrClockSource.csv')
        data_df['Vendor']='Huawei'
        data_df.loc[data_df['RNC'].str.endswith('E'),'Vendor']='HuaweiOverLayer'
        data_df=data_df.loc[data_df['ClockSource'].isin(['PTP','GPS','PTP_GPS']),['siteName','ClockSource','Vendor']].copy()
        data_df=data_df.drop_duplicates(subset='siteName',keep='first')
        data_df.reset_index(drop=True,inplace=True)
        mainDict=data_df.groupby('ClockSource')['siteName'].count().to_dict()
        mainDict['ne_name']='Province'
        result.append(mainDict)
        for item in data_df['Vendor'].unique().tolist():
            mainDict={}
            temp_df=data_df.loc[data_df['Vendor']==item,['siteName','ClockSource','Vendor']].copy()
            temp_df=temp_df.drop_duplicates(subset='siteName',keep='first')
            temp_df.reset_index(drop=True,inplace=True)
            mainDict=temp_df.groupby('ClockSource')['siteName'].count().to_dict()
            mainDict['ne_name']=item
            result.append(mainDict)
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSyncDataExport2({}))
# print(nrShareThroughputLastDataExport2({'agg':'hourly','date':'20260726_01'}))
@offload
def nrShareMimoDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dateKey=dataDict.get('date','lastUpdate')
        ericssonMaster_df=pd.DataFrame()
        masterLastDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiNrMasterDB'):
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
                if item.startswith('HuaweiNrMasterDB'):
                    try:
                        if datetime.strptime(str(item)[-8:],"%Y%m%d")<dt:dateList.append(datetime.strptime(str(item)[-8:],"%Y%m%d"))
                    except:continue
            if len(dateList):
                dateList.sort()
                masterDate=dateList[-1]
                masterDate=masterDate.strftime("%Y%m%d")
            else:masterDate=masterLastDate
        masterCollectionName='HuaweiNrMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'TxRxMode':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['siteName','CellName','TxRxMode','SectorName'])
        if 'TxRxMode' not in huaweiMaster_df.columns.tolist():return(200,[])
        master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df.reset_index(inplace=True,drop=True)
        master_df['TxRxMode']=master_df['TxRxMode'].str.replace(' TX and ','T').str.replace(' RX','R')
        master_df=master_df.drop_duplicates()
        master_df.reset_index(inplace=True,drop=True)
        master_df['CellNameCount']=master_df.groupby('TxRxMode',dropna=True)['CellName'].transform('nunique').fillna(0)
        master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
        master_df['SectorNameCount']=master_df.groupby('TxRxMode',dropna=True)['SectorName'].transform('nunique').fillna(0)
        master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
        master_df['SiteNameCount']=master_df.groupby('TxRxMode',dropna=True)['siteName'].transform('nunique').fillna(0)
        master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
        master_df=master_df.loc[master_df['TxRxMode'].isin(master_df['TxRxMode'].dropna().unique().tolist()),['TxRxMode','CellNameCount','SectorNameCount','SiteNameCount']].copy()
        master_df=master_df.drop_duplicates()
        master_df.reset_index(inplace=True,drop=True)
        return(200,master_df.to_dict(orient='records'))
    except:return(500,serverErrorMsg)
# print(nrShareMimoDataExport({},'ukjlhedsfanjh;oi'))
# print(nrShareMimoDataExport({'date':'20260617'},'ukjlhedsfanjh;oi'))
@offload
def nrShareFreqDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dateKey=dataDict.get('date','lastUpdate')
        ericssonMaster_df=pd.DataFrame()
        masterLastDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiNrMasterDB'):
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
                if item.startswith('HuaweiNrMasterDB'):
                    try:
                        if datetime.strptime(str(item)[-8:],"%Y%m%d")<dt:dateList.append(datetime.strptime(str(item)[-8:],"%Y%m%d"))
                    except:continue
            if len(dateList):
                dateList.sort()
                masterDate=dateList[-1]
                masterDate=masterDate.strftime("%Y%m%d")
            else:masterDate=masterLastDate
        masterCollectionName='HuaweiNrMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'DlNarfcn':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['siteName','CellName','DlNarfcn','SectorName'])
        if 'DlNarfcn' not in huaweiMaster_df.columns.tolist():return(200,[])
        master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df.reset_index(inplace=True,drop=True)
        master_df=master_df.drop_duplicates()
        master_df.reset_index(inplace=True,drop=True)
        master_df['CellNameCount']=master_df.groupby('DlNarfcn',dropna=True)['CellName'].transform('nunique').fillna(0)
        master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
        master_df['SectorNameCount']=master_df.groupby('DlNarfcn',dropna=True)['SectorName'].transform('nunique').fillna(0)
        master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
        master_df['SiteNameCount']=master_df.groupby('DlNarfcn',dropna=True)['siteName'].transform('nunique').fillna(0)
        master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
        master_df=master_df.loc[master_df['DlNarfcn'].isin(master_df['DlNarfcn'].dropna().unique().tolist()),['DlNarfcn','CellNameCount','SectorNameCount','SiteNameCount']].copy()
        master_df=master_df.drop_duplicates()
        master_df.reset_index(inplace=True,drop=True)
        return(200,master_df.to_dict(orient='records'))
    except:return(500,serverErrorMsg)
# print(nrShareFreqDataExport({},'ukjlhedsfanjh;oi'))
# print(nrShareMimoDataExport({'date':'20260617'},'ukjlhedsfanjh;oi'))
@offload
def nrShareinitFreqDataExport2(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dateKey=dataDict.get('date','lastUpdate')
        ericssonMaster_df=pd.DataFrame()
        masterLastDate,masterCollectionName='',''
        for item in myclient['TH_MasterDB'].list_collection_names():
            if item.startswith('HuaweiNrMasterDB'):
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
                if item.startswith('HuaweiNrMasterDB'):
                    try:
                        if datetime.strptime(str(item)[-8:],"%Y%m%d")<dt:dateList.append(datetime.strptime(str(item)[-8:],"%Y%m%d"))
                    except:continue
            if len(dateList):
                dateList.sort()
                masterDate=dateList[-1]
                masterDate=masterDate.strftime("%Y%m%d")
            else:masterDate=masterLastDate
        masterCollectionName='HuaweiNrMasterDB-{}'.format(masterDate)
        huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'DlNarfcn':True})))
        if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['siteName','CellName','DlNarfcn','SectorName'])
        if 'DlNarfcn' not in huaweiMaster_df.columns.tolist():return(200,[])
        master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
        master_df.reset_index(inplace=True,drop=True)
        master_df=master_df.drop_duplicates()
        master_df.reset_index(inplace=True,drop=True)
        master_df.loc[~master_df['DlNarfcn'].str.startswith('6'),'DlNarfcn']='N2300'
        master_df.loc[master_df['DlNarfcn'].str.startswith('6'),'DlNarfcn']='N3700'
        master_df['CellNameCount']=master_df.groupby('DlNarfcn',dropna=True)['CellName'].transform('nunique').fillna(0)
        master_df['CellNameCount']=master_df['CellNameCount'].apply(float).apply(int)
        master_df['SectorNameCount']=master_df.groupby('DlNarfcn',dropna=True)['SectorName'].transform('nunique').fillna(0)
        master_df['SectorNameCount']=master_df['SectorNameCount'].apply(float).apply(int)
        master_df['SiteNameCount']=master_df.groupby('DlNarfcn',dropna=True)['siteName'].transform('nunique').fillna(0)
        master_df['SiteNameCount']=master_df['SiteNameCount'].apply(float).apply(int)
        master_df=master_df.loc[master_df['DlNarfcn'].isin(master_df['DlNarfcn'].dropna().unique().tolist()),['DlNarfcn','CellNameCount','SectorNameCount','SiteNameCount']].copy()
        master_df=master_df.drop_duplicates()
        master_df.reset_index(inplace=True,drop=True)
        return(200,master_df.to_dict(orient='records'))
    except:return(500,serverErrorMsg)
# print(nrShareinitFreqDataExport({},'ukjlhedsfanjh;oi'))
# print(nrShareMimoDataExport({'date':'20260617'},'ukjlhedsfanjh;oi'))
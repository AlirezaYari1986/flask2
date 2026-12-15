from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
from datetime import datetime,timezone,timedelta
from calendar import monthrange
import sys,os,pymongo,time,zipfile,json,shutil
from geopy.distance import geodesic
from datetime import datetime,timezone,timedelta
import pandas as pd
import numpy as np
import geopandas as gpd
from pyproj import Geod
geod=Geod(ellps='WGS84')
from decimal import Decimal
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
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
earthRadius,polygonStep=6371000,2.5
def polygonGeneretor(latitude:float,longitude:float,minSize:float,maxSize:float,minAngel:float,maxAngel:float):
    coordinatesList,returnList=[],[]
    if minSize==0:
        coordinatesList.append([longitude,latitude])
        for az in np.arange(minAngel,maxAngel+polygonStep,polygonStep):
            endPoinTuple=geod.fwd(lats=latitude,lons=longitude,az=az,dist=maxSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        coordinatesList.append([longitude,latitude])
    else:
        for az in np.arange(minAngel,maxAngel+polygonStep,polygonStep):
            endPoinTuple=geod.fwd(lats=latitude,lons=longitude,az=az,dist=minSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        for az in np.arange(maxAngel,minAngel-polygonStep,-polygonStep):
            endPoinTuple=geod.fwd(lats=latitude,lons=longitude,az=az,dist=maxSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        startPoint=coordinatesList[0]
        coordinatesList.append(startPoint)
    returnList.append(coordinatesList)
    return(returnList)
def arasDbRead(mongoDbDataBaseUrl:str='mongodb://localhost:27017/',provinceName:str='tehran'):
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
        # arasCollectionName='TehranArasData_20251222'
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        # arasData_df=pd.DataFrame(list(myclient['ArasData']['ArasRawData'].find({},{'_id':False})))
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
        arasSectorData_df=arasSectorData_df[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        arasSectorData_df.fillna('',inplace=True)
        arasSectorData_df=arasSectorData_df[(arasSectorData_df['LONGITUDE']!='')&(arasSectorData_df['LATITUDE']!='')&(arasSectorData_df['AZIMUTH']!='')].copy()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        # arasSectorData_df.to_csv('aras.csv',index=False,encoding='utf-8-sig')
        return(arasSectorData_df)
    except:return(pd.DataFrame())
def tzInfo(dateKey:str,timeKey:str):
    try:return(datetime(int(dateKey[:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(timeKey),0,tzinfo=timezone.utc))
    except:return('')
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
        m+=1
        if m>12:m,y=1,y+1
    return result
def exportCellLevelDailyKpi(dataFilter:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CellLevel_{}_{}'.format(aggType.title(),item))
        pipeline=[{'$match':{'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['y']=pd.to_numeric(df['y'],errors='coerce')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
        else:
            result=[]
            df=pd.DataFrame(columns=['name','x','y'])
        return(200,df)
    except:return(500,pd.DataFrame(columns=['name','x','y']))
# data_df=exportCellLevelDailyKpi({'kpiName':'L_RA_TA_UE_Index0(Hu_Cell)','agg':'Daily','startDate':'20260701','startTime':'00','endDate':'20260701','endTime':'00'},'requestID')[1]
# print(data_df)
@offload
def timingAdvanceDateListExort(reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=reqBody.get('vendor','').title()
        tec=reqBody.get('tec','4G').upper()
        kpi_ts_list=[]
        if (vendor=='Huawei')&(tec=='4G'):kpi_ts_list=list(map(lambda x:x['kpi_ts'].strftime('%Y%m%d'),myclient['kpi_log_data']['ParsKPIDownloader'].find({'agg':'Daily','kpi_name':'L_RA_TA_UE_Index0(Hu_Cell)'},{'_id':False,'kpi_ts':True}).sort('kpi_ts',-1).limit(100)))
        elif (vendor=='Huawei')&(tec=='5G'):kpi_ts_list=list(map(lambda x:x['kpi_ts'].strftime('%Y%m%d'),myclient['kpi_log_data']['ParsKPIDownloader'].find({'agg':'Daily','kpi_name':'Timing_Advance_0_To_78_Meter%(HU_5G_CELL)'},{'_id':False,'kpi_ts':True}).sort('kpi_ts',-1).limit(100)))
        if (vendor=='Ericsson')&(tec=='4G'):kpi_ts_list=list(map(lambda x:x['kpi_ts'].strftime('%Y%m%d'),myclient['kpi_log_data']['ParsKPIDownloader'].find({'agg':'Daily','kpi_name':'pmTaInit2Distr0(ERICSSON_CELL_4G)'},{'_id':False,'kpi_ts':True}).sort('kpi_ts',-1).limit(100)))
        return(200,kpi_ts_list)
    except:return(500,serverErrorMsg)
# print(taDateListExort({'vendor':'huawei','tec':'5G'}))
@offload
def timingAdvanceDateaLayerExort(folderPath:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=reqBody.get('vendor','').title()
        tec=reqBody.get('tec','4G').upper()
        dateKey=reqBody.get('date','')
        siteName=reqBody.get('siteName','').upper()
        if (vendor=='Huawei')&(tec=='4G'):
            colorList=['#00ff00','#1fdf00','#3fc000','#5f9f00','#7f7f00','#9f5f00','#c03f00','#df1f00','#ff0000']
            colorList=['#00ff00',"#9bfc00","#96c000","#eeff01","#ffc400","#ff9900","#d14600","#ff2200",'#ff0000']
            polygonSize=[[0,156],[156,312],[312,624],[624,1092],[1092,2000],[2000,3500],[3500,6700],[6700,14500],[14500,30000]]
            kpiNameList=[
                'L_RA_TA_UE_Index0(Hu_Cell)',
                'L_RA_TA_UE_Index1(Hu_Cell)',
                'L_RA_TA_UE_Index2(Hu_Cell)',
                'L_RA_TA_UE_Index3(Hu_Cell)',
                'L_RA_TA_UE_Index4(Hu_Cell)',
                'L_RA_TA_UE_Index5(Hu_Cell)',
                'L_RA_TA_UE_Index6(Hu_Cell)',
                'L_RA_TA_UE_Index7(Hu_Cell)',
                'L_RA_TA_UE_Index8(Hu_Cell)',
                # 'L_RA_TA_UE_Index9(Hu_Cell)',
                # 'L_RA_TA_UE_Index10(Hu_Cell)',
                # 'L_RA_TA_UE_Index11(Hu_Cell)'
                ]
            kpiData_df=pd.DataFrame()
            for kpiName in kpiNameList:
                data_df=exportCellLevelDailyKpi({'kpiName':kpiName,'agg':'Daily','startDate':dateKey,'startTime':'00','endDate':dateKey,'endTime':'00'},'requestID')[1]
                if data_df.empty:continue
                data_df.rename(columns={'name':'CellName','y':'value'},inplace=True)
                data_df['siteName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:8]
                data_df['SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:9]
                data_df['kpiName']=kpiName
                data_df['DateKey']=dateKey
                data_df=data_df.loc[data_df['siteName']==siteName,['DateKey','siteName','SectorName','CellName','kpiName','value']].copy()
                data_df:pd.DataFrame=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
                kpiData_df=pd.concat([kpiData_df,data_df])
            kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return(404,'Not found data.')
            kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return(404,'Not found data.')
            aras_df=arasDbRead()
            kpiData_df=pd.merge(kpiData_df,aras_df,how='inner',on='SectorName')
            for i in range(0,len(kpiNameList),1):kpiData_df.loc[kpiData_df['kpiName']==kpiNameList[i],['polygonSizeMin','polygonSizeMax','indexID','color']]=[polygonSize[i][0],polygonSize[i][1],i,colorList[i]]
            kpiData_df['LayerName']=kpiData_df['CellName'].str[2:4]+kpiData_df['CellName'].str[-1]
            kpiData_df['LayerNO']=kpiData_df.groupby('SectorName')['LayerName'].transform('nunique')
            kpiData_df['startAllAngel']=(kpiData_df['AZIMUTH']-5*kpiData_df['LayerNO'])
            kpiData_df['endAllAngel']=(kpiData_df['AZIMUTH']+5*kpiData_df['LayerNO'])
            for item in kpiData_df['SectorName'].unique().tolist():
                Azimuth=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'AZIMUTH'].values.tolist()))[0]
                LayerNO=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerNO'].values.tolist()))[0]
                LayerList=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerName'].values.tolist()))
                startAllAngel=Azimuth-5*LayerNO
                if '1L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '1L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '2L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '2L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '3L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='3L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='3L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '5L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '5L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '5L3' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L3'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L3'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            mainDict={}
            kpiData_df.reset_index(inplace=True,drop=True)
            sectorNameList=kpiData_df['SectorName'].unique().tolist()
            sectorNameList.sort()
            for item in sectorNameList:
                sectorTemp_df:pd.DataFrame=kpiData_df[kpiData_df['SectorName']==str(item)].copy()
                sectorTemp_df.reset_index(inplace=True,drop=True)
                featuerList=[]
                cellNameList=sectorTemp_df['CellName'].unique().tolist()
                cellNameList.sort()
                for subItem in cellNameList:
                    temp_df=sectorTemp_df[sectorTemp_df['CellName']==str(subItem)].copy()
                    temp_df=temp_df.sort_values('indexID')
                    temp_df=temp_df.drop_duplicates()
                    temp_df.reset_index(inplace=True,drop=True)
                    if temp_df['value'].sum()==0:break
                    temp_df['CumulativeTA']=temp_df['value'].cumsum()
                    temp_df['TAPersentage']=100*temp_df['value']/temp_df['CumulativeTA'].max()
                    temp_df['TAPersentage']=temp_df['TAPersentage'].round(2)
                    blockValue=0
                    x=0
                    for element in temp_df.to_dict(orient='records'):
                        # print(element)
                        if blockValue>99:break
                        if element['TAPersentage']<1:
                            opacityvalue=0.01
                            colorCode='#ffffff'
                        else:
                            opacityvalue=0.01*element['TAPersentage']
                            colorCode=element['color']
                        featuerList.append(
                            {
                            "type": "Feature",
                            'properties':{
                                'KPI_Date':element['DateKey'],
                                'CellName':element['CellName'],
                                'TA-Value':element['value'],
                                'CumulativeTA':element['CumulativeTA'],
                                'TAPersentage':element['TAPersentage'],
                                'TA-Range':'{}-{}'.format(int(element['polygonSizeMin']),int(element['polygonSizeMax'])),
                                'fill':colorCode,
                                'fill-opacity':opacityvalue
                                },
                            "geometry":{
                                "type": "Polygon",
                                'coordinates':polygonGeneretor(element['LATITUDE'],element['LONGITUDE'],element['polygonSizeMin'],element['polygonSizeMax'],element['startAngel'],element['endAngel'])
                                }
                            }
                        )
                        x+=1
                        blockValue+=element['TAPersentage']
                mainDict[item]={'type':'FeatureCollection','fileName':siteName,'requestID':'requestID','features':featuerList}
            with open('{}/TA.json'.format(folderPath),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
            with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderPath):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderPath)
                        zipf.write(fullPath,relativePath)
            shutil.rmtree(folderPath)
            return(200,'{}.zip'.format(requestID))
        elif (vendor=='Huawei')&(tec=='5G'):
            colorList=['#00ff00','#1fdf00','#3fc000','#5f9f00','#7f7f00','#9f5f00','#c03f00','#df1f00','#ff0000']
            colorList=['#00ff00',"#9bfc00","#96c000","#eeff01","#ffc400","#ff9900","#d14600","#ff2200",'#ff0000']
            polygonSize=[[0,78],[78,156],[156,312],[312,546],[546,1014],[1014,1794],[1794,3354],[3354,7254],[7254,15054]]
            kpiNameList=[
                'Timing_Advance_0_To_78_Meter%(HU_5G_CELL)',
                'Timing_Advance_78_To_156_Meter%(HU_5G_CELL)',
                'Timing_Advance_156_To_312_Meter%(HU_5G_CELL)',
                'Timing_Advance_312_To_546_Meter%(HU_5G_CELL)',
                'Timing_Advance_546_To_1014_Meter%(HU_5G_CELL)',
                'Timing_Advance_1014_To_1794_Meter%(HU_5G_CELL)',
                'Timing_Advance_1794_To_3354_Meter%(HU_5G_CELL)',
                'Timing_Advance_3354_To_7254_Meter%(HU_5G_CELL)',
                'Timing_Advance_7254_To_15054_Meter%(HU_5G_CELL)',
                # 'Timing_Advance_15054_To_30654_Meter%(HU_5G_CELL)',
                ]
            kpiData_df=pd.DataFrame()
            for kpiName in kpiNameList:
                data_df=exportCellLevelDailyKpi({'kpiName':kpiName,'agg':'Daily','startDate':dateKey,'startTime':'00','endDate':dateKey,'endTime':'00'},'requestID')[1]
                if data_df.empty:continue
                data_df.rename(columns={'name':'CellName','y':'value'},inplace=True)
                data_df['siteName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:8]
                data_df['SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:9]
                data_df['kpiName']=kpiName
                data_df['DateKey']=dateKey
                data_df=data_df.loc[data_df['siteName']==siteName,['DateKey','siteName','SectorName','CellName','kpiName','value']].copy()
                data_df:pd.DataFrame=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
                kpiData_df=pd.concat([kpiData_df,data_df])
            kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return(404,'Not found data.')
            kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return(404,'Not found data.')
            aras_df=arasDbRead()
            kpiData_df=pd.merge(kpiData_df,aras_df,how='inner',on='SectorName')
            for i in range(0,len(kpiNameList),1):kpiData_df.loc[kpiData_df['kpiName']==kpiNameList[i],['polygonSizeMin','polygonSizeMax','indexID','color']]=[polygonSize[i][0],polygonSize[i][1],i,colorList[i]]
            kpiData_df['LayerName']=kpiData_df['CellName'].str[2:4]+kpiData_df['CellName'].str[-1]
            kpiData_df['LayerNO']=kpiData_df.groupby('SectorName')['LayerName'].transform('nunique')
            kpiData_df['startAllAngel']=(kpiData_df['AZIMUTH']-5*kpiData_df['LayerNO'])
            kpiData_df['endAllAngel']=(kpiData_df['AZIMUTH']+5*kpiData_df['LayerNO'])
            for item in kpiData_df['SectorName'].unique().tolist():
                Azimuth=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'AZIMUTH'].values.tolist()))[0]
                LayerNO=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerNO'].values.tolist()))[0]
                LayerList=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerName'].values.tolist()))
                startAllAngel=Azimuth-5*LayerNO
                if '1N1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1N1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1N1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '1N2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1N2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1N2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            mainDict={}
            kpiData_df.reset_index(inplace=True,drop=True)
            sectorNameList=kpiData_df['SectorName'].unique().tolist()
            sectorNameList.sort()
            for item in sectorNameList:
                sectorTemp_df:pd.DataFrame=kpiData_df[kpiData_df['SectorName']==str(item)].copy()
                sectorTemp_df.reset_index(inplace=True,drop=True)
                featuerList=[]
                cellNameList=sectorTemp_df['CellName'].unique().tolist()
                cellNameList.sort()
                for subItem in cellNameList:
                    temp_df=sectorTemp_df[sectorTemp_df['CellName']==str(subItem)].copy()
                    temp_df=temp_df.sort_values('indexID')
                    temp_df=temp_df.drop_duplicates()
                    temp_df.reset_index(inplace=True,drop=True)
                    if temp_df['value'].sum()==0:break
                    temp_df['CumulativeTA']=temp_df['value'].cumsum()
                    temp_df['TAPersentage']=100*temp_df['value']/temp_df['CumulativeTA'].max()
                    temp_df['TAPersentage']=temp_df['TAPersentage'].round(2)
                    blockValue=0
                    x=0
                    for element in temp_df.to_dict(orient='records'):
                        if blockValue>99:break
                        if element['TAPersentage']<1:
                            opacityvalue=0.01
                            colorCode='#ffffff'
                        else:
                            opacityvalue=0.01*element['TAPersentage']
                            colorCode=element['color']
                        featuerList.append(
                            {
                            "type": "Feature",
                            'properties':{
                                'KPI_Date':element['DateKey'],
                                'CellName':element['CellName'],
                                'TA-Value':element['value'],
                                'CumulativeTA':element['CumulativeTA'],
                                'TAPersentage':element['TAPersentage'],
                                'TA-Range':'{}-{}'.format(int(element['polygonSizeMin']),int(element['polygonSizeMax'])),
                                'fill':colorCode,
                                'fill-opacity':opacityvalue
                                },
                            "geometry":{
                                "type": "Polygon",
                                'coordinates':polygonGeneretor(element['LATITUDE'],element['LONGITUDE'],element['polygonSizeMin'],element['polygonSizeMax'],element['startAngel'],element['endAngel'])
                                }
                            }
                        )
                        x+=1
                        blockValue+=element['TAPersentage']
                mainDict[item]={'type':'FeatureCollection','fileName':siteName,'requestID':'requestID','features':featuerList}
            with open('{}/TA.json'.format(folderPath),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
            with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderPath):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderPath)
                        zipf.write(fullPath,relativePath)
            shutil.rmtree(folderPath)
            return(200,'{}.zip'.format(requestID))
        elif (vendor=='Ericsson')&(tec=='4G'):
            colorList=['#00ff00','#3df700','#7aee00','#b8e600','#d4d400','#e8c800','#f0bc00','#f8b000','#ffa400','#ff9800','#ff8c00','#ff8000','#ff7400','#ff6800','#ff5c00','#ff5000','#ff4400','#ff3400','#ff1a00','#ff0000']
            polygonSize=[[0,80],[80,230],[230,630],[630,1010],[1010,1640],[1640,2420],[2420,3360],[3360,4450],[4450,5700],[5700,7180],[7180,8740],[8740,10500],[10500,12500],[12500,14600],[14600,16900],[16900,19400],[19400,22000],[22000,24800],[24800,27900],[27900,31100]]            
            kpiNameList=[
                'pmTaInit2Distr0(ERICSSON_CELL_4G)',
                'pmTaInit2Distr1(ERICSSON_CELL_4G)',
                'pmTaInit2Distr2(ERICSSON_CELL_4G)',
                'pmTaInit2Distr3(ERICSSON_CELL_4G)',
                'pmTaInit2Distr4(ERICSSON_CELL_4G)',
                'pmTaInit2Distr5(ERICSSON_CELL_4G)',
                'pmTaInit2Distr6(ERICSSON_CELL_4G)',
                'pmTaInit2Distr7(ERICSSON_CELL_4G)',
                'pmTaInit2Distr8(ERICSSON_CELL_4G)',
                'pmTaInit2Distr9(ERICSSON_CELL_4G)',
                'pmTaInit2Distr10(ERICSSON_CELL_4G)',
                'pmTaInit2Distr11(ERICSSON_CELL_4G)',
                'pmTaInit2Distr12(ERICSSON_CELL_4G)',
                'pmTaInit2Distr13(ERICSSON_CELL_4G)',
                'pmTaInit2Distr14(ERICSSON_CELL_4G)',
                'pmTaInit2Distr15(ERICSSON_CELL_4G)',
                'pmTaInit2Distr16(ERICSSON_CELL_4G)',
                'pmTaInit2Distr17(ERICSSON_CELL_4G)',
                'pmTaInit2Distr18(ERICSSON_CELL_4G)',
                'pmTaInit2Distr19(ERICSSON_CELL_4G)',
                ]
            kpiData_df=pd.DataFrame()
            for kpiName in kpiNameList:
                data_df=exportCellLevelDailyKpi({'kpiName':kpiName,'agg':'Daily','startDate':dateKey,'startTime':'00','endDate':dateKey,'endTime':'00'},'requestID')[1]
                data_df.rename(columns={'name':'CellName','y':'value'},inplace=True)
                if data_df.empty:continue
                data_df['siteName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:8]
                data_df['SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:9]
                data_df['kpiName']=kpiName
                data_df['DateKey']=dateKey
                data_df=data_df.loc[data_df['siteName']==siteName,['DateKey','siteName','SectorName','CellName','kpiName','value']].copy()
                data_df:pd.DataFrame=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
                kpiData_df=pd.concat([kpiData_df,data_df])
            kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return(404,'Not found data.')
            kpiData_df=kpiData_df[kpiData_df['value'].notna()].copy()
            kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return(404,'Not found data.')
            aras_df=arasDbRead()
            kpiData_df=pd.merge(kpiData_df,aras_df,how='inner',on='SectorName')
            for i in range(0,len(kpiNameList),1):kpiData_df.loc[kpiData_df['kpiName']==kpiNameList[i],['polygonSizeMin','polygonSizeMax','indexID','color']]=[polygonSize[i][0],polygonSize[i][1],i,colorList[i]]
            kpiData_df['LayerName']=kpiData_df['CellName'].str[2:4]+kpiData_df['CellName'].str[-1]
            kpiData_df['LayerNO']=kpiData_df.groupby('SectorName')['LayerName'].transform('nunique')
            kpiData_df['startAllAngel']=(kpiData_df['AZIMUTH']-5*kpiData_df['LayerNO'])
            kpiData_df['endAllAngel']=(kpiData_df['AZIMUTH']+5*kpiData_df['LayerNO'])
            for item in kpiData_df['SectorName'].unique().tolist():
                Azimuth=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'AZIMUTH'].values.tolist()))[0]
                LayerNO=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerNO'].values.tolist()))[0]
                LayerList=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerName'].values.tolist()))
                startAllAngel=Azimuth-5*LayerNO
                if '1L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '1L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '2L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '2L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '3L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='3L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='3L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '5L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '5L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
                if '5L3' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L3'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L3'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            mainDict={}
            kpiData_df.reset_index(inplace=True,drop=True)
            sectorNameList=kpiData_df['SectorName'].unique().tolist()
            sectorNameList.sort()
            for item in sectorNameList:
                sectorTemp_df:pd.DataFrame=kpiData_df[kpiData_df['SectorName']==str(item)].copy()
                sectorTemp_df.reset_index(inplace=True,drop=True)
                featuerList=[]
                cellNameList=sectorTemp_df['CellName'].unique().tolist()
                cellNameList.sort()
                for subItem in cellNameList:
                    temp_df=sectorTemp_df[sectorTemp_df['CellName']==str(subItem)].copy()
                    temp_df=temp_df.sort_values('indexID')
                    temp_df=temp_df.drop_duplicates()
                    temp_df.reset_index(inplace=True,drop=True)
                    if temp_df['value'].sum()==0:break
                    temp_df['CumulativeTA']=temp_df['value'].cumsum()
                    temp_df['TAPersentage']=100*temp_df['value']/temp_df['CumulativeTA'].max()
                    temp_df['TAPersentage']=temp_df['TAPersentage'].round(2)
                    blockValue=0
                    x=0
                    for element in temp_df.to_dict(orient='records'):
                        if blockValue>99:break
                        if element['TAPersentage']<1:
                            opacityvalue=0.01
                            colorCode='#ffffff'
                        else:
                            opacityvalue=0.01*element['TAPersentage']
                            colorCode=element['color']
                        featuerList.append(
                            {
                            "type": "Feature",
                            'properties':{
                                'KPI_Date':element['DateKey'],
                                'CellName':element['CellName'],
                                'TA-Value':element['value'],
                                'CumulativeTA':element['CumulativeTA'],
                                'TAPersentage':element['TAPersentage'],
                                'TA-Range':'{}-{}'.format(int(element['polygonSizeMin']),int(element['polygonSizeMax'])),
                                'fill':colorCode,
                                'fill-opacity':opacityvalue
                                },
                            "geometry":{
                                "type": "Polygon",
                                'coordinates':polygonGeneretor(element['LATITUDE'],element['LONGITUDE'],element['polygonSizeMin'],element['polygonSizeMax'],element['startAngel'],element['endAngel'])
                                }
                            }
                        )
                        x+=1
                        blockValue+=element['TAPersentage']
                mainDict[item]={'type':'FeatureCollection','fileName':siteName,'requestID':'requestID','features':featuerList}
            with open('{}/TA.json'.format(folderPath),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
            with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderPath):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderPath)
                        zipf.write(fullPath,relativePath)
            shutil.rmtree(folderPath)
            return(200,'{}.zip'.format(requestID))
        else:return(404,'Not found data.')
    except:return(500,serverErrorMsg)
# print(timingAdvanceDateaLayerExort('Export/Overshoot/zsdfd',{'vendor':'huawei','tec':'5G','date':'20260701','siteName':'th0147'},''))
# start_ts=time.time()
# print(timingAdvanceDateaLayerExort('Export/Overshoot/zsdfd',{'vendor':'ericsson','tec':'4G','date':'20260721','siteName':'th1053'},''))
# print(time.time()-start_ts)

# data_df=exportCellLevelDailyKpi({'kpiName':'Total_Traffic_GB_MAC_Layer(HU_5G_CELL)','agg':'Daily','startDate':'20260720','startTime':'00','endDate':'20260728','endTime':'00'},'requestID')[1]
# data_df.rename(columns={'name':'na_name','y':'value'},inplace=True)
# data_df['value']=data_df.groupby('na_name')['value'].transform('median')
# data_df=data_df[['na_name','value']]
# data_df=data_df.drop_duplicates()
# data_df.reset_index(inplace=True,drop=True)
# data_df.to_csv('Total_Traffic_GB_MAC_Layer.csv',index=False)
# print(data_df)
# data_df=exportCellLevelDailyKpi({'kpiName':'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)','agg':'Daily','startDate':'20260720','startTime':'00','endDate':'20260728','endTime':'00'},'requestID')[1]
# data_df.rename(columns={'name':'na_name','y':'value'},inplace=True)
# data_df['value']=data_df.groupby('na_name')['value'].transform('median')
# data_df=data_df[['na_name','value']]
# data_df=data_df.drop_duplicates()
# data_df.reset_index(inplace=True,drop=True)
# data_df.to_csv('Downlink_User_Throughput_Mbps_RLC_Layer.csv',index=False)

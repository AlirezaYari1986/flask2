from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,math,json,zipfile,shutil
from geopy.distance import geodesic
from datetime import datetime,timezone,timedelta
from calendar import monthrange
import pandas as pd
import numpy as np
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
        # arasCollectionName='TehranArasData_20251222'
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        # arasData_df=pd.DataFrame(list(myclient['ArasData']['ArasRawData'].find({},{'_id':False})))
        arasData_df['city_on_country_divisions']='NonCity'
        arasData_df.loc[arasData_df['city_on_country_divisions']=='تهران','city_on_country_divisions']='City'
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
def exportCellLevelKpi(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
        else:
            result=[]
            df=pd.DataFrame(columns=['name','x','y'])
        return(200,df)
    except:return(500,pd.DataFrame(columns=['name','x','y']))
def exportSectorLevelKpi(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_SectorLevel_{}_{}'.format(aggType.title(),item))
        pipeline=[{'$match':{'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
        else:
            result=[]
            df=pd.DataFrame(columns=['name','x','y'])
        return(200,df)
    except:return(500,pd.DataFrame(columns=['name','x','y']))
def masterData(mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        masterDate,masterCollectionName='',''
        dbList=myclient['TH_MasterDB'].list_collection_names()
        dbList.sort()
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
        master_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SectorName':True,'CellName':True,'RNC':True,'tac':True,'Layer':True,'SectorMissingTechnology':True,'noOfTxAntennas':True})))
        if master_df.empty:master_df=pd.DataFrame(columns=['CellName','SectorName','RNC','tac','noOfTxAntennas','Layer','SectorMissingTechnology'])
        return(200,master_df)
    except:return(500,'ValueError')
# print(masterData()[1])
@offload
def ericssonModernization(folderPath:str,dateTimeDict:dict):
    try:
        # print(folderPath,dateTimeDict)
        startDate:str=dateTimeDict.get('startDate','')
        startTime:str=dateTimeDict.get('startTime','')
        endDate:str=dateTimeDict.get('endDate','')
        endTime:str=dateTimeDict.get('endTime','')
        if (startDate=='')|(startTime=='')|(endDate=='')|(endTime==''):
            today=datetime.now()
            last_week_saturday=(today-timedelta(days=(today.weekday()+2)%7)).date()
            last_week_saturday=last_week_saturday-timedelta(days=7)
            start_ts=datetime.combine(last_week_saturday,datetime.min.time())
            end_ts=start_ts+timedelta(days=4,hours=23)
            startDate=start_ts.strftime('%Y%m%d')
            startTime=start_ts.strftime('%H')
            endDate=end_ts.strftime('%Y%m%d')
            endTime=end_ts.strftime('%H')
        if f'EricssonModernizationData_{startDate}{startTime}_{endDate}{endTime}.zip' in os.listdir(folderPath):return(200,f'EricssonModernizationData_{startDate}{startTime}_{endDate}{endTime}')
        folderPath=os.path.join(f'{folderPath}/EricssonModernizationData_{startDate}{startTime}_{endDate}{endTime}')
        print((f'{folderPath}/EricssonModernizationData_{startDate}{startTime}_{endDate}{endTime}'))
        os.makedirs(folderPath,exist_ok=True)
        planningGeneralTracker_df=pd.read_excel('DependencyFiles/Modernization/Ericsson/General Tracker for all Planning activities-11-16-2026.xlsx')
        sheetMapping={
            'Relocation':'relocationData_df',
            'Tower Change':'towerChangeData_df',
            'Add-Remove Sector':'AddRemoveSectorData_df'
        }
        dataFrames={name:pd.read_excel('DependencyFiles/Modernization/Ericsson/General Tracker for all Planning activities-11-16-2026.xlsx',sheet_name=sheet) for sheet,name in sheetMapping.items()}
        relocationData_df=dataFrames['relocationData_df']
        relocationData_df:pd.DataFrame=relocationData_df.loc[relocationData_df['RL status'].isin(['WF SA Process','CW / TI in Progress','WF Permission']),['New Site Code','RL status']].copy()
        relocationData_df=relocationData_df.drop_duplicates()
        relocationData_df.reset_index(inplace=True,drop=True)
        towerChangeData_df=dataFrames['towerChangeData_df']
        towerChangeData_df:pd.DataFrame=towerChangeData_df.loc[towerChangeData_df['status'].isin(['TSSR In Progress','Property Approval','Implementation In Progress']),['New Site Code','status']].copy()
        towerChangeData_df=towerChangeData_df.drop_duplicates()
        towerChangeData_df.reset_index(inplace=True,drop=True)
        AddRemoveSectorData_df=dataFrames['AddRemoveSectorData_df']
        AddRemoveSectorData_df:pd.DataFrame=AddRemoveSectorData_df.loc[AddRemoveSectorData_df['Status'].isin(['Sent to NI ','Issue site']),['New Site Code','Status']].copy()
        AddRemoveSectorData_df=AddRemoveSectorData_df.drop_duplicates()
        AddRemoveSectorData_df.reset_index(inplace=True,drop=True)
        NBR_df=pd.read_excel('DependencyFiles/Modernization/Ericsson/NBR.xlsx',sheet_name='NBR')
        NBR_df.rename(columns={'New Site':'NewSite'},inplace=True)
        masterData_df=masterData()[1]
        if not masterData_df.empty:
            masterData_df.fillna('',inplace=True)
            masterData_df=masterData_df[(masterData_df['CellName'].str.startswith('TH'))].copy()
            masterData_df=masterData_df.drop_duplicates()
            masterData_df.reset_index(inplace=True,drop=True)
        if not masterData_df.empty:
            masterData_df['Layer']=masterData_df['Layer'].str.replace('-F1','').str.replace('-F2','').str.replace('-F3','')
            ericssonL900NoOfTxAntenna_df:pd.DataFrame=masterData_df.loc[masterData_df['Layer']=='L900',['SectorName','noOfTxAntennas']].copy()
            ericssonL900NoOfTxAntenna_df.rename(columns={'noOfTxAntennas':'L900'},inplace=True)
            ericssonL900NoOfTxAntenna_df=ericssonL900NoOfTxAntenna_df.drop_duplicates(subset='SectorName',keep='first')
            ericssonL900NoOfTxAntenna_df.reset_index(inplace=True,drop=True)
            ericssonL1800NoOfTxAntenna_df:pd.DataFrame=masterData_df.loc[masterData_df['Layer']=='L1800',['SectorName','noOfTxAntennas']].copy()
            ericssonL1800NoOfTxAntenna_df.rename(columns={'noOfTxAntennas':'L1800'},inplace=True)
            ericssonL1800NoOfTxAntenna_df=ericssonL1800NoOfTxAntenna_df.drop_duplicates(subset='SectorName',keep='first')
            ericssonL1800NoOfTxAntenna_df.reset_index(inplace=True,drop=True)
            ericssonL2100NoOfTxAntenna_df:pd.DataFrame=masterData_df.loc[masterData_df['Layer']=='L2100',['SectorName','noOfTxAntennas']].copy()
            ericssonL2100NoOfTxAntenna_df.rename(columns={'noOfTxAntennas':'L2100'},inplace=True)
            ericssonL2100NoOfTxAntenna_df=ericssonL2100NoOfTxAntenna_df.drop_duplicates(subset='SectorName',keep='first')
            ericssonL2100NoOfTxAntenna_df.reset_index(inplace=True,drop=True)
            ericssonL2300NoOfTxAntenna_df:pd.DataFrame=masterData_df.loc[masterData_df['Layer']=='L2300',['SectorName','noOfTxAntennas']].copy()
            ericssonL2300NoOfTxAntenna_df.rename(columns={'noOfTxAntennas':'L2300'},inplace=True)
            ericssonL2300NoOfTxAntenna_df=ericssonL2300NoOfTxAntenna_df.drop_duplicates(subset='SectorName',keep='first')
            ericssonL2300NoOfTxAntenna_df.reset_index(inplace=True,drop=True)
            ericssonL2600NoOfTxAntenna_df:pd.DataFrame=masterData_df.loc[masterData_df['Layer']=='L2600',['SectorName','noOfTxAntennas']].copy()
            ericssonL2600NoOfTxAntenna_df.rename(columns={'noOfTxAntennas':'L2600'},inplace=True)
            ericssonL2600NoOfTxAntenna_df=ericssonL2600NoOfTxAntenna_df.drop_duplicates(subset='SectorName',keep='first')
            ericssonL2600NoOfTxAntenna_df.reset_index(inplace=True,drop=True)
            masterData_df=(masterData_df[['SectorName','RNC','tac','SectorMissingTechnology']].copy()).merge(ericssonL900NoOfTxAntenna_df,how='left',on='SectorName')
            masterData_df=masterData_df.merge(ericssonL1800NoOfTxAntenna_df,how='left',on='SectorName')
            masterData_df=masterData_df.merge(ericssonL2100NoOfTxAntenna_df,how='left',on='SectorName')
            masterData_df=masterData_df.merge(ericssonL2300NoOfTxAntenna_df,how='left',on='SectorName')
            masterData_df=masterData_df.merge(ericssonL2600NoOfTxAntenna_df,how='left',on='SectorName')
            masterData_df.fillna('',inplace=True)
            masterData_df=masterData_df.drop_duplicates()
            masterData_df.reset_index(inplace=True,drop=True)
            masterData_df['MIMO']=''
            masterData_df.loc[(masterData_df['L1800']!='4')&(masterData_df['L1800']!=''),'MIMO']=masterData_df['MIMO']+'|L1800'
            masterData_df.loc[(masterData_df['L2100']!='4')&(masterData_df['L2100']!=''),'MIMO']=masterData_df['MIMO']+'|L2100'
            masterData_df.loc[(masterData_df['L2600']!='4')&(masterData_df['L2600']!=''),'MIMO']=masterData_df['MIMO']+'|L2600'
            masterData_df.loc[masterData_df['MIMO'].str[0]=='|','MIMO']=masterData_df['MIMO'].str[1:]
        else:masterData_df=pd.DataFrame(columns=['SectorName','RNC','tac','SectorMissingTechnology','L900','L1800','L2100','L2300','L2600','MIMO'])
        rrcData_df:pd.DataFrame=exportSectorLevelKpi({'kpiName':'Average_RRC_Connected_Users(EUCell_Eric)','agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
        rrcData_df.rename(columns={'x':'ts','y':'rrc_value','name':'ne_name'},inplace=True)
        rrcData_df['rrc_value']=pd.to_numeric(rrcData_df['rrc_value'],errors='coerce')
        rrcData_df['DateKey']=rrcData_df['ts'].dt.strftime('%Y%m%d')
        rrcData_df['TimeKey']=rrcData_df['ts'].dt.strftime('%H')
        rrcData_df['max_value_per_date']=rrcData_df.groupby(['DateKey','ne_name'])['rrc_value'].transform('max')
        rrcData_df=rrcData_df[rrcData_df['max_value_per_date']==rrcData_df['rrc_value']].copy()
        rrcData_df=rrcData_df.drop_duplicates()
        rrcData_df.reset_index(inplace=True,drop=True)
        
        thr_df:pd.DataFrame=exportSectorLevelKpi({'kpiName':'Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
        thr_df.rename(columns={'x':'ts','y':'thr_value','name':'ne_name'},inplace=True)
        thr_df['thr_value']=pd.to_numeric(thr_df['thr_value'],errors='coerce')
        thr_df['DateKey']=thr_df['ts'].dt.strftime('%Y%m%d')
        thr_df['TimeKey']=thr_df['ts'].dt.strftime('%H')
        
        data_df=pd.merge(rrcData_df,thr_df,how='inner',on=['DateKey','TimeKey','ne_name'])
        data_df['thr_value']=data_df.groupby('ne_name')['thr_value'].transform('median')
        data_df=data_df[data_df['thr_value'].notna()].copy()
        data_df=data_df[['ne_name','thr_value']].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        
        data_df['Label_THR']=''
        data_df.loc[pd.to_numeric(data_df['thr_value'],errors='coerce')<3,'Label_THR']='Less Than 3 Mbps'
        data_df.loc[(pd.to_numeric(data_df['thr_value'],errors='coerce')>=3)&(pd.to_numeric(data_df['thr_value'],errors='coerce')<5),'Label_THR']='3Mbps<=Thr<5Mbps'
        data_df.loc[(pd.to_numeric(data_df['thr_value'],errors='coerce')>=5)&(pd.to_numeric(data_df['thr_value'],errors='coerce')<7),'Label_THR']='5Mbps<=Thr<7Mbps'
        data_df.loc[pd.to_numeric(data_df['thr_value'],errors='coerce')>=7,'Label_THR']='More Than 7 Mbps'
        
        kpiData_df=pd.merge(data_df,masterData_df,how='left',left_on='ne_name',right_on='SectorName')
        kpiData_df['SectorMissingTechnology']=kpiData_df['SectorMissingTechnology'].apply(str)
        kpiData_df['MisingLayerFDD']=kpiData_df.apply(lambda row:True  if (('L1800-F1' in row['SectorMissingTechnology'])|('L1800-F2' in row['SectorMissingTechnology'])|('L2100-F1' in row['SectorMissingTechnology'])|('L2600-F1' in row['SectorMissingTechnology'])|('L2600-F2' in row['SectorMissingTechnology'])) else False,axis=1)
        kpiData_df['MisingLayerTDD']=kpiData_df.apply(lambda row:True  if (('L2300-F1' in row['SectorMissingTechnology'])|('L2300-F2' in row['SectorMissingTechnology'])|('L2300-F3' in row['SectorMissingTechnology'])) else False,axis=1)
        kpiData_df['SiteName']=kpiData_df['ne_name'].str[:-1]
        kpiData_df[['Relocation','AddRemoveSector','TowerChange']]=['','','']
        kpiData_df['Relocation']=kpiData_df.apply(lambda row:True  if (row['SiteName'] in list(relocationData_df['New Site Code'].unique())) else False,axis=1)
        kpiData_df['AddRemoveSector']=kpiData_df.apply(lambda row:True  if (row['SiteName'] in list(AddRemoveSectorData_df['New Site Code'].unique())) else False,axis=1)
        kpiData_df['TowerChange']=kpiData_df.apply(lambda row:True  if (row['SiteName'] in list(towerChangeData_df['New Site Code'].unique())) else False,axis=1)
        kpiData_df=kpiData_df.merge(NBR_df[['Sector','NewSite','Neighbor Sector']],how='left',left_on='ne_name',right_on='Sector')
        kpiData_df.rename(columns={'Neighbor Sector':'NBRSectorName'},inplace=True)
        kpiData_df.fillna('',inplace=True)
        kpiData_df['NBRSiteName']=kpiData_df.apply(lambda row:row['NBRSectorName'][:-1]  if len(str(row['SiteName']))>0 else '',axis=1)
        kpiDataTemp_df=kpiData_df[['SectorName','thr_value','SectorMissingTechnology','L900','L1800','L2100','L2300','L2600','MIMO','MisingLayerFDD','MisingLayerTDD','Relocation','AddRemoveSector','TowerChange']].copy()
        for item in ['SectorName','thr_value','SectorMissingTechnology','L900','L1800','L2100','L2300','L2600','MIMO','MisingLayerFDD','MisingLayerTDD','Relocation','AddRemoveSector','TowerChange']:kpiDataTemp_df.rename(columns={item:'NBR{}'.format(item)},inplace=True)
        kpiData_df=kpiData_df.merge(kpiDataTemp_df,how='left',on='NBRSectorName')
        kpiData_df['Comment']=''
        def MisingLayerFDDComment(row:dict):#L1800-F1,L1800-F2,L2100-F1,L2300-F1,L2300-F2,L2300-F3
            rowFddLayerList=[]
            if 'L1800-F1' in row['SectorMissingTechnology']:rowFddLayerList.append('L1800-F1')
            if 'L1800-F2' in row['SectorMissingTechnology']:rowFddLayerList.append('L1800-F2')
            if 'L2100-F1' in row['SectorMissingTechnology']:rowFddLayerList.append('L2100-F1')
            if 'L2600-F1' in row['SectorMissingTechnology']:rowFddLayerList.append('L2600-F1')
            if 'L2600-F2' in row['SectorMissingTechnology']:rowFddLayerList.append('L2600-F2')
            comment=row['Comment']+f'/MisingLayerFDD('+','.join(rowFddLayerList)+')'
            return(comment)
        kpiData_df['MisingLayerFDDComment']=''
        kpiData_df.loc[kpiData_df['MisingLayerFDD']==True,'Comment']=kpiData_df.apply(lambda row:MisingLayerFDDComment(row),axis=1)
        # kpiData_df.loc[kpiData_df['MisingLayerFDD']==True,'Comment']=kpiData_df['Comment']+'|MisingLayerFDD'
        kpiData_df.loc[kpiData_df['MIMO']!='','Comment']=kpiData_df['Comment']+'/MIMO('+kpiData_df['MIMO']+')'
        def MisingLayerTDDComment(row:dict):#L1800-F1,L1800-F2,L2100-F1,L2300-F1,L2300-F2,L2300-F3
            rowTddLayerList=[]
            if 'L2300-F1' in row['SectorMissingTechnology']:rowTddLayerList.append('L2300-F1')
            if 'L2300-F2' in row['SectorMissingTechnology']:rowTddLayerList.append('L2300-F2')
            if 'L2300-F3' in row['SectorMissingTechnology']:rowTddLayerList.append('L2100-F3')
            comment=row['Comment']+f'/MisingLayerTDD('+','.join(rowTddLayerList)+')'
            return(comment)
        kpiData_df.loc[kpiData_df['MisingLayerTDD']==True,'Comment']=kpiData_df.apply(lambda row:MisingLayerTDDComment(row),axis=1)
        # kpiData_df.loc[kpiData_df['MisingLayerTDD']==True,'Comment']=kpiData_df['Comment']+'/MisingLayerTDD'
        kpiData_df.loc[kpiData_df['AddRemoveSector']==True,'Comment']=kpiData_df['Comment']+'/AddRemoveSector'
        kpiData_df.loc[kpiData_df['Relocation']==True,'Comment']=kpiData_df['Comment']+'/Relocation'
        kpiData_df.loc[kpiData_df['TowerChange']==True,'Comment']=kpiData_df['Comment']+'/TowerChange'
        # kpiData_df.loc[kpiData_df['NBRMIMO']!='','Comment']=kpiData_df['Comment']+'/NBRMIMO('+kpiData_df['NBRMIMO']+')'
        kpiData_df.loc[kpiData_df['NBRMisingLayerFDD']==True,'Comment']=kpiData_df['Comment']+'/NBRMisingLayerFDD'
        kpiData_df.loc[kpiData_df['NBRMisingLayerTDD']==True,'Comment']=kpiData_df['Comment']+'/NBRMisingLayerTDD'
        kpiData_df.loc[kpiData_df['NBRAddRemoveSector']==True,'Comment']=kpiData_df['Comment']+'/NBRAddRemoveSector'
        kpiData_df.loc[kpiData_df['NBRRelocation']==True,'Comment']=kpiData_df['Comment']+'/NBRRelocation'
        kpiData_df.loc[kpiData_df['NBRTowerChange']==True,'Comment']=kpiData_df['Comment']+'/NBRTowerChange'
        kpiData_df.loc[kpiData_df['NewSite']!='','Comment']=kpiData_df['Comment']+'/NewSite'
        kpiData_df.loc[kpiData_df['Comment'].str[0]=='/','Comment']=kpiData_df['Comment'].str[1:]
        kpiData_df['Plan1']=kpiData_df['Comment'].apply(lambda x:'' if str(x)=='' else str(x).split('/')[0])
        kpiData_df['Plan2']=kpiData_df['Comment'].apply(lambda x:'' if len(str(x).split('/'))<2 else str(x).split('/')[1])
        kpiData_df:pd.DataFrame=kpiData_df[['SiteName','SectorName','RNC','tac','thr_value','Label_THR','SectorMissingTechnology','L900','L1800','L2100','L2300','L2600','MIMO','MisingLayerFDD','MisingLayerTDD','Relocation','AddRemoveSector','TowerChange','Sector','NewSite','NBRSectorName','NBRSiteName','NBRthr_value','NBRSectorMissingTechnology','NBRL900','NBRL1800','NBRL2100','NBRL2300','NBRL2600','NBRMisingLayerFDD','NBRMisingLayerTDD','NBRRelocation','NBRAddRemoveSector','NBRTowerChange','Comment','Plan1','Plan2']].copy()
        # kpiData_df=kpiData_df[['SiteName','SectorName','RNC','tac','thr_value','Label_THR','SectorMissingTechnology','L900','L1800','L2100','L2300','L2600','MIMO','MisingLayerFDD','MisingLayerTDD','Relocation','AddRemoveSector','TowerChange','Sector','NewSite','NBRSectorName','NBRSiteName','NBRthr_value','NBRSectorMissingTechnology','NBRL900','NBRL1800','NBRL2100','NBRL2300','NBRL2600','NBRMIMO','NBRMisingLayerFDD','NBRMisingLayerTDD','NBRRelocation','NBRAddRemoveSector','NBRTowerChange','Comment','Plan1','Plan2']].copy()
        kpiData_df.rename(columns={'Comment':'Comment to Total Requirement'},inplace=True)
        kpiData_df.to_csv(f'{folderPath}/EricssonModernizationData_{startDate}{startTime}_{endDate}{endTime}.csv',index=False)
        if len(os.listdir(folderPath))>0:
            with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderPath):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderPath)
                        zipf.write(fullPath,relativePath)
            shutil.rmtree(folderPath)
        else:return(404,'Not found data.')
        return(200,f'EricssonModernizationData_{startDate}{startTime}_{endDate}{endTime}')
    except:return(500,serverErrorMsg)
# ericssonModernization('D:\Backend\Backend_V1.1\Export\Modernization',{})
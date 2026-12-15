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
earthRadius=6371000
def polygonNodeReuse(Lat:float,Long:float,Azimuth:float,ringRadius:int):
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
def ericssonSectorToSectorHo(sourceFilePath:str='DependencyFiles/HO_Data'):
    try:
        data_df=pd.read_csv('{}/EricssonSectorToSectorHOData.csv'.format(sourceFilePath))
        data_df=data_df[data_df['HOAttempValue']!=''].copy()
        data_df=data_df[['SourceSectorName','DestinationSectorName','HOAttempValue']].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        data_df['TotalHoPerSourceSector']=data_df.groupby('SourceSectorName')['HOAttempValue'].transform('sum')
        data_df['HOPercentage']=100*(pd.to_numeric(data_df['HOAttempValue'],errors='coerce').div(pd.to_numeric(data_df['TotalHoPerSourceSector'],errors='coerce')).replace([np.inf,-np.inf],np.nan))
        data_df['HOPercentage']=data_df['HOPercentage'].round(2)
        data_df=data_df.groupby('SourceSectorName',group_keys=False).apply(lambda x:x.nlargest(5,'HOAttempValue'))
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        data_df=data_df[['SourceSectorName','DestinationSectorName','HOAttempValue','HOPercentage']]
        # data_df.to_csv('HoData.csv',index=False)
        # print(data_df)
        return(data_df)
    except:return(pd.DataFrame(columns=['SourceSectorName','DestinationSectorName','HOAttempValue','HOPercentage']))
# print(ericssonSectorToSectorHo())
def ericssonMasterDBDataExport(mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbNameList=myclient['TH_MasterDB'].list_collection_names()
        ericssonMasterDbDate,ericssonMasterDbName='',''
        for item in dbNameList:
            if item.startswith('EricssonLteMasterDB-'):
                if ericssonMasterDbDate=='':
                    try:ericssonMasterDbDate=int(item[-8:])
                    except:continue
                else:
                    try:
                        if int(item[-8:])>ericssonMasterDbDate:ericssonMasterDbDate=int(item[-8:])
                    except:continue
        ericssonMasterDbName='EricssonLteMasterDB-{}'.format(ericssonMasterDbDate)
        masterDB_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonMasterDbName].find({},{'_id':False,'CellName':True,'SectorName':True,'dlChannelBandwidth':True,'SectorTechnology':True,'SectorMissingTechnology':True,'RNC':True,'tac':True,'Owner':True})))
        def strToInt(x:str):
            try:return int(float(x))
            except:return np.nan
        masterDB_df['BW']=masterDB_df.apply(lambda row:strToInt(row['dlChannelBandwidth']),axis=1)
        masterDB_df['BW']=masterDB_df.groupby('SectorName')['BW'].transform('sum').apply(int)
        masterDB_df['Tac']=masterDB_df['tac']
        masterDB_df=masterDB_df[['SectorName','BW','SectorMissingTechnology','RNC','Tac','Owner']].copy()
        masterDB_df=masterDB_df.drop_duplicates()
        masterDB_df.reset_index(inplace=True,drop=True)
        return(masterDB_df)
    except:return(pd.DataFrame(columns=['SectorName','BW','SectorMissingTechnology','RNC','Tac','Owner']))
def ericssonLoadBalancingDataToJson(outPutFolderPath:str,data_df:pd.DataFrame,sourceFilePath:str='Export',mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        # data_df=pd.read_csv('{}/final.csv'.format(sourceFilePath))
        # data_df['HOAttempValue']=data_df['HOAttempValue'].apply(int)
        data_df:pd.DataFrame=data_df.loc[pd.to_numeric(data_df['SourceThroughput'],errors='coerce').notna(),['SourceSector','TargetSector','HOAttempValue','HOPercentage','SourcePayload','SourceThroughput','SourceBW','SourcePPM','SourceMissingLayer']].copy()
        hoData_df=data_df[['SourceSector','TargetSector','HOAttempValue','HOPercentage']].copy()
        hoData_df:pd.DataFrame=hoData_df.drop_duplicates()
        hoData_df.reset_index(inplace=True,drop=True)
        hoData_df=hoData_df.groupby('SourceSector').apply(
            lambda x:','.join("{}:{}({})".format(row['TargetSector'],row['HOAttempValue'],row['HOPercentage']) for _,row in x.iterrows())
            ).reset_index()
        hoData_df.columns=['SourceSector','DestinationData']
        data_df:pd.DataFrame=data_df[['SourceSector','SourcePayload','SourceThroughput','SourceBW','SourcePPM','SourceMissingLayer']].copy()
        data_df=pd.merge(data_df,hoData_df,how='left',on='SourceSector')
        # aras_df=arasDbRead('mongodb://localhost:27017/','tehran')
        aras_df=arasDbRead()
        data_df=pd.merge(data_df,aras_df[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']].copy(),how='inner',left_on='SourceSector',right_on='SectorName')
        data_df:pd.DataFrame=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        data_df.fillna('',inplace=True)
        # Throughput
        colorList=[
            '#000000',
            '#ff0000',
            '#ffc000',
            '#ffff00',
            '#00ff00',
            '#00b0ff'
            ]
        throughputThresholdList=[
            [7,-1000],
            [9,7],
            [11,9],
            [13,11],
            [17,13],
            [1000000,17]
            ]
        for i in range(0,len(colorList),1):data_df.loc[((data_df['SourceThroughput']<throughputThresholdList[i][0])&(data_df['SourceThroughput']>=throughputThresholdList[i][1])),'color']=colorList[i]
        data_df:pd.DataFrame=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        data_df.fillna('',inplace=True)
        if len(data_df)>0:
            dataDictList=data_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            featuresDictList=[]
            for element in dataDictList:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=element['SectorName']
                DestinationData=element['DestinationData']
                DestinationDataValue={}
                if DestinationData!='':
                    DestinationData=str(DestinationData).split(',')
                    for item in DestinationData:DestinationDataValue[item.split(':')[0]]=item.split(':')[1]
                else:print(element['SectorName'])
                propertiesDict['DestinationData']=DestinationDataValue
                propertiesDict['DL_Throughput']=element['SourceThroughput']
                propertiesDict['color']=element['color']
                propertiesDict['BW']=element['SourceBW']
                propertiesDict['MissingLayer']=element['SourceMissingLayer']
                propertiesDict['SectorCenterPoint']=[(to_float(element['LONGITUDE'])+(180*50/(math.pi*earthRadius*math.cos(to_float(element['LATITUDE'])*math.pi/180)))*math.sin(math.pi*(to_int(to_float(element['AZIMUTH'])))/180)),(to_float(element['LATITUDE'])+(180*50/(math.pi*earthRadius))*math.cos(math.pi*(to_int(to_float(element['AZIMUTH'])))/180))]
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonNodeReuse(to_float(element['LATITUDE']),to_float(element['LONGITUDE']),to_int(to_float(element['AZIMUTH'])),70)
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open('{}/THR.json'.format(outPutFolderPath),'w') as outfile:json.dump(mainDict,outfile,indent=4)
        # Payload
        colorList=[
            '#000000',
            '#ff0000',
            '#ffc000',
            '#ffff00',
            '#00ff00',
            '#00b0ff'
            ]
        throughputThresholdList=[
            [100000,80],
            [80,70],
            [70,60],
            [60,50],
            [50,40],
            [40,-10]
            ]
        for i in range(0,len(colorList),1):data_df.loc[((data_df['SourcePayload']<throughputThresholdList[i][0])&(data_df['SourcePayload']>=throughputThresholdList[i][1])),'color']=colorList[i]
        data_df:pd.DataFrame=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        data_df.fillna('',inplace=True)
        if len(data_df)>0:
            dataDictList=data_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            featuresDictList=[]
            for element in dataDictList:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=element['SectorName']
                DestinationData=element['DestinationData']
                DestinationDataValue={}
                if DestinationData!='':
                    DestinationData=str(DestinationData).split(',')
                    for item in DestinationData:DestinationDataValue[item.split(':')[0]]=item.split(':')[1]
                else:print(element['SectorName'])
                propertiesDict['DestinationData']=DestinationDataValue
                propertiesDict['DL_Traffic']=element['SourcePayload']
                propertiesDict['color']=element['color']
                propertiesDict['BW']=element['SourceBW']
                propertiesDict['SourcePPM']=element['SourcePPM']
                propertiesDict['MissingLayer']=element['SourceMissingLayer']
                propertiesDict['SectorCenterPoint']=[(to_float(element['LONGITUDE'])+(180*50/(math.pi*earthRadius*math.cos(to_float(element['LATITUDE'])*math.pi/180)))*math.sin(math.pi*(to_int(to_float(element['AZIMUTH'])))/180)),(to_float(element['LATITUDE'])+(180*50/(math.pi*earthRadius))*math.cos(math.pi*(to_int(to_float(element['AZIMUTH'])))/180))]
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonNodeReuse(to_float(element['LATITUDE']),to_float(element['LONGITUDE']),to_int(to_float(element['AZIMUTH'])),100)
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open('{}/Payload.json'.format(outPutFolderPath),'w') as outfile:json.dump(mainDict,outfile,indent=4)
    except:print('Error')
# ericssonLoadBalancingDataToJson('Export')
def ericssonLoadBalancingBaseOnPayloadBHKpiData(dateTimeDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        timeType:str=dateTimeDict.get('timeType','continuousTime')
        if timeType=='continuousTime':
            startDate:str=dateTimeDict.get('startDate','20260801')
            startTime:str=dateTimeDict.get('startTime','00')
            endDate:str=dateTimeDict.get('endDate','20260805')
            endTime:str=dateTimeDict.get('endTime','23')
            kpiName='DL_Traffic(GB)(EUCell_Eric)'
            payloadRawData_df:pd.DataFrame=exportSectorLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
            payloadRawData_df.rename(columns={'name':'SectorName','x':'ts','y':'value'},inplace=True)
            kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Numerator)'
            thrNumData_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
            thrNumData_df.rename(columns={'name':'CellName','x':'ts','y':'num_value'},inplace=True)
            kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Denominator)'
            thrDenumData_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
            thrDenumData_df.rename(columns={'name':'CellName','x':'ts','y':'denum_value'},inplace=True)
            thrData_df=pd.merge(thrNumData_df,thrDenumData_df,how='inner',on=['ts','CellName'])
        elif timeType=='fixTime':
            startDate:str=dateTimeDict.get('startDate','20260801')
            endDate:str=dateTimeDict.get('endDate','20260805')
            hoursList:list[str]=dateTimeDict.get('hours',[])
            startDate=datetime.strptime(startDate,'%Y%m%d').date()
            endDate=datetime.strptime(endDate,'%Y%m%d').date()
            currentDate=startDate
            payloadRawData_df=pd.DataFrame()
            thrNumData_df=pd.DataFrame()
            thrDenumData_df=pd.DataFrame()
            while currentDate<=endDate:
                for item in hoursList:
                    kpiName='DL_Traffic(GB)(EUCell_Eric)'
                    tempdata_df:pd.DataFrame=exportSectorLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':currentDate.strftime('%Y%m%d'),'startTime':item,'endDate':currentDate.strftime('%Y%m%d'),'endTime':item})[1]
                    payloadRawData_df=pd.concat([payloadRawData_df,tempdata_df])
                for item in hoursList:
                    kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Numerator)'
                    tempdata_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':currentDate.strftime('%Y%m%d'),'startTime':item,'endDate':currentDate.strftime('%Y%m%d'),'endTime':item})[1]
                    thrNumData_df=pd.concat([thrNumData_df,tempdata_df])
                for item in hoursList:
                    kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Denominator)'
                    tempdata_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':currentDate.strftime('%Y%m%d'),'startTime':item,'endDate':currentDate.strftime('%Y%m%d'),'endTime':item})[1]
                    thrDenumData_df=pd.concat([thrDenumData_df,tempdata_df])
                currentDate+=timedelta(days=1)
            payloadRawData_df.rename(columns={'name':'SectorName','x':'ts','y':'value'},inplace=True)
            thrNumData_df.rename(columns={'name':'CellName','x':'ts','y':'num_value'},inplace=True)
            thrDenumData_df.rename(columns={'name':'CellName','x':'ts','y':'denum_value'},inplace=True)
            thrData_df=pd.merge(thrNumData_df,thrDenumData_df,how='inner',on=['ts','CellName'])
        '''
        if timeType=='continuousTime':
            startDate,startTime,endDate,endTime=dateTimeDict['startDate'],dateTimeDict['startTime'],dateTimeDict['endDate'],dateTimeDict['endTime']
            kpiName='DL_Traffic(GB)(EUCell_Eric)'
            payloadRawData_df:pd.DataFrame=exportSectorLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
            payloadRawData_df.rename(columns={'name':'SectorName','x':'ts','y':'value'},inplace=True)
            kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Numerator)'
            thrNumData_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
            thrNumData_df.rename(columns={'name':'CellName','x':'ts','y':'num_value'},inplace=True)
            kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Denominator)'
            thrDenumData_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime})[1]
            thrDenumData_df.rename(columns={'name':'CellName','x':'ts','y':'denum_value'},inplace=True)
            thrData_df=pd.merge(thrNumData_df,thrDenumData_df,how='inner',on=['ts','CellName'])
        elif timeType=='fixTime':
            startDate,endDate,hoursList=dateTimeDict['startDate'],dateTimeDict['endDate'],dateTimeDict['hours']
            startDate=datetime.strptime(startDate,'%Y%m%d').date()
            endDate=datetime.strptime(endDate,'%Y%m%d').date()
            currentDate=startDate
            payloadRawData_df=pd.DataFrame()
            thrNumData_df=pd.DataFrame()
            thrDenumData_df=pd.DataFrame()
            while currentDate<=endDate:
                for item in hoursList:
                    kpiName='DL_Traffic(GB)(EUCell_Eric)'
                    tempdata_df:pd.DataFrame=exportSectorLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':currentDate.strftime('%Y%m%d'),'startTime':item,'endDate':currentDate.strftime('%Y%m%d'),'endTime':item})[1]
                    payloadRawData_df=pd.concat([payloadRawData_df,tempdata_df])
                for item in hoursList:
                    kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Numerator)'
                    tempdata_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':currentDate.strftime('%Y%m%d'),'startTime':item,'endDate':currentDate.strftime('%Y%m%d'),'endTime':item})[1]
                    thrNumData_df=pd.concat([thrNumData_df,tempdata_df])
                for item in hoursList:
                    kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Denominator)'
                    tempdata_df:pd.DataFrame=exportCellLevelKpi({'kpiName':kpiName,'agg':'hourly','startDate':currentDate.strftime('%Y%m%d'),'startTime':item,'endDate':currentDate.strftime('%Y%m%d'),'endTime':item})[1]
                    thrDenumData_df=pd.concat([thrDenumData_df,tempdata_df])
                currentDate+=timedelta(days=1)
            payloadRawData_df.rename(columns={'name':'SectorName','x':'ts','y':'value'},inplace=True)
            thrNumData_df.rename(columns={'name':'CellName','x':'ts','y':'num_value'},inplace=True)
            thrDenumData_df.rename(columns={'name':'CellName','x':'ts','y':'denum_value'},inplace=True)
            thrData_df=pd.merge(thrNumData_df,thrDenumData_df,how='inner',on=['ts','CellName'])
        '''
        # print(payloadRawData_df)
        # print(thrData_df)
        payloadRawData_df['value']=pd.to_numeric(payloadRawData_df['value'],errors='coerce')
        thrData_df['num_value']=pd.to_numeric(thrData_df['num_value'],errors='coerce')
        thrData_df['denum_value']=pd.to_numeric(thrData_df['denum_value'],errors='coerce')
        payloadRawData_df['DateKey']=payloadRawData_df['ts'].dt.strftime('%Y%m%d')
        payloadRawData_df['TimeKey']=payloadRawData_df['ts'].dt.strftime('%H')
        thrData_df['DateKey']=thrData_df['ts'].dt.strftime('%Y%m%d')
        thrData_df['TimeKey']=thrData_df['ts'].dt.strftime('%H')
        
        BHPayloadData_df:pd.DataFrame=payloadRawData_df[payloadRawData_df['value']==payloadRawData_df.groupby(['DateKey','SectorName'])['value'].transform(max)].copy()
        BHPayloadData_df=BHPayloadData_df[['DateKey','TimeKey','SectorName','value']].copy()
        BHPayloadData_df=BHPayloadData_df.drop_duplicates()
        BHPayloadData_df.reset_index(inplace=True,drop=True)
        # BHPayloadData_df.to_csv('BHPayloadData_df.csv')
        payloadData_df:pd.DataFrame=BHPayloadData_df.copy()
        payloadData_df['Pay_median_value']=payloadData_df.groupby('SectorName')['value'].transform('median')
        payloadData_df=payloadData_df[['SectorName','Pay_median_value']].copy()
        payloadData_df=payloadData_df.drop_duplicates()
        payloadData_df.reset_index(inplace=True,drop=True)
        payloadData_df['payload_contribution_value']=100*(1-((payloadData_df['Pay_median_value'].sum()-payloadData_df['Pay_median_value'])/payloadData_df['Pay_median_value'].sum()))
        
        thrIntraSectorData_df=thrData_df.copy()
        thrInterSectorData_df=thrData_df.copy()
        thrInterSectorData_df['SectorName']=thrInterSectorData_df['CellName'].str[0:2]+thrInterSectorData_df['CellName'].str[4:9]
        thrInterSectorData_df['denum_value']=pd.to_numeric(thrInterSectorData_df['denum_value'],errors='coerce')
        thrInterSectorData_df['denum_value']=thrInterSectorData_df.groupby(['DateKey','TimeKey','SectorName'])['denum_value'].transform('sum')
        thrInterSectorData_df['num_value']=pd.to_numeric(thrInterSectorData_df['num_value'],errors='coerce')
        thrInterSectorData_df['num_value']=thrInterSectorData_df.groupby(['DateKey','TimeKey','SectorName'])['num_value'].transform('sum')
        thrInterSectorData_df['value']=(pd.to_numeric(thrInterSectorData_df['num_value'],errors='coerce').div(pd.to_numeric(thrInterSectorData_df['denum_value'],errors='coerce')).replace([np.inf,-np.inf],np.nan)).round(5)
        thrInterSectorData_df=thrInterSectorData_df[['DateKey','TimeKey','SectorName','num_value','denum_value','value']].copy()
        thrInterSectorData_df=thrInterSectorData_df.drop_duplicates()
        thrInterSectorData_df.reset_index(inplace=True,drop=True)
        kpiData_df=pd.merge(BHPayloadData_df[['DateKey','TimeKey','SectorName']].copy(),thrInterSectorData_df,how='left',on=['DateKey','TimeKey','SectorName'])
        kpiData_df['THR_mean_value']=kpiData_df.groupby('SectorName')['value'].transform('mean')
        kpiData_df['THR_num_mean_value']=kpiData_df.groupby('SectorName')['num_value'].transform('mean')
        kpiData_df['THR_denum_mean_value']=kpiData_df.groupby('SectorName')['denum_value'].transform('mean')
        kpiData_df=kpiData_df[['SectorName','THR_num_mean_value','THR_denum_mean_value','THR_mean_value']].copy()
        kpiData_df=kpiData_df.drop_duplicates()
        kpiData_df.reset_index(inplace=True,drop=True)
        kpiData_df['THR_pro_level_value']=kpiData_df['THR_num_mean_value'].sum()/kpiData_df['THR_denum_mean_value'].sum()
        total_num=kpiData_df['THR_num_mean_value'].sum()
        total_denum=kpiData_df['THR_denum_mean_value'].sum()
        kpiData_df['THR_pro_level_value2']=(total_num-kpiData_df['THR_num_mean_value'])/(total_denum-kpiData_df['THR_denum_mean_value'])
        kpiData_df['THR_contribution_value']=100*(1-(kpiData_df['THR_pro_level_value2']/kpiData_df['THR_pro_level_value']))
        data_df=pd.merge(kpiData_df,payloadData_df,how='left',on=['SectorName'])
        data_df=data_df[['SectorName','THR_mean_value','THR_contribution_value','Pay_median_value','payload_contribution_value']].copy()
        data_df:pd.DataFrame=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        
        thrIntraSectorData_df['SectorName']=thrIntraSectorData_df['CellName'].str[0:2]+thrIntraSectorData_df['CellName'].str[4:9]
        intraSectorkpiData_df=pd.merge(BHPayloadData_df[['DateKey','TimeKey','SectorName']].copy(),thrIntraSectorData_df,how='left',on=['DateKey','TimeKey','SectorName'])
        intraSectorkpiData_df['value']=(pd.to_numeric(intraSectorkpiData_df['num_value'],errors='coerce').div(pd.to_numeric(intraSectorkpiData_df['denum_value'],errors='coerce')).replace([np.inf,-np.inf],np.nan)).round(5)
        intraSectorkpiData_df['THR_mean_value']=intraSectorkpiData_df.groupby('CellName')['value'].transform('mean')
        intraSectorkpiData_df=intraSectorkpiData_df[['SectorName','CellName','THR_mean_value']].copy()
        intraSectorkpiData_df['THR_mean_value_min']=intraSectorkpiData_df.groupby('SectorName')['THR_mean_value'].transform('min')
        intraSectorkpiData_df['THR_intra_Delta']=intraSectorkpiData_df['THR_mean_value']-intraSectorkpiData_df['THR_mean_value_min']
        intraSectorkpiData_df:pd.DataFrame=intraSectorkpiData_df.drop_duplicates()
        intraSectorkpiData_df.reset_index(inplace=True,drop=True)
        intraSectorkpiData_df:pd.DataFrame=intraSectorkpiData_df[intraSectorkpiData_df['THR_intra_Delta']==intraSectorkpiData_df.groupby('SectorName')['THR_intra_Delta'].transform(max)].copy()
        intraSectorkpiData_df:pd.DataFrame=intraSectorkpiData_df[['SectorName','THR_intra_Delta']].copy()
        intraSectorkpiData_df:pd.DataFrame=intraSectorkpiData_df.drop_duplicates()
        intraSectorkpiData_df.reset_index(inplace=True,drop=True)
        # intraSectorkpiData_df.to_csv('xxxxxxx.csv')
        data_df=pd.merge(data_df,intraSectorkpiData_df,how='left',on='SectorName')
        data_df.sort_values('THR_contribution_value',inplace=True)
        # data_df.to_csv('finalLoadBalancData.csv',index=False)
        return(data_df)
    except:return(pd.DataFrame(columns=['SectorName','THR_mean_value','THR_contribution_value','Pay_median_value','payload_contribution_value','THR_intra_Delta']))
@offload
def ericssonLoadBalancingBaseOnPayloadBH(folderPath:str,dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        timeType:str=dataDict.get('timeType','continuousTime')
        timeType:str=dataDict.get('timeType','continuousTime')
        startDate:str=dataDict.get('startDate','')
        startTime:str=dataDict.get('startTime','')
        endDate:str=dataDict.get('endDate','')
        endTime:str=dataDict.get('endTime','')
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
            dataDict['startDate']=startDate
            dataDict['startTime']=startTime
            dataDict['endDate']=endDate
            dataDict['endTime']=endTime
        hoursList:list[str]=dataDict.get('hours',[])
        print(dataDict)
        if timeType=='continuousTime':
            fileName='ericssonLoadBalance_{}_{}{}{}{}'.format(timeType,startDate,startTime,endDate,endTime)
        elif timeType=='fixTime':
            hoursList.sort()
            fileName='ericssonLoadBalance_{}_{}{}{}'.format(timeType,startDate,endDate,''.join(hoursList))
        folderAddress='{}/{}'.format(folderPath,fileName)
        if '{}.zip'.format(fileName) in os.listdir(folderPath):
            return(200,'{}.zip'.format(fileName))
        else:
            folderPath=folderAddress
            os.makedirs(folderAddress,exist_ok=True)
        # kpiRawData_df=pd.read_csv('finalLoadBalancData.csv')
        kpiRawData_df=ericssonLoadBalancingBaseOnPayloadBHKpiData(dataDict)
        # print(kpiRawData_df)
        # kpiRawData_df=pd.read_csv('dataPayloadBase.csv')
        kpiRawData_df=kpiRawData_df.sort_values('THR_contribution_value')
        kpiRawData_df.reset_index(inplace=True,drop=True)
        kpiRawData_df['rank']=kpiRawData_df.index
        kpiRawData_df['rank']=kpiRawData_df['rank']+1
        kpiData_df:pd.DataFrame=kpiRawData_df.copy()
        hoData_df=ericssonSectorToSectorHo()
        for item in kpiData_df.columns.tolist():
            if item!='SectorName':kpiData_df.rename(columns={item:'{}_Source'.format(item)},inplace=True)
        final_df=pd.merge(hoData_df,kpiData_df,how='inner',left_on='SourceSectorName',right_on='SectorName')
        kpiData_df:pd.DataFrame=kpiRawData_df.copy()
        for item in kpiData_df.columns.tolist():
            if item!='SectorName':kpiData_df.rename(columns={item:'{}_Target'.format(item)},inplace=True)
        final_df=pd.merge(final_df,kpiData_df,how='inner',left_on='DestinationSectorName',right_on='SectorName')
        final_df:pd.DataFrame=final_df[['SourceSectorName','DestinationSectorName','HOAttempValue','HOPercentage','Pay_median_value_Source','THR_mean_value_Source','THR_intra_Delta_Source','THR_contribution_value_Source','rank_Source','THR_mean_value_Target','Pay_median_value_Target']].copy()
        final_df=final_df.sort_values('rank_Source')
        final_df=final_df.drop_duplicates()
        final_df.reset_index(inplace=True,drop=True)
        final_df['hoRank']=np.nan
        final_df['hoRank']=''
        final_df.loc[final_df['HOAttempValue']==final_df.groupby('SourceSectorName')['HOAttempValue'].transform('max'),'hoRank']='max'
        final_df['THR_Delta']=final_df['THR_mean_value_Source']-final_df['THR_mean_value_Target']
        final_df['THR_Delta']=final_df['THR_Delta'].abs()
        final_df.rename(columns={
            'SourceSectorName':'SourceSector',
            'DestinationSectorName':'TargetSector',
            'Pay_median_value_Source':'SourcePayload',
            'Pay_median_value_Target':'TargetPayload',
            'THR_mean_value_Source':'SourceThroughput',
            'THR_intra_Delta_Source':'SourceIntraTHR_Delta',
            'THR_mean_value_Target':'TargetThroughput',
            'THR_contribution_value_Source':'SourceTHRContribution',
            'rank_Source':'SourceSectorRank'
            },inplace=True)
        masterDB_df=ericssonMasterDBDataExport()
        masterDB_df=masterDB_df[['SectorName','BW','SectorMissingTechnology']].copy()
        final_df=pd.merge(final_df,masterDB_df,how='left',left_on='SourceSector',right_on='SectorName')
        final_df.rename(columns={
            'BW':'SourceBW',
            'SectorMissingTechnology':'SourceMissingLayer'
            },inplace=True)
        final_df=pd.merge(final_df,masterDB_df,how='left',left_on='TargetSector',right_on='SectorName')
        final_df.rename(columns={
            'BW':'TargetBW',
            'SectorMissingTechnology':'TargetMissingLayer'
            },inplace=True)
        final_df:pd.DataFrame=final_df[['SourceSector','TargetSector','HOAttempValue','HOPercentage','SourcePayload','SourceThroughput','SourceIntraTHR_Delta','SourceTHRContribution','SourceSectorRank','TargetThroughput','TargetPayload','hoRank','THR_Delta','SourceBW','SourceMissingLayer','TargetBW','TargetMissingLayer']].copy()
        final_df=final_df.sort_values('SourceSectorRank')
        final_df=final_df.drop_duplicates()
        final_df.reset_index(inplace=True,drop=True)
        category1_df:pd.DataFrame=final_df[final_df['hoRank']=='max'].copy()
        category1_df.reset_index(inplace=True,drop=True)
        category1_df=category1_df.loc[(category1_df['SourceSectorRank']>0)&(category1_df['SourceSectorRank']<=50),:]
        category1_df=category1_df.sort_values('THR_Delta',ascending=False)
        category1_df.reset_index(inplace=True,drop=True)
        category1_df['Category']='1'
        category1_df['Comment_interSector']=''
        category1_df.loc[(category1_df['THR_Delta']>=8),'Comment_interSector']='UB,W1'
        category1_df.loc[(5<=category1_df['THR_Delta'])&(category1_df['THR_Delta']<8),'Comment_interSector']='UB,W2'
        category1_df.loc[(3<=category1_df['THR_Delta'])&(category1_df['THR_Delta']<5),'Comment_interSector']='UB,W3'
        category1_df.loc[(category1_df['THR_Delta']<3),'Comment_interSector']='B,W4'
        category1_df['Comment_intraSector']=''
        category1_df.loc[(category1_df['SourceIntraTHR_Delta']>=8),'Comment_intraSector']='UB,W1'
        category1_df.loc[(5<=category1_df['SourceIntraTHR_Delta'])&(category1_df['SourceIntraTHR_Delta']<8),'Comment_intraSector']='UB,W2'
        category1_df.loc[(3<=category1_df['SourceIntraTHR_Delta'])&(category1_df['SourceIntraTHR_Delta']<5),'Comment_intraSector']='UB,W3'
        category1_df.loc[(category1_df['SourceIntraTHR_Delta']<3),'Comment_intraSector']='B,W4'
        category1_df['indexKey']=category1_df.index
        # category1_df.to_csv('Export/Category1.csv'.format(startDate),index=False)
        
        category2_df:pd.DataFrame=final_df[final_df['hoRank']=='max'].copy()
        category2_df.reset_index(inplace=True,drop=True)
        category2_df=category2_df.loc[(category2_df['SourceSectorRank']>50)&(category2_df['SourceSectorRank']<=150),:]
        category2_df=category2_df.sort_values('THR_Delta',ascending=False)
        category2_df.reset_index(inplace=True,drop=True)
        category2_df['Category']='2'
        category2_df['Comment_interSector']=''
        category2_df.loc[(category2_df['THR_Delta']>=8),'Comment_interSector']='UB,W1'
        category2_df.loc[(5<=category2_df['THR_Delta'])&(category2_df['THR_Delta']<8),'Comment_interSector']='UB,W2'
        category2_df.loc[(3<=category2_df['THR_Delta'])&(category2_df['THR_Delta']<5),'Comment_interSector']='UB,W3'
        category2_df.loc[(category2_df['THR_Delta']<3),'Comment_interSector']='B,W4'
        category2_df['Comment_intraSector']=''
        category2_df.loc[(category2_df['SourceIntraTHR_Delta']>=8),'Comment_intraSector']='UB,W1'
        category2_df.loc[(5<=category2_df['SourceIntraTHR_Delta'])&(category2_df['SourceIntraTHR_Delta']<8),'Comment_intraSector']='UB,W2'
        category2_df.loc[(3<=category2_df['SourceIntraTHR_Delta'])&(category2_df['SourceIntraTHR_Delta']<5),'Comment_intraSector']='UB,W3'
        category2_df.loc[(category2_df['SourceIntraTHR_Delta']<3),'Comment_intraSector']='B,W4'
        category2_df['indexKey']=len(category1_df.index)+(category2_df.index)
        # category2_df.to_csv('Export/Category2.csv'.format(startDate),index=False)
        
        category3_df:pd.DataFrame=final_df[final_df['hoRank']=='max'].copy()
        category3_df.reset_index(inplace=True,drop=True)
        category3_df=category3_df.loc[150:300,:]
        category3_df=category3_df.sort_values('THR_Delta',ascending=False)
        category3_df.reset_index(inplace=True,drop=True)
        category3_df['Category']='3'
        category3_df['Comment_interSector']=''
        category3_df.loc[(category3_df['THR_Delta']>=8),'Comment_interSector']='UB,W1'
        category3_df.loc[(5<=category3_df['THR_Delta'])&(category3_df['THR_Delta']<8),'Comment_interSector']='UB,W2'
        category3_df.loc[(3<=category3_df['THR_Delta'])&(category3_df['THR_Delta']<5),'Comment_interSector']='UB,W3'
        category3_df.loc[(category3_df['THR_Delta']<3),'Comment_interSector']='B,W4'
        category3_df['Comment_intraSector']=''
        category3_df.loc[(category3_df['SourceIntraTHR_Delta']>=8),'Comment_intraSector']='UB,W1'
        category3_df.loc[(5<=category3_df['SourceIntraTHR_Delta'])&(category3_df['SourceIntraTHR_Delta']<8),'Comment_intraSector']='UB,W2'
        category3_df.loc[(3<=category3_df['SourceIntraTHR_Delta'])&(category3_df['SourceIntraTHR_Delta']<5),'Comment_intraSector']='UB,W3'
        category3_df.loc[(category3_df['SourceIntraTHR_Delta']<3),'Comment_intraSector']='B,W4'
        category3_df['indexKey']=category3_df.index
        category3_df['indexKey']=len(category1_df.index)+len(category2_df.index)+category3_df.index
        # category3_df.to_csv('Export/Category3.csv'.format(startDate),index=False)
        
        category4_df:pd.DataFrame=final_df[final_df['hoRank']=='max'].copy()
        category4_df.reset_index(inplace=True,drop=True)
        category4_df=category4_df.loc[300:600,:]
        category4_df=category4_df.sort_values('THR_Delta',ascending=False)
        category4_df.reset_index(inplace=True,drop=True)
        category4_df['Category']='4'
        category4_df['Comment_interSector']=''
        category4_df.loc[(category4_df['THR_Delta']>=8),'Comment_interSector']='UB,W1'
        category4_df.loc[(5<=category4_df['THR_Delta'])&(category4_df['THR_Delta']<8),'Comment_interSector']='UB,W2'
        category4_df.loc[(3<=category4_df['THR_Delta'])&(category4_df['THR_Delta']<5),'Comment_interSector']='UB,W3'
        category4_df.loc[(category4_df['THR_Delta']<3),'Comment_interSector']='B,W4'
        category4_df['Comment_intraSector']=''
        category4_df.loc[(category4_df['SourceIntraTHR_Delta']>=8),'Comment_intraSector']='UB,W1'
        category4_df.loc[(5<=category4_df['SourceIntraTHR_Delta'])&(category4_df['SourceIntraTHR_Delta']<8),'Comment_intraSector']='UB,W2'
        category4_df.loc[(3<=category4_df['SourceIntraTHR_Delta'])&(category4_df['SourceIntraTHR_Delta']<5),'Comment_intraSector']='UB,W3'
        category4_df.loc[(category4_df['SourceIntraTHR_Delta']<3),'Comment_intraSector']='B,W4'
        category4_df['indexKey']=category4_df.index
        category4_df['indexKey']=len(category1_df.index)+len(category2_df.index)+len(category3_df.index)+category4_df.index
        # category4_df.to_csv('Export/Category4.csv'.format(startDate),index=False)
        
        category5_df:pd.DataFrame=final_df[final_df['hoRank']=='max'].copy()
        category5_df.reset_index(inplace=True,drop=True)
        category5_df=category5_df.loc[600:,:]
        category5_df=category5_df.sort_values('THR_Delta',ascending=False)
        category5_df.reset_index(inplace=True,drop=True)
        category5_df['Category']='5'
        category5_df['Comment_interSector']=''
        category5_df.loc[(category5_df['THR_Delta']>=8),'Comment_interSector']='UB,W1'
        category5_df.loc[(5<=category5_df['THR_Delta'])&(category5_df['THR_Delta']<8),'Comment_interSector']='UB,W2'
        category5_df.loc[(3<=category5_df['THR_Delta'])&(category5_df['THR_Delta']<5),'Comment_interSector']='UB,W3'
        category5_df.loc[(category5_df['THR_Delta']<3),'Comment_interSector']='B,W4'
        category5_df['Comment_intraSector']=''
        category5_df.loc[(category5_df['SourceIntraTHR_Delta']>=8),'Comment_intraSector']='UB,W1'
        category5_df.loc[(5<=category5_df['SourceIntraTHR_Delta'])&(category5_df['SourceIntraTHR_Delta']<8),'Comment_intraSector']='UB,W2'
        category5_df.loc[(3<=category5_df['SourceIntraTHR_Delta'])&(category5_df['SourceIntraTHR_Delta']<5),'Comment_intraSector']='UB,W3'
        category5_df.loc[(category5_df['SourceIntraTHR_Delta']<3),'Comment_intraSector']='B,W4'
        category5_df['indexKey']=category5_df.index
        category5_df['indexKey']=len(category1_df.index)+len(category2_df.index)+len(category3_df.index)+len(category4_df.index)+category5_df.index
        # category5_df.to_csv('Export/Category5.csv'.format(startDate),index=False)
        
        category_df=pd.concat([category1_df,category2_df,category3_df,category4_df,category5_df])
        category_df.reset_index(inplace=True,drop=True)
        category_df['SourcePPM']=1000*(category_df['SourcePayload']/category_df['SourceBW'])
        category_df['SourcePPM']=category_df['SourcePPM'].round(5)
        category_df['TargetPPM']=1000*(category_df['TargetPayload']/category_df['TargetBW'])
        category_df['TargetPPM']=category_df['TargetPPM'].round(5)
        final_df['SourcePPM']=1000*(final_df['SourcePayload']/final_df['SourceBW'])
        final_df['SourcePPM']=final_df['SourcePPM'].round(5)
        final_df['TargetPPM']=1000*(final_df['TargetPayload']/final_df['TargetBW'])
        final_df['TargetPPM']=final_df['TargetPPM'].round(5)
        final_df=pd.merge(final_df,category_df[['indexKey','SourceSector','Category','Comment_interSector','Comment_intraSector']],how='inner',on='SourceSector')
        category_df=category_df[['indexKey','SourceSector','TargetSector','HOAttempValue','HOPercentage','hoRank','SourcePayload','TargetPayload','SourceThroughput','TargetThroughput','SourceBW','TargetBW','SourcePPM','TargetPPM','SourceMissingLayer','TargetMissingLayer','SourceTHRContribution','SourceSectorRank','THR_Delta','SourceIntraTHR_Delta','Category','Comment_interSector','Comment_intraSector']].copy()
        final_df=final_df[['indexKey','SourceSector','TargetSector','HOAttempValue','HOPercentage','hoRank','SourcePayload','TargetPayload','SourceThroughput','TargetThroughput','SourceBW','TargetBW','SourcePPM','TargetPPM','SourceMissingLayer','TargetMissingLayer','SourceTHRContribution','SourceSectorRank','THR_Delta','SourceIntraTHR_Delta','Category','Comment_interSector','Comment_intraSector']].copy()
        # category_df.to_csv('Export/Category.csv'.format(startDate),index=False)
        final_df=final_df.sort_values(by=['indexKey','hoRank'],ascending=[True,False])
        final_df.reset_index(inplace=True,drop=True)
        # final_df.to_csv('Export/final.csv'.format(startDate),index=False)
        ericssonLoadBalancingDataToJson(folderPath,final_df)
        aras_df=arasDbRead()
        distance_df=pd.merge(final_df[['SourceSector','TargetSector']].copy(),aras_df[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']].copy(),how='inner',left_on='SourceSector',right_on='SectorName')
        distance_df.rename(columns={
            'LONGITUDE':'SourceLong',
            'LATITUDE':'SourceLat'
            },inplace=True)
        distance_df=pd.merge(distance_df[['SourceSector','TargetSector','SourceLong','SourceLat']].copy(),aras_df,how='inner',left_on='TargetSector',right_on='SectorName')
        distance_df.rename(columns={
            'LONGITUDE':'TargetLong',
            'LATITUDE':'TargetLat'
            },inplace=True)
        distance_df=distance_df[['SourceSector','TargetSector','SourceLong','SourceLat','TargetLong','TargetLat']].copy()
        distance_df=distance_df.drop_duplicates()
        distance_df.reset_index(inplace=True,drop=True)
        # print(distance_df)
        distance_df['Distance']=distance_df.apply(lambda row:geodesic((float(row['SourceLat']),float(row['SourceLong'])),(float(row['TargetLat']),float(row['TargetLong']))).m,axis=1)
        distance_df['Distance']=distance_df['Distance'].round(2)
        masterDB_df=ericssonMasterDBDataExport()
        masterDB_df=masterDB_df[['SectorName','RNC','Tac','Owner']].copy()
        distance_df=pd.merge(distance_df[['SourceSector','TargetSector','Distance']].copy(),masterDB_df,how='inner',left_on='SourceSector',right_on='SectorName')
        distance_df=distance_df[['SourceSector','TargetSector','Distance','RNC','Tac','Owner']].copy()
        final_df=pd.merge(final_df,distance_df,how='inner',on=['SourceSector','TargetSector'])
        final_df=final_df.sort_values(by=['indexKey','hoRank'],ascending=[True,False])
        final_df.reset_index(inplace=True,drop=True)
        final_df=pd.merge(final_df,aras_df[['SectorName','City']],how='left',left_on='SourceSector',right_on='SectorName')
        final_df.reset_index(inplace=True,drop=True)
        final_df=final_df[['SourceSector','TargetSector','RNC','Tac','Owner','City','Distance','HOAttempValue','hoRank','HOPercentage','SourcePayload','TargetPayload','SourceThroughput','TargetThroughput','SourceBW','TargetBW','SourcePPM','TargetPPM','SourceMissingLayer','TargetMissingLayer','SourceTHRContribution','SourceSectorRank','THR_Delta','SourceIntraTHR_Delta','Category','Comment_interSector','Comment_intraSector']].copy()
        final_df.to_csv('{}/finalData.csv'.format(folderPath),index=False)
        category_df=pd.merge(category_df,distance_df,how='inner',on=['SourceSector','TargetSector'])
        category_df=category_df.sort_values(by=['indexKey','hoRank'],ascending=[True,False])
        category_df.reset_index(inplace=True,drop=True)
        category_df=pd.merge(category_df,aras_df[['SectorName','City']],how='left',left_on='SourceSector',right_on='SectorName')
        category_df.reset_index(inplace=True,drop=True)
        category_df=category_df[['SourceSector','TargetSector','RNC','Tac','Owner','City','Distance','HOAttempValue','hoRank','HOPercentage','SourcePayload','TargetPayload','SourceThroughput','TargetThroughput','SourceBW','TargetBW','SourcePPM','TargetPPM','SourceMissingLayer','TargetMissingLayer','SourceTHRContribution','SourceSectorRank','THR_Delta','SourceIntraTHR_Delta','Category','Comment_interSector','Comment_intraSector']].copy()
        category_df.to_csv('{}/Category.csv'.format(folderPath),index=False)
        if len(os.listdir(folderPath))>0:
            with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderPath):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderPath)
                        zipf.write(fullPath,relativePath)
            shutil.rmtree(folderPath)
        else:return(404,'Not found data.')
        return(200,'{}.zip'.format(fileName))
    except:return(500,serverErrorMsg)
        # print(final_df)
# ericssonLoadBalancingBaseOnPayloadBH('D:\\Backend\\Backend_V1.1\\Export\\Dashboard\\LoadBalance',{'provinceName': "Tehran", 'vendorName': "Ericsson", 'serviceName': "ericssonLoadBalancing"})

# # today=datetime.today()
# # days_since_saturday=(today.weekday()-5)%7
# # this_week_saturday=today-timedelta(days=days_since_saturday)
# # start_date=this_week_saturday-timedelta(days=7)
# # end_date=start_date+timedelta(days=4)
# # startDate=start_date.strftime('%Y%m%d')
# # endDate=end_date.strftime('%Y%m%d')
# # # startDate=20260530
# # # endDate=202600602
# startDate='20260711'
# startTime='00'
# endDate='20260715'
# endTime='23'
# # print(startDate,endDate)
# # st=time.time()
# timeType='continuousTime'
# dateTimeDict={
#     'startDate':startDate,
#     'startTime':startTime,
#     'endDate':endDate,
#     'endTime':endTime,
#     'timeType':timeType,
# }
# '''
# '''
# timeType='fixTime'
# dateTimeDict={
#     'startDate':startDate,
#     'endDate':endDate,
#     'timeType':timeType,
#     'hours':['13','10','11','12','14','2']
#     # 'hours':['0','1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','21','22','23']
#     # 'hours':['0','1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','21','22','23']
# }
# st=time.time()
# # ericssonLoadBalancingBaseOnPayloadBHKpiData(dateTimeDict)
# print(ericssonLoadBalancingBaseOnPayloadBH('Export/Dashboard/LoadBalance',dateTimeDict))
# print(time.time()-st)
# # print(ericssonMasterDBDataExport())
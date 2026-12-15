import warnings
warnings.filterwarnings('ignore')
import math,os,time,pymongo,zipfile,json,io
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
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
def kpiTsExport(dateKey:str,aggtype:str):
    # try:
        if dateKey=='lastUpdate':
            if os.path.exists('DependencyFiles/nrShareDateData.json'):
                with open('DependencyFiles/nrShareDateData.json','r',encoding='utf-8') as outfile:neShareDateKeyDict=json.load(outfile)
                if aggtype=='Daily':
                    LastDate=neShareDateKeyDict.get(aggtype,'')
                    kpi_ts:datetime=datetime(int(LastDate[0:4]),int(LastDate[4:6]),int(LastDate[6:8]),0,0,0)
                else:
                    LastDate=neShareDateKeyDict.get(aggtype,'')
                    kpi_ts:datetime=datetime(int(LastDate[0:4]),int(LastDate[4:6]),int(LastDate[6:8]),0,0,0)
            else:kpi_ts:datetime=datetime(2026,5,1,0,0,0)
        else:
            if aggtype=='Daily':
                kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),0,0,0)
            else:
                print('Test')
        return(kpi_ts)
def nrShareKmlJsonCreate(folderPath:str,dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        kpi_ts=kpiTsExport(dateKey,aggtype)
        dateKey=kpi_ts.strftime('%Y%m%d')
        shareLayerColorList=['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#0000ff']
        shareLayerThresholdList=[[120,45],[45,35],[35,27],[27,20],[20,15],[15,-10]]
        aras_df=arasDbRead()
        data_df=pd.DataFrame(list(myclient['DashboardData_{}_{}'.format(aggtype,dateKey[:-1])]['5G_Share_SectorLevel'].find({'ts':kpi_ts},{'_id':False,'ne_name':True,'5G_value':True,'5G_share':True,'4G_value':True})))
        if data_df.empty:return(404,'Not found data.')
        data_df=pd.merge(data_df,aras_df,how='left',left_on='ne_name',right_on='SectorName')
        data_df.drop_duplicates(subset='ne_name',keep='first',inplace=True)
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
        with open('{}/ShareLayer.json'.format(folderPath),'w') as outfile:json.dump({
            'type':'FeatureCollection',
            'requestID':requestID,
            'features':featuresDictList
            },outfile,indent=4)
        return(200,'ShareLayer.json')
    except:return(500,serverErrorMsg)
# current_ts=datetime(2026,5,10,0,0,0)
# print(nrShareKmlJsonCreate('Export/Dashboard/5GShare/test',{'kpi_ts':current_ts},'requestID':'ukjlhedsfanjh;oi'))
# print(nrShareKmlJsonCreate('Export/Dashboard/5GShare/test',{'date':'20260510','time':'0','agg':'daily'},'ukjlhedsfanjh;oi'))
# print(nrShareKmlJsonCreate('Export/Dashboard/5GShare/test',{},'ukjlhedsfanjh;oi'))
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
def nrshareDataGraph(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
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
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','ts']).groupby('name')[['ts','5G_share','5G_traffic','4G_traffic']].apply(lambda g:g.to_dict('records')).reset_index(name='data').to_dict('records'))
        else:result=[]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrshareDataGraph({'kpi_ts':current_ts},'requestID':'ukjlhedsfanjh;oi'))
# print(nrshareDataGraph({'date':'20260620','time':'0','agg':'daily','ne_name':[]},'ukjlhedsfanjh;oi'))
# print(nrshareDataGraph({'date':'20260620','time':'0','agg':'daily'},'ukjlhedsfanjh;oi'))
# print(nrshareDataGraph({},'ukjlhedsfanjh;oi'))
# print(nrshareDataGraph({'neType':'site','ne_name':['TH0004']},'ukjlhedsfanjh;oi'))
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
def nrShareNeNameListExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
# print(nrShareNeNameListExport({'neType':'sector'},'ukjlhedsfanjh;oi'))
def nrShareSiteDataGraph(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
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
        kpi_ts=kpiTsExport(dateKey,'Daily')
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_Daily_{}'.format(item))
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
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            nr_df=df.copy()
        else:nr_df=pd.DataFrame(columns=['ts','site','sector','5G_cell','name'])
        df=pd.merge(nr_df,lte_df,how='inner',on=['ts','site','sector','name'])
        if df.empty:result=[]
        result=(df.sort_values(['name','ts']).groupby('name')[['ts','site','sector','4G_cell','5G_cell']].apply(lambda g:g.to_dict('records')).reset_index(name='data').to_dict('records'))
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSiteDataGraph({'neType':'City','ne_name':['City','NonCity']},'ukjlhedsfanjh;oi'))
def nrShareSiteCountListExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
        else:result=[]
        result.sort()
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSiteCountListExport({'neType':'tac'},'ukjlhedsfanjh;oi'))
def nrShareLastDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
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
# print(nrShareLastDataExport({'date':'20260605'},'ukjlhedsfanjh;oi'))
def nrShareLastSiteDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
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
# print(nrShareLastSiteDataExport({'date':'20260605'},'ukjlhedsfanjh;oi'))
# print(nrShareLastSiteDataExport({},'ukjlhedsfanjh;oi'))
def nrbestWorstSectorTableDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        tableType=dataDict.get('tableType','worst')
        dateKey=dataDict.get('date','lastUpdate')
        collectionName='5G_Share_SectorLevel'
        kpi_ts=kpiTsExport(dateKey,aggtype)
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(aggtype,item))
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
            last_two_days=sorted(df['ts'].dt.normalize().unique())[-2:]
            if len(last_two_days)!=2:return(404,'Not found data.')
            pre_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_two_days[0]]
            pre_df.reset_index(drop=True,inplace=True)
            post_df:pd.DataFrame=df[df['ts'].dt.normalize()==last_two_days[1]]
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
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrbestWorstSectorTableDataExport({'tableType':'top','date':'20260520'},'requestID'))
# print(nrbestWorstSectorTableDataExport({'tableType':'worst','date':'20260520','agg':'daily'},'requestID'))
def nrShareMimoDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def nrShareFreqDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def nrShareinitFreqDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def nrShareSelectedKpiLastDataExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        aggtype=dataDict.get('agg','daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        neList=['Tehran']
        kpiList=['N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)','N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)','N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)']
        kpiNameDict={
            'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_':'N_GAP',
            'Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)':'RRC_User',
            'N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)':'Symbol6',
            'N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)':'Symbol13',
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
                if kpi in ['Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)']:mainDict['value_diff']=round(postData['value']-preData['value'],3)
                else:mainDict['value_diff']=round(preData['value']-postData['value'],3)
            elif len(dataDictList)==1:
                postData=dataDictList[-1]
                mainDict={'ts':postData['ts'],'ne_name':'Tehran','value':postData['value'],'kpi_name':kpiNameDict.get(kpi,''),'value_diff':np.nan}
            else:
                mainDict={'ts':datetime.now().replace(minute=0,second=0,microsecond=0),'ne_name':'Tehran','value':np.nan,'kpi_name':kpiNameDict.get(kpi,''),'value_diff':np.nan}
            result.append(mainDict)            
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSelectedKpiLastDataExport({},'ukjlhedsfanjh;oi'))
# print(nrShareSelectedKpiLastDataExport({'date':'20260720'},'ukjlhedsfanjh;oi'))
def nrShareSelectedKpiNeNameListExport(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
# print(nrShareSelectedKpiNeNameListExport({'neType':'RNC'},'ukjlhedsfanjh;oi'))
def kpiTsExportFinal(dateKey:str,timeKey:str,aggtype:str):
    # try:
        if dateKey=='lastUpdate':
            if os.path.exists('DependencyFiles/nrShareDateData.json'):
                with open('DependencyFiles/nrShareDateData.json','r',encoding='utf-8') as outfile:neShareDateKeyDict=json.load(outfile)
                LastDate=neShareDateKeyDict.get(aggtype,'')
                if aggtype=='Daily':kpi_ts:datetime=datetime(int(LastDate[0:4]),int(LastDate[4:6]),int(LastDate[6:8]),0,0,0)
                else:kpi_ts:datetime=datetime(int(LastDate[0:4]),int(LastDate[4:6]),int(LastDate[6:8]),int(LastDate[-2:]),0,0)
            else:kpi_ts:datetime=datetime(2026,5,1,0,0,0)
        else:
            if aggtype=='Daily':kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),0,0,0)
            else:kpi_ts:datetime=datetime(int(dateKey[0:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(timeKey),0,0)
        return(kpi_ts)
def nrShareSelectedKpiDataGraph(dataDict:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=dataDict.get('kpiName','N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_')
        agg=dataDict.get('agg','Daily').title()
        dateKey=dataDict.get('date','lastUpdate')
        timeKey=dataDict.get('time','lastUpdate')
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
        kpi_ts=kpiTsExportFinal(dateKey,timeKey,agg)
        startDateTime=kpi_ts-timedelta(days=30)
        endDateTime=kpi_ts
        kpiDbList=[]
        for item in getDbList(startDateTime,endDateTime):kpiDbList.append('DashboardData_{}_{}'.format(agg,item))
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
            df=df.drop_duplicates(subset=['name','ts'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','ts']).groupby('name')[['ts','value']].apply(lambda g:g.to_dict('records')).reset_index(name='data').to_dict('records'))
        else:result=[]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(nrShareSelectedKpiDataGraph({'neType':'City','ne_name':['City','NonCity']},'ukjlhedsfanjh;oi'))
# print(nrShareSelectedKpiDataGraph({'neType':'vendor','ne_name':['Huawei'],"kpiName":"N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_",'agg':'hourly'},'ukjlhedsfanjh;oi'))

from app.utils.workers import offload
import os,sys,pymongo,random,math,time,random,json
import numpy as np
import pandas as pd
from pyproj import Geod
geod=Geod(ellps='WGS84')
from geopy.distance import geodesic
from shapely.geometry import Polygon,Point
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
    except:return(s)
def to_float(s):
    try:return(float(s))
    except:return(s)
def dbNameExport(provinceName:str):
    provinceName=provinceName.lower()
    provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
    provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
    province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
    provinceKey_df=province_df.loc[province_df['ProvinceName']==provinceName]
    if len(provinceKey_df)>0:
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        return(dbName)
    else:return('')
earthRadius=6371000
def polygonNodeReuse(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    coordinateList=[]
    coordinateList.append([float(Long),float(Lat)])
    az=float(Azimuth)+20
    for q in range(1,6,1):coordinateList.append([(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(coordinateList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)),(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))])
    coordinateList.append([float(Long),float(Lat)])
    return([coordinateList])
def polygonNode(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    latList,longList=[],[]
    latList.append(float(Lat))
    longList.append(float(Long))
    az=float(Azimuth)+20
    for q in range(1,6,1):
        latList.append(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))
        longList.append(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180))
    latList.append(Lat)
    longList.append(Long)
    return(np.column_stack((longList,latList)))
def polygonNodeStr(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    coordinateList=[]
    coordinateList.append([float(Long),float(Lat)])
    az=float(Azimuth)+20
    for q in range(1,6,1):coordinateList.append([(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(coordinateList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)),(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))])
    coordinateList.append([float(Long),float(Lat)])
    return([coordinateList])
# ***************************************************************************************************************************************************


@offload
def pscCodeReuse(pscJsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        collectionNameList=myclient['TH_MasterDB'].list_collection_names()
        dbName=dbNameExport(provinceName)
        ericssonUmtsDate,ericssonUmtsCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonUmtsMasterDB'):
                if ericssonUmtsDate=='':
                    try:ericssonUmtsDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonUmtsDate:ericssonUmtsDate=int(str(item)[-8:])
                    except:continue
        ericssonUmtsCollectionName='EricssonUmtsMasterDB-{}'.format(ericssonUmtsDate)
        ericssonUmtsMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonUmtsCollectionName].find({},{'_id':False,'SiteName':True,'UTRANCELL':True,'PSC':True,'Longitude':True,'Latitude':True,'Azimuth':True}))) 
        if not ericssonUmtsMasterData_df.empty:
            ericssonUmtsMasterData_df.fillna('',inplace=True)
            ericssonUmtsMasterData_df.rename(columns={'SiteName':'umtsSiteName','UTRANCELL':'CellName'},inplace=True)
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df[(ericssonUmtsMasterData_df['CellName'].str.startswith('TH'))].copy()
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df.drop_duplicates()
            ericssonUmtsMasterData_df.reset_index(inplace=True,drop=True)
        else:ericssonUmtsMasterData_df=pd.DataFrame(columns=['umtsSiteName','CellName','PSC','Latitude','Longitude','Azimuth'])
        huaweiUmtsDate,huaweiUmtsCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiUmtsMasterDB'):
                if huaweiUmtsDate=='':
                    try:huaweiUmtsDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiUmtsDate:huaweiUmtsDate=int(str(item)[-8:])
                    except:continue
        huaweiUmtsCollectionName='HuaweiUmtsMasterDB-{}'.format(huaweiUmtsDate)
        huaweiUmtsMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiUmtsCollectionName].find({},{'_id':False,'SiteName':True,'UTRANCELL':True,'PSC':True,'Longitude':True,'Latitude':True,'Azimuth':True}))) 
        if not huaweiUmtsMasterData_df.empty:
            huaweiUmtsMasterData_df.fillna('',inplace=True)
            huaweiUmtsMasterData_df.rename(columns={'SiteName':'umtsSiteName','UTRANCELL':'CellName'},inplace=True)
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df[(huaweiUmtsMasterData_df['CellName'].str.startswith('TH'))].copy()
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df.drop_duplicates()
            huaweiUmtsMasterData_df.reset_index(inplace=True,drop=True)
        else:huaweiUmtsMasterData_df=pd.DataFrame(columns=['umtsSiteName','CellName','PSC','Latitude','Longitude','Azimuth'])
        umtsData_df=pd.concat([ericssonUmtsMasterData_df,huaweiUmtsMasterData_df])
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        if len(umtsData_df)>0:
            umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].str.split('/').str[0]
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else 0)
            umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:int(float(x)) if isInt(x) else '')
            umtsData_df['Latitude'] = pd.to_numeric(umtsData_df['Latitude'], errors='coerce')
            umtsData_df['Longitude'] = pd.to_numeric(umtsData_df['Longitude'], errors='coerce')
            umtsData_df['Azimuth'] = pd.to_numeric(umtsData_df['Azimuth'], errors='coerce')
            umtsData_df.fillna('',inplace=True)
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC'])
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            umtsData_df['count']=umtsData_df.groupby('SectorName')['SectorName'].transform('size')
            umtsData_df=umtsData_df[(umtsData_df['Latitude']!='')&(umtsData_df['Longitude']!='')&(umtsData_df['Azimuth']!='')&(umtsData_df['count']==1)].copy()
            umtsData_df['point']=[Point(xy) for xy in zip(umtsData_df['Longitude'], umtsData_df['Latitude'])]
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC','point'])
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(umtsData_df)>0:
            UmtsDataDictList=umtsData_df.to_dict(orient='records')
            siteList=[]
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for element in UmtsDataDictList:
                if element['umtsSiteName'] not in siteList:
                    featuresDict={}
                    featuresDict['type']='Feature'
                    propertiesDict={}
                    propertiesDict['SiteName']=element['umtsSiteName']
                    propertiesDict['Longitude']=to_float(element['Longitude'])
                    propertiesDict['Latitude']=to_float(element['Latitude'])
                    propertiesDict['color']='#ff00ff'
                    featuresDict['properties']=propertiesDict
                    geometryDict={}
                    geometryDict['type']='Point'
                    geometryDict['coordinates']=[to_float(element['Longitude']),to_float(element['Latitude'])]
                    featuresDict['geometry']=geometryDict
                    featuresDictList.append(featuresDict)
                    siteList.append(element['umtsSiteName'])
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=element['SectorName']
                propertiesDict['Azimuth']=to_int(to_float(element['Azimuth']))
                propertiesDict['PSC']=to_int(to_float(element['PSC']))
                propertiesDict['SectorCenterPoint']=[(to_float(element['Longitude'])+(180*50/(math.pi*earthRadius*math.cos(to_float(element['Latitude'])*math.pi/180)))*math.sin(math.pi*(to_int(to_float(element['Azimuth'])))/180)),(to_float(element['Latitude'])+(180*50/(math.pi*earthRadius))*math.cos(math.pi*(to_int(to_float(element['Azimuth'])))/180))]
                propertiesDict['color']='#00ff00'
                # propertiesDict['opacity']=0.5
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonNodeReuse(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),100)
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(pscJsonFileAddress,'w') as outfile:json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
'''
def pscCodeReuse(pscJsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        collectionNameList=myclient['TH_MasterDB'].list_collection_names()
        dbName=dbNameExport(provinceName)
        ericssonUmtsDate,ericssonUmtsCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonUmtsMasterDB'):
                if ericssonUmtsDate=='':
                    try:ericssonUmtsDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonUmtsDate:ericssonUmtsDate=int(str(item)[-8:])
                    except:continue
        ericssonUmtsCollectionName='EricssonUmtsMasterDB-{}'.format(ericssonUmtsDate)
        ericssonUmtsMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonUmtsCollectionName].find({},{'_id':False,'SiteName':True,'UTRANCELL':True,'PSC':True,'Longitude':True,'Latitude':True,'Azimuth':True}))) 
        if not ericssonUmtsMasterData_df.empty:
            ericssonUmtsMasterData_df.fillna('',inplace=True)
            ericssonUmtsMasterData_df.rename(columns={'SiteName':'umtsSiteName','UTRANCELL':'CellName'},inplace=True)
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df[(ericssonUmtsMasterData_df['CellName'].str.startswith('TH'))].copy()
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df.drop_duplicates()
            ericssonUmtsMasterData_df.reset_index(inplace=True,drop=True)
        else:ericssonUmtsMasterData_df=pd.DataFrame(columns=['umtsSiteName','CellName','PSC','Latitude','Longitude','Azimuth'])
        huaweiUmtsDate,huaweiUmtsCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiUmtsMasterDB'):
                if huaweiUmtsDate=='':
                    try:huaweiUmtsDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiUmtsDate:huaweiUmtsDate=int(str(item)[-8:])
                    except:continue
        huaweiUmtsCollectionName='HuaweiUmtsMasterDB-{}'.format(huaweiUmtsDate)
        huaweiUmtsMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiUmtsCollectionName].find({},{'_id':False,'SiteName':True,'UTRANCELL':True,'PSC':True,'Longitude':True,'Latitude':True,'Azimuth':True}))) 
        if not huaweiUmtsMasterData_df.empty:
            huaweiUmtsMasterData_df.fillna('',inplace=True)
            huaweiUmtsMasterData_df.rename(columns={'SiteName':'umtsSiteName','UTRANCELL':'CellName'},inplace=True)
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df[(huaweiUmtsMasterData_df['CellName'].str.startswith('TH'))].copy()
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df.drop_duplicates()
            huaweiUmtsMasterData_df.reset_index(inplace=True,drop=True)
        else:huaweiUmtsMasterData_df=pd.DataFrame(columns=['umtsSiteName','CellName','PSC','Latitude','Longitude','Azimuth'])
        umtsData_df=pd.concat([ericssonUmtsMasterData_df,huaweiUmtsMasterData_df])
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        # ************
        df=pd.read_csv('houses_labeled_optimizedLastAll.csv')
    
        if len(umtsData_df)>0:
            umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]
            umtsData_df=pd.merge(umtsData_df,df,how='inner',left_on='SectorName',right_on='id')
            umtsData_df['PSC']=umtsData_df['label']
            umtsData_df=umtsData_df[['umtsSiteName','CellName','PSC','Latitude','Longitude','Azimuth','SectorName']].copy()
            print(umtsData_df)
        # ************
        # if len(umtsData_df)>0:
            # umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]            umtsData_df['Azimuth']=umtsData_df['Azimuth'].str.split('/').str[0]
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else 0)
            umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:int(float(x)) if isInt(x) else '')
            umtsData_df['Latitude'] = pd.to_numeric(umtsData_df['Latitude'], errors='coerce')
            umtsData_df['Longitude'] = pd.to_numeric(umtsData_df['Longitude'], errors='coerce')
            umtsData_df['Azimuth'] = pd.to_numeric(umtsData_df['Azimuth'], errors='coerce')
            umtsData_df.fillna('',inplace=True)
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC'])
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            umtsData_df['count']=umtsData_df.groupby('SectorName')['SectorName'].transform('size')
            umtsData_df=umtsData_df[(umtsData_df['Latitude']!='')&(umtsData_df['Longitude']!='')&(umtsData_df['Azimuth']!='')&(umtsData_df['count']==1)].copy()
            umtsData_df['point']=[Point(xy) for xy in zip(umtsData_df['Longitude'], umtsData_df['Latitude'])]
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC','point'])
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(umtsData_df)>0:
            UmtsDataDictList=umtsData_df.to_dict(orient='records')
            siteList=[]
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for element in UmtsDataDictList:
                if element['umtsSiteName'] not in siteList:
                    featuresDict={}
                    featuresDict['type']='Feature'
                    propertiesDict={}
                    propertiesDict['SiteName']=element['umtsSiteName']
                    propertiesDict['Longitude']=to_float(element['Longitude'])
                    propertiesDict['Latitude']=to_float(element['Latitude'])
                    propertiesDict['color']='#ff00ff'
                    featuresDict['properties']=propertiesDict
                    geometryDict={}
                    geometryDict['type']='Point'
                    geometryDict['coordinates']=[to_float(element['Longitude']),to_float(element['Latitude'])]
                    featuresDict['geometry']=geometryDict
                    featuresDictList.append(featuresDict)
                    siteList.append(element['umtsSiteName'])
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=element['SectorName']
                propertiesDict['Azimuth']=to_int(to_float(element['Azimuth']))
                propertiesDict['PSC']=to_int(to_float(element['PSC']))
                propertiesDict['SectorCenterPoint']=[(to_float(element['Longitude'])+(180*50/(math.pi*earthRadius*math.cos(to_float(element['Latitude'])*math.pi/180)))*math.sin(math.pi*(to_int(to_float(element['Azimuth'])))/180)),(to_float(element['Latitude'])+(180*50/(math.pi*earthRadius))*math.cos(math.pi*(to_int(to_float(element['Azimuth'])))/180))]
                propertiesDict['color']='#00ff00'
                # propertiesDict['opacity']=0.5
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonNodeReuse(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),100)
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(pscJsonFileAddress,'w') as outfile:json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(pscCodeReuse('D:\\TehranProject\\tehranApp\\Backend_V1.1/Export/PscLayer/4e3bff96-3942-4f67-a24b-ce4929eef420.json','mongodb://Localhost:27017/','tehran','4e3bff96-3942-4f67-a24b-ce4929eef420'))
'''
@offload
def pscCodeAssign(pscJsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    # try:
        msg=''
        earthRadius,initRingRadius=6371000,20000
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        cellName=reqBody['cellName']
        pscRange=reqBody['pscRange']
        SectorNameList=[]
        cellName=str(cellName).upper()
        if ((len(cellName)==7)&(~cellName.__contains__('R'))):SectorNameList.append(cellName)
        if ((len(cellName)==9)&(cellName[3]=='U')&(~cellName.__contains__('R'))):SectorNameList.append(cellName[0:2]+cellName[4:9])
        SectorNameList=list(dict.fromkeys(SectorNameList))
        if len(SectorNameList)>0:
            umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({},{'_id':False,'CellName':True,'umtsSiteName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'PSC':True,'PlanStatus':True})))
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            if len(umtsData_df)>0:
                umtsData_df=umtsData_df[umtsData_df['PlanStatus']].copy()
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','Longitude','Latitude','Azimuth','PSC'])
            if len(umtsData_df)>0:
                umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else '')
                umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else '')
                umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else '')
                umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:int(float(x)) if isInt(x) else '')
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]
                umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC'])
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
                umtsData_df['count']=umtsData_df.groupby('SectorName')['SectorName'].transform('size')
                umtsData_df=umtsData_df[(umtsData_df['Latitude']!='')&(umtsData_df['Longitude']!='')&(umtsData_df['Azimuth']!='')&(umtsData_df['PSC']!='')&(umtsData_df['count']==1)].copy()
                umtsData_df['point']=[Point(xy) for xy in zip(umtsData_df['Longitude'], umtsData_df['Latitude'])]
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
                del umtsData_df['count']
            if len(umtsData_df)>0:
                for item in SectorNameList:
                    sourceSectorUmtsData_df=umtsData_df.copy()
                    sourceSectorUmtsData_df.reset_index(inplace=True,drop=True)
                    tempSectorData_df=sourceSectorUmtsData_df[sourceSectorUmtsData_df['SectorName']==str(item)].copy()
                    tempSectorData_df=tempSectorData_df.drop_duplicates()
                    tempSectorData_df.reset_index(inplace=True,drop=True)
                    if len(tempSectorData_df)>0:
                        SourceSiteName,SourceSectorName,sourceLat,sourceLong,sourceAimuth=tempSectorData_df.loc[0,'umtsSiteName'],tempSectorData_df.loc[0,'SectorName'],tempSectorData_df.loc[0,'Latitude'],tempSectorData_df.loc[0,'Longitude'],tempSectorData_df.loc[0,'Azimuth']
                        sourceSectorUmtsData_df['Distance']=sourceSectorUmtsData_df.apply(lambda row: (math.sin(sourceLat*math.pi/180)*math.sin(row['Latitude']*math.pi/180)+math.cos(sourceLat*math.pi/180)*math.cos(row['Latitude']*math.pi/180)*math.cos((row['Longitude']*math.pi/180)-(sourceLong*math.pi/180))),axis=1)
                        sourceSectorUmtsData_df.loc[sourceSectorUmtsData_df['Distance']>1,'Distance']=1
                        sourceSectorUmtsData_df['Distance']=sourceSectorUmtsData_df['Distance'].apply(lambda row: earthRadius*math.acos(row))
                        sourceSectorUmtsData_df['Distance']=sourceSectorUmtsData_df['Distance'].apply(round)
                        sourceSectorUmtsData_df=sourceSectorUmtsData_df.sort_values('Distance')
                        sourceSectorUmtsData_df.reset_index(inplace=True,drop=True)
                        pscList=[]
                        # if ((item[2]=='4')|(item[2]=='5')|(item[2]=='6')):pscList=list(range(0,17,1))
                        # else:pscList=list(range(17,512,1))
                        pscList=list(range(pscRange[0],pscRange[1],1))
                        CandidatePSCUmtsData_df=pd.DataFrame(columns=['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC','point','Distance'])
                        while True:
                            FreePSCList=list(set(pscList).difference(list(dict.fromkeys(list(sourceSectorUmtsData_df.loc[sourceSectorUmtsData_df['Distance']<=initRingRadius,'PSC'])))))
                            if len(FreePSCList)>4:
                                tempSourceSectorUmtsData_df=sourceSectorUmtsData_df[sourceSectorUmtsData_df['PSC'].isin(FreePSCList)].copy()
                                tempSourceSectorUmtsData_df=tempSourceSectorUmtsData_df.sort_values('Distance')
                                tempSourceSectorUmtsData_df.reset_index(inplace=True,drop=True)
                                sourceSectorPolygon=Polygon(polygonNode(sourceLat,sourceLong,sourceAimuth,initRingRadius*3))
                                faildPscList=list(dict.fromkeys(list(tempSourceSectorUmtsData_df.loc[tempSourceSectorUmtsData_df['point'].apply(sourceSectorPolygon.contains),'PSC'])))
                                CandidatePSCList=list(set(FreePSCList).difference(faildPscList))
                                if len(CandidatePSCList)>3:
                                    CandidatePSC=CandidatePSCList[random.randint(0,len(CandidatePSCList)-1)]
                                    CandidatePSCUmtsData_df=sourceSectorUmtsData_df[sourceSectorUmtsData_df['PSC']==CandidatePSC].copy()
                                    CandidatePSCUmtsData_df=CandidatePSCUmtsData_df.sort_values('Distance')
                                    CandidatePSCUmtsData_df.reset_index(inplace=True,drop=True)
                                    if len(CandidatePSCUmtsData_df)>0:
                                        break
                                    else:initRingRadius-=100
                                else:initRingRadius-=100
                            else:initRingRadius-=100
                        if len(CandidatePSCUmtsData_df)>0:
                            CandidatePSCUmtsData_df=CandidatePSCUmtsData_df[['umtsSiteName','SectorName','Longitude','Latitude','Azimuth','PSC']].copy()
                            CandidatePSCUmtsDataDictList=CandidatePSCUmtsData_df.to_dict(orient='records')
                            sourceSectorDataDict={}
                            sourceSectorDataDict['umtsSiteName'],sourceSectorDataDict['SectorName'],sourceSectorDataDict['Longitude'],sourceSectorDataDict['Latitude'],sourceSectorDataDict['Azimuth'],sourceSectorDataDict['PSC']=SourceSiteName,SourceSectorName,sourceLong,sourceLat,sourceAimuth,CandidatePSC
                            CandidatePSCUmtsDataDictList.insert(0,sourceSectorDataDict)
                            mainDict={}
                            mainDict['type']='FeatureCollection'
                            mainDict['requestID']=requestID
                            featuresDictList=[]
                            for element in CandidatePSCUmtsDataDictList:
                                featuresDict={}
                                featuresDict['type']='Feature'
                                propertiesDict={}
                                propertiesDict['SiteName']=element['umtsSiteName']
                                propertiesDict['color']='#ff00ff'
                                featuresDict['properties']=propertiesDict
                                geometryDict={}
                                geometryDict['type']='Point'
                                geometryDict['coordinates']=[to_float(element['Longitude']),to_float(element['Latitude'])]
                                featuresDict['geometry']=geometryDict
                                featuresDictList.append(featuresDict)
                                featuresDict={}
                                featuresDict['type']='Feature'
                                propertiesDict={}
                                propertiesDict['SectorName']=element['SectorName']
                                propertiesDict['Longitude']=to_float(element['Longitude'])
                                propertiesDict['Latitude']=to_float(element['Latitude'])
                                propertiesDict['Azimuth']=to_int(to_float(element['Azimuth']))
                                endPoinTuple=geod.fwd(lats=to_float(element['Latitude']),lons=to_float(element['Longitude']),az=to_float(element['Azimuth']),dist=50)
                                propertiesDict['SectorCenterPoint']=[endPoinTuple[0],endPoinTuple[1]]
                                propertiesDict['PSC']=to_int(to_float(element['PSC']))
                                if element['SectorName']==SourceSectorName:propertiesDict['color']='#00ff00'
                                else:propertiesDict['color']='#ff0000'
                                propertiesDict['opacity']=0.5
                                featuresDict['properties']=propertiesDict
                                geometryDict={}
                                geometryDict['type']='Polygon'
                                if element['SectorName']!=SourceSectorName:geometryDict['coordinates']=polygonNodeStr(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),400)
                                else:geometryDict['coordinates']=polygonNodeStr(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),200)
                                featuresDict['geometry']=geometryDict
                                featuresDictList.append(featuresDict)
                            mainDict['features']=featuresDictList
                            with open(pscJsonFileAddress,'w') as outfile:json.dump(mainDict,outfile,indent=4)
                            return('ResponceOK',mainDict)
                        else:return('NoData','NoData')
                    else:return('NoData','NoData')
            else:return('NoData','NoData')
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(pscCodeAssign('PSCData.json','mongodb://localhost:27017/','tehran',{'cellName':'th1053a','pscRange':[17,512]},'4e3bff96-3942-4f67-a24b-ce4929eef420'))
# ***************************************************************************************************************************************************
@offload
def pciCodeReuse(pciJsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        collectionNameList=myclient['TH_MasterDB'].list_collection_names()
        dbName=dbNameExport(provinceName)
        ericssonLteDate,ericssonLteCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonLteMasterDB'):
                if ericssonLteDate=='':
                    try:ericssonLteDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonLteDate:ericssonLteDate=int(str(item)[-8:])
                    except:continue
        ericssonLteCollectionName='EricssonLteMasterDB-{}'.format(ericssonLteDate)
        ericssonLteMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonLteCollectionName].find({},{'_id':False,'SiteName':True,'CellName':True,'PCI':True,'Longitude':True,'Latitude':True,'Azimuth':True}))) 
        if not ericssonLteMasterData_df.empty:
            ericssonLteMasterData_df.fillna('',inplace=True)
            ericssonLteMasterData_df.rename(columns={'SiteName':'lteSiteName'},inplace=True)
            ericssonLteMasterData_df=ericssonLteMasterData_df[(ericssonLteMasterData_df['CellName'].str.startswith('TH'))].copy()
            ericssonLteMasterData_df=ericssonLteMasterData_df.drop_duplicates()
            ericssonLteMasterData_df.reset_index(inplace=True,drop=True)
        huaweiLteDate,huaweiLteCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiLteMasterDB'):
                if huaweiLteDate=='':
                    try:huaweiLteDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiLteDate:huaweiLteDate=int(str(item)[-8:])
                    except:continue
        huaweiLteCollectionName='HuaweiLteMasterDB-{}'.format(huaweiLteDate)
        huaweiLteMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiLteCollectionName].find({},{'_id':False,'siteName':True,'CellName':True,'PhyCellId':True,'Longitude':True,'Latitude':True,'Azimuth':True}))) 
        if not huaweiLteMasterData_df.empty:
            huaweiLteMasterData_df.fillna('',inplace=True)
            huaweiLteMasterData_df.rename(columns={'siteName':'lteSiteName','PhyCellId':'PCI'},inplace=True)
            huaweiLteMasterData_df=huaweiLteMasterData_df[(huaweiLteMasterData_df['CellName'].str.startswith('TH'))].copy()
            huaweiLteMasterData_df=huaweiLteMasterData_df.drop_duplicates()
            huaweiLteMasterData_df.reset_index(inplace=True,drop=True)
        lteData_df=pd.concat([ericssonLteMasterData_df,huaweiLteMasterData_df])
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        # lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({},{'_id':False,'CellName':True,'lteSiteName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'PCI':True,'PlanStatus':True})))
        if len(lteData_df)>0:
            lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]
            # lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else '')
            # lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else '')
            lteData_df['Azimuth']=lteData_df['Azimuth'].str.split('/').str[0]
            lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else 0)
            lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:int(float(x)) if isInt(x) else '')
            lteData_df['Latitude'] = pd.to_numeric(lteData_df['Latitude'], errors='coerce')
            lteData_df['Longitude'] = pd.to_numeric(lteData_df['Longitude'], errors='coerce')
            lteData_df['Azimuth'] = pd.to_numeric(lteData_df['Azimuth'], errors='coerce')
            lteData_df.fillna('',inplace=True)
            lteData_df=lteData_df.reindex(columns=['lteSiteName','SectorName','Longitude','Latitude','Azimuth','PCI'])
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
            lteData_df['count']=lteData_df.groupby('SectorName')['SectorName'].transform('size')
            lteData_df=lteData_df[(lteData_df['Latitude']!='')&(lteData_df['Longitude']!='')&(lteData_df['Azimuth']!='')&(lteData_df['count']==1)].copy()
            lteData_df['point']=[Point(xy) for xy in zip(lteData_df['Longitude'], lteData_df['Latitude'])]
            lteData_df=lteData_df.reindex(columns=['lteSiteName','SectorName','Longitude','Latitude','Azimuth','PCI','point'])
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        if len(lteData_df)>0:
            PCIIDLTEDataDictList=lteData_df.to_dict(orient='records')
            siteList=[]
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for element in PCIIDLTEDataDictList:
                if element['lteSiteName'] not in siteList:
                    featuresDict={}
                    featuresDict['type']='Feature'
                    propertiesDict={}
                    propertiesDict['SiteName']=element['lteSiteName']
                    propertiesDict['color']='#ff00ff'
                    featuresDict['properties']=propertiesDict
                    geometryDict={}
                    geometryDict['type']='Point'
                    geometryDict['coordinates']=[to_float(element['Longitude']),to_float(element['Latitude'])]
                    featuresDict['geometry']=geometryDict
                    featuresDictList.append(featuresDict)
                    siteList.append(element['lteSiteName'])
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=element['SectorName']
                propertiesDict['Longitude']=to_float(element['Longitude'])
                propertiesDict['Latitude']=to_float(element['Latitude'])
                propertiesDict['Azimuth']=to_int(to_float(element['Azimuth']))
                propertiesDict['PCI']=to_int(to_float(element['PCI']))
                propertiesDict['SectorCenterPoint']=[(to_float(element['Longitude'])+(180*50/(math.pi*earthRadius*math.cos(to_float(element['Latitude'])*math.pi/180)))*math.sin(math.pi*(to_int(to_float(element['Azimuth'])))/180)),(to_float(element['Latitude'])+(180*50/(math.pi*earthRadius))*math.cos(math.pi*(to_int(to_float(element['Azimuth'])))/180))]
                if isDecimal(element['PCI']):propertiesDict['SSSID'],propertiesDict['PSSID']=to_int(to_float(element['PCI'])//3),to_int(to_float(element['PCI'])%3)
                else:propertiesDict['SSSID'],propertiesDict['PSSID']='',''
                propertiesDict['color']='#00ff00'
                # propertiesDict['opacity']=0.5
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonNodeReuse(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),200)
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(pciJsonFileAddress,'w') as outfile:json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# pciCodeReuse('PCIData.json','mongodb://localhost:27017/','tehran','tehran')
@offload
def pciCodeAssign(pciJsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    # try:
        msg=''
        earthRadius,initRingRadius=6371000,20000
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        cellName=reqBody['cellName']
        pciRange=reqBody['pciRange']
        SectorNameList=[]
        cellName=str(cellName).upper()
        if ((len(cellName)==7)&(~cellName.__contains__('R'))):SectorNameList.append(cellName)
        if ((len(cellName)==9)&(cellName[3]=='L')&(~cellName.__contains__('R'))):SectorNameList.append(cellName[0:2]+cellName[4:9])
        SectorNameList=list(dict.fromkeys(SectorNameList))
        if len(SectorNameList)>0:
            lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({},{'_id':False,'CellName':True,'lteSiteName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'PCI':True,'PlanStatus':True})))
            lteData_df=lteData_df[lteData_df['PlanStatus']].copy()
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
            lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','Longitude','Latitude','Azimuth','PCI'])
            if len(lteData_df)>0:
                lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else '')
                lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else '')
                lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else '')
                lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:int(float(x)) if isInt(x) else '')
                lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]
                lteData_df=lteData_df.reindex(columns=['lteSiteName','SectorName','Longitude','Latitude','Azimuth','PCI'])
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
                lteData_df['count']=lteData_df.groupby('SectorName')['SectorName'].transform('size')
                lteData_df=lteData_df[(lteData_df['Latitude']!='')&(lteData_df['Longitude']!='')&(lteData_df['Azimuth']!='')&(lteData_df['PCI']!='')&(lteData_df['count']==1)].copy()
                lteData_df['point']=[Point(xy) for xy in zip(lteData_df['Longitude'], lteData_df['Latitude'])]
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
                del lteData_df['count']
                if len(lteData_df)>0:
                    for item in SectorNameList:
                        finalSectorList=[]
                        item=str(item)
                        siteItem=item[:-1]
                        finalSectorList=list(dict.fromkeys(list(lteData_df.loc[((lteData_df['lteSiteName']==siteItem)&((((item[-1]=='A')|(item[-1]=='B')|(item[-1]=='C'))&((lteData_df['SectorName'].str[-1]=='A')|(lteData_df['SectorName'].str[-1]=='B')|(lteData_df['SectorName'].str[-1]=='C')))|(((item[-1]=='D')|(item[-1]=='E')|(item[-1]=='F'))&((lteData_df['SectorName'].str[-1]=='D')|(lteData_df['SectorName'].str[-1]=='E')|(lteData_df['SectorName'].str[-1]=='F'))))),'SectorName'])))
                        lteData_df['SSSID']=lteData_df['PCI']//3
                        lteData_df['PSSID']=lteData_df['PCI']%3
                        sourceSectorLteData_df=lteData_df.copy()
                        sourceSectorLteData_df.reset_index(inplace=True,drop=True)
                        tempSectorData_df=sourceSectorLteData_df[sourceSectorLteData_df['SectorName']==str(item)].copy()
                        tempSectorData_df=tempSectorData_df.drop_duplicates()
                        tempSectorData_df.reset_index(inplace=True,drop=True)
                        if len(tempSectorData_df)>0:
                            SourceSiteName,SourceSectorName,sourceLat,sourceLong,sourceAimuth=tempSectorData_df.loc[0,'lteSiteName'],tempSectorData_df.loc[0,'SectorName'],tempSectorData_df.loc[0,'Latitude'],tempSectorData_df.loc[0,'Longitude'],tempSectorData_df.loc[0,'Azimuth']
                            sourceSectorLteData_df['Distance']=sourceSectorLteData_df.apply(lambda row: (math.sin(sourceLat*math.pi/180)*math.sin(row['Latitude']*math.pi/180)+math.cos(sourceLat*math.pi/180)*math.cos(row['Latitude']*math.pi/180)*math.cos((row['Longitude']*math.pi/180)-(sourceLong*math.pi/180))),axis=1)
                            sourceSectorLteData_df.loc[sourceSectorLteData_df['Distance']>1,'Distance']=1
                            sourceSectorLteData_df['Distance']=sourceSectorLteData_df['Distance'].apply(lambda row: earthRadius*math.acos(row))
                            sourceSectorLteData_df['Distance']=sourceSectorLteData_df['Distance'].apply(round)
                            sourceSectorLteData_df=sourceSectorLteData_df.sort_values('Distance')
                            sourceSectorLteData_df.reset_index(inplace=True,drop=True)
                            SSSIDList=[]
                            SSSIDList=list(range(int(round(pciRange[0]//3)),int(round(pciRange[1]//3)),1))
                            CandidateSSSIDLteData_df=pd.DataFrame(columns=['lteSiteName','SectorName','Longitude','Latitude','Azimuth','PCI','SSSID','PSSID','point','Distance'])
                            while True:
                                FreeSSSIDList=list(set(SSSIDList).difference(list(dict.fromkeys(list(sourceSectorLteData_df.loc[sourceSectorLteData_df['Distance']<=initRingRadius,'SSSID'])))))
                                if len(FreeSSSIDList)>4:
                                    tempsourceSectorLteData_df=sourceSectorLteData_df[sourceSectorLteData_df['SSSID'].isin(FreeSSSIDList)].copy()
                                    tempsourceSectorLteData_df=tempsourceSectorLteData_df.sort_values('Distance')
                                    tempsourceSectorLteData_df.reset_index(inplace=True,drop=True)
                                    CandidateSSSIDList=FreeSSSIDList
                                    if len(CandidateSSSIDList)>3:
                                        CandidateSSSID=CandidateSSSIDList[random.randint(0,len(CandidateSSSIDList)-1)]
                                        CandidateSSSIDLteData_df=sourceSectorLteData_df[sourceSectorLteData_df['SSSID']==CandidateSSSID].copy()
                                        CandidateSSSIDLteData_df=CandidateSSSIDLteData_df.sort_values('Distance')
                                        CandidateSSSIDLteData_df.reset_index(inplace=True,drop=True)
                                        if len(CandidateSSSIDLteData_df)>0:
                                            break
                                        else:initRingRadius-=100
                                    else:initRingRadius-=100
                                else:initRingRadius-=100
                            if len(CandidateSSSIDLteData_df)>0:
                                CandidateSSSIDLteData_df=CandidateSSSIDLteData_df[['lteSiteName','SectorName','Longitude','Latitude','Azimuth','PCI','SSSID','PSSID']].copy()
                                CandidateSSSIDLTEDataDictList=CandidateSSSIDLteData_df.to_dict(orient='records')
                                for subItem in finalSectorList:
                                    subItemSectorData_df=sourceSectorLteData_df[sourceSectorLteData_df['SectorName']==str(subItem)].copy()
                                    subItemSectorData_df=subItemSectorData_df.drop_duplicates()
                                    subItemSectorData_df.reset_index(inplace=True,drop=True)
                                    if len(tempSectorData_df)>0:
                                        sourceSectorDataDict={}
                                        sourceSectorDataDict['lteSiteName'],sourceSectorDataDict['SectorName'],sourceSectorDataDict['Longitude'],sourceSectorDataDict['Latitude'],sourceSectorDataDict['Azimuth']=subItemSectorData_df.loc[0,'lteSiteName'],subItemSectorData_df.loc[0,'SectorName'],subItemSectorData_df.loc[0,'Longitude'],subItemSectorData_df.loc[0,'Latitude'],subItemSectorData_df.loc[0,'Azimuth']
                                        if ((str(subItem)[-1]=='A')|(str(subItem)[-1]=='D')):sourceSectorDataDict['PCI'],sourceSectorDataDict['SSSID'],sourceSectorDataDict['PSSID']=3*CandidateSSSID+0,CandidateSSSID,0
                                        if ((str(subItem)[-1]=='B')|(str(subItem)[-1]=='E')):sourceSectorDataDict['PCI'],sourceSectorDataDict['SSSID'],sourceSectorDataDict['PSSID']=3*CandidateSSSID+1,CandidateSSSID,1
                                        if ((str(subItem)[-1]=='C')|(str(subItem)[-1]=='F')):sourceSectorDataDict['PCI'],sourceSectorDataDict['SSSID'],sourceSectorDataDict['PSSID']=3*CandidateSSSID+2,CandidateSSSID,2
                                        CandidateSSSIDLTEDataDictList.insert(0,sourceSectorDataDict)
                                mainDict={}
                                mainDict['type']='FeatureCollection'
                                featuresDictList=[]
                                for element in CandidateSSSIDLTEDataDictList:
                                    featuresDict={}
                                    featuresDict['type']='Feature'
                                    propertiesDict={}
                                    propertiesDict['SiteName']=element['lteSiteName']
                                    propertiesDict['color']='#ff00ff'
                                    featuresDict['properties']=propertiesDict
                                    geometryDict={}
                                    geometryDict['type']='Point'
                                    geometryDict['coordinates']=[to_float(element['Longitude']),to_float(element['Latitude'])]
                                    featuresDict['geometry']=geometryDict
                                    featuresDictList.append(featuresDict)
                                    featuresDict={}
                                    featuresDict['type']='Feature'
                                    propertiesDict={}
                                    propertiesDict['SectorName']=element['SectorName']
                                    propertiesDict['Longitude']=to_float(element['Longitude'])
                                    propertiesDict['Latitude']=to_float(element['Latitude'])
                                    propertiesDict['Azimuth']=to_int(to_float(element['Azimuth']))
                                    endPoinTuple=geod.fwd(lats=to_float(element['Latitude']),lons=to_float(element['Longitude']),az=to_float(element['Azimuth']),dist=50)
                                    propertiesDict['SectorCenterPoint']=[endPoinTuple[0],endPoinTuple[1]]
                                    propertiesDict['PCI']=to_int(to_float(element['PCI']))
                                    propertiesDict['SSSID']=to_int(to_float(element['SSSID']))
                                    propertiesDict['PSSID']=to_int(to_float(element['PSSID']))
                                    if element['lteSiteName']==str(SourceSectorName)[:-1]:propertiesDict['color']='#00ff00'
                                    else:propertiesDict['color']='#ff0000'
                                    # if element['SectorName']==SourceSectorName:propertiesDict['color']='#00ff00'
                                    # else:propertiesDict['color']='#0000ff'
                                    propertiesDict['opacity']=0.5
                                    featuresDict['properties']=propertiesDict
                                    geometryDict={}
                                    geometryDict['type']='Polygon'
                                    if element['lteSiteName']==str(SourceSectorName)[:-1]:geometryDict['coordinates']=polygonNodeStr(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),400)
                                    else:geometryDict['coordinates']=polygonNodeStr(to_float(element['Latitude']),to_float(element['Longitude']),to_int(to_float(element['Azimuth'])),200)
                                    featuresDict['geometry']=geometryDict
                                    featuresDictList.append(featuresDict)
                                mainDict['features']=featuresDictList
                                with open(pciJsonFileAddress,'w') as outfile:json.dump(mainDict,outfile,indent=4)
                                return('ResponceOK',mainDict)
                            else:return('NoData','NoData')
                        else:return('NoData','NoData')
                    else:return('NoData','NoData')
                else:return('NoData','NoData')
            else:return('NoData','NoData')
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(pciCodeAssign('PCIData.json','mongodb://172.27.112.66:27017/','tehran',{'cellName':'th1053a','pciRange':[0,500]},'4e3bff96-3942-4f67-a24b-ce4929eef420'))
# ***************************************************************************************************************************************************
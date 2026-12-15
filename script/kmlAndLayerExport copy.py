import sys,os,pymongo,json,math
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
def polygonPoint(SiteName:str,sizeNo:int,Latitude:str,Longitude:str,Azimuth:str):
    earthRadius=6371000
    coordinatesList=[]
    returnList=[]
    macroSectorSize=[100,75,50,25]#GSM/U900/L1800
    microSectorSize=[40,30,20,10]#GSM/U900/L1800
    ibsSectorSize=[40,30,20,10]#GSM/U900/L1800
    subwaySectorSize=[40,30,20,10]#GSM/U900/L1800
    Longitude,Latitude,Azimuth=float(Longitude),float(Latitude),float(Azimuth)
    if ((SiteName[2]=='0')|(SiteName[2]=='1')|(SiteName[2]=='2')|(SiteName[2]=='3')|(SiteName[2]=='8')|(SiteName[2]=='9')):
        sectorSize,az=macroSectorSize[sizeNo],Azimuth+20
        coordinatesList.append([Longitude,Latitude])
        for q in range(1,6,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(coordinatesList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)
            coordinatesList.append([long,lat])
        coordinatesList.append([Longitude,Latitude])
    elif (SiteName[2]=='4')|(SiteName[2]=='7'):
        D,az=microSectorSize[sizeNo],Azimuth+20
        coordinatesList.append([Longitude,Latitude])
        for q in range(1,6,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(coordinatesList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)
            coordinatesList.append([long,lat]) 
        coordinatesList.append([Longitude,Latitude])                         
    elif (str(SiteName)[2]=='5'):
        D,az=ibsSectorSize[sizeNo],Azimuth
        for q in range(0,37,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(lat*math.pi/180)))*math.sin(math.pi*(az-(10*(q)))/180)
            coordinatesList.append([long,lat])
    elif (str(SiteName)[2]=='6'):
        D,az=subwaySectorSize[sizeNo],Azimuth
        for q in range(0,3,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(120*(q)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(lat*math.pi/180)))*math.sin(math.pi*(az-(120*(q)))/180)
            coordinatesList.append([long,lat])
        coordinatesList.append(coordinatesList[0]) 
    returnList.append(coordinatesList)
    return(returnList)
def generalKmlPolygonPoint(siteName:str,sizeNo:int,Latitude:str,Longitude:str,Azimuth:str):
    earthRadius,BeamW=6371000,60
    resStr,latList,longList='',[],[]
    macroSectorSize=[110,100,90,80,70,60,50,40]#GSM/U900/U2100/L1800/L2100/L2600/L2300
    microSectorSize=[57.5,50,42.5,35,27.5,20,12.5,5]#GSM/U900/U2100/L1800/L2100/L2600
    ibsSectorSize=[57.5,50,42.5,35,27.5,20,12.5,5]#GSM/U900/U2100/L1800/L2100/L2600
    subwaySectorSize=[57.5,50,42.5,35,27.5,20,12.5,5]#GSM/U900/U2100/L1800/L2100/L2600
    if ((siteName[2]=='0')|(siteName[2]=='1')|(siteName[2]=='2')|(siteName[2]=='3')|(siteName[2]=='8')|(siteName[2]=='9')):
        sectorSize=macroSectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)+20
        for q in range(1,6,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180))
    elif (siteName[2]=='4')|(siteName[2]=='7'):
        sectorSize=microSectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)+20 
        for q in range(1,6,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180))                            
    elif (str(siteName)[2]=='5'):
        sectorSize=ibsSectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)
        for q in range(0,37,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q]*math.pi/180)))*math.sin(math.pi*(az-(10*(q)))/180))
        del latList[0]
        del longList[0]
    elif (str(siteName)[2]=='6'):
        sectorSize=subwaySectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)
        for q in range(0,3,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(120*(q)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q]*math.pi/180)))*math.sin(math.pi*(az-(120*(q)))/180))
        del latList[0]
        del longList[0]
    for i in range(0,len(latList),1):
        resStr+='{},{},0 '.format(str(longList[i]),str(latList[i]))
    resStr+='{},{},0 '.format(str(longList[0]),str(latList[0]))
    return(resStr)
def totalKmlPolygonPoint(siteName:str,sizeNo:int,Latitude:str,Longitude:str,Azimuth:str):
    earthRadius,BeamW=6371000,60
    resStr,latList,longList='',[],[]
    macroSectorSize=[140,130,120,110,100,90,80,70,60,50,40,30,20,10]#GSM/U900/U2100/L1800/L2100/L2600/L2300
    microSectorSize=[70,65,60,55,50,45,40,35,30,25,20,15,10,5]#GSM/U900/U2100/L1800/L2100/L2600
    ibsSectorSize=[70,65,60,55,50,45,40,35,30,25,20,15,10,5]#GSM/U900/U2100/L1800/L2100/L2600
    subwaySectorSize=[70,65,60,55,50,45,40,35,30,25,20,15,10,5]#GSM/U900/U2100/L1800/L2100/L2600
    if ((siteName[2]=='0')|(siteName[2]=='1')|(siteName[2]=='2')|(siteName[2]=='3')|(siteName[2]=='8')|(siteName[2]=='9')):
        sectorSize=macroSectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)+20
        for q in range(1,6,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180))
    elif (siteName[2]=='4')|(siteName[2]=='7'):
        sectorSize=microSectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)+20 
        for q in range(1,6,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180))                            
    elif (str(siteName)[2]=='5'):
        sectorSize=ibsSectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)
        for q in range(0,37,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q]*math.pi/180)))*math.sin(math.pi*(az-(10*(q)))/180))
        del latList[0]
        del longList[0]
    elif (str(siteName)[2]=='6'):
        sectorSize=subwaySectorSize[sizeNo]
        latList.append(float(Latitude))
        longList.append(float(Longitude))
        az=float(Azimuth)
        for q in range(0,3,1):
            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(120*(q)))/180))
            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[q]*math.pi/180)))*math.sin(math.pi*(az-(120*(q)))/180))
        del latList[0]
        del longList[0]
    for i in range(0,len(latList),1):
        # latList.append(latList[0]+(180*sectorSize/(math.pi*R))*math.cos(math.pi*(az-(10*(i-1)))/180))
        # longList.append(longList[0]+(180*sectorSize/(math.pi*R*math.cos(latList[i-1]*math.pi/180)))*math.sin(math.pi*(az-(10*(i-1)))/180))
        resStr+='{},{},0 '.format(str(longList[i]),str(latList[i]))
    resStr+='{},{},0 '.format(str(longList[0]),str(latList[0]))
    return(resStr)

# ***************************************************************************************************************************************************
def siteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteCategory:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        resStatus,resMsg='',''
        siteData_df=pd.DataFrame()
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False}))
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        if len(siteData_df)>0:
            siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            siteData_df[['SiteCategory','color']]=['',''] 
            siteData_df.loc[((siteData_df['Site'].str[2]=='0')|(siteData_df['Site'].str[2]=='1')|(siteData_df['Site'].str[2]=='2')|(siteData_df['Site'].str[2]=='3')),['SiteCategory','color']]=['Macro','#ff00ff'] #Macro==>Pink
            siteData_df.loc[((siteData_df['Site'].str[2]=='4')),['SiteCategory','color']]=['Micro','#ff0000'] #Micro==>Blue
            siteData_df.loc[((siteData_df['Site'].str[2]=='5')),['SiteCategory','color']]=['IBS','#00ff00'] #IBS==>Green
            siteData_df.loc[((siteData_df['Site'].str[2]=='6')),['SiteCategory','color']]=['Subway','#000000'] #Subway==>Black
            siteData_df.loc[((siteData_df['Site'].str[2]=='7')),['SiteCategory','color']]=['Cow','#0000ff'] #Cow==>Red
            siteData_df.loc[((siteData_df['Site'].str[2]=='8')|(siteData_df['Site'].str[2]=='9')),['SiteCategory','color']]=['Test','#00c0ff'] #Test/Other==>Red
            siteData_df.loc[((siteData_df['Site'].str[-1]=='R')),['SiteCategory','color']]=['Relocation','#ffaaaa'] #Relocation==>Violet
            siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments','SiteCategory','color','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            siteDataDict=siteData_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['provinceName']=provinceName
            mainDict['layerType']='Site'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for item in siteDataDict:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['Site']=item['Site']
                propertiesDict['Longitude']=item['Longitude']
                propertiesDict['Latitude']=item['Latitude']
                propertiesDict['Region']=item['Region']
                propertiesDict['Province']=item['Province']
                propertiesDict['City']=item['City']
                propertiesDict['SiteType']=item['SiteType']
                propertiesDict['TowerType']=item['TowerType']
                propertiesDict['IndoorOutdoor']=item['IndoorOutdoor']
                propertiesDict['SiteName']=item['SiteName']
                propertiesDict['TowerHeight']=item['TowerHeight']
                propertiesDict['BuildType']=item['BuildType']
                propertiesDict['SiteAddress']=item['SiteAddress']
                propertiesDict['SiteStatus']=item['SiteStatus']
                propertiesDict['Comments']=item['Comments']
                propertiesDict['lastChangeBy']=item['lastChangeBy']
                if isinstance(item['lastChangeDate'],datetime):propertiesDict['lastChangeDate']=item['lastChangeDate'].strftime('%Y-%m-%d %H:%M')
                else:propertiesDict['lastChangeDate']=''
                if isinstance(item['updateWithArasDate'],datetime):propertiesDict['updateWithArasDate']=item['updateWithArasDate'].strftime('%Y-%m-%d %H:%M')
                else:propertiesDict['updateWithArasDate']=''
                if isinstance(item['updateWithDumpDate'],datetime):propertiesDict['updateWithDumpDate']=item['updateWithDumpDate'].strftime('%Y-%m-%d %H:%M')
                else:propertiesDict['updateWithDumpDate']=''
                propertiesDict['SiteCategory']=item['SiteCategory']
                propertiesDict['color']=item['color']
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Point'
                geometryDict['coordinates']=[to_float(item['Longitude']),to_float(item['Latitude'])]
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(siteLayerExport('testFolder/siteTest.json','mongodb://localhost:27017/','tehran','requestID'))
def gsmLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,vendor:list,band:list,carrier:list,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        resStatus,resMsg='',''
        exportBandList,exportVendorList,exportCarrierList=band,[],[]
        if 'All' in vendor:exportVendorList=['E','H','N']
        if 'Ericsson' in vendor:exportVendorList.append('E')
        if 'Huawei' in vendor:exportVendorList.append('H')
        if 'Nokia' in vendor:exportVendorList.append('N')
        gsmData_df=pd.DataFrame()
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True}))
        gsmDataDict=list(myclient[dbName]['Gsm'].find({},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        if len(gsmData_df)>0:
            gsmData_df=gsmData_df[(gsmData_df['BSC'].str[-1]).isin(exportVendorList)].copy()
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        if len(gsmData_df)>0:
            if (('G900' in exportBandList)&('G1800' not in exportBandList)&('ALL' not in exportBandList)):gsmData_df=gsmData_df[gsmData_df['BCCH900']!=''].copy()
            if (('G900' not in exportBandList)&('G1800' in exportBandList)&('ALL' not in exportBandList)):gsmData_df=gsmData_df[gsmData_df['BCCH1800']!=''].copy()
            if ((('G900' in exportBandList)&('G1800' in exportBandList))|('ALL' in exportBandList)):gsmData_df=gsmData_df.copy()
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        if len(gsmData_df)>0:
            gsmData_df.fillna('',inplace=True)
            gsmData_df.loc[((gsmData_df['CellName'].str[-2]!='R')),'color']='#00ff00' #Gsm==>Green
            gsmData_df.loc[((gsmData_df['CellName'].str[-2]=='R')),'color']='#ffaaaa' #Relocation==>Violet
            gsmData_df.loc[((gsmData_df['gsmSiteName'].isin(list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))))),'color']='#ff0000' #Gsm==>Red
            gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['SectorName']=''
            gsmData_df['SectorName']=gsmData_df['CellName']
            gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','CellStatus','PlanStatus'])
            gsmData_df=gsmData_df.drop_duplicates() 
            gsmData_df.reset_index(inplace=True,drop=True)
            gsmDataDict=gsmData_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['provinceName']=provinceName
            mainDict['layerType']='Gsm'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for item in gsmDataDict:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=item['SectorName']
                propertiesDict['color']=item['color']
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonPoint(item['SectorName'],0,item['Latitude'],item['Longitude'],item['Azimuth']) #Gsm=>sizeNo=0
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(gsmLayerExport('testFolder/gsmTest.json','mongodb://localhost:27017/','tehran',['All'],['G900'],[''],''))
def umtsLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,vendor:list,band:list,carrier:list,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        exportBandList,exportVendorList,exportCarrierList=[],[],[]
        if 'All' in band:exportBandList=['1U','2U']
        if 'U900' in band:exportBandList.append('2U')
        if 'U2100' in band:exportBandList.append('1U')
        if 'All' in vendor:exportVendorList=['E','H','N']
        if 'Ericsson' in vendor:exportVendorList.append('E')
        if 'Huawei' in vendor:exportVendorList.append('H')
        if 'Nokia' in vendor:exportVendorList.append('N')
        if 'All' in carrier:exportCarrierList=['1','2','3']
        if '1' in carrier:exportCarrierList.append('1')
        if '2' in carrier:exportCarrierList.append('2')
        if '3' in carrier:exportCarrierList.append('3')
        umtsData_df=pd.DataFrame()
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True}))
        umtsDataDict=list(myclient[dbName]['Umts'].find({},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        if len(umtsData_df)>0:
            umtsData_df=umtsData_df[(((umtsData_df['CellName'].str[2:4]).isin(exportBandList))&((umtsData_df['CellName'].str[-1]).isin(exportCarrierList))&((umtsData_df['RNC'].str[-1]).isin(exportVendorList)))].copy()
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(umtsData_df)>0:
            umtsData_df.fillna('',inplace=True)
            umtsData_df.loc[((umtsData_df['CellName'].str[-3]!='R')),'color']='#0000ff' #Umts==>Blue
            umtsData_df.loc[((umtsData_df['CellName'].str[-3]=='R')),'color']='#ffaaaa' #Relocation==>Violet
            umtsData_df.loc[((umtsData_df['umtsSiteName'].isin(list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))))),'color']='#ff0000' #Umts==>Red
            umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['SectorName']=''
            umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','RNC','CellStatus','PlanStatus'])
            umtsData_df=umtsData_df.drop_duplicates() 
            umtsData_df.reset_index(inplace=True,drop=True)
            umtsDataDict=umtsData_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['provinceName']=provinceName
            mainDict['layerType']='Umts'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for item in umtsDataDict:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=item['SectorName']
                propertiesDict['color']=item['color']
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonPoint(item['SectorName'],1,item['Latitude'],item['Longitude'],item['Azimuth']) #Umts=>sizeNo=1
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(umtsLayerExport('testFolder/umtsTest.json','mongodb://localhost:27017/','tehran',['All'],['U900'],['1'],''))
def lteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,vendor:list,band:list,carrier:list,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        exportBandList,exportVendorList,exportCarrierList=[],vendor,[]
        if 'All' in band:exportBandList=['1L','2L','3L','4L','5L']
        if 'L2600' in band:exportBandList.append('1L')
        if 'L1800' in band:exportBandList.append('2L')
        if 'L2100' in band:exportBandList.append('3L')
        if 'L900' in band:exportBandList.append('4L')
        if 'L2300' in band:exportBandList.append('5L')
        if 'All' in vendor:exportVendorList=['Ericsson','Huawei','Nokia']
        # if 'Ericsson' in vendor:exportVendorList.append('E')
        # if 'Huawei' in vendor:exportVendorList.append('H')
        # if 'Nokia' in vendor:exportVendorList.append('N')
        if 'All' in carrier:exportCarrierList=['1','2','3']
        if '1' in carrier:exportCarrierList.append('1')
        if '2' in carrier:exportCarrierList.append('2')
        if '3' in carrier:exportCarrierList.append('3')
        lteData_df=pd.DataFrame()
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True}))
        lteDataDict=list(myclient[dbName]['Lte'].find({},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        print(lteData_df)
        if len(lteData_df)>0:
            lteData_df=lteData_df[(((lteData_df['CellName'].str[2:4]).isin(exportBandList))&((lteData_df['CellName'].str[-1]).isin(exportCarrierList))&((lteData_df['Vendor']).isin(exportVendorList)))].copy()
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        if len(lteData_df)>0:
            lteData_df.fillna('',inplace=True)
            lteData_df.loc[((lteData_df['CellName'].str[-3]!='R')),'color']='#00ffff' #Lte==>Blue
            lteData_df.loc[((lteData_df['CellName'].str[-3]=='R')),'color']='#ffaaaa' #Relocation==>Violet
            lteData_df.loc[((lteData_df['lteSiteName'].isin(list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))))),'color']='#ff0000' #Lte==>Red
            lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['SectorName']=''
            lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]
            lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','Vendor','CellStatus','PlanStatus'])
            lteData_df=lteData_df.drop_duplicates() 
            lteData_df.reset_index(inplace=True,drop=True)
            lteDataDict=lteData_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['provinceName']=provinceName
            mainDict['layerType']='Lte'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for item in lteDataDict:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=item['SectorName']
                propertiesDict['color']=item['color']
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonPoint(item['SectorName'],2,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=1
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(lteLayerExport('testFolder/lteTest.json','mongodb://localhost:27017/','tehran',['Ericsson','Nokia'],['L1800'],['1'],''))
def nrLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,vendor:list,band:list,carrier:list,requestID:str):
    # try:
        print(jsonFileAddress,mongoDbDataBaseUrl,provinceName,vendor,band,carrier,requestID)
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        exportBandList,exportVendorList,exportCarrierList=[],vendor,[]
        if 'All' in band:exportBandList=['1N']
        if 'N3500' in band:exportBandList.append('1N')
        # if 'L1800' in band:exportBandList.append('2L')
        # if 'L2100' in band:exportBandList.append('3L')
        # if 'L900' in band:exportBandList.append('4L')
        # if 'L2300' in band:exportBandList.append('5L')
        if 'All' in vendor:exportVendorList=['Ericsson','Huawei','Nokia']
        # if 'Ericsson' in vendor:exportVendorList.append('E')
        # if 'Huawei' in vendor:exportVendorList.append('H')
        # if 'Nokia' in vendor:exportVendorList.append('N')
        if 'All' in carrier:exportCarrierList=['1','2','3']
        if '1' in carrier:exportCarrierList.append('1')
        if '2' in carrier:exportCarrierList.append('2')
        if '3' in carrier:exportCarrierList.append('3')
        nrData_df=pd.DataFrame()
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True}))
        nrDataDict=list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        nrData_df=pd.DataFrame(nrDataDict)
        nrData_df=nrData_df.drop_duplicates()
        nrData_df.reset_index(inplace=True,drop=True)
        if len(nrData_df)>0:
            nrData_df=nrData_df[(((nrData_df['CellName'].str[2:4]).isin(exportBandList))&((nrData_df['CellName'].str[-1]).isin(exportCarrierList))&((nrData_df['Vendor']).isin(exportVendorList)))].copy()
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
        if len(nrData_df)>0:
            nrData_df.fillna('',inplace=True)
            nrData_df.loc[((nrData_df['CellName'].str[-3]!='R')),'color']='#ffff00' #nr==>Blue
            nrData_df.loc[((nrData_df['CellName'].str[-3]=='R')),'color']='#ffaaaa' #Relocation==>Violet
            nrData_df.loc[((nrData_df['nrSiteName'].isin(list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))))),'color']='#ff0000' #nr==>Red
            nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['SectorName']=''
            nrData_df['SectorName']=nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-1]
            nrData_df=nrData_df.reindex(columns=['nrSiteName','CellName','SectorName','Vendor','Latitude','Longitude','Azimuth','color','CellStatus','PlanStatus'])
            nrData_df=nrData_df.drop_duplicates() 
            nrData_df.reset_index(inplace=True,drop=True)
            nrDataDict=nrData_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            mainDict['provinceName']=provinceName
            mainDict['layerType']='Nr'
            mainDict['requestID']=requestID
            featuresDictList=[]
            for item in nrDataDict:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['SectorName']=item['SectorName']
                propertiesDict['color']=item['color']
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Polygon'
                geometryDict['coordinates']=polygonPoint(item['SectorName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(nrLayerExport('testFolder/nrTest.json','mongodb://localhost:27017/','tehran',['Ericsson','Nokia'],['All'],['1'],''))
def repeaterLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        repeaterData_df=pd.DataFrame()
        repeaterDataDict=list(myclient[dbName]['Repeater'].find({},{'_id':False}))
        repeaterData_df=pd.DataFrame(repeaterDataDict)
        repeaterData_df=repeaterData_df.drop_duplicates()
        repeaterData_df.reset_index(inplace=True,drop=True)
        if len(repeaterData_df)>0:
            repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            repeaterData_df['NumberOfAntenna']=repeaterData_df['NumberOfAntenna'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            repeaterDataDict=repeaterData_df.to_dict(orient='records')
            mainDict={}
            mainDict['type']='FeatureCollection'
            featuresDictList=[]
            for item in repeaterDataDict:
                featuresDict={}
                featuresDict['type']='Feature'
                propertiesDict={}
                propertiesDict['Name']=item['Name']
                propertiesDict['Longitude']=item['Longitude']
                propertiesDict['Latitude']=item['Latitude']
                propertiesDict['Region']=item['Region']
                propertiesDict['Province']=item['Province']
                propertiesDict['City']=item['City']
                propertiesDict['SiteType']=item['SiteType']
                propertiesDict['IndoorOutdoor']=item['IndoorOutdoor']
                propertiesDict['SiteName']=item['SiteName']
                propertiesDict['TowerHeight']=item['TowerHeight']
                propertiesDict['Address']=item['Address']
                propertiesDict['SiteLocationStatus']=item['SiteLocationStatus']
                propertiesDict['Technology']=item['Technology']
                propertiesDict['NumberOfAntenna']=item['NumberOfAntenna']
                propertiesDict['BSC']=item['BSC']
                propertiesDict['RNC']=item['RNC']
                propertiesDict['Comments']=item['Comments']
                propertiesDict['LastChangeBy']=item['History']
                propertiesDict['SiteCategory']='Repeater' #Repeater==>Yellow
                propertiesDict['color']='#00ffff'
                featuresDict['properties']=propertiesDict
                geometryDict={}
                geometryDict['type']='Point'
                geometryDict['coordinates']=[to_float(item['Longitude']),to_float(item['Latitude'])]
                featuresDict['geometry']=geometryDict
                featuresDictList.append(featuresDict)
            mainDict['features']=featuresDictList
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',mainDict)
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(repeaterLayerExport('testFolder/repeaterTest.json','mongodb://localhost:27017/','tehran','requestID'))

# ***************************************************************************************************************************************************
def gsmSectorDataExport(mongoDbDataBaseUrl:str,provinceName:str,sectorName:str):
    try:
        sectorName=sectorName.upper()
        siteName=sectorName[:-1]
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        gsmData_df=pd.DataFrame()
        gsmCellID_df=pd.DataFrame()
        gsmDataDict=list(myclient[dbName]['Gsm'].find({'gsmSiteName':siteName},{'_id':False,'CellID':False}))
        gsmCellIdDict=list(myclient[dbName]['GsmCellID'].find({'SiteName':siteName},{'_id':False,'CellName':True,'CellID':True}))
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmCellID_df=pd.DataFrame(gsmCellIdDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        if len(gsmData_df)>0:
            gsmData_df=gsmData_df[gsmData_df['CellName']==sectorName].copy()
            if len(gsmCellID_df)>0:gsmData_df=gsmData_df.merge(gsmCellID_df,how='left',on='CellName')
            else:gsmData_df['CellID']=''
            gsmData_df.fillna('',inplace=True)
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
            gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BSIC']=gsmData_df['BSIC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['HSN900']=gsmData_df['HSN900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['HSN1800']=gsmData_df['HSN1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['CellID']=gsmData_df['CellID'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['lastChangeDate']=gsmData_df['lastChangeDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            gsmData_df['updateWithArasDate']=gsmData_df['updateWithArasDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            gsmData_df['updateWithDumpDate']=gsmData_df['updateWithDumpDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','BCCH1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            gsmData_df=gsmData_df.drop_duplicates() 
            gsmData_df.reset_index(inplace=True,drop=True)
            gsmDataDict=gsmData_df.to_dict(orient='records')
            return('ResponceOK',gsmDataDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(gsmSectorDataExport('mongodb://localhost:27017/','tehran','TH1053A'))
def umtsSectorDataExport(mongoDbDataBaseUrl:str,provinceName:str,sectorName:str):
    try:
        sectorName=sectorName.upper()
        siteName=sectorName[:-1]
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        umtsData_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        umtsDataDict=list(myclient[dbName]['Umts'].find({'umtsSiteName':siteName},{'_id':False,'CellID':False}))
        umtsCellIdDict=list(myclient[dbName]['UmtsCellID'].find({'SiteName':siteName},{'_id':False,'CellName':True,'CellID':True}))
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsCellID_df=pd.DataFrame(umtsCellIdDict)
        if len(umtsData_df)>0:
            umtsData_df=umtsData_df[umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]==sectorName].copy()
            if len(umtsCellID_df)>0:umtsData_df=umtsData_df.merge(umtsCellID_df,how='left',on='CellName')
            else:umtsData_df['CellID']=''
            umtsData_df.fillna('',inplace=True)
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(umtsData_df)>0:
            umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['URA']=umtsData_df['URA'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['UarfcnDl']=umtsData_df['UarfcnDl'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['UarfcnUl']=umtsData_df['UarfcnUl'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['MaxPower']=umtsData_df['MaxPower'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['PilotPower']=umtsData_df['PilotPower'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['CellRange']=umtsData_df['CellRange'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['CellID']=umtsData_df['CellID'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['lastChangeDate']=umtsData_df['lastChangeDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            umtsData_df['updateWithArasDate']=umtsData_df['updateWithArasDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            umtsData_df['updateWithDumpDate']=umtsData_df['updateWithDumpDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            umtsData_df=umtsData_df.drop_duplicates() 
            umtsData_df.reset_index(inplace=True,drop=True)
            umtsDataDict=umtsData_df.to_dict(orient='records')
            return('ResponceOK',umtsDataDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(umtsSectorDataExport('mongodb://localhost:27017/','tehran','TH1053A'))
def lteSectorDataExport(mongoDbDataBaseUrl:str,provinceName:str,sectorName:str):
    # try:
        sectorName=sectorName.upper()
        siteName=sectorName[:-1]
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        lteData_df=pd.DataFrame()
        lteDataDict=list(myclient[dbName]['Lte'].find({'lteSiteName':siteName},{'_id':False}))
        lteData_df=pd.DataFrame(lteDataDict)
        if len(lteData_df)>0:
            lteData_df=lteData_df[lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]==sectorName].copy()
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        if len(lteData_df)>0:
            lteData_df['eNBId']=lteData_df['eNBId'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['EarfcnDl']=lteData_df['EarfcnDl'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['EarfcnUl']=lteData_df['EarfcnUl'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['Bandwidth']=lteData_df['Bandwidth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['MaxPower']=lteData_df['MaxPower'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['CellID']=lteData_df['CellID'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['CellRange']=lteData_df['CellRange'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['lastChangeDate']=lteData_df['lastChangeDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            lteData_df['updateWithArasDate']=lteData_df['updateWithArasDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            lteData_df['updateWithDumpDate']=lteData_df['updateWithDumpDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            lteData_df=lteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            lteData_df=lteData_df.drop_duplicates() 
            lteData_df.reset_index(inplace=True,drop=True)
            lteDataDict=lteData_df.to_dict(orient='records')
            return('ResponceOK',lteDataDict)
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(lteSectorDataExport('mongodb://localhost:27017/','tehran','TH1053A'))
def nrSectorDataExport(mongoDbDataBaseUrl:str,provinceName:str,sectorName:str):
    try:
        sectorName=sectorName.upper()
        siteName=sectorName[:-1]
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        nrData_df=pd.DataFrame()
        nrDataDict=list(myclient[dbName]['Nr'].find({'nrSiteName':siteName},{'_id':False}))
        nrData_df=pd.DataFrame(nrDataDict)
        if len(nrData_df)>0:
            nrData_df=nrData_df[nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-1]==sectorName].copy()
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
        if len(nrData_df)>0:
            nrData_df['gNBId']=nrData_df['gNBId'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            # nrData_df['EarfcnDl']=nrData_df['EarfcnDl'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            # nrData_df['EarfcnUl']=nrData_df['EarfcnUl'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['Bandwidth']=nrData_df['Bandwidth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['Technology']=nrData_df['Technology'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['MaxPower']=nrData_df['MaxPower'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['CellID']=nrData_df['CellID'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['CellRange']=nrData_df['CellRange'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['lastChangeDate']=nrData_df['lastChangeDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            nrData_df['updateWithArasDate']=nrData_df['updateWithArasDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            nrData_df['updateWithDumpDate']=nrData_df['updateWithDumpDate'].apply(lambda x:x.strftime('%Y-%m-%d %H:%M') if isinstance(x,datetime) else '')
            nrData_df=nrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            nrData_df=nrData_df.drop_duplicates() 
            nrData_df.reset_index(inplace=True,drop=True)
            nrDataDict=nrData_df.to_dict(orient='records')
            return('ResponceOK',nrDataDict)
        else:return('NoData','NoData')
    except:return('ValueError','OperationError')
# print(nrSectorDataExport('mongodb://localhost:27017/','tehran','TH1053a'))

# ***************************************************************************************************************************************************
def generalKmlExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,documentName:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'TowerType':True,'SiteName':True,'TowerHeight':True,'SiteStatus':True,'Comments':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','City','SiteType','TowerType','SiteName','TowerHeight','SiteStatus','Comments'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        if len(siteData_df)>0:
            gsmData_df=pd.DataFrame()
            gsmDataDict=list(myclient[dbName]['Gsm'].find({},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True}))
            gsmData_df=pd.DataFrame(gsmDataDict)
            gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
            umtsData_df=pd.DataFrame()
            umtsDataDict=list(myclient[dbName]['Umts'].find({},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True}))
            umtsData_df=pd.DataFrame(umtsDataDict)
            umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            lteData_df=pd.DataFrame()
            lteDataDict=list(myclient[dbName]['Lte'].find({},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True}))
            lteData_df=pd.DataFrame(lteDataDict)
            lteData_df=lteData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
            nrData_df=pd.DataFrame()
            nrDataDict=list(myclient[dbName]['Nr'].find({},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True}))
            nrData_df=pd.DataFrame(nrDataDict)
            nrData_df=nrData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','Technology','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
            repeaterData_df=pd.DataFrame()
            repeaterDataDict=list(myclient[dbName]['Repeater'].find({},{'_id':False,'Name':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'SiteName':True,'TowerHeight':True,'SiteLocationStatus':True,'Technology':True,'Comments':True}))
            repeaterData_df=pd.DataFrame(repeaterDataDict)
            repeaterData_df=repeaterData_df.reindex(columns=['Name','Longitude','Latitude','City','SiteType','SiteName','TowerHeight','SiteLocationStatus','Technology','Comments'])
            repeaterData_df=repeaterData_df.drop_duplicates()
            repeaterData_df.reset_index(inplace=True,drop=True)
            siteData_df=siteData_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='left',left_on='Site',right_on='gsmSiteName')
            siteData_df=siteData_df.merge(umtsData_df[['umtsSiteName','RNC']].copy(),how='left',left_on='Site',right_on='umtsSiteName')
            siteData_df.fillna('',inplace=True)
            siteData_df=siteData_df.drop_duplicates()
            siteData_df.reset_index(inplace=True,drop=True)
            siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            siteData_df=siteData_df[(siteData_df['Latitude']!='')&(siteData_df['Longitude']!='')].copy()
            
            gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df=gsmData_df[(gsmData_df['Latitude']!='')&(gsmData_df['Longitude']!='')&(gsmData_df['Azimuth']!='')].copy()
            
            umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df=umtsData_df[(umtsData_df['Latitude']!='')&(umtsData_df['Longitude']!='')&(umtsData_df['Azimuth']!='')].copy()
            
            lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df=lteData_df[(lteData_df['Latitude']!='')&(lteData_df['Longitude']!='')&(lteData_df['Azimuth']!='')].copy()
            
            nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df=nrData_df[(nrData_df['Latitude']!='')&(nrData_df['Longitude']!='')&(nrData_df['Azimuth']!='')].copy()
            siteData_df.reset_index(inplace=True,drop=True)
            gsmData_df.reset_index(inplace=True,drop=True)
            umtsData_df.reset_index(inplace=True,drop=True)
            lteData_df.reset_index(inplace=True,drop=True)
            nrData_df.reset_index(inplace=True,drop=True)
            NewSiteList,OffairSiteList,relocationSiteList=[],[],[]
            NewSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))
            iconColor,iconSize,lableColor,lableSize,polygonColorList=['ffff00ff','ffff0000','ff00ff00','ff000000','ff0000ff','ff00ffff','ffffaaaa','ffffff00','ff7faaff','ff00c0ff'],['0.75','0.75'],['ff00ffff','ffff0000'],'0.8',['9900ffaa','99ff0000','ffface87','ff00c0ff','ff0000ff','ff000000']
            KML=open(fileAddress,'w',encoding='utf-8')
            KML.write('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2" xmlns:gx="http://www.google.com/kml/ext/2.2" xmlns:kml="http://www.opengis.net/kml/2.2" xmlns:atom="http://www.w3.org/2005/Atom">\n<Document><name>{}</name>\n<open>1</open>\n'.format(documentName))
            KML.write('<Style id="macroSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[0],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="microSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[1],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="ibsSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[2],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="subwaySite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[3],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="cowSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[4],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="repeaterSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[5],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="relocationSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[6],iconSize[1],lableColor[0],lableSize))
            KML.write('<Style id="AddsectorSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/paddle/ltblu-stars.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[7],iconSize[1],lableColor[0],lableSize))
            KML.write('<Style id="towerChangeSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[8],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="testSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[9],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="NewSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99000000</color></LineStyle><PolyStyle id="Outdoor"><color>990000ff</color></PolyStyle></Style>\n')
            KML.write('<Style id="GsmSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>9900ffaa</color></LineStyle><PolyStyle id="Outdoor"><color>9900ffaa</color></PolyStyle></Style>\n')
            KML.write('<Style id="U900SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99ffe8be</color></LineStyle><PolyStyle id="Outdoor"><color>99ffe8be</color></PolyStyle></Style>\n')
            KML.write('<Style id="U900SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>99ffe8be</color></LineStyle><PolyStyle id="Outdoor"><color>99ffe8be</color></PolyStyle></Style>\n')
            KML.write('<Style id="U2100SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99ff7000</color></LineStyle><PolyStyle id="Outdoor"><color>99ff7000</color></PolyStyle></Style>\n')
            KML.write('<Style id="U2100SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>99ff7000</color></LineStyle><PolyStyle id="Outdoor"><color>99ff7000</color></PolyStyle></Style>\n')
            KML.write('<Style id="L1800SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>9900ffff</color></LineStyle><PolyStyle id="Outdoor"><color>9900ffff</color></PolyStyle></Style>\n')
            KML.write('<Style id="L1800SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>9900ffff</color></LineStyle><PolyStyle id="Outdoor"><color>9900ffff</color></PolyStyle></Style>\n')
            KML.write('<Style id="L2100SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>997f00ff</color></LineStyle><PolyStyle id="Outdoor"><color>997f00ff</color></PolyStyle></Style>\n')
            KML.write('<Style id="L2100SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>997f00ff</color></LineStyle><PolyStyle id="Outdoor"><color>997f00ff</color></PolyStyle></Style>\n')
            KML.write('<Style id="L2600SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>9900aaff</color></LineStyle><PolyStyle id="Outdoor"><color>9900aaff</color></PolyStyle></Style>\n')
            KML.write('<Style id="L2600SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>9900aaff</color></LineStyle><PolyStyle id="Outdoor"><color>9900aaff</color></PolyStyle></Style>\n')
            KML.write('<Style id="L2300SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99ff0055</color></LineStyle><PolyStyle id="Outdoor"><color>99ff0055</color></PolyStyle></Style>\n')
            KML.write('<Style id="L2300SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>99ff0055</color></LineStyle><PolyStyle id="Outdoor"><color>99ff0055</color></PolyStyle></Style>\n')
            KML.write('<Style id="N3500SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99ffff00</color></LineStyle><PolyStyle id="Outdoor"><color>99ffff00</color></PolyStyle></Style>\n')
            KML.write('<Style id="RelocationSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99000000</color></LineStyle><PolyStyle id="Outdoor"><color>99bebeff</color></PolyStyle></Style>\n')
            KML.write('<Style id="addSectorSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>9900aaff</color></LineStyle><PolyStyle id="Outdoor"><color>ffffffff</color></PolyStyle></Style>\n')
            # ***************************************** KML Lable *****************************************#
            KML.write('<Folder><name>siteName</name>\n')
            macro_df=siteData_df[((siteData_df['Site'].str[2]=='0')|(siteData_df['Site'].str[2]=='1')|(siteData_df['Site'].str[2]=='2')|(siteData_df['Site'].str[2]=='3'))&(siteData_df['Site'].str[-1]!='R')].copy()
            macro_df=macro_df.drop_duplicates()
            macro_df.reset_index(inplace=True,drop=True)
            macroDataDict=macro_df.to_dict(orient='records')
            siteList=[]
            if len(macro_df)>0:
                KML.write('<Folder>\n<name>Macro</name>\n')
                for item in macroDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#macroSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Macro</name>\n</Folder>\n')
            micro_df=siteData_df[(siteData_df['Site'].str[2]=='4')&(siteData_df['Site'].str[-1]!='R')].copy()
            micro_df=micro_df.drop_duplicates()
            micro_df.reset_index(inplace=True,drop=True)
            microDataDict=micro_df.to_dict(orient='records')
            siteList=[]
            if len(micro_df)>0:
                KML.write('<Folder>\n<name>Micro</name>\n')
                for item in microDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#microSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Micro</name>\n</Folder>\n')
            ibs_df=siteData_df[(siteData_df['Site'].str[2]=='5')&(siteData_df['Site'].str[-1]!='R')].copy()
            ibs_df=ibs_df.drop_duplicates()
            ibs_df.reset_index(inplace=True,drop=True)
            ibsDataDict=ibs_df.to_dict(orient='records')
            siteList=[]
            if len(ibs_df)>0:
                KML.write('<Folder>\n<name>IBS</name>\n')
                for item in ibsDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#ibsSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>IBS</name>\n</Folder>\n')
            subway_df=siteData_df[(siteData_df['Site'].str[2]=='6')&(siteData_df['Site'].str[-1]!='R')].copy()
            subway_df=subway_df.drop_duplicates()
            subway_df.reset_index(inplace=True,drop=True)
            subwayDataDict=subway_df.to_dict(orient='records')
            siteList=[]
            if len(subway_df)>0:
                KML.write('<Folder>\n<name>Subway</name>\n')
                for item in subwayDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#subwaySite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Subway</name>\n</Folder>\n')
            cow_df=siteData_df[(siteData_df['Site'].str[2]=='7')&(siteData_df['Site'].str[-1]!='R')].copy()
            cow_df=cow_df.drop_duplicates()
            cow_df.reset_index(inplace=True,drop=True)
            cowDataDict=cow_df.to_dict(orient='records')
            siteList=[]
            if len(cow_df)>0:
                KML.write('<Folder>\n<name>Cow</name>\n')
                for item in cowDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#cowSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Cow</name>\n</Folder>\n')
            relocation_df=siteData_df[(siteData_df['Site'].str[-1]=='R')].copy()
            relocation_df=relocation_df.drop_duplicates()
            relocation_df.reset_index(inplace=True,drop=True)
            relocationDataDict=relocation_df.to_dict(orient='records')
            siteList=[]
            if len(relocation_df)>0:
                KML.write('<Folder>\n<name>Relocation</name>\n')
                for item in relocationDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#relocationSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Cow</name>\n</Folder>\n')
            if len(repeaterData_df)>0:
                repeaterDataDict=repeaterData_df.to_dict(orient='records')
                siteList=[]
                KML.write('<Folder>\n<name>Repeater</name>\n')
                for item in repeaterDataDict:
                    if (item['Name'] not in siteList):
                        siteList.append(item['Name'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#repeaterSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Location Status</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Name'],item['Latitude'],item['Longitude'],item['Comments'],'RP','RP',item['SiteName'],'Tehran',item['City'],item['SiteType'],item['SiteLocationStatus'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Repeater</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            KML.write('<Folder>\n<name>Plan Site</name>\n')
            addSector_df=siteData_df.copy()
            addSector_df['Comments']=addSector_df['Comments'].str.replace(' ','')
            addSector_df['Comments']=addSector_df['Comments'].str.upper()
            addSector_df=addSector_df[((addSector_df['Comments'].str.contains('ADDSECTOR')))].copy()
            addSector_df=addSector_df.drop_duplicates()
            addSector_df.reset_index(inplace=True,drop=True)
            addSectorDataDict=addSector_df.to_dict(orient='records')
            siteList=[]
            if len(addSector_df)>0:
                KML.write('<Folder>\n<name>Add Sector</name>\n')
                for item in addSectorDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><visibility>0</visibility><styleUrl>#AddSectorSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>'.format(item['Site']))
                        earthRadius,sectorSize=6371000,25
                        latList,longList=[],[]
                        latList.append(float(item['Latitude']))
                        longList.append(float(item['Longitude']))
                        az=0
                        for i in range(0,37,1):
                            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(i)))/180))
                            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[i]*math.pi/180)))*math.sin(math.pi*(az-(10*(i)))/180))
                            KML.write(str(longList[i+1])+','+str(latList[i+1])+',0 ')
                        KML.write('</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Add Sector</name>\n</Folder>\n')
            towerChange_df=siteData_df.copy()
            towerChange_df['Comments']=towerChange_df['Comments'].str.replace(' ','')
            towerChange_df['Comments']=towerChange_df['Comments'].str.upper()
            towerChange_df=towerChange_df[((towerChange_df['Comments'].str.contains('TOWERCHANGE')))].copy()
            towerChange_df=towerChange_df.drop_duplicates()
            towerChange_df.reset_index(inplace=True,drop=True)
            towerChangeDataDict=towerChange_df.to_dict(orient='records')
            siteList=[]
            if len(towerChange_df)>0:
                KML.write('<Folder>\n<name>Tower Change</name>\n')
                for item in towerChangeDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#towerChangeSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Tower Change</name>\n</Folder>\n')
            test_df=siteData_df[((siteData_df['Site'].str[2]=='8')|(siteData_df['Site'].str[2]=='9'))&(siteData_df['Site'].str[-1]!='R')].copy()
            test_df=test_df.drop_duplicates()
            test_df.reset_index(inplace=True,drop=True)
            testDataDict=test_df.to_dict(orient='records')
            siteList=[]
            if len(test_df)>0:
                KML.write('<Folder>\n<name>Test</name>\n')
                for item in testDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#testSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Test</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            # ******************************************* GSM *******************************************#
            if len(gsmData_df)>0:
                gsmCellData_df=gsmData_df[gsmData_df['PlanStatus']].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmCellData_df=gsmCellData_df.drop_duplicates()
                gsmCellData_df.reset_index(inplace=True,drop=True)
                gsmCellDataDict=gsmCellData_df.to_dict(orient='records')
                if len(gsmCellData_df)>0:
                    KML.write('<Folder>\n<name>GSM</name>\n')
                    GsmCellList=['']
                    for item in gsmCellDataDict:
                        if (item['CellName'] not in GsmCellList):
                            GsmCellList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BSC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BCCH 900</td><td>{}</td></tr><tr><td>BCCH 1800</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>MAL 900</td><td>{}</td></tr><tr><td>MAL 1800</td><td>{}</td></tr></table>]]></description><styleUrl>#GsmSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['BSC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['BCCH900'],item['BCCH1800'],item['MAL900'],item['MAL1800'],generalKmlPolygonPoint(item['gsmSiteName'],0,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            # ****************************************** UMTS *******************************************#
            if len(umtsData_df)>0:
                umtsCellData_df=umtsData_df[umtsData_df['PlanStatus']].copy()
                umtsCellData_df['umtsTransmitter']=umtsCellData_df['CellName'].str[:-1]
                umtsCellData_df=umtsCellData_df.reindex(columns=['umtsTransmitter','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsCellData_df=umtsCellData_df.drop_duplicates()
                umtsCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>UMTS</name>\n') 
                umts900CellData_df=umtsCellData_df[((umtsCellData_df['umtsTransmitter'].str[2:4]=='2U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='5U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='8U'))].copy()
                umts900CellData_df=umts900CellData_df.drop_duplicates()
                umts900CellData_df.reset_index(inplace=True,drop=True)
                umts900CellDataDict=umts900CellData_df.to_dict(orient='records')
                if len(umts900CellData_df)>0:
                    KML.write('<Folder>\n<name>U900</name>\n')
                    u900TransmitterList=['']
                    for item in umts900CellDataDict:
                        if (item['umtsTransmitter'] not in u900TransmitterList):
                            u900TransmitterList.append(item['umtsTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr></table>]]></description><styleUrl>#U900SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['umtsTransmitter'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],generalKmlPolygonPoint(item['umtsSiteName'],1,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U900</name>\n</Folder>\n')
                umts2100CellData_df=umtsCellData_df[((umtsCellData_df['umtsTransmitter'].str[2:4]=='1U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='4U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='7U'))].copy()
                umts2100CellData_df=umts2100CellData_df.drop_duplicates()
                umts2100CellData_df.reset_index(inplace=True,drop=True)
                umts2100CellDataDict=umts2100CellData_df.to_dict(orient='records')
                if len(umts2100CellData_df)>0:
                    KML.write('<Folder>\n<name>U2100</name>\n')
                    u2100TransmitterList=['']
                    for item in umts2100CellDataDict:
                        if (item['umtsTransmitter'] not in u2100TransmitterList):
                            u2100TransmitterList.append(item['umtsTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr></table>]]></description><styleUrl>#U2100SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['umtsTransmitter'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],generalKmlPolygonPoint(item['umtsSiteName'],2,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U2100</name>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>UMTS</name>\n<Folder>\n<name>U900</name>\n</Folder>\n<Folder>\n<name>U2100</name>\n</Folder>\n</Folder>\n')
            # ******************************************* LTE *******************************************#
            if ((len(lteData_df)>0)):
                lteCellData_df=lteData_df[lteData_df['PlanStatus']].copy()
                lteCellData_df['lteTransmitter']=lteCellData_df['CellName'].str[:-1]
                lteCellData_df=lteCellData_df.reindex(columns=['lteTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteCellData_df=lteCellData_df.drop_duplicates()
                lteCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>LTE</name>\n') 
                lte1800CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='2L')|((lteCellData_df['lteTransmitter'].str[2:4]=='5L')&((lteCellData_df['lteTransmitter'].str[4]!='0')&(lteCellData_df['lteTransmitter'].str[4]!='1')&(lteCellData_df['lteTransmitter'].str[4]!='2')&(lteCellData_df['lteTransmitter'].str[4]!='3')))|(lteCellData_df['lteTransmitter'].str[2:4]=='8L')].copy()
                lte1800CellData_df=lte1800CellData_df.drop_duplicates()
                lte1800CellData_df.reset_index(inplace=True,drop=True)
                lte1800CellDataDict=lte1800CellData_df.to_dict(orient='records')
                if len(lte1800CellData_df)>0:
                    KML.write('<Folder>\n<name>L1800</name>\n')
                    l1800TransmitterList=['']
                    for item in lte1800CellDataDict:
                        if (item['lteTransmitter'] not in l1800TransmitterList):
                            l1800TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#L1800SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L1800</name>\n</Folder>\n')
                lte2100CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='3L')|(lteCellData_df['lteTransmitter'].str[2:4]=='6L')|(lteCellData_df['lteTransmitter'].str[2:4]=='9L')].copy()
                lte2100CellData_df=lte2100CellData_df.drop_duplicates()
                lte2100CellData_df.reset_index(inplace=True,drop=True)
                lte2100CellDataDict=lte2100CellData_df.to_dict(orient='records')
                if len(lte2100CellData_df)>0:
                    KML.write('<Folder>\n<name>L2100</name>\n')
                    l2100TransmitterList=['']
                    for item in lte2100CellDataDict:
                        if (item['lteTransmitter'] not in l2100TransmitterList):
                            l2100TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#L2100SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],4,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2100</name>\n</Folder>\n')
                lte2600CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='1L')|(lteCellData_df['lteTransmitter'].str[2:4]=='4L')|(lteCellData_df['lteTransmitter'].str[2:4]=='7L')].copy()
                lte2600CellData_df=lte2600CellData_df.drop_duplicates()
                lte2600CellData_df.reset_index(inplace=True,drop=True)
                lte2600CellDataDict=lte2600CellData_df.to_dict(orient='records')
                if len(lte2600CellData_df)>0:
                    KML.write('<Folder>\n<name>L2600</name>\n')
                    l2600TransmitterList=['']
                    for item in lte2600CellDataDict:
                        if (item['lteTransmitter'] not in l2600TransmitterList):
                            l2600TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#L2600SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],5,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2600</name>\n</Folder>\n')
                lte2300CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='5L')&((lteCellData_df['lteTransmitter'].str[4]=='0')|(lteCellData_df['lteTransmitter'].str[4]=='1')|(lteCellData_df['lteTransmitter'].str[4]=='2')|(lteCellData_df['lteTransmitter'].str[4]=='3'))].copy()
                lte2300CellData_df=lte2300CellData_df.drop_duplicates()
                lte2300CellData_df.reset_index(inplace=True,drop=True)
                lte2300CellDataDict=lte2300CellData_df.to_dict(orient='records')
                if len(lte2300CellData_df)>0:
                    KML.write('<Folder>\n<name>L2300</name>\n')
                    l2300TransmitterList=['']
                    for item in lte2300CellDataDict:
                        if (item['lteTransmitter'] not in l2300TransmitterList):
                            l2300TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#L2300SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],6,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2300</name>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>LTE</name>\n<Folder>\n<name>L1800</name>\n</Folder>\n<Folder>\n<name>L2100</name>\n</Folder>\n<Folder>\n<name>L2600</name>\n</Folder>\n<Folder>\n<name>L2300</name>\n</Folder>\n</Folder>\n')
            # ******************************************** NR *******************************************#
            if len(nrData_df)>0:
                nrCellData_df=nrData_df[nrData_df['PlanStatus']].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-2]
                nrCellData_df=nrCellData_df.reindex(columns=['nrTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrCellData_df=nrCellData_df.drop_duplicates()
                nrCellData_df.reset_index(inplace=True,drop=True)
                nrCellDataDict=nrCellData_df.to_dict(orient='records')
                if len(nrCellData_df)>0:
                    KML.write('<Folder>\n<name>5G</name>\n')
                    nrTransmitterList=['']
                    for item in nrCellDataDict:
                        if (item['nrTransmitter'] not in nrTransmitterList):
                            nrTransmitterList.append(item['nrTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>nRTAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#N3500SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['nrTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['nRTAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['nrSiteName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')                            
                else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            KML.write('<Folder>\n<name>New Site</name>\n')
            # *************************************** NewSite GSM ***************************************#
            NewSiteList=list(siteData_df[siteData_df['SiteStatus']=='newsite'])
            if len(gsmData_df)>0:
                # gsmCellData_df=gsmData_df[~gsmData_df['PlanStatus']].copy()
                gsmCellData_df=gsmData_df[gsmData_df['gsmSiteName'].isin(NewSiteList)].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmCellData_df=gsmCellData_df.drop_duplicates()
                gsmCellData_df.reset_index(inplace=True,drop=True)
                gsmCellDataDict=gsmCellData_df.to_dict(orient='records')
                if len(gsmCellData_df)>0:
                    KML.write('<Folder>\n<name>GSM</name>\n')
                    GsmCellList=['']
                    for item in gsmCellDataDict:
                        if (item['CellName'] not in GsmCellList):
                            GsmCellList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BSC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BCCH 900</td><td>{}</td></tr><tr><td>BCCH 1800</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>MAL 900</td><td>{}</td></tr><tr><td>MAL 1800</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['BSC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['BCCH900'],item['BCCH1800'],item['MAL900'],item['MAL1800'],generalKmlPolygonPoint(item['gsmSiteName'],0,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            # ************************************** NewSite UMTS ***************************************#
            if len(umtsData_df)>0:
                # umtsCellData_df=umtsData_df[~umtsData_df['PlanStatus']].copy()
                umtsCellData_df=umtsData_df[umtsData_df['umtsSiteName'].isin(NewSiteList)].copy()
                umtsCellData_df['umtsTransmitter']=umtsCellData_df['CellName'].str[:-1]
                umtsCellData_df=umtsCellData_df.reindex(columns=['umtsTransmitter','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsCellData_df=umtsCellData_df.drop_duplicates()
                umtsCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>UMTS</name>\n') 
                umts900CellData_df=umtsCellData_df[((umtsCellData_df['umtsTransmitter'].str[2:4]=='2U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='5U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='8U'))].copy()
                umts900CellData_df=umts900CellData_df.drop_duplicates()
                umts900CellData_df.reset_index(inplace=True,drop=True)
                umts900CellDataDict=umts900CellData_df.to_dict(orient='records')
                if len(umts900CellData_df)>0:
                    KML.write('<Folder>\n<name>U900</name>\n')
                    u900TransmitterList=['']
                    for item in umts900CellDataDict:
                        if (item['umtsTransmitter'] not in u900TransmitterList):
                            u900TransmitterList.append(item['umtsTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['umtsTransmitter'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],generalKmlPolygonPoint(item['umtsSiteName'],1,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U900</name>\n</Folder>\n')
                umts2100CellData_df=umtsCellData_df[((umtsCellData_df['umtsTransmitter'].str[2:4]=='1U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='4U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='7U'))].copy()
                umts2100CellData_df=umts2100CellData_df.drop_duplicates()
                umts2100CellData_df.reset_index(inplace=True,drop=True)
                umts2100CellDataDict=umts2100CellData_df.to_dict(orient='records')
                if len(umts2100CellData_df)>0:
                    KML.write('<Folder>\n<name>U2100</name>\n')
                    u2100TransmitterList=['']
                    for item in umts2100CellDataDict:
                        if (item['umtsTransmitter'] not in u2100TransmitterList):
                            u900TransmitterList.append(item['umtsTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['umtsTransmitter'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],generalKmlPolygonPoint(item['umtsSiteName'],2,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U2100</name>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>UMTS</name>\n<Folder>\n<name>U900</name>\n</Folder>\n<Folder>\n<name>U2100</name>\n</Folder>\n</Folder>\n')
            # *************************************** NewSite LTE ***************************************#
            if ((len(lteData_df)>0)):
                # lteCellData_df=lteData_df[~lteData_df['PlanStatus']].copy()
                lteCellData_df=lteData_df[lteData_df['lteSiteName'].isin(NewSiteList)].copy()
                lteCellData_df['lteTransmitter']=lteCellData_df['CellName'].str[:-1]
                lteCellData_df=lteCellData_df.reindex(columns=['lteTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteCellData_df=lteCellData_df.drop_duplicates()
                lteCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>LTE</name>\n') 
                lte1800CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='2L')|((lteCellData_df['lteTransmitter'].str[2:4]=='5L')&((lteCellData_df['lteTransmitter'].str[4]!='0')&(lteCellData_df['lteTransmitter'].str[4]!='1')&(lteCellData_df['lteTransmitter'].str[4]!='2')&(lteCellData_df['lteTransmitter'].str[4]!='3')))|(lteCellData_df['lteTransmitter'].str[2:4]=='8L')].copy()
                lte1800CellData_df=lte1800CellData_df.drop_duplicates()
                lte1800CellData_df.reset_index(inplace=True,drop=True)
                lte1800CellDataDict=lte1800CellData_df.to_dict(orient='records')
                if len(lte1800CellData_df)>0:
                    KML.write('<Folder>\n<name>L1800</name>\n')
                    l1800TransmitterList=['']
                    for item in lte1800CellDataDict:
                        if (item['lteTransmitter'] not in l1800TransmitterList):
                            l1800TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L1800</name>\n</Folder>\n')
                lte2100CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='3L')|(lteCellData_df['lteTransmitter'].str[2:4]=='6L')|(lteCellData_df['lteTransmitter'].str[2:4]=='9L')].copy()
                lte2100CellData_df=lte2100CellData_df.drop_duplicates()
                lte2100CellData_df.reset_index(inplace=True,drop=True)
                lte2100CellDataDict=lte2100CellData_df.to_dict(orient='records')
                if len(lte2100CellData_df)>0:
                    KML.write('<Folder>\n<name>L2100</name>\n')
                    l2100TransmitterList=['']
                    for item in lte2100CellDataDict:
                        if (item['lteTransmitter'] not in l2100TransmitterList):
                            l2100TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],4,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2100</name>\n</Folder>\n')
                lte2600CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='1L')|(lteCellData_df['lteTransmitter'].str[2:4]=='4L')|(lteCellData_df['lteTransmitter'].str[2:4]=='7L')].copy()
                lte2600CellData_df=lte2600CellData_df.drop_duplicates()
                lte2600CellData_df.reset_index(inplace=True,drop=True)
                lte2600CellDataDict=lte2600CellData_df.to_dict(orient='records')
                if len(lte2600CellData_df)>0:
                    KML.write('<Folder>\n<name>L2600</name>\n')
                    l2600TransmitterList=['']
                    for item in lte2600CellDataDict:
                        if (item['lteTransmitter'] not in l2600TransmitterList):
                            l2600TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],5,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2600</name>\n</Folder>\n')
                lte2300CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='5L')&((lteCellData_df['lteTransmitter'].str[4]=='0')|(lteCellData_df['lteTransmitter'].str[4]=='1')|(lteCellData_df['lteTransmitter'].str[4]=='2')|(lteCellData_df['lteTransmitter'].str[4]=='3'))].copy()
                lte2300CellData_df=lte2300CellData_df.drop_duplicates()
                lte2300CellData_df.reset_index(inplace=True,drop=True)
                lte2300CellDataDict=lte2300CellData_df.to_dict(orient='records')
                if len(lte2300CellData_df)>0:
                    KML.write('<Folder>\n<name>L2300</name>\n')
                    l2300TransmitterList=['']
                    for item in lte2300CellDataDict:
                        if (item['lteTransmitter'] not in l2300TransmitterList):
                            l2300TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],6,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2300</name>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>LTE</name>\n<Folder>\n<name>L1800</name>\n</Folder>\n<Folder>\n<name>L2100</name>\n</Folder>\n<Folder>\n<name>L2600</name>\n</Folder>\n<Folder>\n<name>L2300</name>\n</Folder>\n</Folder>\n')
            # **************************************** NewSite NR ***************************************#
            if len(nrData_df)>0:
                # nrCellData_df=nrData_df[~nrData_df['PlanStatus']].copy()
                nrCellData_df=nrData_df[nrData_df['nrSiteName'].isin(NewSiteList)].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-2]
                nrCellData_df=nrCellData_df.reindex(columns=['nrTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrCellData_df=nrCellData_df.drop_duplicates()
                nrCellData_df.reset_index(inplace=True,drop=True)
                nrCellDataDict=nrCellData_df.to_dict(orient='records')
                if len(nrCellData_df)>0:
                    KML.write('<Folder>\n<name>5G</name>\n')
                    nrTransmitterList=['']
                    for item in nrCellDataDict:
                        if (item['nrTransmitter'] not in nrTransmitterList):
                            nrTransmitterList.append(item['nrTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>nRTAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['nrTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['nRTAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['nrSiteName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')                            
                else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            KML.write('<Folder>\n<name>Relocation</name>\n')
            # ************************************* Relocation GSM **************************************#
            if len(gsmData_df)>0:
                gsmCellData_df=gsmData_df[gsmData_df['CellName'].str[-2]=='R'].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmCellData_df=gsmCellData_df.drop_duplicates()
                gsmCellData_df.reset_index(inplace=True,drop=True)
                gsmCellDataDict=gsmCellData_df.to_dict(orient='records')
                if len(gsmCellData_df)>0:
                    KML.write('<Folder>\n<name>GSM</name>\n')
                    GsmCellList=['']
                    for item in gsmCellDataDict:
                        if (item['CellName'] not in GsmCellList):
                            GsmCellList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BSC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BCCH 900</td><td>{}</td></tr><tr><td>BCCH 1800</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>MAL 900</td><td>{}</td></tr><tr><td>MAL 1800</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['BSC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['BCCH900'],item['BCCH1800'],item['MAL900'],item['MAL1800'],generalKmlPolygonPoint(item['gsmSiteName'],0,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            # ************************************* Relocation UMTS *************************************#
            if len(umtsData_df)>0:
                umtsCellData_df=umtsData_df[umtsData_df['CellName'].str[-3]=='R'].copy()
                umtsCellData_df['umtsTransmitter']=umtsCellData_df['CellName'].str[:-1]
                umtsCellData_df=umtsCellData_df.reindex(columns=['umtsTransmitter','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsCellData_df=umtsCellData_df.drop_duplicates()
                umtsCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>UMTS</name>\n') 
                umts900CellData_df=umtsCellData_df[((umtsCellData_df['umtsTransmitter'].str[2:4]=='2U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='5U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='8U'))].copy()
                umts900CellData_df=umts900CellData_df.drop_duplicates()
                umts900CellData_df.reset_index(inplace=True,drop=True)
                umts900CellDataDict=umts900CellData_df.to_dict(orient='records')
                if len(umts900CellData_df)>0:
                    KML.write('<Folder>\n<name>U900</name>\n')
                    u900TransmitterList=['']
                    for item in umts900CellDataDict:
                        if (item['umtsTransmitter'] not in u900TransmitterList):
                            u900TransmitterList.append(item['umtsTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['umtsTransmitter'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],generalKmlPolygonPoint(item['umtsSiteName'],1,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U900</name>\n</Folder>\n')
                umts2100CellData_df=umtsCellData_df[((umtsCellData_df['umtsTransmitter'].str[2:4]=='1U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='4U')|(umtsCellData_df['umtsTransmitter'].str[2:4]=='7U'))].copy()
                umts2100CellData_df=umts2100CellData_df.drop_duplicates()
                umts2100CellData_df.reset_index(inplace=True,drop=True)
                umts2100CellDataDict=umts2100CellData_df.to_dict(orient='records')
                if len(umts2100CellData_df)>0:
                    KML.write('<Folder>\n<name>U2100</name>\n')
                    u2100TransmitterList=['']
                    for item in umts2100CellDataDict:
                        if (item['umtsTransmitter'] not in u2100TransmitterList):
                            u900TransmitterList.append(item['umtsTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['umtsTransmitter'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],generalKmlPolygonPoint(item['umtsSiteName'],2,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U2100</name>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>UMTS</name>\n<Folder>\n<name>U900</name>\n</Folder>\n<Folder>\n<name>U2100</name>\n</Folder>\n</Folder>\n')
            # ************************************** Relocation LTE *************************************#
            if ((len(lteData_df)>0)):
                lteCellData_df=lteData_df[lteData_df['CellName'].str[-3]=='R'].copy()
                lteCellData_df['lteTransmitter']=lteCellData_df['CellName'].str[:-1]
                lteCellData_df=lteCellData_df.reindex(columns=['lteTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteCellData_df=lteCellData_df.drop_duplicates()
                lteCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>LTE</name>\n') 
                lte1800CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='2L')|((lteCellData_df['lteTransmitter'].str[2:4]=='5L')&((lteCellData_df['lteTransmitter'].str[4]!='0')&(lteCellData_df['lteTransmitter'].str[4]!='1')&(lteCellData_df['lteTransmitter'].str[4]!='2')&(lteCellData_df['lteTransmitter'].str[4]!='3')))|(lteCellData_df['lteTransmitter'].str[2:4]=='8L')].copy()
                lte1800CellData_df=lte1800CellData_df.drop_duplicates()
                lte1800CellData_df.reset_index(inplace=True,drop=True)
                lte1800CellDataDict=lte1800CellData_df.to_dict(orient='records')
                if len(lte1800CellData_df)>0:
                    KML.write('<Folder>\n<name>L1800</name>\n')
                    l1800TransmitterList=['']
                    for item in lte1800CellDataDict:
                        if (item['lteTransmitter'] not in l1800TransmitterList):
                            l1800TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L1800</name>\n</Folder>\n')
                lte2100CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='3L')|(lteCellData_df['lteTransmitter'].str[2:4]=='6L')|(lteCellData_df['lteTransmitter'].str[2:4]=='9L')].copy()
                lte2100CellData_df=lte2100CellData_df.drop_duplicates()
                lte2100CellData_df.reset_index(inplace=True,drop=True)
                lte2100CellDataDict=lte2100CellData_df.to_dict(orient='records')
                if len(lte2100CellData_df)>0:
                    KML.write('<Folder>\n<name>L2100</name>\n')
                    l2100TransmitterList=['']
                    for item in lte2100CellDataDict:
                        if (item['lteTransmitter'] not in l2100TransmitterList):
                            l2100TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],4,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2100</name>\n</Folder>\n')
                lte2600CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='1L')|(lteCellData_df['lteTransmitter'].str[2:4]=='4L')|(lteCellData_df['lteTransmitter'].str[2:4]=='7L')].copy()
                lte2600CellData_df=lte2600CellData_df.drop_duplicates()
                lte2600CellData_df.reset_index(inplace=True,drop=True)
                lte2600CellDataDict=lte2600CellData_df.to_dict(orient='records')
                if len(lte2600CellData_df)>0:
                    KML.write('<Folder>\n<name>L2600</name>\n')
                    l2600TransmitterList=['']
                    for item in lte2600CellDataDict:
                        if (item['lteTransmitter'] not in l2600TransmitterList):
                            l2600TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],5,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2600</name>\n</Folder>\n')
                lte2300CellData_df=lteCellData_df[(lteCellData_df['lteTransmitter'].str[2:4]=='5L')&((lteCellData_df['lteTransmitter'].str[4]=='0')|(lteCellData_df['lteTransmitter'].str[4]=='1')|(lteCellData_df['lteTransmitter'].str[4]=='2')|(lteCellData_df['lteTransmitter'].str[4]=='3'))].copy()
                lte2300CellData_df=lte2300CellData_df.drop_duplicates()
                lte2300CellData_df.reset_index(inplace=True,drop=True)
                lte2300CellDataDict=lte2300CellData_df.to_dict(orient='records')
                if len(lte2300CellData_df)>0:
                    KML.write('<Folder>\n<name>L2300</name>\n')
                    l2300TransmitterList=['']
                    for item in lte2300CellDataDict:
                        if (item['lteTransmitter'] not in l2300TransmitterList):
                            l2300TransmitterList.append(item['lteTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['lteTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['lteSiteName'],6,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2300</name>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>LTE</name>\n<Folder>\n<name>L1800</name>\n</Folder>\n<Folder>\n<name>L2100</name>\n</Folder>\n<Folder>\n<name>L2600</name>\n</Folder>\n<Folder>\n<name>L2300</name>\n</Folder>\n</Folder>\n')
            # ************************************** Relocation NR **************************************#
            if len(nrData_df)>0:
                nrCellData_df=nrData_df[nrData_df['CellName'].str[-3]=='R'].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-2]
                nrCellData_df=nrCellData_df.reindex(columns=['nrTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrCellData_df=nrCellData_df.drop_duplicates()
                nrCellData_df.reset_index(inplace=True,drop=True)
                nrCellDataDict=nrCellData_df.to_dict(orient='records')
                if len(nrCellData_df)>0:
                    KML.write('<Folder>\n<name>5G</name>\n')
                    nrTransmitterList=['']
                    for item in nrCellDataDict:
                        if (item['nrTransmitter'] not in nrTransmitterList):
                            nrTransmitterList.append(item['nrTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>nRTAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['nrTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['nRTAC'],item['PCI'],item['PRACH'],generalKmlPolygonPoint(item['nrSiteName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')                            
                else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            KML.write('</Document>\n</kml>\n')
            return('ResponceOK')
        else:return('NoData')
    # except:return('ValueError')
# print(generalKmlExport('generalTest.kml','mongodb://localhost:27017/','tehran'))
def totalKmlExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,documentName:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'TowerType':True,'SiteName':True,'TowerHeight':True,'SiteStatus':True,'Dismantle':True,'TowerChangePlan':True,'AddSectorPlan':True,'HeightIncreasePlan':True,'RelocationPlan':True,'AddTechnologyPlan':True,'AddCarrierPlan':True,'Comments':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','City','SiteType','TowerType','SiteName','TowerHeight','SiteStatus','Dismantle','TowerChangePlan','AddSectorPlan','HeightIncreasePlan','RelocationPlan','AddTechnologyPlan','AddCarrierPlan','Comments'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        if len(siteData_df)>0:
            gsmData_df=pd.DataFrame()
            gsmDataDict=list(myclient[dbName]['Gsm'].find({},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True}))
            gsmData_df=pd.DataFrame(gsmDataDict)
            gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
            umtsData_df=pd.DataFrame()
            umtsDataDict=list(myclient[dbName]['Umts'].find({},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True}))
            umtsData_df=pd.DataFrame(umtsDataDict)
            umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            lteData_df=pd.DataFrame()
            lteDataDict=list(myclient[dbName]['Lte'].find({},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True}))
            lteData_df=pd.DataFrame(lteDataDict)
            lteData_df=lteData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
            nrData_df=pd.DataFrame()
            nrDataDict=list(myclient[dbName]['Nr'].find({},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True}))
            nrData_df=pd.DataFrame(nrDataDict)
            nrData_df=nrData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','Technology','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
            repeaterData_df=pd.DataFrame()
            repeaterDataDict=list(myclient[dbName]['Repeater'].find({},{'_id':False,'Name':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'SiteName':True,'TowerHeight':True,'SiteLocationStatus':True,'Technology':True,'Comments':True}))
            repeaterData_df=pd.DataFrame(repeaterDataDict)
            repeaterData_df=repeaterData_df.reindex(columns=['Name','Longitude','Latitude','City','SiteType','SiteName','TowerHeight','SiteLocationStatus','Technology','Comments'])
            repeaterData_df=repeaterData_df.drop_duplicates()
            repeaterData_df.reset_index(inplace=True,drop=True)
            siteData_df=siteData_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='left',left_on='Site',right_on='gsmSiteName')
            siteData_df=siteData_df.merge(umtsData_df[['umtsSiteName','RNC']].copy(),how='left',left_on='Site',right_on='umtsSiteName')
            siteData_df.fillna('',inplace=True)
            siteData_df=siteData_df.drop_duplicates()
            siteData_df.reset_index(inplace=True,drop=True)
            siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            siteData_df=siteData_df[(siteData_df['Latitude']!='')&(siteData_df['Longitude']!='')].copy()
            gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            gsmData_df=gsmData_df[(gsmData_df['Latitude']!='')&(gsmData_df['Longitude']!='')&(gsmData_df['Azimuth']!='')].copy()
            umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            umtsData_df=umtsData_df[(umtsData_df['Latitude']!='')&(umtsData_df['Longitude']!='')&(umtsData_df['Azimuth']!='')].copy()
            lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            lteData_df=lteData_df[(lteData_df['Latitude']!='')&(lteData_df['Longitude']!='')&(lteData_df['Azimuth']!='')].copy()
            nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            nrData_df=nrData_df[(nrData_df['Latitude']!='')&(nrData_df['Longitude']!='')&(nrData_df['Azimuth']!='')].copy()
            siteData_df.reset_index(inplace=True,drop=True)
            gsmData_df.reset_index(inplace=True,drop=True)
            umtsData_df.reset_index(inplace=True,drop=True)
            lteData_df.reset_index(inplace=True,drop=True)
            nrData_df.reset_index(inplace=True,drop=True)

            NewSiteList,OffairSiteList,relocationSiteList=[],[],[]
            iconColor,iconSize,lableColor,lableSize,polygonColorList=['ffff00ff','ffff0000','ff00ff00','ff000000','ff0000ff','ff00ffff','ffffaaaa','ffffff00','ff7faaff','ff00c0ff'],['0.75','0.75'],['ff00ffff','ffff0000'],'0.8',['9900ffaa','99ff0000','99e16941','990000ff','995c5ccd','997aa0ff','99008080','9900d7ff','99ffff00','99ff00ff','999314ff','998b3d48','99b48246']
            KML=open(fileAddress,'w',encoding='utf-8')
            KML.write('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2" xmlns:gx="http://www.google.com/kml/ext/2.2" xmlns:kml="http://www.opengis.net/kml/2.2" xmlns:atom="http://www.w3.org/2005/Atom">\n<Document><name>{}</name>\n<open>1</open>\n'.format(documentName))
            KML.write('<Style id="macroSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[0],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="microSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[1],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="ibsSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[2],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="subwaySite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[3],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="cowSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[4],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="repeaterSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[5],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="relocationSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[6],iconSize[1],lableColor[0],lableSize))
            KML.write('<Style id="AddsectorSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/paddle/ltblu-stars.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[7],iconSize[1],lableColor[0],lableSize))
            KML.write('<Style id="towerChangeSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[8],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="testSite"><IconStyle><color>{}</color><scale>{}</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png</href></Icon></IconStyle><LabelStyle><color>{}</color><scale>{}</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width></LineStyle></Style>\n'.format(iconColor[9],iconSize[0],lableColor[0],lableSize))
            KML.write('<Style id="GsmSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[0],polygonColorList[0]))
            KML.write('<Style id="U900SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[1],polygonColorList[1]))
            KML.write('<Style id="U900SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[2],polygonColorList[2]))
            KML.write('<Style id="U2100SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[3],polygonColorList[3]))
            KML.write('<Style id="U2100SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[4],polygonColorList[4]))
            KML.write('<Style id="U2100SiteColor3"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[5],polygonColorList[5]))
            KML.write('<Style id="L1800SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[6],polygonColorList[6]))
            KML.write('<Style id="L1800SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[7],polygonColorList[7]))
            KML.write('<Style id="L2100SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[8],polygonColorList[8]))
            KML.write('<Style id="L2600SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[9],polygonColorList[9]))
            KML.write('<Style id="L2600SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[10],polygonColorList[10]))
            KML.write('<Style id="L2300SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[11],polygonColorList[11]))
            KML.write('<Style id="L2300SiteColor2"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>2</width><color>{}</color></LineStyle><PolyStyle id="Outdoor"><color>{}</color></PolyStyle></Style>\n'.format(polygonColorList[12],polygonColorList[12]))
            KML.write('<Style id="N3500SiteColor1"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99ffff00</color></LineStyle><PolyStyle id="Outdoor"><color>99ffff00</color></PolyStyle></Style>\n')
            KML.write('<Style id="NewSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99000000</color></LineStyle><PolyStyle id="Outdoor"><color>990000ff</color></PolyStyle></Style>\n')
            KML.write('<Style id="RelocationSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>99000000</color></LineStyle><PolyStyle id="Outdoor"><color>99bebeff</color></PolyStyle></Style>\n')
            KML.write('<Style id="addSectorSiteColor"><LabelStyle><color>ff00ffff</color><scale>0.65</scale></LabelStyle><BalloonStyle id="Balloon"><text><![CDATA[<b><font color="#CC0000"size="+1">$[name]</font></b><br/><br/>$[description]<br/><br/><font color="#42C0FB"size="1">Copy@NAK</font><br/>]]></text></BalloonStyle><LineStyle><width>1</width><color>9900aaff</color></LineStyle><PolyStyle id="Outdoor"><color>ffffffff</color></PolyStyle></Style>\n')
            # ***************************************** KML Lable *****************************************#
            KML.write('<Folder><name>siteName</name>\n')
            macro_df=siteData_df[((siteData_df['Site'].str[2]=='0')|(siteData_df['Site'].str[2]=='1')|(siteData_df['Site'].str[2]=='2')|(siteData_df['Site'].str[2]=='3'))&(siteData_df['Site'].str[-1]!='R')].copy()
            macro_df=macro_df.drop_duplicates()
            macro_df.reset_index(inplace=True,drop=True)
            macroDataDict=macro_df.to_dict(orient='records')
            siteList=[]
            if len(macro_df)>0:
                KML.write('<Folder>\n<name>Macro</name>\n')
                for item in macroDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#macroSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Macro</name>\n</Folder>\n')
            micro_df=siteData_df[(siteData_df['Site'].str[2]=='4')&(siteData_df['Site'].str[-1]!='R')].copy()
            micro_df=micro_df.drop_duplicates()
            micro_df.reset_index(inplace=True,drop=True)
            microDataDict=micro_df.to_dict(orient='records')
            siteList=[]
            if len(micro_df)>0:
                KML.write('<Folder>\n<name>Micro</name>\n')
                for item in microDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#microSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Micro</name>\n</Folder>\n')
            ibs_df=siteData_df[(siteData_df['Site'].str[2]=='5')&(siteData_df['Site'].str[-1]!='R')].copy()
            ibs_df=ibs_df.drop_duplicates()
            ibs_df.reset_index(inplace=True,drop=True)
            ibsDataDict=ibs_df.to_dict(orient='records')
            siteList=[]
            if len(ibs_df)>0:
                KML.write('<Folder>\n<name>IBS</name>\n')
                for item in ibsDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#ibsSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>IBS</name>\n</Folder>\n')
            subway_df=siteData_df[(siteData_df['Site'].str[2]=='6')&(siteData_df['Site'].str[-1]!='R')].copy()
            subway_df=subway_df.drop_duplicates()
            subway_df.reset_index(inplace=True,drop=True)
            subwayDataDict=subway_df.to_dict(orient='records')
            siteList=[]
            if len(subway_df)>0:
                KML.write('<Folder>\n<name>Subway</name>\n')
                for item in subwayDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#subwaySite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Subway</name>\n</Folder>\n')
            cow_df=siteData_df[(siteData_df['Site'].str[2]=='7')&(siteData_df['Site'].str[-1]!='R')].copy()
            cow_df=cow_df.drop_duplicates()
            cow_df.reset_index(inplace=True,drop=True)
            cowDataDict=cow_df.to_dict(orient='records')
            siteList=[]
            if len(cow_df)>0:
                KML.write('<Folder>\n<name>Cow</name>\n')
                for item in cowDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#cowSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Cow</name>\n</Folder>\n')
            relocation_df=siteData_df[(siteData_df['Site'].str[-1]=='R')].copy()
            relocation_df=relocation_df.drop_duplicates()
            relocation_df.reset_index(inplace=True,drop=True)
            relocationDataDict=relocation_df.to_dict(orient='records')
            siteList=[]
            if len(relocation_df)>0:
                KML.write('<Folder>\n<name>Relocation</name>\n')
                for item in relocationDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#relocationSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Cow</name>\n</Folder>\n')
            if len(repeaterData_df)>0:
                repeaterDataDict=repeaterData_df.to_dict(orient='records')
                siteList=[]
                KML.write('<Folder>\n<name>Repeater</name>\n')
                for item in repeaterDataDict:
                    if (item['Name'] not in siteList):
                        siteList.append(item['Name'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#repeaterSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Location Status</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Name'],item['Latitude'],item['Longitude'],item['Comments'],'RP','RP',item['SiteName'],'Tehran',item['City'],item['SiteType'],item['SiteLocationStatus'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Repeater</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            KML.write('<Folder>\n<name>Plan Site</name>\n')
            addSector_df=siteData_df.copy()
            addSector_df['AddSectorPlan']=addSector_df['AddSectorPlan'].str.replace(' ','')
            addSector_df=addSector_df[(addSector_df['AddSectorPlan']!='')].copy()
            addSector_df=addSector_df.drop_duplicates()
            addSector_df.reset_index(inplace=True,drop=True)
            addSectorDataDict=addSector_df.to_dict(orient='records')
            siteList=[]
            if len(addSector_df)>0:
                KML.write('<Folder>\n<name>Add Sector</name>\n')
                for item in addSectorDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><visibility>0</visibility><styleUrl>#AddSectorSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>'.format(item['Site']))
                        earthRadius,sectorSize=6371000,25
                        latList,longList=[],[]
                        latList.append(float(item['Latitude']))
                        longList.append(float(item['Longitude']))
                        az=0
                        for i in range(0,37,1):
                            latList.append(latList[0]+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(i)))/180))
                            longList.append(longList[0]+(180*sectorSize/(math.pi*earthRadius*math.cos(latList[i]*math.pi/180)))*math.sin(math.pi*(az-(10*(i)))/180))
                            KML.write(str(longList[i+1])+','+str(latList[i+1])+',0 ')
                        KML.write('</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Add Sector</name>\n</Folder>\n')
            towerChange_df=siteData_df.copy()
            towerChange_df['TowerChangePlan']=towerChange_df['TowerChangePlan'].str.replace(' ','')
            towerChange_df=towerChange_df[(towerChange_df['TowerChangePlan']!='')].copy()
            towerChange_df=towerChange_df.drop_duplicates()
            towerChange_df.reset_index(inplace=True,drop=True)
            towerChangeDataDict=towerChange_df.to_dict(orient='records')
            siteList=[]
            if len(towerChange_df)>0:
                KML.write('<Folder>\n<name>Tower Change</name>\n')
                for item in towerChangeDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#towerChangeSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Add Sector</name>\n</Folder>\n')
            test_df=siteData_df[((siteData_df['Site'].str[2]=='8')|(siteData_df['Site'].str[2]=='9'))&(siteData_df['Site'].str[-1]!='R')].copy()
            test_df=test_df.drop_duplicates()
            test_df.reset_index(inplace=True,drop=True)
            testDataDict=test_df.to_dict(orient='records')
            siteList=[]
            if len(test_df)>0:
                KML.write('<Folder>\n<name>Test</name>\n')
                for item in testDataDict:
                    if (item['Site'] not in siteList):
                        siteList.append(item['Site'])
                        KML.write('<Placemark><name>{}</name><styleUrl>#testSite</styleUrl><BalloonStyleUrl>#Balloon</BalloonStyleUrl><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td><b>Latitude</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Longitude</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Comments</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>BSC</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>RNC</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Site Name</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Province</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>City</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Site Type</b></td><td><font size="-1">{}</font></td></tr><tr><td><b>Tower Type</b></td><td><font size="-1">{}</font></td></tr><tr bgcolor="#D4E4F3"><td><b>Tower Height</b></td><td><font size="-1">{}</font></td></tr></table>]]></description><Point><coordinates>{},{}</coordinates></Point></Placemark>\n'.format(item['Site'],item['Latitude'],item['Longitude'],item['Comments'],item['BSC'],item['RNC'],item['SiteName'],'Tehran',item['City'],item['SiteType'],item['TowerType'],item['TowerHeight'],item['Longitude'],item['Latitude']))
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>Test</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            # ******************************************* GSM *******************************************#
            if len(gsmData_df)>0:
                gsmCellData_df=gsmData_df[gsmData_df['PlanStatus']].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmCellData_df=gsmCellData_df.drop_duplicates()
                gsmCellData_df.reset_index(inplace=True,drop=True)
                gsmCellDataDict=gsmCellData_df.to_dict(orient='records')
                if len(gsmCellData_df)>0:
                    KML.write('<Folder>\n<name>GSM</name>\n')
                    GsmCellList=['']
                    for item in gsmCellDataDict:
                        if (item['CellName'] not in GsmCellList):
                            GsmCellList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BSC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BCCH 900</td><td>{}</td></tr><tr><td>BCCH 1800</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>MAL 900</td><td>{}</td></tr><tr><td>MAL 1800</td><td>{}</td></tr></table>]]></description><styleUrl>#GsmSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['BSC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['BCCH900'],item['BCCH1800'],item['MAL900'],item['MAL1800'],totalKmlPolygonPoint(item['gsmSiteName'],0,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            # ****************************************** UMTS *******************************************#
            if len(umtsData_df)>0:
                umtsCellData_df=umtsData_df[umtsData_df['PlanStatus']].copy()
                umtsCellData_df['umtsTransmitter']=umtsCellData_df['CellName'].str[:-1]
                umtsCellData_df=umtsCellData_df.reindex(columns=['CellName','umtsTransmitter','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsCellData_df=umtsCellData_df.drop_duplicates()
                umtsCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>UMTS</name>\n') 
                umts900CellData_df=umtsCellData_df[((umtsCellData_df['CellName'].str[2:4]=='2U')|(umtsCellData_df['CellName'].str[2:4]=='5U')|(umtsCellData_df['CellName'].str[2:4]=='8U'))].copy()
                umts900CellData_df=umts900CellData_df.drop_duplicates()
                umts900CellData_df.reset_index(inplace=True,drop=True)
                if len(umts900CellData_df)>0:
                    KML.write('<Folder>\n<name>U900</name>\n')
                    umts900C1CellData_df=umts900CellData_df[(umts900CellData_df['CellName'].str[-1]=='1')].copy()
                    umts900C1CellData_df=umts900C1CellData_df.drop_duplicates()
                    umts900C1CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts900C1CellData_df)>0:
                        umts900C1CellDataDict=umts900C1CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C1</name>\n')
                        u900C1CellList=['']
                        for item in umts900C1CellDataDict:
                            if (item['CellName'] not in u900C1CellList):
                                u900C1CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#U900SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],1,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    umts900C2CellData_df=umts900CellData_df[(umts900CellData_df['CellName'].str[-1]=='2')].copy()
                    umts900C2CellData_df=umts900C2CellData_df.drop_duplicates()
                    umts900C2CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts900C2CellData_df)>0:
                        umts900C2CellDataDict=umts900C2CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C2</name>\n')
                        u900C2CellList=['']
                        for item in umts900C2CellDataDict:
                            if (item['CellName'] not in u900C2CellList):
                                u900C2CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#U900SiteColor2</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],2,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U900</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                umts2100CellData_df=umtsCellData_df[((umtsCellData_df['CellName'].str[2:4]=='1U')|(umtsCellData_df['CellName'].str[2:4]=='4U')|(umtsCellData_df['CellName'].str[2:4]=='7U'))].copy()
                umts2100CellData_df=umts2100CellData_df.drop_duplicates()
                umts2100CellData_df.reset_index(inplace=True,drop=True)
                if len(umts2100CellData_df)>0:
                    KML.write('<Folder>\n<name>U2100</name>\n')
                    umts2100C1CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='1')].copy()
                    umts2100C1CellData_df=umts2100C1CellData_df.drop_duplicates()
                    umts2100C1CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C1CellData_df)>0:
                        umts2100C1CellDataDict=umts2100C1CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C1</name>\n')
                        u2100C1CellList=['']
                        for item in umts2100C1CellDataDict:
                            if (item['CellName'] not in u2100C1CellList):
                                u2100C1CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#U2100SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    umts2100C2CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='2')].copy()
                    umts2100C2CellData_df=umts2100C2CellData_df.drop_duplicates()
                    umts2100C2CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C2CellData_df)>0:
                        umts2100C2CellDataDict=umts2100C2CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C2</name>\n')
                        u2100C2CellList=['']
                        for item in umts2100C2CellDataDict:
                            if (item['CellName'] not in u2100C2CellList):
                                u2100C2CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#U2100SiteColor2</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],4,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    umts2100C3CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='3')].copy()
                    umts2100C3CellData_df=umts2100C3CellData_df.drop_duplicates()
                    umts2100C3CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C3CellData_df)>0:
                        umts2100C3CellDataDict=umts2100C3CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C3</name>\n')
                        u2100C3CellList=['']
                        for item in umts2100C3CellDataDict:
                            if (item['CellName'] not in u2100C3CellList):
                                u2100C3CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#U2100SiteColor3</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],5,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C3</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U2100</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n<Folder>\n<name>C3</name>\n</Folder>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>UMTS</name>\n<Folder>\n<name>U900</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n<Folder>\n<name>U2100</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n<Folder>\n<name>C3</name>\n</Folder>\n</Folder>\n</Folder>\n')
            # ******************************************* LTE *******************************************#
            if ((len(lteData_df)>0)):
                lteCellData_df=lteData_df[lteData_df['PlanStatus']].copy()
                lteCellData_df['lteTransmitter']=lteCellData_df['CellName'].str[:-1]
                lteCellData_df=lteCellData_df.reindex(columns=['CellName','lteTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteCellData_df=lteCellData_df.drop_duplicates()
                lteCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>LTE</name>\n') 
                lte1800CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='2L')|((lteCellData_df['CellName'].str[2:4]=='5L')&((lteCellData_df['CellName'].str[4]!='0')&(lteCellData_df['CellName'].str[4]!='1')&(lteCellData_df['CellName'].str[4]!='2')&(lteCellData_df['CellName'].str[4]!='3')))|(lteCellData_df['CellName'].str[2:4]=='8L')].copy()
                lte1800CellData_df=lte1800CellData_df.drop_duplicates()
                lte1800CellData_df.reset_index(inplace=True,drop=True)
                if len(lte1800CellData_df)>0:
                    KML.write('<Folder>\n<name>L1800</name>\n')
                    lte1800C1CellData_df=lte1800CellData_df[(lte1800CellData_df['CellName'].str[-1]=='1')].copy()
                    lte1800C1CellData_df=lte1800C1CellData_df.drop_duplicates()
                    lte1800C1CellData_df.reset_index(inplace=True,drop=True)
                    lte1800C1CellDataDict=lte1800C1CellData_df.to_dict(orient='records')
                    if len(lte1800C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l1800C1TransmitterList=['']
                        for item in lte1800C1CellDataDict:
                            if (item['CellName'] not in l1800C1TransmitterList):
                                l1800C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L1800SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],6,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte1800C2CellData_df=lte1800CellData_df[(lte1800CellData_df['CellName'].str[-1]=='2')].copy()
                    lte1800C2CellData_df=lte1800C2CellData_df.drop_duplicates()
                    lte1800C2CellData_df.reset_index(inplace=True,drop=True)
                    lte1800C2CellDataDict=lte1800C2CellData_df.to_dict(orient='records')
                    if len(lte1800C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l1800C2TransmitterList=['']
                        for item in lte1800C2CellDataDict:
                            if (item['CellName'] not in l1800C2TransmitterList):
                                l1800C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L1800SiteColor2</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L1800</name>\n</Folder>\n')
                lte2100CellData_df=lteCellData_df[((lteCellData_df['CellName'].str[2:4]=='3L')|(lteCellData_df['CellName'].str[2:4]=='6L')|(lteCellData_df['CellName'].str[2:4]=='9L'))&(lteCellData_df['CellName'].str[-1]=='1')].copy()
                lte2100CellData_df=lte2100CellData_df.drop_duplicates()
                lte2100CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2100CellData_df)>0:
                    lte2100CellDataDict=lte2100CellData_df.to_dict(orient='records')
                    KML.write('<Folder>\n<name>L2100</name>\n')
                    l2100TransmitterList=['']
                    for item in lte2100CellDataDict:
                        if (item['CellName'] not in l2100TransmitterList):
                            l2100TransmitterList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L2100SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],8,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2100</name>\n</Folder>\n')
                lte2600CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='1L')|(lteCellData_df['CellName'].str[2:4]=='4L')|(lteCellData_df['CellName'].str[2:4]=='7L')].copy()
                lte2600CellData_df=lte2600CellData_df.drop_duplicates()
                lte2600CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2600CellData_df)>0:
                    KML.write('<Folder>\n<name>L2600</name>\n')
                    lte2600C1CellData_df=lte2600CellData_df[(lte2600CellData_df['CellName'].str[-1]=='1')].copy()
                    lte2600C1CellData_df=lte2600C1CellData_df.drop_duplicates()
                    lte2600C1CellData_df.reset_index(inplace=True,drop=True)
                    lte2600C1CellDataDict=lte2600C1CellData_df.to_dict(orient='records')
                    if len(lte2600C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l2600C1TransmitterList=['']
                        for item in lte2600C1CellDataDict:
                            if (item['CellName'] not in l2600C1TransmitterList):
                                l2600C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L2600SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],9,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte2600C2CellData_df=lte2600CellData_df[(lte2600CellData_df['CellName'].str[-1]=='2')].copy()
                    lte2600C2CellData_df=lte2600C2CellData_df.drop_duplicates()
                    lte2600C2CellData_df.reset_index(inplace=True,drop=True)
                    lte2600C2CellDataDict=lte2600C2CellData_df.to_dict(orient='records')
                    if len(lte2600C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l2600C2TransmitterList=['']
                        for item in lte2600C2CellDataDict:
                            if (item['CellName'] not in l2600C2TransmitterList):
                                l2600C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L2600SiteColor2</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],10,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2600</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                lte2300CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='5L')&((lteCellData_df['CellName'].str[4]=='0')|(lteCellData_df['CellName'].str[4]=='1')|(lteCellData_df['CellName'].str[4]=='2')|(lteCellData_df['CellName'].str[4]=='3'))].copy()
                lte2300CellData_df=lte2300CellData_df.drop_duplicates()
                lte2300CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2300CellData_df)>0:
                    KML.write('<Folder>\n<name>L2300</name>\n')
                    lte2300C1CellData_df=lte2300CellData_df[(lte2300CellData_df['CellName'].str[-1]=='1')].copy()
                    lte2300C1CellData_df=lte2300C1CellData_df.drop_duplicates()
                    lte2300C1CellData_df.reset_index(inplace=True,drop=True)
                    lte2300C1CellDataDict=lte2300C1CellData_df.to_dict(orient='records')
                    if len(lte2300C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l2300C1TransmitterList=['']
                        for item in lte2300C1CellDataDict:
                            if (item['CellName'] not in l2300C1TransmitterList):
                                l2300C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L2300SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],11,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte2300C2CellData_df=lte2300CellData_df[(lte2300CellData_df['CellName'].str[-1]=='2')].copy()
                    lte2300C2CellData_df=lte2300C2CellData_df.drop_duplicates()
                    lte2300C2CellData_df.reset_index(inplace=True,drop=True)
                    lte2300C2CellDataDict=lte2300C2CellData_df.to_dict(orient='records')
                    if len(lte2300C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l2300C2TransmitterList=['']
                        for item in lte2300C2CellDataDict:
                            if (item['CellName'] not in l2300C2TransmitterList):
                                l2300C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#L2300SiteColor2</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],12,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2300</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>LTE</name>\n<Folder>\n<name>L1800</name>\n</Folder>\n<Folder>\n<name>L2100</name>\n</Folder>\n<Folder>\n<name>L2600</name>\n</Folder>\n<Folder>\n<name>L2300</name>\n</Folder>\n</Folder>\n')
            # ******************************************** NR *******************************************#
            if len(nrData_df)>0:
                nrCellData_df=nrData_df[nrData_df['PlanStatus']].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-2]
                nrCellData_df=nrCellData_df.reindex(columns=['nrTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrCellData_df=nrCellData_df.drop_duplicates()
                nrCellData_df.reset_index(inplace=True,drop=True)
                nrCellDataDict=nrCellData_df.to_dict(orient='records')
                if len(nrCellData_df)>0:
                    KML.write('<Folder>\n<name>5G</name>\n')
                    nrTransmitterList=['']
                    for item in nrCellDataDict:
                        if (item['nrTransmitter'] not in nrTransmitterList):
                            nrTransmitterList.append(item['nrTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>nRTAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#N3500SiteColor1</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['nrTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['nRTAC'],item['PCI'],item['PRACH'],totalKmlPolygonPoint(item['nrSiteName'],13,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')                            
                else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            KML.write('<Folder>\n<name>New Site</name>\n')
            # *************************************** NewSite GSM ***************************************#
            NewSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))
            if len(gsmData_df)>0:
                # gsmCellData_df=gsmData_df[~gsmData_df['PlanStatus']].copy()
                gsmCellData_df=gsmData_df[gsmData_df['gsmSiteName'].isin(NewSiteList)].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmCellData_df=gsmCellData_df.drop_duplicates()
                gsmCellData_df.reset_index(inplace=True,drop=True)
                gsmCellDataDict=gsmCellData_df.to_dict(orient='records')
                if len(gsmCellData_df)>0:
                    KML.write('<Folder>\n<name>GSM</name>\n')
                    GsmCellList=['']
                    for item in gsmCellDataDict:
                        if (item['CellName'] not in GsmCellList):
                            GsmCellList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BSC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BCCH 900</td><td>{}</td></tr><tr><td>BCCH 1800</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>MAL 900</td><td>{}</td></tr><tr><td>MAL 1800</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['BSC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['BCCH900'],item['BCCH1800'],item['MAL900'],item['MAL1800'],totalKmlPolygonPoint(item['gsmSiteName'],0,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            # ************************************** NewSite UMTS ***************************************#
            if len(umtsData_df)>0:
                # umtsCellData_df=umtsData_df[~umtsData_df['PlanStatus']].copy()
                umtsCellData_df=umtsData_df[umtsData_df['umtsSiteName'].isin(NewSiteList)].copy()
                umtsCellData_df['umtsTransmitter']=umtsCellData_df['CellName'].str[:-1]
                umtsCellData_df=umtsCellData_df.reindex(columns=['CellName','umtsTransmitter','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsCellData_df=umtsCellData_df.drop_duplicates()
                umtsCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>UMTS</name>\n') 
                umts900CellData_df=umtsCellData_df[((umtsCellData_df['CellName'].str[2:4]=='2U')|(umtsCellData_df['CellName'].str[2:4]=='5U')|(umtsCellData_df['CellName'].str[2:4]=='8U'))].copy()
                umts900CellData_df=umts900CellData_df.drop_duplicates()
                umts900CellData_df.reset_index(inplace=True,drop=True)
                if len(umts900CellData_df)>0:
                    KML.write('<Folder>\n<name>U900</name>\n')
                    umts900C1CellData_df=umts900CellData_df[(umts900CellData_df['CellName'].str[-1]=='1')].copy()
                    umts900C1CellData_df=umts900C1CellData_df.drop_duplicates()
                    umts900C1CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts900C1CellData_df)>0:
                        umts900C1CellDataDict=umts900C1CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C1</name>\n')
                        u900C1CellList=['']
                        for item in umts900C1CellDataDict:
                            if (item['CellName'] not in u900C1CellList):
                                u900C1CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],1,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    umts900C2CellData_df=umts900CellData_df[(umts900CellData_df['CellName'].str[-1]=='2')].copy()
                    umts900C2CellData_df=umts900C2CellData_df.drop_duplicates()
                    umts900C2CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts900C2CellData_df)>0:
                        umts900C2CellDataDict=umts900C2CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C2</name>\n')
                        u900C2CellList=['']
                        for item in umts900C2CellDataDict:
                            if (item['CellName'] not in u900C2CellList):
                                u900C2CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],2,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U900</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                umts2100CellData_df=umtsCellData_df[((umtsCellData_df['CellName'].str[2:4]=='1U')|(umtsCellData_df['CellName'].str[2:4]=='4U')|(umtsCellData_df['CellName'].str[2:4]=='7U'))].copy()
                umts2100CellData_df=umts2100CellData_df.drop_duplicates()
                umts2100CellData_df.reset_index(inplace=True,drop=True)
                if len(umts2100CellData_df)>0:
                    KML.write('<Folder>\n<name>U2100</name>\n')
                    umts2100C1CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='1')].copy()
                    umts2100C1CellData_df=umts2100C1CellData_df.drop_duplicates()
                    umts2100C1CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C1CellData_df)>0:
                        umts2100C1CellDataDict=umts2100C1CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C1</name>\n')
                        u2100C1CellList=['']
                        for item in umts2100C1CellDataDict:
                            if (item['CellName'] not in u2100C1CellList):
                                u2100C1CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    umts2100C2CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='2')].copy()
                    umts2100C2CellData_df=umts2100C2CellData_df.drop_duplicates()
                    umts2100C2CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C2CellData_df)>0:
                        umts2100C2CellDataDict=umts2100C2CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C2</name>\n')
                        u2100C2CellList=['']
                        for item in umts2100C2CellDataDict:
                            if (item['CellName'] not in u2100C2CellList):
                                u2100C2CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],4,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    umts2100C3CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='3')].copy()
                    umts2100C3CellData_df=umts2100C3CellData_df.drop_duplicates()
                    umts2100C3CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C3CellData_df)>0:
                        umts2100C3CellDataDict=umts2100C3CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C3</name>\n')
                        u2100C3CellList=['']
                        for item in umts2100C3CellDataDict:
                            if (item['CellName'] not in u2100C3CellList):
                                u2100C3CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],5,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C3</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U2100</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n<Folder>\n<name>C3</name>\n</Folder>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>UMTS</name>\n<Folder>\n<name>U900</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n<Folder>\n<name>U2100</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n<Folder>\n<name>C3</name>\n</Folder>\n</Folder>\n</Folder>\n')
            # *************************************** NewSite LTE ***************************************#
            if ((len(lteData_df)>0)):
                # lteCellData_df=lteData_df[~lteData_df['PlanStatus']].copy()
                lteCellData_df=lteData_df[lteData_df['lteSiteName'].isin(NewSiteList)].copy()
                lteCellData_df['lteTransmitter']=lteCellData_df['CellName'].str[:-1]
                lteCellData_df=lteCellData_df.reindex(columns=['CellName','lteTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteCellData_df=lteCellData_df.drop_duplicates()
                lteCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>LTE</name>\n') 
                lte1800CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='2L')|((lteCellData_df['CellName'].str[2:4]=='5L')&((lteCellData_df['CellName'].str[4]!='0')&(lteCellData_df['CellName'].str[4]!='1')&(lteCellData_df['CellName'].str[4]!='2')&(lteCellData_df['CellName'].str[4]!='3')))|(lteCellData_df['CellName'].str[2:4]=='8L')].copy()
                lte1800CellData_df=lte1800CellData_df.drop_duplicates()
                lte1800CellData_df.reset_index(inplace=True,drop=True)
                if len(lte1800CellData_df)>0:
                    KML.write('<Folder>\n<name>L1800</name>\n')
                    lte1800C1CellData_df=lte1800CellData_df[(lte1800CellData_df['CellName'].str[-1]=='1')].copy()
                    lte1800C1CellData_df=lte1800C1CellData_df.drop_duplicates()
                    lte1800C1CellData_df.reset_index(inplace=True,drop=True)
                    lte1800C1CellDataDict=lte1800C1CellData_df.to_dict(orient='records')
                    if len(lte1800C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l1800C1TransmitterList=['']
                        for item in lte1800C1CellDataDict:
                            if (item['CellName'] not in l1800C1TransmitterList):
                                l1800C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],6,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte1800C2CellData_df=lte1800CellData_df[(lte1800CellData_df['CellName'].str[-1]=='2')].copy()
                    lte1800C2CellData_df=lte1800C2CellData_df.drop_duplicates()
                    lte1800C2CellData_df.reset_index(inplace=True,drop=True)
                    lte1800C2CellDataDict=lte1800C2CellData_df.to_dict(orient='records')
                    if len(lte1800C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l1800C2TransmitterList=['']
                        for item in lte1800C2CellDataDict:
                            if (item['CellName'] not in l1800C2TransmitterList):
                                l1800C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L1800</name>\n</Folder>\n')
                lte2100CellData_df=lteCellData_df[((lteCellData_df['CellName'].str[2:4]=='3L')|(lteCellData_df['CellName'].str[2:4]=='6L')|(lteCellData_df['CellName'].str[2:4]=='9L'))&(lteCellData_df['CellName'].str[-1]=='1')].copy()
                lte2100CellData_df=lte2100CellData_df.drop_duplicates()
                lte2100CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2100CellData_df)>0:
                    lte2100CellDataDict=lte2100CellData_df.to_dict(orient='records')
                    KML.write('<Folder>\n<name>L2100</name>\n')
                    l2100TransmitterList=['']
                    for item in lte2100CellDataDict:
                        if (item['CellName'] not in l2100TransmitterList):
                            l2100TransmitterList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],8,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2100</name>\n</Folder>\n')
                lte2600CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='1L')|(lteCellData_df['CellName'].str[2:4]=='4L')|(lteCellData_df['CellName'].str[2:4]=='7L')].copy()
                lte2600CellData_df=lte2600CellData_df.drop_duplicates()
                lte2600CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2600CellData_df)>0:
                    KML.write('<Folder>\n<name>L2600</name>\n')
                    lte2600C1CellData_df=lte2600CellData_df[(lte2600CellData_df['CellName'].str[-1]=='1')].copy()
                    lte2600C1CellData_df=lte2600C1CellData_df.drop_duplicates()
                    lte2600C1CellData_df.reset_index(inplace=True,drop=True)
                    lte2600C1CellDataDict=lte2600C1CellData_df.to_dict(orient='records')
                    if len(lte2600C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l2600C1TransmitterList=['']
                        for item in lte2600C1CellDataDict:
                            if (item['CellName'] not in l2600C1TransmitterList):
                                l2600C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],9,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte2600C2CellData_df=lte2600CellData_df[(lte2600CellData_df['CellName'].str[-1]=='2')].copy()
                    lte2600C2CellData_df=lte2600C2CellData_df.drop_duplicates()
                    lte2600C2CellData_df.reset_index(inplace=True,drop=True)
                    lte2600C2CellDataDict=lte2600C2CellData_df.to_dict(orient='records')
                    if len(lte2600C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l2600C2TransmitterList=['']
                        for item in lte2600C2CellDataDict:
                            if (item['CellName'] not in l2600C2TransmitterList):
                                l2600C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],10,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2600</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                lte2300CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='5L')&((lteCellData_df['CellName'].str[4]=='0')|(lteCellData_df['CellName'].str[4]=='1')|(lteCellData_df['CellName'].str[4]=='2')|(lteCellData_df['CellName'].str[4]=='3'))].copy()
                lte2300CellData_df=lte2300CellData_df.drop_duplicates()
                lte2300CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2300CellData_df)>0:
                    KML.write('<Folder>\n<name>L2300</name>\n')
                    lte2300C1CellData_df=lte2300CellData_df[(lte2300CellData_df['CellName'].str[-1]=='1')].copy()
                    lte2300C1CellData_df=lte2300C1CellData_df.drop_duplicates()
                    lte2300C1CellData_df.reset_index(inplace=True,drop=True)
                    lte2300C1CellDataDict=lte2300C1CellData_df.to_dict(orient='records')
                    if len(lte2300C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l2300C1TransmitterList=['']
                        for item in lte2300C1CellDataDict:
                            if (item['CellName'] not in l2300C1TransmitterList):
                                l2300C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],11,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte2300C2CellData_df=lte2300CellData_df[(lte2300CellData_df['CellName'].str[-1]=='2')].copy()
                    lte2300C2CellData_df=lte2300C2CellData_df.drop_duplicates()
                    lte2300C2CellData_df.reset_index(inplace=True,drop=True)
                    lte2300C2CellDataDict=lte2300C2CellData_df.to_dict(orient='records')
                    if len(lte2300C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l2300C2TransmitterList=['']
                        for item in lte2300C2CellDataDict:
                            if (item['CellName'] not in l2300C2TransmitterList):
                                l2300C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],12,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2300</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>LTE</name>\n<Folder>\n<name>L1800</name>\n</Folder>\n<Folder>\n<name>L2100</name>\n</Folder>\n<Folder>\n<name>L2600</name>\n</Folder>\n<Folder>\n<name>L2300</name>\n</Folder>\n</Folder>\n')
            # **************************************** NewSite NR ***************************************#
            if len(nrData_df)>0:
                # nrCellData_df=nrData_df[~nrData_df['PlanStatus']].copy()
                nrCellData_df=nrData_df[nrData_df['nrSiteName'].isin(NewSiteList)].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-2]
                nrCellData_df=nrCellData_df.reindex(columns=['nrTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrCellData_df=nrCellData_df.drop_duplicates()
                nrCellData_df.reset_index(inplace=True,drop=True)
                nrCellDataDict=nrCellData_df.to_dict(orient='records')
                if len(nrCellData_df)>0:
                    KML.write('<Folder>\n<name>5G</name>\n')
                    nrTransmitterList=['']
                    for item in nrCellDataDict:
                        if (item['nrTransmitter'] not in nrTransmitterList):
                            nrTransmitterList.append(item['nrTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>nRTAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#NewSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['nrTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['nRTAC'],item['PCI'],item['PRACH'],totalKmlPolygonPoint(item['nrSiteName'],13,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')                            
                else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            KML.write('<Folder>\n<name>Relocation</name>\n')
            # ************************************* Relocation GSM **************************************#
            if len(gsmData_df)>0:
                gsmCellData_df=gsmData_df[gsmData_df['CellName'].str[-2]=='R'].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmCellData_df=gsmCellData_df.drop_duplicates()
                gsmCellData_df.reset_index(inplace=True,drop=True)
                gsmCellDataDict=gsmCellData_df.to_dict(orient='records')
                if len(gsmCellData_df)>0:
                    KML.write('<Folder>\n<name>GSM</name>\n')
                    GsmCellList=['']
                    for item in gsmCellDataDict:
                        if (item['CellName'] not in GsmCellList):
                            GsmCellList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BSC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>BCCH 900</td><td>{}</td></tr><tr><td>BCCH 1800</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>MAL 900</td><td>{}</td></tr><tr><td>MAL 1800</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['BSC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['BCCH900'],item['BCCH1800'],item['MAL900'],item['MAL1800'],totalKmlPolygonPoint(item['gsmSiteName'],0,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>GSM</name>\n</Folder>\n')
            # ************************************* Relocation UMTS *************************************#
            if len(umtsData_df)>0:
                umtsCellData_df=umtsData_df[umtsData_df['CellName'].str[-3]=='R'].copy()
                umtsCellData_df=umtsCellData_df.reindex(columns=['CellName','umtsTransmitter','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsCellData_df=umtsCellData_df.drop_duplicates()
                umtsCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>UMTS</name>\n') 
                umts900CellData_df=umtsCellData_df[((umtsCellData_df['CellName'].str[2:4]=='2U')|(umtsCellData_df['CellName'].str[2:4]=='5U')|(umtsCellData_df['CellName'].str[2:4]=='8U'))].copy()
                umts900CellData_df=umts900CellData_df.drop_duplicates()
                umts900CellData_df.reset_index(inplace=True,drop=True)
                if len(umts900CellData_df)>0:
                    KML.write('<Folder>\n<name>U900</name>\n')
                    umts900C1CellData_df=umts900CellData_df[(umts900CellData_df['CellName'].str[-1]=='1')].copy()
                    umts900C1CellData_df=umts900C1CellData_df.drop_duplicates()
                    umts900C1CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts900C1CellData_df)>0:
                        umts900C1CellDataDict=umts900C1CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C1</name>\n')
                        u900C1CellList=['']
                        for item in umts900C1CellDataDict:
                            if (item['CellName'] not in u900C1CellList):
                                u900C1CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],1,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    umts900C2CellData_df=umts900CellData_df[(umts900CellData_df['CellName'].str[-1]=='2')].copy()
                    umts900C2CellData_df=umts900C2CellData_df.drop_duplicates()
                    umts900C2CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts900C2CellData_df)>0:
                        umts900C2CellDataDict=umts900C2CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C2</name>\n')
                        u900C2CellList=['']
                        for item in umts900C2CellDataDict:
                            if (item['CellName'] not in u900C2CellList):
                                u900C2CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],2,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U900</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                umts2100CellData_df=umtsCellData_df[((umtsCellData_df['CellName'].str[2:4]=='1U')|(umtsCellData_df['CellName'].str[2:4]=='4U')|(umtsCellData_df['CellName'].str[2:4]=='7U'))].copy()
                umts2100CellData_df=umts2100CellData_df.drop_duplicates()
                umts2100CellData_df.reset_index(inplace=True,drop=True)
                if len(umts2100CellData_df)>0:
                    KML.write('<Folder>\n<name>U2100</name>\n')
                    umts2100C1CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='1')].copy()
                    umts2100C1CellData_df=umts2100C1CellData_df.drop_duplicates()
                    umts2100C1CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C1CellData_df)>0:
                        umts2100C1CellDataDict=umts2100C1CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C1</name>\n')
                        u2100C1CellList=['']
                        for item in umts2100C1CellDataDict:
                            if (item['CellName'] not in u2100C1CellList):
                                u2100C1CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],3,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    umts2100C2CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='2')].copy()
                    umts2100C2CellData_df=umts2100C2CellData_df.drop_duplicates()
                    umts2100C2CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C2CellData_df)>0:
                        umts2100C2CellDataDict=umts2100C2CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C2</name>\n')
                        u2100C2CellList=['']
                        for item in umts2100C2CellDataDict:
                            if (item['CellName'] not in u2100C2CellList):
                                u2100C2CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],4,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    umts2100C3CellData_df=umts2100CellData_df[(umts2100CellData_df['CellName'].str[-1]=='3')].copy()
                    umts2100C3CellData_df=umts2100C3CellData_df.drop_duplicates()
                    umts2100C3CellData_df.reset_index(inplace=True,drop=True)
                    if len(umts2100C3CellData_df)>0:
                        umts2100C3CellDataDict=umts2100C3CellData_df.to_dict(orient='records')
                        KML.write('<Folder>\n<name>C3</name>\n')
                        u2100C3CellList=['']
                        for item in umts2100C3CellDataDict:
                            if (item['CellName'] not in u2100C3CellList):
                                u2100C3CellList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>RNC</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>LAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PSC</td><td>{}</td></tr><tr><td>UarfcnDl</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>UarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['RNC'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['LAC'],item['PSC'],item['UarfcnDl'],item['UarfcnUl'],totalKmlPolygonPoint(item['umtsSiteName'],5,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C3</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>U2100</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n<Folder>\n<name>C3</name>\n</Folder>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>UMTS</name>\n<Folder>\n<name>U900</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n<Folder>\n<name>U2100</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n<Folder>\n<name>C3</name>\n</Folder>\n</Folder>\n</Folder>\n')
            # ************************************** Relocation LTE *************************************#
            if ((len(lteData_df)>0)):
                lteCellData_df=lteData_df[lteData_df['CellName'].str[-3]=='R'].copy()
                lteCellData_df['lteTransmitter']=lteCellData_df['CellName'].str[:-1]
                lteCellData_df=lteCellData_df.reindex(columns=['CellName','lteTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteCellData_df=lteCellData_df.drop_duplicates()
                lteCellData_df.reset_index(inplace=True,drop=True)
                KML.write('<Folder>\n<name>LTE</name>\n') 
                lte1800CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='2L')|((lteCellData_df['CellName'].str[2:4]=='5L')&((lteCellData_df['CellName'].str[4]!='0')&(lteCellData_df['CellName'].str[4]!='1')&(lteCellData_df['CellName'].str[4]!='2')&(lteCellData_df['CellName'].str[4]!='3')))|(lteCellData_df['CellName'].str[2:4]=='8L')].copy()
                lte1800CellData_df=lte1800CellData_df.drop_duplicates()
                lte1800CellData_df.reset_index(inplace=True,drop=True)
                if len(lte1800CellData_df)>0:
                    KML.write('<Folder>\n<name>L1800</name>\n')
                    lte1800C1CellData_df=lte1800CellData_df[(lte1800CellData_df['CellName'].str[-1]=='1')].copy()
                    lte1800C1CellData_df=lte1800C1CellData_df.drop_duplicates()
                    lte1800C1CellData_df.reset_index(inplace=True,drop=True)
                    lte1800C1CellDataDict=lte1800C1CellData_df.to_dict(orient='records')
                    if len(lte1800C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l1800C1TransmitterList=['']
                        for item in lte1800C1CellDataDict:
                            if (item['CellName'] not in l1800C1TransmitterList):
                                l1800C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],6,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte1800C2CellData_df=lte1800CellData_df[(lte1800CellData_df['CellName'].str[-1]=='2')].copy()
                    lte1800C2CellData_df=lte1800C2CellData_df.drop_duplicates()
                    lte1800C2CellData_df.reset_index(inplace=True,drop=True)
                    lte1800C2CellDataDict=lte1800C2CellData_df.to_dict(orient='records')
                    if len(lte1800C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l1800C2TransmitterList=['']
                        for item in lte1800C2CellDataDict:
                            if (item['CellName'] not in l1800C2TransmitterList):
                                l1800C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L1800</name>\n</Folder>\n')
                lte2100CellData_df=lteCellData_df[((lteCellData_df['CellName'].str[2:4]=='3L')|(lteCellData_df['CellName'].str[2:4]=='6L')|(lteCellData_df['CellName'].str[2:4]=='9L'))&(lteCellData_df['CellName'].str[-1]=='1')].copy()
                lte2100CellData_df=lte2100CellData_df.drop_duplicates()
                lte2100CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2100CellData_df)>0:
                    lte2100CellDataDict=lte2100CellData_df.to_dict(orient='records')
                    KML.write('<Folder>\n<name>L2100</name>\n')
                    l2100TransmitterList=['']
                    for item in lte2100CellDataDict:
                        if (item['CellName'] not in l2100TransmitterList):
                            l2100TransmitterList.append(item['CellName'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],8,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2100</name>\n</Folder>\n')
                lte2600CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='1L')|(lteCellData_df['CellName'].str[2:4]=='4L')|(lteCellData_df['CellName'].str[2:4]=='7L')].copy()
                lte2600CellData_df=lte2600CellData_df.drop_duplicates()
                lte2600CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2600CellData_df)>0:
                    KML.write('<Folder>\n<name>L2600</name>\n')
                    lte2600C1CellData_df=lte2600CellData_df[(lte2600CellData_df['CellName'].str[-1]=='1')].copy()
                    lte2600C1CellData_df=lte2600C1CellData_df.drop_duplicates()
                    lte2600C1CellData_df.reset_index(inplace=True,drop=True)
                    lte2600C1CellDataDict=lte2600C1CellData_df.to_dict(orient='records')
                    if len(lte2600C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l2600C1TransmitterList=['']
                        for item in lte2600C1CellDataDict:
                            if (item['CellName'] not in l2600C1TransmitterList):
                                l2600C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],9,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte2600C2CellData_df=lte2600CellData_df[(lte2600CellData_df['CellName'].str[-1]=='2')].copy()
                    lte2600C2CellData_df=lte2600C2CellData_df.drop_duplicates()
                    lte2600C2CellData_df.reset_index(inplace=True,drop=True)
                    lte2600C2CellDataDict=lte2600C2CellData_df.to_dict(orient='records')
                    if len(lte2600C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l2600C2TransmitterList=['']
                        for item in lte2600C2CellDataDict:
                            if (item['CellName'] not in l2600C2TransmitterList):
                                l2600C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],10,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2600</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                lte2300CellData_df=lteCellData_df[(lteCellData_df['CellName'].str[2:4]=='5L')&((lteCellData_df['CellName'].str[4]=='0')|(lteCellData_df['CellName'].str[4]=='1')|(lteCellData_df['CellName'].str[4]=='2')|(lteCellData_df['CellName'].str[4]=='3'))].copy()
                lte2300CellData_df=lte2300CellData_df.drop_duplicates()
                lte2300CellData_df.reset_index(inplace=True,drop=True)
                if len(lte2300CellData_df)>0:
                    KML.write('<Folder>\n<name>L2300</name>\n')
                    lte2300C1CellData_df=lte2300CellData_df[(lte2300CellData_df['CellName'].str[-1]=='1')].copy()
                    lte2300C1CellData_df=lte2300C1CellData_df.drop_duplicates()
                    lte2300C1CellData_df.reset_index(inplace=True,drop=True)
                    lte2300C1CellDataDict=lte2300C1CellData_df.to_dict(orient='records')
                    if len(lte2300C1CellData_df)>0:
                        KML.write('<Folder>\n<name>C1</name>\n')
                        l2300C1TransmitterList=['']
                        for item in lte2300C1CellDataDict:
                            if (item['CellName'] not in l2300C1TransmitterList):
                                l2300C1TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],11,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C1</name>\n</Folder>\n')
                    lte2300C2CellData_df=lte2300CellData_df[(lte2300CellData_df['CellName'].str[-1]=='2')].copy()
                    lte2300C2CellData_df=lte2300C2CellData_df.drop_duplicates()
                    lte2300C2CellData_df.reset_index(inplace=True,drop=True)
                    lte2300C2CellDataDict=lte2300C2CellData_df.to_dict(orient='records')
                    if len(lte2300C2CellData_df)>0:
                        KML.write('<Folder>\n<name>C2</name>\n')
                        l2300C2TransmitterList=['']
                        for item in lte2300C2CellDataDict:
                            if (item['CellName'] not in l2300C2TransmitterList):
                                l2300C2TransmitterList.append(item['CellName'])
                                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>TAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI<td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>EarfcnDl</td><td>{}</td></tr><tr><td>EarfcnUl</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['CellName'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['TAC'],item['PCI'],item['PRACH'],item['EarfcnDl'],item['EarfcnUl'],totalKmlPolygonPoint(item['lteSiteName'],12,item['Latitude'],item['Longitude'],item['Azimuth'])))
                        KML.write('</Folder>\n')
                    else:KML.write('<Folder>\n<name>C2</name>\n</Folder>\n')
                    KML.write('</Folder>\n')
                else:KML.write('<Folder>\n<name>L2300</name>\n<Folder>\n<name>C1</name>\n</Folder>\n<Folder>\n<name>C2</name>\n</Folder>\n</Folder>\n')
                KML.write('</Folder>\n')
            else:KML.write('<Folder>\n<name>LTE</name>\n<Folder>\n<name>L1800</name>\n</Folder>\n<Folder>\n<name>L2100</name>\n</Folder>\n<Folder>\n<name>L2600</name>\n</Folder>\n<Folder>\n<name>L2300</name>\n</Folder>\n</Folder>\n')
            # ************************************** Relocation NR **************************************#
            if len(nrData_df)>0:
                nrCellData_df=nrData_df[nrData_df['CellName'].str[-3]=='R'].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-2]
                nrCellData_df=nrCellData_df.reindex(columns=['nrTransmitter','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrCellData_df=nrCellData_df.drop_duplicates()
                nrCellData_df.reset_index(inplace=True,drop=True)
                nrCellDataDict=nrCellData_df.to_dict(orient='records')
                if len(nrCellData_df)>0:
                    KML.write('<Folder>\n<name>5G</name>\n')
                    nrTransmitterList=['']
                    for item in nrCellDataDict:
                        if (item['nrTransmitter'] not in nrTransmitterList):
                            nrTransmitterList.append(item['nrTransmitter'])
                            KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>Latitude</td><td>{}</td></tr><tr><td>Longitude</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Vendor</td><td>{}</td></tr><tr><td>Antenna Height(m)</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>Azimuth</td><td>{}</td></tr><tr><td>MTilt</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>ETilt</td><td>{}</td></tr><tr><td>nRTAC</td><td>{}</td></tr><tr bgcolor="#D4E4F3"><td>PCI</td><td>{}</td></tr><tr><td>PRACH</td><td>{}</td></tr></table>]]></description><styleUrl>#RelocationSiteColor</styleUrl><Polygon><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><outerBoundaryIs><LinearRing><coordinates>{}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>\n'.format(item['nrTransmitter'],item['Latitude'],item['Longitude'],item['Vendor'],item['AntennaHeight'],item['Azimuth'],item['MTilt'],item['ETilt'],item['nRTAC'],item['PCI'],item['PRACH'],totalKmlPolygonPoint(item['nrSiteName'],13,item['Latitude'],item['Longitude'],item['Azimuth'])))
                    KML.write('</Folder>\n')                            
                else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            else:KML.write('<Folder>\n<name>5G</name>\n</Folder>\n')
            KML.write('</Folder>\n')
            KML.write('</Document>\n</kml>\n')
            return('ResponceOK')
        else:return('NoData')
    # except:return('ValueError')
# print(totalKmlExport('generalTest.kml','mongodb://localhost:27017/','tehran'))
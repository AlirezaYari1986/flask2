from app.utils.workers import offload
import sys,os,pymongo,json,math
import pandas as pd
import numpy as np
from datetime import datetime
from decimal import Decimal
# from app.services.siteData import siteNameListExport
# from siteData  import siteNameListExport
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
        sectorSize,az=microSectorSize[sizeNo],Azimuth+20
        coordinatesList.append([Longitude,Latitude])
        for q in range(1,6,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(coordinatesList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)
            coordinatesList.append([long,lat]) 
        coordinatesList.append([Longitude,Latitude])                         
    elif (str(SiteName)[2]=='5'):
        sectorSize,az=ibsSectorSize[sizeNo],Azimuth
        for q in range(0,37,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(lat*math.pi/180)))*math.sin(math.pi*(az-(10*(q)))/180)
            coordinatesList.append([long,lat])
    elif (str(SiteName)[2]=='6'):
        sectorSize,az=subwaySectorSize[sizeNo],Azimuth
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
def siteDataToJson(dataDict:list,provinceName:str,requestID:str):
    returnDict={}
    returnDict['type']='FeatureCollection'
    returnDict['provinceName']=provinceName
    returnDict['layerType']='Site'
    returnDict['requestID']=requestID
    featuresDictList=[]
    for item in dataDict:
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
        propertiesDict['color']=item['color']
        featuresDict['properties']=propertiesDict
        geometryDict={}
        geometryDict['type']='Point'
        geometryDict['coordinates']=[to_float(item['Longitude']),to_float(item['Latitude'])]
        featuresDict['geometry']=geometryDict
        featuresDictList.append(featuresDict)
    returnDict['features']=featuresDictList
    return(returnDict)
def siteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    # try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        if 'ALL' in siteNameList:siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({},{'_id':False})))
        else:siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False})))
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        mainDict={}
        macroDict,microDict,ibsDict,subwayDict,cowDict,relocationDict={},{},{},{},{},{}
        if len(siteData_df)>0:
            siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            siteData_df['color']='' 
            siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments','color','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            macroSiteData_df=siteData_df[((siteData_df['Site'].str[2]=='0')|(siteData_df['Site'].str[2]=='1')|(siteData_df['Site'].str[2]=='2')|(siteData_df['Site'].str[2]=='3'))].copy()
            macroSiteData_df=macroSiteData_df.drop_duplicates()
            macroSiteData_df.reset_index(inplace=True,drop=True)
            macroSiteData_df['color']='#ff00ff' #Macro==>Pink
            if len(macroSiteData_df)>0:macroDict=siteDataToJson(macroSiteData_df.to_dict(orient='records'),provinceName,requestID)
            microSiteData_df=siteData_df[((siteData_df['Site'].str[2]=='4'))].copy()
            microSiteData_df=microSiteData_df.drop_duplicates()
            microSiteData_df.reset_index(inplace=True,drop=True)
            microSiteData_df['color']='#0000ff' #Micro==>Blue
            if len(microSiteData_df)>0:microDict=siteDataToJson(microSiteData_df.to_dict(orient='records'),provinceName,requestID)
            ibsSiteData_df=siteData_df[((siteData_df['Site'].str[2]=='5'))].copy()
            ibsSiteData_df=ibsSiteData_df.drop_duplicates()
            ibsSiteData_df.reset_index(inplace=True,drop=True)
            ibsSiteData_df['color']='#00ff00' #IBS==>Green
            if len(ibsSiteData_df)>0:ibsDict=siteDataToJson(ibsSiteData_df.to_dict(orient='records'),provinceName,requestID)
            subwaySiteData_df=siteData_df[((siteData_df['Site'].str[2]=='6'))].copy()
            subwaySiteData_df=subwaySiteData_df.drop_duplicates()
            subwaySiteData_df.reset_index(inplace=True,drop=True)
            subwaySiteData_df['color']='#000000' #Subway==>Black
            if len(subwaySiteData_df)>0:subwayDict=siteDataToJson(subwaySiteData_df.to_dict(orient='records'),provinceName,requestID)
            cowSiteData_df=siteData_df[((siteData_df['Site'].str[2]=='7'))].copy()
            cowSiteData_df=cowSiteData_df.drop_duplicates()
            cowSiteData_df.reset_index(inplace=True,drop=True)
            cowSiteData_df['color']='#ff0000' #Cow==>Red
            if len(cowSiteData_df)>0:cowDict=siteDataToJson(cowSiteData_df.to_dict(orient='records'),provinceName,requestID)
            relocationSiteData_df=siteData_df[((siteData_df['Site'].str[-1]=='R'))].copy()
            relocationSiteData_df=relocationSiteData_df.drop_duplicates()
            relocationSiteData_df.reset_index(inplace=True,drop=True)
            relocationSiteData_df['color']='#ffaaaa' #Relocation==>Violet
            if len(relocationSiteData_df)>0:relocationDict=siteDataToJson(relocationSiteData_df.to_dict(orient='records'),provinceName,requestID)
        mainDict['SiteName_Macro']=macroDict
        mainDict['SiteName_Micro']=microDict
        mainDict['SiteName_IBS']=ibsDict
        mainDict['SiteName_Subway']=subwayDict
        mainDict['SiteName_Cow']=cowDict
        mainDict['SiteName_Relocation']=relocationDict
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        return('ResponceOK')
    # except:return('OperationError')
def gsmLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmSileNameList=[]
        if ('ALL' in siteNameList)&('ALL' in tecList):
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True})))
            gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))
        elif ('ALL' in siteNameList)&('ALL' not in tecList):
            if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH900':{'$ne':''}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH1800':{'$ne':''}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if len(gsmData_df):
                gsmData_df.reset_index(inplace=True,drop=True)
                gsmSileNameList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
            else:gsmSileNameList=[]
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(gsmSileNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
        elif ('ALL' not in siteNameList)&('ALL' not in tecList):
            if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':siteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':siteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if len(gsmData_df):
                gsmData_df.reset_index(inplace=True,drop=True)
                gsmSileNameList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
            else:gsmSileNameList=[]
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(gsmSileNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
        elif ('ALL' not in siteNameList)&('ALL' in tecList):
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'SiteStatus':True})))
            gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'gsmSiteName':{'$in':siteNameList}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        mainDict={}
        g900GsmDataDict,g1800GsmDataDict={},{}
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
            gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','BCCH900','BCCH1800','color','CellStatus','PlanStatus'])
            gsmData_df=gsmData_df.drop_duplicates() 
            gsmData_df.reset_index(inplace=True,drop=True)
            gsm900Data_df=gsmData_df[gsmData_df['BCCH900']!=''].copy()
            gsm900Data_df.reset_index(inplace=True,drop=True)
            if len(gsm900Data_df)>0:
                gsmDataDict=gsm900Data_df.to_dict(orient='records')
                g900GsmDataDict['type']='FeatureCollection'
                g900GsmDataDict['provinceName']=provinceName
                g900GsmDataDict['layerType']='Gsm'
                g900GsmDataDict['requestID']=requestID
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
                g900GsmDataDict['features']=featuresDictList
            gsm1800Data_df=gsmData_df[gsmData_df['BCCH1800']!=''].copy()
            gsm1800Data_df.reset_index(inplace=True,drop=True)
            if len(gsm1800Data_df)>0:
                gsmDataDict=gsm1800Data_df.to_dict(orient='records')
                g1800GsmDataDict['type']='FeatureCollection'
                g1800GsmDataDict['provinceName']=provinceName
                g1800GsmDataDict['layerType']='Gsm'
                g1800GsmDataDict['requestID']=requestID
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
                g1800GsmDataDict['features']=featuresDictList
        mainDict['Gsm900']=g900GsmDataDict
        mainDict['Gsm1800']=g1800GsmDataDict
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        return('ResponceOK')
    except:return('OperationError')
def umtsLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    # try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        if ('ALL' in siteNameList)&('ALL' in tecList):
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True})))
            umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))
        elif ('ALL' in siteNameList)&('ALL' not in tecList):
            if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if len(umtsData_df):
                umtsData_df.reset_index(inplace=True,drop=True)
                umtsSileNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            else:umtsSileNameList=[]
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(umtsSileNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
        elif ('ALL' not in siteNameList)&('ALL' not in tecList):
            if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
            if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
            if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
            if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
            if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
            if len(umtsData_df):
                umtsData_df.reset_index(inplace=True,drop=True)
                umtsSileNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            else:umtsSileNameList=[]
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(umtsSileNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
        elif ('ALL' not in siteNameList)&('ALL' in tecList):
            umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':{'$in':siteNameList}},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'SiteStatus':True})))
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        mainDict={}
        u900C1UmtsDataDict,u900C2UmtsDataDict,u2100C1UmtsDataDict,u2100C2UmtsDataDict,u2100C3UmtsDataDict={},{},{},{},{}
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
            u900C1Data_df=umtsData_df[(umtsData_df['CellName'].str[2:4]=='2U')&(umtsData_df['CellName'].str[-1]=='1')].copy()
            u900C1Data_df.reset_index(inplace=True,drop=True)
            if len(u900C1Data_df)>0:
                umts900C1DataDict=u900C1Data_df.to_dict(orient='records')
                u900C1UmtsDataDict['type']='FeatureCollection'
                u900C1UmtsDataDict['provinceName']=provinceName
                u900C1UmtsDataDict['layerType']='Umts'
                u900C1UmtsDataDict['requestID']=requestID
                featuresDictList=[]
                for item in umts900C1DataDict:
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
                u900C1UmtsDataDict['features']=featuresDictList
            u900C2Data_df=umtsData_df[(umtsData_df['CellName'].str[2:4]=='2U')&(umtsData_df['CellName'].str[-1]=='2')].copy()
            u900C2Data_df.reset_index(inplace=True,drop=True)
            if len(u900C2Data_df)>0:
                umts900C2DataDict=u900C2Data_df.to_dict(orient='records')
                u900C2UmtsDataDict['type']='FeatureCollection'
                u900C2UmtsDataDict['provinceName']=provinceName
                u900C2UmtsDataDict['layerType']='Umts'
                u900C2UmtsDataDict['requestID']=requestID
                featuresDictList=[]
                for item in umts900C2DataDict:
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
                u900C2UmtsDataDict['features']=featuresDictList
            u2100C1Data_df=umtsData_df[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='1')].copy()
            u2100C1Data_df.reset_index(inplace=True,drop=True)
            if len(u2100C1Data_df)>0:
                umts2100C1DataDict=u2100C1Data_df.to_dict(orient='records')
                u2100C1UmtsDataDict['type']='FeatureCollection'
                u2100C1UmtsDataDict['provinceName']=provinceName
                u2100C1UmtsDataDict['layerType']='Umts'
                u2100C1UmtsDataDict['requestID']=requestID
                featuresDictList=[]
                for item in umts2100C1DataDict:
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
                u2100C1UmtsDataDict['features']=featuresDictList
            u2100C2Data_df=umtsData_df[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='2')].copy()
            u2100C2Data_df.reset_index(inplace=True,drop=True)
            if len(u2100C2Data_df)>0:
                umts2100C2DataDict=u2100C2Data_df.to_dict(orient='records')
                u2100C2UmtsDataDict['type']='FeatureCollection'
                u2100C2UmtsDataDict['provinceName']=provinceName
                u2100C2UmtsDataDict['layerType']='Umts'
                u2100C2UmtsDataDict['requestID']=requestID
                featuresDictList=[]
                for item in umts2100C2DataDict:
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
                u2100C2UmtsDataDict['features']=featuresDictList
            u2100C3Data_df=umtsData_df[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='3')].copy()
            u2100C3Data_df.reset_index(inplace=True,drop=True)
            if len(u2100C3Data_df)>0:
                umts2100C3DataDict=u2100C3Data_df.to_dict(orient='records')
                u2100C3UmtsDataDict['type']='FeatureCollection'
                u2100C3UmtsDataDict['provinceName']=provinceName
                u2100C3UmtsDataDict['layerType']='Umts'
                u2100C3UmtsDataDict['requestID']=requestID
                featuresDictList=[]
                for item in umts2100C3DataDict:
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
                u2100C3UmtsDataDict['features']=featuresDictList
        mainDict['Umts900C1']=u900C1UmtsDataDict
        mainDict['Umts900C2']=u900C2UmtsDataDict
        mainDict['Umts2100C1']=u2100C1UmtsDataDict
        mainDict['Umts2100C2']=u2100C2UmtsDataDict
        mainDict['Umts2100C3']=u2100C3UmtsDataDict
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        return('ResponceOK')
    # except:return('OperationError')
def lteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    # try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        if ('ALL' in siteNameList)&('ALL' in tecList):
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True})))
            lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))
        elif ('ALL' in siteNameList)&('ALL' not in tecList):
            if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if len(lteData_df):
                lteData_df.reset_index(inplace=True,drop=True)
                lteSileNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            else:lteSileNameList=[]
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(lteSileNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
        elif ('ALL' not in siteNameList)&('ALL' not in tecList):
            if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            if len(lteData_df):
                lteData_df.reset_index(inplace=True,drop=True)
                lteSileNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            else:lteSileNameList=[]
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(lteSileNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
        elif ('ALL' not in siteNameList)&('ALL' in tecList):
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'SiteStatus':True})))
            lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':{'$in':siteNameList}},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        mainDict={}
        l1800C1LteDataDict,l1800C2LteDataDict,l2100C1LteDataDict,l2100C2LteDataDict,l2300C1LteDataDict,l2300C2LteDataDict,l2600C1LteDataDict,l2600C2LteDataDict={},{},{},{},{},{},{},{}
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
            l1800C1Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='2L')&(lteData_df['CellName'].str[-1]=='1')].copy()
            l1800C1Data_df.reset_index(inplace=True,drop=True)
            if len(l1800C1Data_df)>0:
                lte1800C1DataDict=l1800C1Data_df.to_dict(orient='records')
                l1800C1LteDataDict['type']='FeatureCollection'
                l1800C1LteDataDict['provinceName']=provinceName
                l1800C1LteDataDict['layerType']='Lte'
                l1800C1LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte1800C1DataDict:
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
                l1800C1LteDataDict['features']=featuresDictList
            l1800C2Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='2L')&(lteData_df['CellName'].str[-1]=='2')].copy()
            l1800C2Data_df.reset_index(inplace=True,drop=True)
            if len(l1800C2Data_df)>0:
                lte1800C2DataDict=l1800C2Data_df.to_dict(orient='records')
                l1800C2LteDataDict['type']='FeatureCollection'
                l1800C2LteDataDict['provinceName']=provinceName
                l1800C2LteDataDict['layerType']='Lte'
                l1800C2LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte1800C2DataDict:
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
                l1800C2LteDataDict['features']=featuresDictList
            l2100C1Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='3L')&(lteData_df['CellName'].str[-1]=='1')].copy()
            l2100C1Data_df.reset_index(inplace=True,drop=True)
            if len(l2100C1Data_df)>0:
                lte2100C1DataDict=l2100C1Data_df.to_dict(orient='records')
                l2100C1LteDataDict['type']='FeatureCollection'
                l2100C1LteDataDict['provinceName']=provinceName
                l2100C1LteDataDict['layerType']='Lte'
                l2100C1LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte2100C1DataDict:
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
                l2100C1LteDataDict['features']=featuresDictList
            l2100C2Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='3L')&(lteData_df['CellName'].str[-1]=='2')].copy()
            l2100C2Data_df.reset_index(inplace=True,drop=True)
            if len(l2100C2Data_df)>0:
                lte2100C2DataDict=l2100C2Data_df.to_dict(orient='records')
                l2100C2LteDataDict['type']='FeatureCollection'
                l2100C2LteDataDict['provinceName']=provinceName
                l2100C2LteDataDict['layerType']='Lte'
                l2100C2LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte2100C2DataDict:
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
                l2100C2LteDataDict['features']=featuresDictList
            l2300C1Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='5L')&(lteData_df['CellName'].str[-1]=='1')].copy()
            l2300C1Data_df.reset_index(inplace=True,drop=True)
            if len(l2300C1Data_df)>0:
                lte2300C1DataDict=l2300C1Data_df.to_dict(orient='records')
                l2300C1LteDataDict['type']='FeatureCollection'
                l2300C1LteDataDict['provinceName']=provinceName
                l2300C1LteDataDict['layerType']='Lte'
                l2300C1LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte2300C1DataDict:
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
                l2300C1LteDataDict['features']=featuresDictList
            l2300C2Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='5L')&(lteData_df['CellName'].str[-1]=='2')].copy()
            l2300C2Data_df.reset_index(inplace=True,drop=True)
            if len(l2300C2Data_df)>0:
                lte2300C2DataDict=l2300C2Data_df.to_dict(orient='records')
                l2300C2LteDataDict['type']='FeatureCollection'
                l2300C2LteDataDict['provinceName']=provinceName
                l2300C2LteDataDict['layerType']='Lte'
                l2300C2LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte2300C2DataDict:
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
                l2300C2LteDataDict['features']=featuresDictList
            l2600C1Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='1L')&(lteData_df['CellName'].str[-1]=='1')].copy()
            l2600C1Data_df.reset_index(inplace=True,drop=True)
            if len(l2600C1Data_df)>0:
                lte2600C1DataDict=l2600C1Data_df.to_dict(orient='records')
                l2600C1LteDataDict['type']='FeatureCollection'
                l2600C1LteDataDict['provinceName']=provinceName
                l2600C1LteDataDict['layerType']='Lte'
                l2600C1LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte2600C1DataDict:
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
                l2600C1LteDataDict['features']=featuresDictList
            l2600C2Data_df=lteData_df[(lteData_df['CellName'].str[2:4]=='1L')&(lteData_df['CellName'].str[-1]=='2')].copy()
            l2600C2Data_df.reset_index(inplace=True,drop=True)
            if len(l2600C2Data_df)>0:
                lte2600C2DataDict=l2600C2Data_df.to_dict(orient='records')
                l2600C2LteDataDict['type']='FeatureCollection'
                l2600C2LteDataDict['provinceName']=provinceName
                l2600C2LteDataDict['layerType']='Lte'
                l2600C2LteDataDict['requestID']=requestID
                featuresDictList=[]
                for item in lte2600C2DataDict:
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
                l2600C2LteDataDict['features']=featuresDictList
        mainDict['Lte1800C1']=l1800C1LteDataDict
        mainDict['Lte1800C2']=l1800C2LteDataDict
        mainDict['Lte2100C1']=l2100C1LteDataDict
        mainDict['Lte2100C2']=l2100C2LteDataDict
        mainDict['Lte2300C1']=l2300C1LteDataDict
        mainDict['Lte2300C2']=l2300C2LteDataDict
        mainDict['Lte2600C1']=l2600C1LteDataDict
        mainDict['Lte2600C2']=l2600C2LteDataDict
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        return('ResponceOK')
    # except:return('OperationError')
def nrLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    # try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        if 'ALL' in siteNameList:     
            siteDataDict=list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'SiteStatus':True}))
            nrDataDict=list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True}))
        else:
            siteDataDict=list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'SiteStatus':True}))
            nrDataDict=list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True}))
        siteData_df=pd.DataFrame(siteDataDict)
        nrData_df=pd.DataFrame(nrDataDict)
        nrData_df=nrData_df.drop_duplicates()
        nrData_df.reset_index(inplace=True,drop=True)
        mainDict={}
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
        return('ResponceOK')
    # except:return('OperationError')
def repeaterLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    # try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        repeaterData_df=pd.DataFrame()
        if 'ALL' in siteNameList:repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({},{'_id':False})))
        else:repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({'Name':{'$in':siteNameList}},{'_id':False})))
        repeaterData_df=repeaterData_df.drop_duplicates()
        repeaterData_df.reset_index(inplace=True,drop=True)
        mainDict={}
        if len(repeaterData_df)>0:
            repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            repeaterData_df['NumberOfAntenna']=repeaterData_df['NumberOfAntenna'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            repeaterDataDict=repeaterData_df.to_dict(orient='records')
            mainDict['type']='FeatureCollection'
            mainDict['provinceName']=provinceName
            mainDict['layerType']='Repeater'
            mainDict['requestID']=requestID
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
        return('ResponceOK')
    # except:return('OperationError')

@offload
def siteNameListLayerExport(mongoDbDataBaseUrl:str,dataFilter:dict):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        filterDict=list(dataFilter.keys())
        siteNameListDict={}
        siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=[],[],[],[],[]
        provinceName=str(dataFilter['provinceName']).lower()
        dbName=dbNameExport(provinceName)
        if 'SiteName' in filterDict:
            siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
            if len(siteNameList):
                while '' in siteNameList:
                    if '' in siteNameList:siteNameList.remove('')
                while ' ' in siteNameList:
                    if ' ' in siteNameList:siteNameList.remove(' ')
            siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=siteNameList,siteNameList,siteNameList,siteNameList,siteNameList
        else:
            gsmSiteList,umtsSiteList,lteSiteList,nrSiteList=[],[],[],[]
            if ('vendor' in filterDict):
                bscRncKey=''
                if 'Ericsson' in dataFilter['vendor']:bscRncKey+='E'
                if 'Huawei' in dataFilter['vendor']:bscRncKey+='H'
                if 'Nokia' in dataFilter['vendor']:bscRncKey+='N'
                if ('BSC' not in filterDict)&('RNC' not in filterDict):
                    gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BSC':{'$regex':'[{}$]'.format(bscRncKey)}},{'_id':False,'gsmSiteName':True,'BSC':True})))
                    if len(gsmData_df):gsmSiteList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
                    umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'RNC':{'$regex':'[{}$]'.format(bscRncKey)}},{'_id':False,'umtsSiteName':True,'RNC':True})))
                    if len(umtsData_df):umtsSiteList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
                    lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'Vendor':{'$in':dataFilter['vendor']}},{'_id':False,'lteSiteName':True})))
                    if len(lteData_df):lteSiteList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
                    nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'Vendor':{'$in':dataFilter['vendor']}},{'_id':False,'nrSiteName':True})))
                    if len(nrData_df):nrSiteList=list(dict.fromkeys(list(nrData_df['nrSiteName'])))
                    siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=list(dict.fromkeys(gsmSiteList+umtsSiteList+lteSiteList+nrSiteList)),list(dict.fromkeys(gsmSiteList)),list(dict.fromkeys(umtsSiteList)),list(dict.fromkeys(lteSiteList)),list(dict.fromkeys(nrSiteList))
                elif ('BSC' in filterDict)&('RNC' not in filterDict):
                    gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BSC':{'$in':dataFilter['BSC']}},{'_id':False,'gsmSiteName':True})))
                    if len(gsmData_df):gsmSiteList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
                    siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=gsmSiteList,gsmSiteList,gsmSiteList,gsmSiteList,gsmSiteList
                elif ('BSC' not in filterDict)&('RNC' in filterDict):
                    umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'RNC':{'$in':dataFilter['RNC']}},{'_id':False,'umtsSiteName':True})))
                    if len(umtsData_df):umtsSiteList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
                    siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=umtsSiteList,umtsSiteList,umtsSiteList,umtsSiteList,umtsSiteList
                elif ('BSC' in filterDict)&('RNC' in filterDict):
                    gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BSC':{'$in':dataFilter['BSC']}},{'_id':False,'gsmSiteName':True})))
                    if len(gsmData_df):gsmSiteList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
                    umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'RNC':{'$in':dataFilter['RNC']}},{'_id':False,'umtsSiteName':True})))
                    if len(umtsData_df):umtsSiteList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
                    siteNameList=list(dict.fromkeys(set(gsmSiteList).intersection(set(umtsSiteList))))
                    siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=siteNameList,siteNameList,siteNameList,siteNameList,siteNameList
            else:siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=['ALL'],['ALL'],['ALL'],['ALL'],['ALL']
        return('ResponceOK',siteNameListDict)
    # except:return('ValueError','OperationError')
# print(siteNameListLayerExport('mongodb://localhost:27017/',{'provinceName':'Tehran','vendor':['Ericsson']}))
# print(siteNameListExport('mongodb://localhost:27017/',{'provinceName':'Tehran','SiteName':['TH1053']}))
def siteDataAllLayerExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        # siteListExportRes,siteNameDict=siteNameListLayerExport(mongoDbDataBaseUrl,dataFilter)
        siteLayerExport('{}/site.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameDict['Site'],tecList,requestID)
        gsmLayerExport('{}/gsm.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameDict['gsmSiteName'],tecList,requestID)
        umtsLayerExport('{}/umts.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameDict['umtsSiteName'],tecList,requestID)
        lteLayerExport('{}/lte.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameDict['lteSiteName'],tecList,requestID)
        nrLayerExport('{}/nr.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameDict['nrSiteName'],tecList,requestID)
        repeaterLayerExport('{}/repeater.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameDict['Site'],tecList,requestID)
        return('ResponceOK')
    # except:return('OperationError')
# siteDataAllLayerExport('Export/Layer/test','mongodb://localhost:27017/','Tehran',{'Site': ['TH1053'], 'gsmSiteName': ['TH1053'], 'umtsSiteName': ['TH1053'], 'lteSiteName': ['TH1053'], 'nrSiteName': ['TH1053']},{'provinceName':'Tehran','SiteName':['TH1053']},'test')
# siteDataAllLayerExport('Export/Layer/test','mongodb://localhost:27017/','Tehran',{'Site': ['TH1053'], 'gsmSiteName': ['TH1053'], 'umtsSiteName': ['TH1053'], 'lteSiteName': ['TH1053'], 'nrSiteName': ['TH1053']},{'provinceName':'Tehran'},'test')
# # siteDataAllLayerExport('/Export/Layer/test','mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','vendor':['Ericsson'],'BSC':['B049E']},'test')

# def sectorDataExport(mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
#     # try:
#         myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
#         dbName=dbNameExport(provinceName)
#         sectorName=
#         if dataFilter['layerTpe']=='Gsm':
#             gsmData_df=pd.DataFrame()
#             gsmCellID_df=pd.DataFrame()
#             gsmDataDict=list(myclient[dbName]['Gsm'].find({'gsmSiteName':siteName},{'_id':False,'CellID':False}))
#             gsmCellIdDict=list(myclient[dbName]['GsmCellID'].find({'SiteName':siteName},{'_id':False,'CellName':True,'CellID':True}))
#         # elif dataFilter['layerTpe']=='Umts':
#         # elif dataFilter['layerTpe']=='Lte':
#         # elif dataFilter['layerTpe']=='Nr':


#     # except:return('ValueError')
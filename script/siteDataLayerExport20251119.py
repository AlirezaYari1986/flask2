import sys,os,pymongo,json,math,zipfile
import pandas as pd
import numpy as np
from datetime import datetime
from decimal import Decimal
# from script.siteData import siteNameListExport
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
    macroSectorSize=[120,110,100,90,80,70,60,50]#GSM/U900/L1800
    microSectorSize=[80,70,60,50,40,30,20,10]#GSM/U900/L1800
    ibsSectorSize=[80,70,60,50,40,30,20,10]#GSM/U900/L1800
    subwaySectorSize=[80,70,60,50,40,30,20,10]#GSM/U900/L1800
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
        gsmSiteNameList=[]
        if ('G900' in tecList)|('G1800' in tecList):
            if ('ALL' in siteNameList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH900':{'$ne':''}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH1800':{'$ne':''}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(gsmData_df):
                    gsmData_df.reset_index(inplace=True,drop=True)
                    gsmSiteNameList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
            else:
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':siteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':siteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(gsmData_df):
                    gsmData_df.reset_index(inplace=True,drop=True)
                    gsmSiteNameList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(gsmSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
            mainDict,gsmDataDict={},{}
            if not gsmData_df.empty:
                # gsmData_df=gsmData_df[(~gsmData_df['gsmSiteName'].isin(offaireSiteList))&(~gsmData_df['gsmSiteName'].isin(newSiteList))&(gsmData_df['CellStatus']==True)].copy()
                # gsmData_df=gsmData_df[(~gsmData_df['gsmSiteName'].isin(offaireSiteList))&(gsmData_df['CellStatus']==True)].copy()
                gsmData_df=gsmData_df[(~gsmData_df['gsmSiteName'].isin(offaireSiteList))].copy()
                gsmData_df=gsmData_df.drop_duplicates()
                gsmData_df.reset_index(inplace=True,drop=True)
            if not gsmData_df.empty:
                gsmData_df.fillna('',inplace=True)
                gsmData_df['color']=''
                gsmData_df.loc[((gsmData_df['CellName'].str[-2]!='R')&(gsmData_df['CellStatus']==True)),'color']='#00ff00' #Gsm==>Green
                gsmData_df.loc[((gsmData_df['CellName'].str[-2]=='R')),'color']='#ffaaaa' #Relocation==>Violet
                gsmData_df.loc[((gsmData_df['gsmSiteName'].isin(newSiteList))),'color']='#ff0000' #Gsm==>Red
                gsmData_df=gsmData_df[(gsmData_df['color']!='')].copy()
            if not gsmData_df.empty:
                gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                gsmData_df['SectorName']=''
                gsmData_df['SectorName']=gsmData_df['CellName']
                gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','BCCH900','BCCH1800','color','CellStatus','PlanStatus'])
                gsmData_df=gsmData_df.drop_duplicates() 
                gsmData_df.reset_index(inplace=True,drop=True)
                gsmDataSourceDict=gsmData_df.to_dict(orient='records')
                gsmDataDict['type']='FeatureCollection'
                gsmDataDict['provinceName']=provinceName
                gsmDataDict['layerType']='Gsm'
                gsmDataDict['requestID']=requestID
                featuresDictList=[]
                for item in gsmDataSourceDict:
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
                gsmDataDict['features']=featuresDictList
            mainDict['GSM']=gsmDataDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',gsmSiteNameList)
        else:
            mainDict['GSM']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',gsmSiteNameList)  
    except:return('OperationError',[])
def umtsLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsSiteNameList=[]
        if ('U900C1' in tecList)|('U900C2' in tecList)|('U2100C1' in tecList)|('U2100C2' in tecList)|('U2100C3' in tecList):
            if ('ALL' in siteNameList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(umtsData_df):
                    umtsData_df.reset_index(inplace=True,drop=True)
                    umtsSiteNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            else:
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(umtsData_df):
                    umtsData_df.reset_index(inplace=True,drop=True)
                    umtsSiteNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            # if ('ALL' in siteNameList):
            #     if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if len(umtsData_df):
            #         umtsData_df.reset_index(inplace=True,drop=True)
            #         umtsSiteNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            # else:
            #     if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if len(umtsData_df):
            #         umtsData_df.reset_index(inplace=True,drop=True)
            #         umtsSiteNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(umtsSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            mainDict={}
            u900UmtsDataDict,u2100UmtsDataDict={},{}
            if not umtsData_df.empty:
                # umtsData_df=umtsData_df[(~umtsData_df['umtsSiteName'].isin(offaireSiteList))&(~umtsData_df['umtsSiteName'].isin(newSiteList))&(umtsData_df['CellStatus']==True)].copy()
                # umtsData_df=umtsData_df[(~umtsData_df['umtsSiteName'].isin(offaireSiteList))&(umtsData_df['CellStatus']==True)].copy()
                umtsData_df=umtsData_df[(~umtsData_df['umtsSiteName'].isin(offaireSiteList))].copy()
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
            if len(umtsData_df)>0:
                umtsData_df.fillna('',inplace=True)
                # umtsData_df.to_csv('testdfsfd.csv')
                umtsData_df['color']=''
                umtsData_df.loc[(((umtsData_df['CellName'].str[2:4]=='2U')|(umtsData_df['CellName'].str[2:4]=='5U')|(umtsData_df['CellName'].str[2:4]=='8U'))&(umtsData_df['CellName'].str[-3]!='R')&(umtsData_df['CellStatus']==True)),'color']='#bee8ff' #Umts==>Blue
                umtsData_df.loc[(((umtsData_df['CellName'].str[2:4]=='1U')|(umtsData_df['CellName'].str[2:4]=='4U')|(umtsData_df['CellName'].str[2:4]=='7U'))&(umtsData_df['CellName'].str[-3]!='R')&(umtsData_df['CellStatus']==True)),'color']='#0070ff' #Umts==>Blue
                umtsData_df.loc[((umtsData_df['CellName'].str[-3]=='R')),'color']='#ffaaaa' #Relocation==>Violet
                umtsData_df.loc[((umtsData_df['umtsSiteName'].isin(newSiteList))),'color']='#ff0000' #Umts==>Red
                umtsData_df=umtsData_df[umtsData_df['color']!=''].copy()
            if len(umtsData_df)>0:
                umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df['SectorName']=''
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]
                umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','RNC','CellStatus','PlanStatus'])
                umtsData_df=umtsData_df.drop_duplicates() 
                umtsData_df.reset_index(inplace=True,drop=True)
                u900Data_df=umtsData_df.loc[((umtsData_df['CellName'].str[2:4]=='2U')|(umtsData_df['CellName'].str[2:4]=='5U')|(umtsData_df['CellName'].str[2:4]=='8U')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                u900Data_df=u900Data_df.drop_duplicates()
                u900Data_df.reset_index(inplace=True,drop=True)
                if len(u900Data_df)>0:
                    umts900DataDict=u900Data_df.to_dict(orient='records')
                    u900UmtsDataDict['type']='FeatureCollection'
                    u900UmtsDataDict['provinceName']=provinceName
                    u900UmtsDataDict['layerType']='Umts'
                    u900UmtsDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in umts900DataDict:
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
                    u900UmtsDataDict['features']=featuresDictList
                u2100Data_df=umtsData_df.loc[(((umtsData_df['CellName'].str[2:4]=='1U')|(umtsData_df['CellName'].str[2:4]=='4U')|(umtsData_df['CellName'].str[2:4]=='7U'))&(umtsData_df['CellName'].str[-3]!='R')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                u2100Data_df=u2100Data_df.drop_duplicates()
                u2100Data_df.reset_index(inplace=True,drop=True)
                if len(u2100Data_df)>0:
                    umts2100DataDict=u2100Data_df.to_dict(orient='records')
                    u2100UmtsDataDict['type']='FeatureCollection'
                    u2100UmtsDataDict['provinceName']=provinceName
                    u2100UmtsDataDict['layerType']='Umts'
                    u2100UmtsDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in umts2100DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],2,item['Latitude'],item['Longitude'],item['Azimuth']) #Umts=>sizeNo=2
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    u2100UmtsDataDict['features']=featuresDictList
            mainDict['Umts900']=u900UmtsDataDict
            mainDict['Umts2100']=u2100UmtsDataDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',umtsSiteNameList)
        else:
            mainDict['Umts900']={}
            mainDict['Umts2100']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',umtsSiteNameList)
    except:return('OperationError',[])
def lteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        lteSiteNameList=[]
        if ('L1800C1' in tecList)|('L1800C2' in tecList)|('L2100C1' in tecList)|('L2100C2' in tecList)|('L2100C3' in tecList)|('L2300C1' in tecList)|('L2300C2' in tecList)|('L2300C3' in tecList)|('L2600C1' in tecList)|('L2600C2' in tecList):
            if ('ALL' in siteNameList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(lteData_df):
                    lteData_df.reset_index(inplace=True,drop=True)
                    lteSiteNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            else:
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(lteData_df):
                    lteData_df.reset_index(inplace=True,drop=True)
                    lteSiteNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            # if ('ALL' in siteNameList):
            #     if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2300C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if len(lteData_df):
            #         lteData_df.reset_index(inplace=True,drop=True)
            #         lteSiteNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            # else:
            #     if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2300C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
            #     if len(lteData_df):
            #         lteData_df.reset_index(inplace=True,drop=True)
            #         lteSiteNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(lteSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
            mainDict={}
            l1800LteDataDict,l2100LteDataDict,l2300LteDataDict,l2600LteDataDict={},{},{},{}
            if not lteData_df.empty:
            #     lteData_df=lteData_df[(~lteData_df['lteSiteName'].isin(offaireSiteList))&(~lteData_df['lteSiteName'].isin(newSiteList))&(lteData_df['CellStatus']==True)].copy()
            #     lteData_df=lteData_df[(~lteData_df['lteSiteName'].isin(offaireSiteList))&(lteData_df['CellStatus']==True)].copy()
                lteData_df=lteData_df[(~lteData_df['lteSiteName'].isin(offaireSiteList))].copy()
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
            if len(lteData_df)>0:
                lteData_df.fillna('',inplace=True)
                lteData_df['color']=''
                lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&(lteData_df['CellName'].str[-3]!='R')&(lteData_df['CellStatus']==True)),'color']='#ffaa00' #Lte==>Blue
                lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&(lteData_df['CellName'].str[-3]!='R')&(lteData_df['CellStatus']==True)),'color']='#ffff00' #Lte==>Blue
                lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&(lteData_df['CellName'].str[-3]!='R')&(lteData_df['CellStatus']==True)),'color']='#ff007f' #Lte==>Blue
                lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&(lteData_df['CellName'].str[-3]!='R')&(lteData_df['CellStatus']==True)),'color']='#550055' #Lte==>Blue
                lteData_df.loc[((lteData_df['CellName'].str[-3]=='R')),'color']='#ffaaaa' #Relocation==>Violet
                lteData_df.loc[((lteData_df['lteSiteName'].isin(newSiteList))),'color']='#ff0000' #Lte==>Red
                lteData_df=lteData_df[lteData_df['color']!=''].copy()
            if len(lteData_df)>0:
                lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                lteData_df['SectorName']=''
                lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]
                lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','Vendor','CellStatus','PlanStatus'])
                lteData_df=lteData_df.drop_duplicates() 
                lteData_df.reset_index(inplace=True,drop=True)
                l1800Data_df=lteData_df.loc[((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l1800Data_df=l1800Data_df.drop_duplicates()
                l1800Data_df.reset_index(inplace=True,drop=True)
                if len(l1800Data_df)>0:
                    lte1800DataDict=l1800Data_df.to_dict(orient='records')
                    l1800LteDataDict['type']='FeatureCollection'
                    l1800LteDataDict['provinceName']=provinceName
                    l1800LteDataDict['layerType']='Lte'
                    l1800LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte1800DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],3,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=3
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l1800LteDataDict['features']=featuresDictList
                l2100Data_df=lteData_df.loc[((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l2100Data_df=l2100Data_df.drop_duplicates()
                l2100Data_df.reset_index(inplace=True,drop=True)
                if len(l2100Data_df)>0:
                    lte2100DataDict=l2100Data_df.to_dict(orient='records')
                    l2100LteDataDict['type']='FeatureCollection'
                    l2100LteDataDict['provinceName']=provinceName
                    l2100LteDataDict['layerType']='Lte'
                    l2100LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte2100DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],4,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=4
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l2100LteDataDict['features']=featuresDictList
                l2300Data_df=lteData_df.loc[(lteData_df['CellName'].str[2:4]=='5L'),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l2300Data_df=l2300Data_df.drop_duplicates()
                l2300Data_df.reset_index(inplace=True,drop=True)
                if len(l2300Data_df)>0:
                    lte2300DataDict=l2300Data_df.to_dict(orient='records')
                    l2300LteDataDict['type']='FeatureCollection'
                    l2300LteDataDict['provinceName']=provinceName
                    l2300LteDataDict['layerType']='Lte'
                    l2300LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte2300DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],5,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=5
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l2300LteDataDict['features']=featuresDictList
                l2600Data_df=lteData_df.loc[((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l2600Data_df=l2600Data_df.drop_duplicates()
                l2600Data_df.reset_index(inplace=True,drop=True)
                if len(l2600Data_df)>0:
                    lte2600DataDict=l2600Data_df.to_dict(orient='records')
                    l2600LteDataDict['type']='FeatureCollection'
                    l2600LteDataDict['provinceName']=provinceName
                    l2600LteDataDict['layerType']='Lte'
                    l2600LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte2600DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],6,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=6
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l2600LteDataDict['features']=featuresDictList
            mainDict['Lte1800']=l1800LteDataDict
            mainDict['Lte2100']=l2100LteDataDict
            mainDict['Lte2300']=l2300LteDataDict
            mainDict['Lte2600']=l2600LteDataDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',lteSiteNameList)
        else:
            mainDict['Lte1800']={}
            mainDict['Lte2100']={}
            mainDict['Lte2300']={}
            mainDict['Lte2600']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',lteSiteNameList)
    except:return('OperationError',[])
def nrLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        nrSiteNameList=[]
        mainDict={}
        if ('N3500' in tecList):
            if 'ALL' in siteNameList:
                nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))
            else:
                nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))
            if len(nrData_df):
                nrData_df.reset_index(inplace=True,drop=True)
                nrSiteNameList=list(dict.fromkeys(list(nrData_df['nrSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(nrSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
            mainDict={}
            nrDict={}
            if not nrData_df.empty:
                # nrData_df=nrData_df[(~nrData_df['nrSiteName'].isin(offaireSiteList))&(~nrData_df['nrSiteName'].isin(newSiteList))&(nrData_df['CellStatus']==True)].copy()
                # nrData_df=nrData_df[(~nrData_df['nrSiteName'].isin(offaireSiteList))&(nrData_df['CellStatus']==True)].copy()
                nrData_df=nrData_df[(~nrData_df['nrSiteName'].isin(offaireSiteList))].copy()
                nrData_df=nrData_df.drop_duplicates()
                nrData_df.reset_index(inplace=True,drop=True)
            if len(nrData_df)>0:
                nrData_df.fillna('',inplace=True)
                nrData_df['color']=''
                nrData_df.loc[((nrData_df['CellName'].str[-3]!='R')&(nrData_df['CellStatus']==True)),'color']='#00ffff' #nr==>Blue
                nrData_df.loc[((nrData_df['CellName'].str[-3]=='R')),'color']='#ffaaaa' #Relocation==>Violet
                nrData_df.loc[((nrData_df['nrSiteName'].isin(newSiteList))),'color']='#ff0000' #nr==>Red
                nrData_df=nrData_df[nrData_df['nrSiteName']!=''].copy()
            if len(nrData_df)>0:
                nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                nrData_df['SectorName']=''
                nrData_df['SectorName']=nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-2]
                nrData_df=nrData_df.reindex(columns=['SectorName','Latitude','Longitude','Azimuth','color'])
                nrData_df=nrData_df.drop_duplicates() 
                nrData_df.reset_index(inplace=True,drop=True)
                nrDataDict=nrData_df.to_dict(orient='records')
                nrDict['type']='FeatureCollection'
                nrDict['provinceName']=provinceName
                nrDict['layerType']='Nr'
                nrDict['requestID']=requestID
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
                    geometryDict['coordinates']=polygonPoint(item['SectorName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])
                    featuresDict['geometry']=geometryDict
                    featuresDictList.append(featuresDict)
                nrDict['features']=featuresDictList
            mainDict['5G']=nrDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',nrSiteNameList)
        else:
            mainDict['5G']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',nrSiteNameList)
    except:return('OperationError',[])
def repeaterLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        repeaterData_df=pd.DataFrame()
        if 'ALL' in siteNameList:repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({},{'_id':False})))
        else:repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({'Name':{'$in':siteNameList}},{'_id':False})))
        repeaterData_df=repeaterData_df.drop_duplicates()
        repeaterData_df.reset_index(inplace=True,drop=True)
        mainDict={}
        repeaterDict={}
        if len(repeaterData_df)>0:
            repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
            repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            repeaterData_df['NumberOfAntenna']=repeaterData_df['NumberOfAntenna'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            repeaterDataDict=repeaterData_df.to_dict(orient='records')
            repeaterDict['type']='FeatureCollection'
            repeaterDict['provinceName']=provinceName
            repeaterDict['layerType']='Repeater'
            repeaterDict['requestID']=requestID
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
            repeaterDict['features']=featuresDictList
        mainDict['Repeater']=repeaterDict
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        return('ResponceOK')
    except:return('OperationError')
def gsmNewSiteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmSiteNameList=[]
        if ('G900' in tecList)|('G1800' in tecList):
            if ('ALL' in siteNameList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH900':{'$ne':''}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH1800':{'$ne':''}},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(gsmData_df):
                    gsmData_df.reset_index(inplace=True,drop=True)
                    gsmSiteNameList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
            else:
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':siteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':siteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Latitude':True,'Longitude':True,'Azimuth':True,'BSC':True,'BCCH900':True,'BCCH1800':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(gsmData_df):
                    gsmData_df.reset_index(inplace=True,drop=True)
                    gsmSiteNameList=list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(gsmSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
        if not siteData_df.empty:
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
            mainDict,gsmDataDict={},{}
            if not gsmData_df.empty:
                gsmData_df=gsmData_df[gsmData_df['gsmSiteName'].isin(newSiteList)].copy()
                gsmData_df=gsmData_df.drop_duplicates()
                gsmData_df.reset_index(inplace=True,drop=True)
            if not gsmData_df.empty:
                gsmData_df.fillna('',inplace=True)
                gsmData_df['color']='#ff0000' #Gsm==>Red
                gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                gsmData_df['SectorName']=''
                gsmData_df['SectorName']=gsmData_df['CellName']
                gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','BCCH900','BCCH1800','color','CellStatus','PlanStatus'])
                gsmData_df=gsmData_df.drop_duplicates() 
                gsmData_df.reset_index(inplace=True,drop=True)
                gsmDataSourceDict=gsmData_df.to_dict(orient='records')
                gsmDataDict['type']='FeatureCollection'
                gsmDataDict['provinceName']=provinceName
                gsmDataDict['layerType']='Gsm'
                gsmDataDict['requestID']=requestID
                featuresDictList=[]
                for item in gsmDataSourceDict:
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
                gsmDataDict['features']=featuresDictList
            mainDict['NewSiteGSM']=gsmDataDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',gsmSiteNameList)
        else:
            mainDict['NewSiteGSM']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',gsmSiteNameList)
    except:return('OperationError',[])
def umtsNewSiteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsSiteNameList=[]
        if ('U900C1' in tecList)|('U900C2' in tecList)|('U2100C1' in tecList)|('U2100C2' in tecList)|('U2100C3' in tecList):
            if ('ALL' in siteNameList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(umtsData_df):
                    umtsData_df.reset_index(inplace=True,drop=True)
                    umtsSiteNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            else:
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'RNC':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(umtsData_df):
                    umtsData_df.reset_index(inplace=True,drop=True)
                    umtsSiteNameList=list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(umtsSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            mainDict={}
            u900UmtsDataDict,u2100UmtsDataDict={},{}
            if not umtsData_df.empty:
                umtsData_df=umtsData_df[umtsData_df['umtsSiteName'].isin(newSiteList)].copy()
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
            if len(umtsData_df)>0:
                umtsData_df.fillna('',inplace=True)
                umtsData_df['color']='#ff0000' #Umts==>Red
                umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df['SectorName']=''
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]
                umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','RNC','CellStatus','PlanStatus'])
                umtsData_df=umtsData_df.drop_duplicates() 
                umtsData_df.reset_index(inplace=True,drop=True)
                u900Data_df=umtsData_df.loc[((umtsData_df['CellName'].str[2:4]=='2U')|(umtsData_df['CellName'].str[2:4]=='5U')|(umtsData_df['CellName'].str[2:4]=='8U')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                u900Data_df=u900Data_df.drop_duplicates()
                u900Data_df.reset_index(inplace=True,drop=True)
                if len(u900Data_df)>0:
                    umts900DataDict=u900Data_df.to_dict(orient='records')
                    u900UmtsDataDict['type']='FeatureCollection'
                    u900UmtsDataDict['provinceName']=provinceName
                    u900UmtsDataDict['layerType']='Umts'
                    u900UmtsDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in umts900DataDict:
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
                    u900UmtsDataDict['features']=featuresDictList
                u2100Data_df=umtsData_df.loc[(((umtsData_df['CellName'].str[2:4]=='1U')|(umtsData_df['CellName'].str[2:4]=='4U')|(umtsData_df['CellName'].str[2:4]=='7U'))&(umtsData_df['CellName'].str[-3]!='R')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                u2100Data_df=u2100Data_df.drop_duplicates()
                u2100Data_df.reset_index(inplace=True,drop=True)
                if len(u2100Data_df)>0:
                    umts2100DataDict=u2100Data_df.to_dict(orient='records')
                    u2100UmtsDataDict['type']='FeatureCollection'
                    u2100UmtsDataDict['provinceName']=provinceName
                    u2100UmtsDataDict['layerType']='Umts'
                    u2100UmtsDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in umts2100DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],2,item['Latitude'],item['Longitude'],item['Azimuth']) #Umts=>sizeNo=2
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    u2100UmtsDataDict['features']=featuresDictList
            mainDict['NewSiteUmts900']=u900UmtsDataDict
            mainDict['NewSiteUmts2100']=u2100UmtsDataDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',umtsSiteNameList)
        else:
            mainDict['NewSiteUmts900']={}
            mainDict['NewSiteUmts2100']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',umtsSiteNameList)
    except:return('OperationError',[])
def lteNewSiteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        lteSiteNameList=[]
        if ('L1800C1' in tecList)|('L1800C2' in tecList)|('L2100C1' in tecList)|('L2100C2' in tecList)|('L2100C3' in tecList)|('L2300C1' in tecList)|('L2300C2' in tecList)|('L2300C3' in tecList)|('L2600C1' in tecList)|('L2600C2' in tecList):
            if ('ALL' in siteNameList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(lteData_df):
                    lteData_df.reset_index(inplace=True,drop=True)
                    lteSiteNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            else:
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2300C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':siteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))],axis=0)
                if len(lteData_df):
                    lteData_df.reset_index(inplace=True,drop=True)
                    lteSiteNameList=list(dict.fromkeys(list(lteData_df['lteSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(lteSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
            mainDict={}
            l1800LteDataDict,l2100LteDataDict,l2300LteDataDict,l2600LteDataDict={},{},{},{}
            if not lteData_df.empty:
                lteData_df=lteData_df[lteData_df['lteSiteName'].isin(newSiteList)].copy()
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
            if len(lteData_df)>0:
                lteData_df.fillna('',inplace=True)
                lteData_df['color']='#ff0000' #Lte==>Red
                lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                lteData_df['SectorName']=''
                lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]
                lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','SectorName','Latitude','Longitude','Azimuth','color','Vendor','CellStatus','PlanStatus'])
                lteData_df=lteData_df.drop_duplicates() 
                lteData_df.reset_index(inplace=True,drop=True)
                l1800Data_df=lteData_df.loc[((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l1800Data_df=l1800Data_df.drop_duplicates()
                l1800Data_df.reset_index(inplace=True,drop=True)
                if len(l1800Data_df)>0:
                    lte1800DataDict=l1800Data_df.to_dict(orient='records')
                    l1800LteDataDict['type']='FeatureCollection'
                    l1800LteDataDict['provinceName']=provinceName
                    l1800LteDataDict['layerType']='Lte'
                    l1800LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte1800DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],3,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=3
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l1800LteDataDict['features']=featuresDictList
                l2100Data_df=lteData_df.loc[((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l2100Data_df=l2100Data_df.drop_duplicates()
                l2100Data_df.reset_index(inplace=True,drop=True)
                if len(l2100Data_df)>0:
                    lte2100DataDict=l2100Data_df.to_dict(orient='records')
                    l2100LteDataDict['type']='FeatureCollection'
                    l2100LteDataDict['provinceName']=provinceName
                    l2100LteDataDict['layerType']='Lte'
                    l2100LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte2100DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],4,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=4
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l2100LteDataDict['features']=featuresDictList
                l2300Data_df=lteData_df.loc[(lteData_df['CellName'].str[2:4]=='5L'),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l2300Data_df=l2300Data_df.drop_duplicates()
                l2300Data_df.reset_index(inplace=True,drop=True)
                if len(l2300Data_df)>0:
                    lte2300DataDict=l2300Data_df.to_dict(orient='records')
                    l2300LteDataDict['type']='FeatureCollection'
                    l2300LteDataDict['provinceName']=provinceName
                    l2300LteDataDict['layerType']='Lte'
                    l2300LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte2300DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],5,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=5
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l2300LteDataDict['features']=featuresDictList
                l2600Data_df=lteData_df.loc[((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L')),['SectorName','Latitude','Longitude','Azimuth','color']].copy()
                l2600Data_df=l2600Data_df.drop_duplicates()
                l2600Data_df.reset_index(inplace=True,drop=True)
                if len(l2600Data_df)>0:
                    lte2600DataDict=l2600Data_df.to_dict(orient='records')
                    l2600LteDataDict['type']='FeatureCollection'
                    l2600LteDataDict['provinceName']=provinceName
                    l2600LteDataDict['layerType']='Lte'
                    l2600LteDataDict['requestID']=requestID
                    featuresDictList=[]
                    for item in lte2600DataDict:
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SectorName']=item['SectorName']
                        propertiesDict['color']=item['color']
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonPoint(item['SectorName'],6,item['Latitude'],item['Longitude'],item['Azimuth']) #Lte=>sizeNo=6
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    l2600LteDataDict['features']=featuresDictList
            mainDict['NewSiteLte1800']=l1800LteDataDict
            mainDict['NewSiteLte2100']=l2100LteDataDict
            mainDict['NewSiteLte2300']=l2300LteDataDict
            mainDict['NewSiteLte2600']=l2600LteDataDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',lteSiteNameList)
        else:
            mainDict['NewSiteLte1800']={}
            mainDict['NewSiteLte2100']={}
            mainDict['NewSiteLte2300']={}
            mainDict['NewSiteLte2600']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',lteSiteNameList)
    except:return('OperationError',[])
def nrNewSiteLayerExport(jsonFileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameList:list,tecList:list,requestID:str):
    try:
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        nrSiteNameList=[]
        mainDict={}
        if ('N3500' in tecList):
            if 'ALL' in siteNameList:
                nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))
            else:
                nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False,'nrSiteName':True,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True,'Vendor':True,'CellStatus':True,'PlanStatus':True})))
            if len(nrData_df):
                nrData_df.reset_index(inplace=True,drop=True)
                nrSiteNameList=list(dict.fromkeys(list(nrData_df['nrSiteName'])))
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(nrSiteNameList))}},{'_id':False,'Site':True,'SiteStatus':True})))
            siteData_df=siteData_df.reindex(columns=['Site','SiteStatus'])
        if not siteData_df.empty:
            newSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
            offaireSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
        if not siteData_df.empty:
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
            mainDict={}
            nrDict={}
            if not nrData_df.empty:
                nrData_df=nrData_df[nrData_df['nrSiteName'].isin(newSiteList)].copy()
                nrData_df=nrData_df.drop_duplicates()
                nrData_df.reset_index(inplace=True,drop=True)
            if len(nrData_df)>0:
                nrData_df.fillna('',inplace=True)
                nrData_df['color']='#ff0000' #nr==>Red
                nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else x)
                nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                nrData_df['SectorName']=''
                nrData_df['SectorName']=nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-2]
                nrData_df=nrData_df.reindex(columns=['SectorName','Latitude','Longitude','Azimuth','color'])
                nrData_df=nrData_df.drop_duplicates() 
                nrData_df.reset_index(inplace=True,drop=True)
                nrDataDict=nrData_df.to_dict(orient='records')
                nrDict['type']='FeatureCollection'
                nrDict['provinceName']=provinceName
                nrDict['layerType']='Nr'
                nrDict['requestID']=requestID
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
                    geometryDict['coordinates']=polygonPoint(item['SectorName'],7,item['Latitude'],item['Longitude'],item['Azimuth'])
                    featuresDict['geometry']=geometryDict
                    featuresDictList.append(featuresDict)
                nrDict['features']=featuresDictList
            mainDict['NewSite5G']=nrDict
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',nrSiteNameList)
        else:
            mainDict['NewSite5G']={}
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
            return('ResponceOK',nrSiteNameList)
    except:return('OperationError',[])



def siteDataAllLayerExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        filterDict=list(dataFilter.keys())
        siteNameListDict={}
        siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName'],siteNameListDict['Repeater']=[],[],[],[],[],[]
        provinceName=str(dataFilter['provinceName']).lower()
        dbName=dbNameExport(provinceName)
        if 'SiteName' in filterDict:
            siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
            if len(siteNameList):
                while '' in siteNameList:
                    if '' in siteNameList:siteNameList.remove('')
                while ' ' in siteNameList:
                    if ' ' in siteNameList:siteNameList.remove(' ')
            siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName'],siteNameListDict['Repeater']=siteNameList,siteNameList,siteNameList,siteNameList,siteNameList,siteNameList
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
                    # nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'Vendor':{'$in':dataFilter['vendor']}},{'_id':False,'nrSiteName':True})))
                    # if len(nrData_df):nrSiteList=list(dict.fromkeys(list(nrData_df['nrSiteName'])))
                    # siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=list(dict.fromkeys(gsmSiteList+umtsSiteList+lteSiteList+nrSiteList)),gsmSiteList,umtsSiteList,lteSiteList,nrSiteList
                    siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName']=list(dict.fromkeys(gsmSiteList+umtsSiteList+lteSiteList+nrSiteList)),gsmSiteList,umtsSiteList,lteSiteList,lteSiteList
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
            else:siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName'],siteNameListDict['Repeater']=['ALL'],['ALL'],['ALL'],['ALL'],['ALL'],['ALL']
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['G900','G1800','U900C1','U900C2','U2100C1','U2100C2','U2100C3','L1800C1','L1800C2','L2100C1','L2100C2','L2300C1','L2300C2','L2300C3','L2600C1','L2600C2','N3500']
        gsmResStatus,gsmSiteList=gsmLayerExport('{}/gsm.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['gsmSiteName'],tecList,requestID)
        # gsmNewResStatus,gsmNewSiteList=gsmNewSiteLayerExport('{}/gsmNewSite.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['gsmSiteName'],tecList,requestID)
        umtsResStatus,umtsSiteList=umtsLayerExport('{}/umts.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['umtsSiteName'],tecList,requestID)
        # umtsNewResStatus,umtsNewSiteList=umtsNewSiteLayerExport('{}/umtsNewSite.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['umtsSiteName'],tecList,requestID)
        lteResStatus,lteSiteList=lteLayerExport('{}/lte.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['lteSiteName'],tecList,requestID)
        # lteNewResStatus,lteNewSiteList=lteNewSiteLayerExport('{}/lteNewSite.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['lteSiteName'],tecList,requestID)
        nrResStatus,nrSiteList=nrLayerExport('{}/nr.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['nrSiteName'],tecList,requestID)
        # nrNewResStatus,nrNewSiteList=nrNewSiteLayerExport('{}/nrNewSite.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['nrSiteName'],tecList,requestID)
        # siteLayerExport('{}/site.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,list(dict.fromkeys(list(gsmSiteList+gsmNewSiteList+umtsSiteList+umtsNewSiteList+lteSiteList+lteNewSiteList+nrSiteList+nrNewSiteList))),tecList,requestID)
        siteLayerExport('{}/site.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,list(dict.fromkeys(list(gsmSiteList+umtsSiteList+lteSiteList+nrSiteList))),tecList,requestID)
        repeaterLayerExport('{}/repeater.json'.format(folderAddress),mongoDbDataBaseUrl,provinceName,siteNameListDict['Repeater'],tecList,requestID)
        with open('{}/sitaLayerLastUpdate.json'.format(folderAddress),'w',encoding='utf-8') as outfile: json.dump({'siteLayerLastUpdate':'{}_{}'.format(dbName[0:2],datetime.now().strftime('%Y-%m-%d %H:%M'))},outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')
# reqBody={'provinceName':'Tehran','vendor':['Ericsson'],'BSC':['B049E'],'tec':['G900','G1800','U900C1','U900C2','U2100C1','U2100C2','U2100C3','L1800C1','L1800C2','L2100C1','L2100C2','L2300C1','L2300C2','L2300C3','L2600C1','L2600C2','N3500']}
# reqBody={'provinceName':'Tehran','tec':['G900','G1800']}
# reqBody={'provinceName':'Tehran','SiteName':['TH1053']}
# reqBody={'provinceName':'Tehran'}
# print(siteDataAllLayerExport('Export/Layer/test','mongodb://172.27.112.66:27017/','Tehran',reqBody,'test'))
# print(siteDataAllLayerExport('Export/Layer/test','mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran'},'test'))
# print(siteDataAllLayerExport('mongodb://172.27.112.66:27017/',{'provinceName':'Tehran','SiteName':['TH1053']}))

def planningSectorDataExport(mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        layerType,SectorName=dataFilter['layerType'],str(dataFilter['SectorName'])
        data_df=pd.DataFrame()
        if layerType=='GSM':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'gsmSiteName':siteName},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'HSN900':True,'HSN1800':True,'CellID':True,'MTilt':True,'ETilt':True,'CallSource':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[data_df['CellName']==SectorName].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='Umts900':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':siteName},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MaxPower':True,'PilotPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CallSource':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[((data_df['CellName'].str[2:4]=='2U')|(data_df['CellName'].str[2:4]=='5U')|(data_df['CellName'].str[2:4]=='8U'))&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='Umts2100':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':siteName},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MaxPower':True,'PilotPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CallSource':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[((data_df['CellName'].str[2:4]=='1U')|(data_df['CellName'].str[2:4]=='4U')|(data_df['CellName'].str[2:4]=='7U'))&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='Lte1800':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':siteName},{'_id':False,'CellName':True,'eNBId':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'MaxPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[((data_df['CellName'].str[2:4]=='2L')|(data_df['CellName'].str[2:4]=='8L'))&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='Lte2100':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':siteName},{'_id':False,'CellName':True,'eNBId':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'MaxPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[((data_df['CellName'].str[2:4]=='3L')|(data_df['CellName'].str[2:4]=='6L')|(data_df['CellName'].str[2:4]=='9L'))&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='Lte2300':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':siteName},{'_id':False,'CellName':True,'eNBId':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'MaxPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[(data_df['CellName'].str[2:4]=='5L')&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='Lte2600':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':siteName},{'_id':False,'CellName':True,'eNBId':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'MaxPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[((data_df['CellName'].str[2:4]=='1L')|(data_df['CellName'].str[2:4]=='7L'))&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
        elif layerType=='5G':
            siteName=SectorName[:-1]
            data_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':siteName},{'_id':False,'CellName':True,'gNBId':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'nRTAC':True,'PRACH':True,'PCI':True,'arfcnDl':True,'arfcnUl':True,'Bandwidth':True,'Technology':True,'MaxPower':True,'CellRange':True,'CellID':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lastChangeBy':True,'lastChangeDate':True,'updateWithArasDate':True,'updateWithDumpDate':True})))
            data_df=data_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate'])
            if len(data_df)>0:
                data_df=data_df[(data_df['CellName'].str[2:4]=='1N')&(data_df['CellName'].str[0:2]==SectorName[0:2])&(data_df['CellName'].str[4:9]==SectorName[2:])].copy()
                data_df=data_df.drop_duplicates()
                data_df.reset_index(inplace=True,drop=True)
                # print(data_df)
        if len(data_df)>0:
            data_df['lastChangeDate']=data_df['lastChangeDate'].apply(str)
            data_df['lastChangeDate']=data_df['lastChangeDate'].str[0:19]
            data_df['updateWithArasDate']=data_df['updateWithArasDate'].apply(str)
            data_df['updateWithArasDate']=data_df['updateWithArasDate'].str[0:19]
            data_df['updateWithDumpDate']=data_df['updateWithDumpDate'].apply(str)
            data_df['updateWithDumpDate']=data_df['updateWithDumpDate'].str[0:19]
            # data_df['lastChangeDate']=data_df['lastChangeDate'].apply(lambda x:x.strftime("%Y/%m/%d %H:%M:%S") if isinstance(x,pd.Timestamp) else str(x))
            # data_df['updateWithArasDate']=data_df['updateWithArasDate'].apply(lambda x:x.strftime("%Y/%m/%d %H:%M:%S") if isinstance(x,pd.Timestamp) else str(x))
            # data_df['updateWithDumpDate']=data_df['updateWithDumpDate'].apply(lambda x:x.strftime("%Y/%m/%d %H:%M:%S") if isinstance(x,pd.Timestamp) else str(x))
        return('ResponceOK',data_df.to_dict(orient='records'))
    except:return('ValueError',[])

# reqBody={'provinceName':'Tehran','layerType':'5G','SectorName':'TH2634A'}
# print(planningSectorDataExport('mongodb://172.27.114.59:27017/','Tehran',reqBody,'test'))Z
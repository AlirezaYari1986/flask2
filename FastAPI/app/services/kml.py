from app.utils.workers import offload
import sys,os,pymongo,math,time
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

def kmlSiteNameListExport(mongoDbDataBaseUrl:str,dataFilter:dict):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        filterDict=list(dataFilter.keys())
        siteNameListDict={}
        siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName'],siteNameListDict['repeaterName']=[],[],[],[],[],[]
        provinceName=str(dataFilter['provinceName']).lower()
        dbName=dbNameExport(provinceName)
        if 'SiteName' in filterDict:
            siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
            if len(siteNameList):
                while '' in siteNameList:
                    if '' in siteNameList:siteNameList.remove('')
                while ' ' in siteNameList:
                    if ' ' in siteNameList:siteNameList.remove(' ')
            siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName'],siteNameListDict['repeaterName']=siteNameList,siteNameList,siteNameList,siteNameList,siteNameList,siteNameList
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
            else:siteNameListDict['Site'],siteNameListDict['gsmSiteName'],siteNameListDict['umtsSiteName'],siteNameListDict['lteSiteName'],siteNameListDict['nrSiteName'],siteNameListDict['repeaterName']=['ALL'],['ALL'],['ALL'],['ALL'],['ALL'],['ALL']
        return('ResponceOK',siteNameListDict)
    # except:return('ValueError','OperationError')
# print(siteNameListLayerExport('mongodb://localhost:27017/',{'provinceName':'Tehran','vendor':['Ericsson']}))
# print(siteNameListLayerExport('mongodb://localhost:27017/',{'provinceName':'Tehran','SiteName':['TH1053']}))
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

@offload
def kmlExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        documentName=datetime.now().strftime('%Y_%m_%d')
        fileAddress='{}/{}({}).kml'.format(folderAddress,dbName[0:2],documentName)
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmCellID_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        repeaterData_df=pd.DataFrame()
        if len(siteNameDict['gsmSiteName'])>0:
            gsmSiteNameList=siteNameDict['gsmSiteName']
            if ('ALL' in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True})))
            elif ('ALL' in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH900':{'$ne':''}},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH1800':{'$ne':''}},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'gsmSiteName':{'$in':gsmSiteNameList}},{'_id':False,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'gsmSiteName':True})))
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['umtsSiteName'])>0:
            umtsSiteNameList=siteNameDict['umtsSiteName']
            if ('ALL' in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))
            elif ('ALL' in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'4$'}}]},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'4$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':{'$in':umtsSiteNameList}},{'_id':False,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'LAC':True,'PSC':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'umtsSiteName':True})))
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['lteSiteName'])>0:
            lteSiteNameList=siteNameDict['lteSiteName']
            if ('ALL' in lteSiteNameList)&('ALL' in tecList):
                lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))
            elif ('ALL' in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' in tecList):lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':{'$in':lteSiteNameList}},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'lteSiteName':True})))
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['nrSiteName'])>0:
            nrSiteNameList=siteNameDict['nrSiteName']
            if ('ALL' in nrSiteNameList)&('ALL' in tecList):
                nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True})))
            elif ('ALL' in nrSiteNameList)&('ALL' not in tecList):
                if ('N3500C1' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True})))],axis=0)
                if ('N3500C2' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True})))],axis=0)
            elif ('ALL' not in nrSiteNameList)&('ALL' not in tecList):
                if ('N3500C1' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'lteSiteName':{'$in':nrSiteNameList}},{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True})))],axis=0)
                if ('N3500C2' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'lteSiteName':{'$in':nrSiteNameList}},{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True})))],axis=0)
            elif ('ALL' not in nrSiteNameList)&('ALL' in tecList):nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':nrSiteNameList}},{'_id':False,'CellName':True,'Vendor':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'nRTAC':True,'PRACH':True,'PCI':True,'Technology':True,'MTilt':True,'ETilt':True,'CellStatus':True,'PlanStatus':True,'nrSiteName':True})))
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['repeaterName'])>0:
            repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({},{'_id':False,'Name':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'SiteName':True,'TowerHeight':True,'SiteLocationStatus':True,'Technology':True,'Comments':True})))
            repeaterData_df=repeaterData_df.drop_duplicates()
            repeaterData_df.reset_index(inplace=True,drop=True)
        siteNameList=[]
        if len(gsmData_df)>0:
            siteNameList.extend(list(gsmData_df['gsmSiteName']))
            gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if len(umtsData_df)>0:
            siteNameList.extend(list(umtsData_df['umtsSiteName']))
            umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if len(lteData_df)>0:siteNameList.extend(list(lteData_df['lteSiteName']))
        if len(nrData_df)>0:siteNameList.extend(list(nrData_df['nrSiteName']))
        siteNameList=list(dict.fromkeys(list(siteNameList)))
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'TowerType':True,'SiteName':True,'TowerHeight':True,'SiteStatus':True,'Comments':True})))
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','City','SiteType','TowerType','SiteName','TowerHeight','SiteStatus','Comments'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        if len(repeaterData_df)>0:
            repeaterData_df=repeaterData_df.reindex(columns=['Name','Longitude','Latitude','City','SiteType','SiteName','TowerHeight','SiteLocationStatus','Technology','Comments'])
            repeaterData_df=repeaterData_df.drop_duplicates()
            repeaterData_df.reset_index(inplace=True,drop=True)
        else:repeaterData_df=repeaterData_df.reindex(columns=['Name','Longitude','Latitude','City','SiteType','SiteName','TowerHeight','SiteLocationStatus','Technology','Comments'])
        if (len(siteData_df)>0)&(len(gsmData_df)>0):siteData_df=siteData_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='left',left_on='Site',right_on='gsmSiteName')
        if (len(siteData_df)>0)&(len(umtsData_df)>0):siteData_df=siteData_df.merge(umtsData_df[['umtsSiteName','RNC']].copy(),how='left',left_on='Site',right_on='umtsSiteName')
        if len(siteData_df)>0:
            siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
            siteData_df=siteData_df[(siteData_df['Latitude']!='')&(siteData_df['Longitude']!='')].copy()
            siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','City','BSC','RNC','SiteType','TowerType','SiteName','TowerHeight','SiteStatus','Comments'])
            siteData_df=siteData_df.drop_duplicates()
            siteData_df.reset_index(inplace=True,drop=True)
        if len(siteData_df)>0:
            if len(gsmData_df)>0:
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
                gsmData_df.reset_index(inplace=True,drop=True)
            if len(gsmData_df)>0:
                gsmData_df=gsmData_df.merge(gsmCellID_df,how='left',on='CellName')
                gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
                gsmData_df=gsmData_df.drop_duplicates()
                gsmData_df.reset_index(inplace=True,drop=True)
            else:gsmData_df=pd.DataFrame(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','BCCH900','BCCH1800','MAL900','MAL1800','MTilt','ETilt','CellStatus','PlanStatus','gsmSiteName'])
            if len(umtsData_df)>0:
                umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
                umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
                umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
                umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else x)
                umtsData_df=umtsData_df[(umtsData_df['Latitude']!='')&(umtsData_df['Longitude']!='')&(umtsData_df['Azimuth']!='')].copy()
                umtsData_df.reset_index(inplace=True,drop=True)
            if len(umtsData_df)>0:
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]
                umtsData_df=umtsData_df.merge(umtsCellID_df,how='left',on='CellName')
                umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
            else:umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','LAC','PSC','UarfcnDl','UarfcnUl','MTilt','ETilt','CellStatus','PlanStatus','umtsSiteName'])
            if len(lteData_df)>0:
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
                lteData_df.reset_index(inplace=True,drop=True)
            if len(lteData_df)>0:
                lteData_df=lteData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
            else:lteData_df=pd.DataFrame(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','DivisionDuplex','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
            if len(nrData_df)>0:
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
                nrData_df.reset_index(inplace=True,drop=True)
            if len(nrData_df)>0:
                nrData_df=nrData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','Technology','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                nrData_df=nrData_df.drop_duplicates()
                nrData_df.reset_index(inplace=True,drop=True)
            else:nrData_df=nrData_df.reindex(columns=['CellName','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','nRTAC','PRACH','PCI','Technology','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
            NewSiteList,OffairSiteList,relocationSiteList=[],[],[]
            OffairSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='offair','Site'].values.tolist()))
            NewSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site'].values.tolist()))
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
                gsmCellData_df=gsmData_df[(gsmData_df['CellStatus'])&(~(gsmData_df['gsmSiteName'].isin(NewSiteList)))&(~(gsmData_df['gsmSiteName'].isin(OffairSiteList)))].copy()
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
                umtsCellData_df=umtsData_df[(umtsData_df['CellStatus'])&(~(umtsData_df['umtsSiteName'].isin(NewSiteList)))&(~(umtsData_df['umtsSiteName'].isin(OffairSiteList)))].copy()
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
                lteCellData_df=lteData_df[(lteData_df['CellStatus'])&(~(lteData_df['lteSiteName'].isin(NewSiteList)))&(~(lteData_df['lteSiteName'].isin(OffairSiteList)))].copy()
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
                nrCellData_df=nrData_df[(nrData_df['CellStatus'])&(~(nrData_df['nrSiteName'].isin(NewSiteList)))&(~(nrData_df['nrSiteName'].isin(OffairSiteList)))].copy()
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-1]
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
            # NewSiteList=list(dict.fromkeys(siteData_df.loc[siteData_df['SiteStatus']=='newsite','Site']))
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
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-1]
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
                nrCellData_df['nrTransmitter']=nrCellData_df['CellName'].str[:-1]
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

# start_time=time.time()
# reqBody={'provinceName':'Tehran','vendor':['Ericsson']}
# # reqBody={'provinceName':'Tehran'}
# print(kmlExport('KML.kml','mongodb://localhost:27017/','Tehran',kmlSiteNameListExport('mongodb://localhost:27017/',reqBody)[1],reqBody))
# print(time.time()-start_time)
from app.utils.workers import offload
import sys,os,pymongo,json,time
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

def siteNameListExport(mongoDbDataBaseUrl:str,dataFilter:dict):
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
# print(siteNameListLayerExport('mongodb://localhost:27017/',{'provinceName':'Tehran','SiteName':['TH1053']}))
@offload
def epExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict):
    # try:
        emptyTec_df=pd.DataFrame(columns=['Phase','Plan Status','Province','City(Aras_تقسیمات کشوری)','Physical Site ID','Latitude','Longitude','Site Name','Node Vendor','Status','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Site Type(Macro/Micro/Pico/IBS/COW site/Subway)','Indoor/Outdoor','Build Type','Tower type','Tower Height','Building Height','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','Antenna Gain (dBi)','RRU type','Site Address','Coverage Type','plan type','Comment','Is sharing','G900/G1800/U900/U2100/L1800/L2100/L2600','2G/U900/U2100/L1800/L2100/L2600'])
        emptyTec_df.to_csv(fileAddress,index=False,encoding='utf-8-sig')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        documentName=datetime.now().strftime('%Y-%m-%d')
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        arasData_df=pd.DataFrame()
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmCellID_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        if len(siteNameDict['gsmSiteName'])>0:
            gsmSiteNameList=siteNameDict['gsmSiteName']
            if ('ALL' in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellStatus':True},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MTilt':True,'ETilt':True})))
            elif ('ALL' in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MTilt':True,'ETilt':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MTilt':True,'ETilt':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MTilt':True,'ETilt':True})))
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['umtsSiteName'])>0:
            umtsSiteNameList=siteNameDict['umtsSiteName']
            if ('ALL' in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellStatus':True},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))
            elif ('ALL' in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Longitude':True,'Latitude':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'MTilt':True,'ETilt':True})))
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['lteSiteName'])>0:
            lteSiteNameList=siteNameDict['lteSiteName']
            if ('ALL' in lteSiteNameList)&('ALL' in tecList):
                lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))
            elif ('ALL' in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' in tecList):lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Longitude':True,'Latitude':True,'Vendor':True,'Azimuth':True,'AntennaHeight':True,'AntennaType':True,'CellID':True,'PCI':True,'PRACH':True,'TAC':True,'EarfcnDl':True,'EarfcnUl':True,'DivisionDuplex':True,'Bandwidth':True,'MTilt':True,'ETilt':True})))
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        siteNameList=[]
        if not gsmData_df.empty:
            siteNameList.extend(list(gsmData_df['gsmSiteName']))
            gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if not umtsData_df.empty:
            siteNameList.extend(list(umtsData_df['umtsSiteName']))
            umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if not lteData_df.empty:siteNameList.extend(list(lteData_df['lteSiteName']))
        siteNameList=list(dict.fromkeys(list(siteNameList)))
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'SiteType':True,'TowerType':True,'IndoorOutdoor':True,'SiteName':True,'TowerHeight':True,'BuildType':True,'SiteAddress':True,'Comments':True})))
        siteData_df=siteData_df.reindex(columns=['Site','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','Comments'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        arasData_df=pd.DataFrame(list(myclient['ArasData'][provinceName.title()].find({'Site':{'$in':siteNameList}},{'_id':False,'SectorName':True,'TransmitterName':True,'CellsNpoCoverage':True,'LocationCounty':True,'CellsAntennaGain':True})))
        arasData_df=arasData_df.reindex(columns=['SectorName','TransmitterName','CellsNpoCoverage','LocationCounty','CellsAntennaGain'])
        arasData_df=arasData_df.drop_duplicates()
        arasData_df.reset_index(inplace=True,drop=True)
        if not arasData_df.empty:
            arasData_df=arasData_df.reindex(columns=['SectorName','TransmitterName','CellsNpoCoverage','LocationCounty','CellsAntennaGain'])
            arasData_df=arasData_df.drop_duplicates()
            arasData_df.reset_index(inplace=True,drop=True)
        else:arasData_df=pd.DataFrame(columns=['SectorName','TransmitterName','CellsNpoCoverage','LocationCounty','CellsAntennaGain'])
        if not siteData_df.empty:
            siteData_df=siteData_df[(siteData_df['Site'].str[-1]!='R')].copy()
            siteData_df.reset_index(inplace=True,drop=True)
        if not siteData_df.empty:
            tec_df=pd.DataFrame()
            if not gsmData_df.empty:
                gsmData_df=gsmData_df[(gsmData_df['CellName'].str[-2]!='R')&(gsmData_df['BSC']!='')].copy()
                gsmData_df=gsmData_df.drop_duplicates()
                gsmData_df.reset_index(inplace=True,drop=True)
            if not gsmData_df.empty:
                gsmData_df['SectorName']=gsmData_df['CellName']
                gsmData_df=gsmData_df.merge(gsmCellID_df,how='left',on='CellName')
                gsmData_df[['Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','RAC ID','DL E/UARFCN','UL E/UARFCN','RRU type','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','MSC/MME Name','BSC/RNC/MSC/MME Location Center']]=['','','200KHz','1','','','','','','GSRHC','']
                gsmData_df.loc[gsmData_df['BSC'].str[-1]=='E','Node Vendor']='Ericsson'
                gsmData_df.loc[gsmData_df['BSC'].str[-1]=='H','Node Vendor']='Huawei'
                gsmData_df.loc[gsmData_df['BSC'].str[-1]=='N','Node Vendor']='Nokia'
                gsmData_df.loc[gsmData_df['BCCH900']!='','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='GSM900'
                gsmData_df.loc[gsmData_df['BCCH1800']!='','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='GSM1800'
                gsmData_df['BCCH/PSC/PCI']=gsmData_df['BCCH900']
                gsmData_df.loc[gsmData_df['BCCH1800']!='','BCCH/PSC/PCI']=gsmData_df['BCCH1800']
                gsmData_df['Node ID']=gsmData_df['CellName']
                gsmData_df['Transmitter']=gsmData_df['CellName']
                gsmData_df.rename(columns={'gsmSiteName':'Physical Site ID','CellName':'Cell Name','CellID':'CELL ID','BSIC':'BSIC/PRACH','BSC':'BSC/RNC Name','LAC':'2G/3G/4G LAC,TAC ID','AntennaHeight':'Antenna Height','MTilt':'M tilt','ETilt':'E tilt','AntennaType':'Antenna Type'},inplace=True)
                gsm=gsmData_df.groupby('Physical Site ID')['SectorName'].agg(list)
                gsmData_df['Len']=gsmData_df['Physical Site ID'].map(gsm)
                gsmData_df['Len']=gsmData_df['Len'].apply(lambda a: list(dict.fromkeys(a)))
                gsmData_df['Len']=gsmData_df['Len'].apply(lambda a: len(a)).apply(str)
                gsmData_df['cellTec']='Gsm'
                gsmData_df=gsmData_df.reindex(columns=['SectorName','Physical Site ID','Latitude','Longitude','Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','RRU type','Len','cellTec'])
                gsmArasData_df=arasData_df.loc[(arasData_df['TransmitterName'].str[3]=='G'),['SectorName','CellsNpoCoverage','LocationCounty','CellsAntennaGain']].copy()
                gsmData_df=gsmData_df.merge(gsmArasData_df,how='inner',on='SectorName')
                gsmData_df=gsmData_df.drop_duplicates()
                gsmData_df.reset_index(inplace=True,drop=True)
            else:gsmData_df=pd.DataFrame(columns=['SectorName','Physical Site ID','Latitude','Longitude','Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','RRU type','Len','CellsNpoCoverage','LocationCounty','CellsAntennaGain'])
            if not umtsData_df.empty:
                umtsData_df=umtsData_df[(umtsData_df['CellName'].str[-3]!='R')&(umtsData_df['RNC']!='')].copy()
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
            if not umtsData_df.empty:
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]
                umtsData_df=umtsData_df.merge(umtsCellID_df,how='left',on='CellName')
                umtsData_df[['Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','RAC ID','RRU type','BSIC/PRACH','E NodeB ID(L1800/L2100/L2600)','MSC/MME Name']]=['','','5MHz','50','','','','GSRHC']
                umtsData_df.loc[umtsData_df['RNC'].str[-1]=='E','Node Vendor']='Ericsson'
                umtsData_df.loc[umtsData_df['RNC'].str[-1]=='H','Node Vendor']='Huawei'
                umtsData_df.loc[umtsData_df['RNC'].str[-1]=='N','Node Vendor']='Nokia'
                umtsData_df.loc[((umtsData_df['CellName'].str[2:4]=='1U')|(umtsData_df['CellName'].str[2:4]=='4U')|(umtsData_df['CellName'].str[2:4]=='7U')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='U2100'
                umtsData_df.loc[((umtsData_df['CellName'].str[2:4]=='2U')|(umtsData_df['CellName'].str[2:4]=='5U')|(umtsData_df['CellName'].str[2:4]=='8U')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='U900'
                umtsData_df['Node ID']=umtsData_df['CellName'].str[:-2]
                umtsData_df['Transmitter']=umtsData_df['CellName'].str[:-1]
                umtsData_df.rename(columns={'umtsSiteName':'Physical Site ID','CellName':'Cell Name','CellID':'CELL ID','RNC':'BSC/RNC Name','LAC':'2G/3G/4G LAC,TAC ID','AntennaHeight':'Antenna Height','MTilt':'M tilt','ETilt':'E tilt','AntennaType':'Antenna Type','UarfcnDl':'DL E/UARFCN','UarfcnUl':'UL E/UARFCN','PSC':'BCCH/PSC/PCI'},inplace=True)
                umts=umtsData_df.groupby('Physical Site ID')['SectorName'].agg(list)
                umtsData_df['Len']=umtsData_df['Physical Site ID'].map(umts)
                umtsData_df['Len']=umtsData_df['Len'].apply(lambda a: list(dict.fromkeys(a)))
                umtsData_df['Len']=umtsData_df['Len'].apply(lambda a: len(a)).apply(str)
                umtsData_df['cellTec']='Umts'
                umtsData_df=umtsData_df.reindex(columns=['SectorName','Physical Site ID','Latitude','Longitude','Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','RRU type','Len','cellTec'])
                umtsArasData_df=arasData_df.loc[(arasData_df['TransmitterName'].str[3]=='U'),['SectorName','CellsNpoCoverage','LocationCounty','CellsAntennaGain']].copy()
                umtsData_df=umtsData_df.merge(umtsArasData_df,how='inner',on='SectorName')
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
                # print(umtsData_df)
            else:umtsData_df=pd.DataFrame(columns=['SectorName','Physical Site ID','Latitude','Longitude','Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','RRU type','Len','CellsNpoCoverage','LocationCounty','CellsAntennaGain'])
            if not lteData_df.empty:
                lteData_df=lteData_df[(lteData_df['CellName'].str[-3]!='R')].copy()
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
            if not lteData_df.empty:
                lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]
                lteData_df[['Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','RAC ID','RRU type','MSC/MME Name']]=['','','50','','GSRHC']
                lteData_df.loc[((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='L2600'
                lteData_df.loc[((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='L1800'
                lteData_df.loc[((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='L2100'
                lteData_df.loc[((lteData_df['CellName'].str[2:4]=='5L')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='L2300'
                lteData_df.loc[((lteData_df['CellName'].str[2:4]=='4L')),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='L900'
                # lteData_df.loc[(lteData_df['DivisionDuplex']=='TDD'),'Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)']='L2300'
                lteData_df['Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)']=lteData_df['Bandwidth'].str[:-3]+'MHz'
                
                # lteData_df.loc[(lteData_df['Bandwidth']=='5000'),'Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)']='5MHz'
                # lteData_df.loc[(lteData_df['Bandwidth']=='10000'),'Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)']='10MHz'
                # lteData_df.loc[(lteData_df['Bandwidth']=='15000'),'Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)']='15MHz'
                # lteData_df.loc[(lteData_df['Bandwidth']=='20000'),'Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)']='20MHz'
                lteData_df['Node ID']=lteData_df['CellName'].str[:-2]
                lteData_df['Transmitter']=lteData_df['CellName'].str[:-1]
                lteData_df.rename(columns={'lteSiteName':'Physical Site ID','Vendor':'Node Vendor','CellName':'Cell Name','CellID':'CELL ID','eNBId':'E NodeB ID(L1800/L2100/L2600)','PCI':'BCCH/PSC/PCI','PRACH':'BSIC/PRACH','TAC':'2G/3G/4G LAC,TAC ID','AntennaHeight':'Antenna Height','MTilt':'M tilt','ETilt':'E tilt','AntennaType':'Antenna Type','EarfcnDl':'DL E/UARFCN','EarfcnUl':'UL E/UARFCN'},inplace=True)
                lte=lteData_df.groupby('Physical Site ID')['SectorName'].agg(list)
                lteData_df['Len']=lteData_df['Physical Site ID'].map(lte)
                lteData_df['Len']=lteData_df['Len'].apply(lambda a: list(dict.fromkeys(a)))
                lteData_df['Len']=lteData_df['Len'].apply(lambda a: len(a)).apply(str)
                lteData_df['cellTec']='Lte'
                lteData_df=lteData_df.reindex(columns=['SectorName','Physical Site ID','Latitude','Longitude','Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','RRU type','Len','cellTec'])
                lteArasData_df=arasData_df.loc[(arasData_df['TransmitterName'].str[3]=='L'),['SectorName','CellsNpoCoverage','LocationCounty','CellsAntennaGain']].copy()
                lteData_df=lteData_df.merge(lteArasData_df,how='inner',on='SectorName')
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
            else:lteData_df=pd.DataFrame(columns=['SectorName','Physical Site ID','Latitude','Longitude','Node Vendor','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','RRU type','Len','CellsNpoCoverage','LocationCounty','CellsAntennaGain'])
            tec_df=pd.concat([gsmData_df,umtsData_df,lteData_df],axis=0)
            tec_df=tec_df.drop_duplicates()
            tec_df.reset_index(inplace=True,drop=True)
            if not tec_df.empty:
                siteData_df[['Phase','Plan Status','Province']]=['Tehran','Swap','Tehran']
                tec_df=tec_df.merge(siteData_df[['Phase','Plan Status','Province','Site','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','Comments']],how='inner',left_on='Physical Site ID',right_on='Site')
                tec_df.rename(columns={'SiteName':'Site Name','SiteType':'Site Type(Macro/Micro/Pico/IBS/COW site/Subway)','IndoorOutdoor':'Indoor/Outdoor','BuildType':'Build Type','TowerType':'Tower type','TowerHeight':'Tower Height','Comments':'Comment','SiteAddress':'Site Address'},inplace=True)
                tec_df['Status']=tec_df['Comment']
                tec_df[['Is sharing','G900/G1800/U900/U2100/L1800/L2100/L2600','2G/U900/U2100/L1800/L2100/L2600']]=['','','']
                u=tec_df.groupby('Physical Site ID')['Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)'].agg(list)
                tec_df["G900/G1800/U900/U2100/L1800/L2100/L2600"] = tec_df["Physical Site ID"].map(u)
                tec_df["G900/G1800/U900/U2100/L1800/L2100/L2600"]=tec_df["G900/G1800/U900/U2100/L1800/L2100/L2600"].apply(lambda a: str(list(dict.fromkeys(a))))
                tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600']=tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600'].str.replace('[','')
                tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600']=tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600'].str.replace(']','')
                tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600']=tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600'].str.replace("'","")
                tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600']=tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600'].str.replace(',','/')
                tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600']=tec_df['G900/G1800/U900/U2100/L1800/L2100/L2600'].str.replace(' ','')
                tec_df.rename(columns={'LocationCounty':'City(Aras_تقسیمات کشوری)','CellsAntennaGain':'Antenna Gain (dBi)','CellsNpoCoverage':'Coverage Type',},inplace=True)
                tec_df=tec_df.reindex(columns=['Phase','Plan Status','Province','City(Aras_تقسیمات کشوری)','Physical Site ID','Latitude','Longitude','Site Name','Node Vendor','Status','Technology(G900/G1800/U900/U2100/L1800/L2100/L2600)','Bandwidth(G900/G1800/U900/U2100/L1800/L2100/L2600)','Node ID','Transmitter','Cell Name','CELL ID','E NodeB ID(L1800/L2100/L2600)','BCCH/PSC/PCI','BSIC/PRACH','BSC/RNC Name','MSC/MME Name','BSC/RNC/MSC/MME Location Center','2G/3G/4G LAC,TAC ID','RAC ID','DL E/UARFCN','UL E/UARFCN','Site Type(Macro/Micro/Pico/IBS/COW site/Subway)','Indoor/Outdoor','Build Type','Tower type','Tower Height','Building Height','Antenna Height','Azimuth','M tilt','E tilt','Antenna Type','Antenna Gain (dBi)','RRU type','Site Address','Coverage Type','plan type','Comment','Is sharing','G900/G1800/U900/U2100/L1800/L2100/L2600','2G/U900/U2100/L1800/L2100/L2600'])
                tec_df['Latitude']=tec_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['Longitude']=tec_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['CELL ID']=tec_df['CELL ID'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['E NodeB ID(L1800/L2100/L2600)']=tec_df['E NodeB ID(L1800/L2100/L2600)'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['BCCH/PSC/PCI']=tec_df['BCCH/PSC/PCI'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['BSIC/PRACH']=tec_df['BSIC/PRACH'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['2G/3G/4G LAC,TAC ID']=tec_df['2G/3G/4G LAC,TAC ID'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['RAC ID']=tec_df['RAC ID'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['DL E/UARFCN']=tec_df['DL E/UARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['UL E/UARFCN']=tec_df['UL E/UARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['Tower Height']=tec_df['Tower Height'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['Antenna Height']=tec_df['Antenna Height'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['Azimuth']=tec_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['M tilt']=tec_df['M tilt'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df['E tilt']=tec_df['E tilt'].apply(lambda x:float(x) if isDecimal(x) else x)
                tec_df.to_csv(fileAddress,index=False,encoding='utf-8-sig')
        return('ResponceOK')
    # except:return('ValueError')
# start_time=time.time()
# reqBody={'provinceName':'Tehran','vendor':['Ericsson']}
# reqBody={'provinceName':'Tehran'}
# print(epDataExport('epTest.xlsx','mongodb://localhost:27017/','Tehran',siteNameListExport('mongodb://localhost:27017/',reqBody)[1],reqBody))
# print(time.time()-start_time)
# epDataExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody,requestID)
@offload
def cellFileExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict):
    # try:
        with open(fileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        documentName=datetime.now().strftime('%Y-%m-%d')
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        arasData_df=pd.DataFrame()
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmCellID_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        if len(siteNameDict['gsmSiteName'])>0:
            gsmSiteNameList=siteNameDict['gsmSiteName']
            if ('ALL' in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellStatus':True},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))
            elif ('ALL' in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['umtsSiteName'])>0:
            umtsSiteNameList=siteNameDict['umtsSiteName']
            if ('ALL' in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellStatus':True},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))
            elif ('ALL' in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True})))
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['lteSiteName'])>0:
            lteSiteNameList=siteNameDict['lteSiteName']
            if ('ALL' in lteSiteNameList)&('ALL' in tecList):
                lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))
            elif ('ALL' in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' in tecList):lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True,'TAC':True})))
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        siteNameList=[]
        if not gsmData_df.empty:
            siteNameList.extend(list(gsmData_df['gsmSiteName']))
            gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if not umtsData_df.empty:
            siteNameList.extend(list(umtsData_df['umtsSiteName']))
            umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if not lteData_df.empty:siteNameList.extend(list(lteData_df['lteSiteName']))
        siteNameList=list(dict.fromkeys(list(siteNameList)))
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        if not siteData_df.empty:
            siteData_df=siteData_df[(siteData_df['Site'].str[-1]!='R')].copy()
            siteData_df.reset_index(inplace=True,drop=True)
        if not siteData_df.empty:
            if not gsmData_df.empty:
                gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','Azimuth','LAC','BSIC','BCCH900','BCCH1800'])
                gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                gsmData_df=gsmData_df.drop_duplicates() 
                gsmData_df.reset_index(inplace=True,drop=True)
                if len(gsmCellID_df)>0:
                    gsmCellID_df=gsmCellID_df.reindex(columns=['CellName','CellID'])
                    gsmCellID_df=gsmCellID_df.drop_duplicates() 
                    gsmCellID_df.reset_index(inplace=True,drop=True)
                else:gsmCellID_df=pd.DataFrame(columns=['CellName','CellID'])
                gsmData_df=gsmData_df.merge(gsmCellID_df,how='inner',on='CellName')
                gsmCellData_df=gsmData_df.merge(siteData_df,how='inner',left_on='gsmSiteName',right_on='Site')
                gsmCellData_df['BeamWidth']='60'
                gsmCellData_df.loc[gsmCellData_df['BCCH900']!='','BCCH']=gsmCellData_df['BCCH900']
                gsmCellData_df.loc[gsmCellData_df['BCCH1800']!='','BCCH']=gsmCellData_df['BCCH1800']
                gsmCellData_df.loc[gsmCellData_df['BCCH900']!='','BcchBand']='900'
                gsmCellData_df.loc[gsmCellData_df['BCCH1800']!='','BcchBand']='1800'
                gsmCellData_df['BSIC']=gsmCellData_df['BSIC'].apply(lambda x:float(x) if isDecimal(x) else '')
                gsmCellData_df=gsmCellData_df[gsmCellData_df['BSIC']!=''].copy()
                gsmCellData_df['NCC']=gsmCellData_df['BSIC']//10
                gsmCellData_df['BCC']=gsmCellData_df['BSIC']%10
                gsmCellData_df['NCC']=gsmCellData_df['NCC'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                gsmCellData_df['BCC']=gsmCellData_df['BCC'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                gsmCellData_df['BSIC']=gsmCellData_df['BSIC'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                gsmCellData_df=gsmCellData_df[((gsmCellData_df['BSIC']!='')&(gsmCellData_df['NCC']!='')&(gsmCellData_df['BCC']!=''))].copy()
                gsmCellData_df=gsmCellData_df.reindex(columns=['gsmSiteName','CellName','Longitude','Latitude','Azimuth','BeamWidth','BCCH','BcchBand','NCC','BCC','LAC','CellID'])
                gsmCellData_df=gsmCellData_df.drop_duplicates() 
                gsmCellData_df.reset_index(inplace=True,drop=True)
            else:gsmCellData_df=pd.DataFrame(columns=['gsmSiteName','CellName','Longitude','Latitude','Azimuth','BeamWidth','BCCH','BcchBand','NCC','BCC','LAC','CellID'])
            if not umtsData_df.empty:
                umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','Azimuth','LAC','PSC','UarfcnDl','URA'])
                umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
                if len(umtsCellID_df)>0:
                    umtsCellID_df=umtsCellID_df.reindex(columns=['CellName','CellID'])
                    umtsCellID_df=umtsCellID_df.drop_duplicates() 
                    umtsCellID_df.reset_index(inplace=True,drop=True)
                else:umtsCellID_df=pd.DataFrame(columns=['CellName','CellID'])
                umtsData_df=umtsData_df.merge(umtsCellID_df,how='inner',on='CellName')
                umtsCellData_df=umtsData_df.merge(siteData_df,how='inner',left_on='umtsSiteName',right_on='Site')
                umtsCellData_df.reset_index(inplace=True,drop=True)
                umtsCellData_df['BeamWidth']='60'
                if not umtsCellData_df.empty:
                    umtsCellData_df.loc[umtsCellData_df['CellName'].str[-2]=='A','SectorID']='1'
                    umtsCellData_df.loc[umtsCellData_df['CellName'].str[-2]=='B','SectorID']='2'
                    umtsCellData_df.loc[umtsCellData_df['CellName'].str[-2]=='C','SectorID']='3'
                    umtsCellData_df.loc[umtsCellData_df['CellName'].str[-2]=='D','SectorID']='4'
                    umtsCellData_df.loc[umtsCellData_df['CellName'].str[-2]=='E','SectorID']='5'
                    umtsCellData_df.loc[umtsCellData_df['CellName'].str[-2]=='F','SectorID']='6'
                umtsCellData_df=umtsCellData_df.reindex(columns=['umtsSiteName','CellName','SectorID','Longitude','Latitude','Azimuth','BeamWidth','PSC','LAC','CellID','UarfcnDl','URA'])
                umtsCellData_df=umtsCellData_df.drop_duplicates() 
                umtsCellData_df.reset_index(inplace=True,drop=True)
            else:umtsCellData_df=pd.DataFrame(columns=['umtsSiteName','CellName','SectorID','Longitude','Latitude','Azimuth','BeamWidth','PSC','LAC','CellID','UarfcnDl','URA'])
            if not umtsData_df.empty:
                lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','Azimuth','TAC','PCI','EarfcnDl','CellID'])
                lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                lteData_df=lteData_df.drop_duplicates() 
                lteData_df.reset_index(inplace=True,drop=True)
                lteCellData_df=lteData_df.merge(siteData_df,how='inner',left_on='lteSiteName',right_on='Site')
                lteCellData_df['PCI']=lteCellData_df['PCI'].apply(lambda x:float(x) if isDecimal(x) else '')
                lteCellData_df=lteCellData_df[lteCellData_df['PCI']!=''].copy()
                lteCellData_df['SSS']=lteCellData_df['PCI']//3
                lteCellData_df['PSS']=lteCellData_df['PCI']%3
                lteCellData_df['SSS']=lteCellData_df['SSS'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                lteCellData_df['PSS']=lteCellData_df['PSS'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                lteCellData_df['PCI']=lteCellData_df['PCI'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                lteCellData_df=lteCellData_df[((lteCellData_df['PCI']!='')&(lteCellData_df['SSS']!='')&(lteCellData_df['PSS']!=''))].copy()
                lteCellData_df['BeamWidth']='60'
                lteCellData_df=lteCellData_df.reindex(columns=['lteSiteName','CellName','Longitude','Latitude','Azimuth','TAC','CellID','BeamWidth','EarfcnDl','PCI','SSS','PSS'])
                lteCellData_df=lteCellData_df.drop_duplicates() 
                lteCellData_df.reset_index(inplace=True,drop=True)
            else:lteCellData_df=pd.DataFrame(columns=['lteSiteName','CellName','Longitude','Latitude','Azimuth','TAC','CellID','BeamWidth','EarfcnDl','PCI','SSS','PSS'])
            # nrData_df=nrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus'])
            # nrData_df=nrData_df.drop_duplicates()
            # nrData_df.reset_index(inplace=True,drop=True)
            CellFileFile=open(fileAddress,'w',encoding='utf-8')
            CellFileFile.write('<?xml version="1.0" encoding="UTF-8"?>\n<TEMS_CELL_EXPORT xmlns:dataType="http://www.ascom.com/networktesting/dataTypes" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="TEMSCell.xsd" VERSION="1.2">\n\t<GENERATED_DATE>{}</GENERATED_DATE>\n'.format(documentName))
            CellFileFile.write('\t<WCDMA VERSION="1.1">\n\t\t<CELL_LIST NET_OPERATOR="MCI">')
            if (len(umtsCellData_df)>0):
                for i in range(0,len(umtsCellData_df['CellName']),1):
                    umtsCellName,sectorID,umtsCellID,lat,long,azimuth,beamWidth,umtsLAC,umtsPsc,uarfcnDl,ura=umtsCellData_df.loc[i,'CellName'],umtsCellData_df.loc[i,'SectorID'],umtsCellData_df.loc[i,'CellID'],umtsCellData_df.loc[i,'Latitude'],umtsCellData_df.loc[i,'Longitude'],umtsCellData_df.loc[i,'Azimuth'],umtsCellData_df.loc[i,'BeamWidth'],umtsCellData_df.loc[i,'LAC'],umtsCellData_df.loc[i,'PSC'],umtsCellData_df.loc[i,'UarfcnDl'],umtsCellData_df.loc[i,'URA']
                    CellFileFile.write('\n\t\t\t<WCDMA_CELL>\n\t\t\t\t<CELLNAME SYSTEM_TYPE="WCDMA">{}</CELLNAME>\n\t\t\t\t<CELL_NUMBER>{}</CELL_NUMBER>\n\t\t\t\t<CELL_TYPE>String</CELL_TYPE>\n\t\t\t\t<LOCALCELLID>{}</LOCALCELLID>\n\t\t\t\t<POSITION>\n\t\t\t\t\t<GEODETIC_DATUM>WGS84</GEODETIC_DATUM>\n\t\t\t\t\t<LATITUDE>{}</LATITUDE>\n\t\t\t\t\t<LONGITUDE>{}</LONGITUDE>\n\t\t\t\t</POSITION>\n\t\t\t\t<ANTENNA>\n\t\t\t\t\t<DIRECTION>{}</DIRECTION>\n\t\t\t\t\t<BEAM_WIDTH>{}</BEAM_WIDTH>\n\t\t\t\t</ANTENNA>\n\t\t\t\t<RAC>50</RAC>\n\t\t\t\t<CGI>\n\t\t\t\t\t<MCC>432</MCC>\n\t\t\t\t\t<MNC_LENGTH>2</MNC_LENGTH>\n\t\t\t\t\t<MNC>11</MNC>\n\t\t\t\t\t<LAC>{}</LAC>\n\t\t\t\t\t<CI>{}</CI>\n\t\t\t\t</CGI>\n\t\t\t\t<SC>{}</SC>\n\t\t\t\t<UARFCN_DL>{}</UARFCN_DL>\n\t\t\t\t<URA>{}</URA>\n\t\t\t\t<CPICH_POWER>330</CPICH_POWER>\n\t\t\t\t<MAX_TX_POWER>460</MAX_TX_POWER>\n\t\t\t\t<NODE_B>Base Station 1</NODE_B>\n\t\t\t\t<NODE_B_STATUS>Operational</NODE_B_STATUS>\n\t\t\t</WCDMA_CELL>'.format(umtsCellName,sectorID,umtsCellID,lat,long,azimuth,beamWidth,umtsLAC,umtsCellID,umtsPsc,uarfcnDl,ura))
            CellFileFile.write('\n\t\t</CELL_LIST>\n\t</WCDMA>')
            CellFileFile.write('\n\t<LTE>\n\t\t<CELL_LIST NET_OPERATOR="MCI">')
            if (len(lteCellData_df)>0):
                for i in range(0,len(lteCellData_df['CellName']),1):
                    lteCellName,earfcnDl,lat,long,sssID,pssID,lteTAC,lteCellID,azimuth=lteCellData_df.loc[i,'CellName'],lteCellData_df.loc[i,'EarfcnDl'],lteCellData_df.loc[i,'Latitude'],lteCellData_df.loc[i,'Longitude'],lteCellData_df.loc[i,'SSS'],lteCellData_df.loc[i,'PSS'],lteCellData_df.loc[i,'TAC'],lteCellData_df.loc[i,'CellID'],lteCellData_df.loc[i,'Azimuth']
                    CellFileFile.write('\n\t\t\t<LTE_CELL>\n\t\t\t\t<CELLNAME SYSTEM_TYPE="LTE">{}</CELLNAME>\n\t\t\t\t<EARFCN_DL>{}</EARFCN_DL>\n\t\t\t\t<POSITION>\n\t\t\t\t\t<GEODETIC_DATUM>WGS84</GEODETIC_DATUM>\n\t\t\t\t\t<LATITUDE>{}</LATITUDE>\n\t\t\t\t\t<LONGITUDE>{}</LONGITUDE>\n\t\t\t\t</POSITION>\n\t\t\t\t<PCI>{}</PCI>\n\t\t\t\t<PCIG>{}</PCIG>\n\t\t\t\t<LTE_CGI>\n\t\t\t\t\t<MCC>432</MCC>\n\t\t\t\t\t<MNC>11</MNC>\n\t\t\t\t\t<TAC>{}</TAC>\n\t\t\t\t\t<CI>{}</CI>\n\t\t\t\t</LTE_CGI>\n\t\t\t\t<ANTENNA>\n\t\t\t\t\t<DIRECTION>{}</DIRECTION>\n\t\t\t\t\t<BEAM_WIDTH>60</BEAM_WIDTH>\n\t\t\t\t</ANTENNA>\n\t\t\t</LTE_CELL>'.format(lteCellName,earfcnDl,lat,long,pssID,sssID,lteTAC,lteCellID,azimuth))
            CellFileFile.write('\n\t\t</CELL_LIST>\n\t</LTE>')
            CellFileFile.write('\n\t<GSM>\n\t\t<CELL_LIST NET_OPERATOR="MCI">')
            if (len(gsmCellData_df)>0):
                for i in range(0,len(gsmCellData_df['CellName']),1):
                    gsmCellName,lat,long,gsmBcch,bcchBand,ncc,bcc,gsmLAC,gsmCellID,azimuth,beamWidth=gsmCellData_df.loc[i,'CellName'],gsmCellData_df.loc[i,'Latitude'],gsmCellData_df.loc[i,'Longitude'],gsmCellData_df.loc[i,'BCCH'],gsmCellData_df.loc[i,'BcchBand'],gsmCellData_df.loc[i,'NCC'],gsmCellData_df.loc[i,'BCC'],gsmCellData_df.loc[i,'LAC'],gsmCellData_df.loc[i,'CellID'],gsmCellData_df.loc[i,'Azimuth'],gsmCellData_df.loc[i,'BeamWidth']
                    CellFileFile.write('\n\t\t\t<GSM_CELL>\n\t\t\t\t<CELLNAME SYSTEM_TYPE="GSM">{}</CELLNAME>\n\t\t\t\t<POSITION>\n\t\t\t\t\t<GEODETIC_DATUM>WGS84</GEODETIC_DATUM>\n\t\t\t\t\t<LATITUDE>{}</LATITUDE>\n\t\t\t\t\t<LONGITUDE>{}</LONGITUDE>\n\t\t\t\t</POSITION>\n\t\t\t\t<CHANNEL_INFO>\n\t\t\t\t\t<BCCH>\n\t\t\t\t\t\t<ARFCN>{}</ARFCN>\n\t\t\t\t\t\t<BAND>GSM {}</BAND>\n\t\t\t\t\t</BCCH>\n\t\t\t\t</CHANNEL_INFO>\n\t\t\t\t<BSIC>\n\t\t\t\t\t<NCC>{}</NCC>\n\t\t\t\t\t<BCC>{}</BCC>\n\t\t\t\t</BSIC>\n\t\t\t\t<CGI>\n\t\t\t\t\t<MCC>432</MCC>\n\t\t\t\t\t<MNC>11</MNC>\n\t\t\t\t\t<MNC_LENGTH>2</MNC_LENGTH>\n\t\t\t\t\t<LAC>{}</LAC>\n\t\t\t\t\t<CI>{}</CI>\n\t\t\t\t</CGI>\n\t\t\t\t<ANTENNA>\n\t\t\t\t\t<DIRECTION>{}</DIRECTION>\n\t\t\t\t\t<BEAM_WIDTH>{}</BEAM_WIDTH>\n\t\t\t\t</ANTENNA>\n\t\t\t</GSM_CELL>'.format(gsmCellName,lat,long,gsmBcch,bcchBand,ncc,bcc,gsmLAC,gsmCellID,azimuth,beamWidth))
            CellFileFile.write('\n\t\t</CELL_LIST>\n\t</GSM>')
            CellFileFile.write('\n</TEMS_CELL_EXPORT>')
        return('ResponceOK')
    # except:return('ValueError')
# start_time=time.time()
# # reqBody={'provinceName':'Tehran','vendor':['Ericsson']}
# reqBody={'provinceName':'Tehran'}
# print(cellFileExport('cellFileTest.xml','mongodb://localhost:27017/','Tehran',siteNameListExport('mongodb://localhost:27017/',reqBody)[1],reqBody))
# print(time.time()-start_time)
@offload
def cellRefExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict):
    # try:
        with open(fileAddress,'w',encoding='utf-8') as outfile:pass
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        documentName=datetime.now().strftime('%Y-%m-%d')
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        arasData_df=pd.DataFrame()
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmCellID_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        if len(siteNameDict['gsmSiteName'])>0:
            gsmSiteNameList=siteNameDict['gsmSiteName']
            if ('ALL' in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellStatus':True},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))
            elif ('ALL' in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'CellStatus':True},{'gsmSiteName':{'$in':gsmSiteNameList}}]},{'_id':False,'gsmSiteName':True,'CellName':True,'Azimuth':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'BSIC':True})))
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['umtsSiteName'])>0:
            umtsSiteNameList=siteNameDict['umtsSiteName']
            if ('ALL' in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellStatus':True},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))
            elif ('ALL' in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' in tecList):
                umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellStatus':True},{'umtsSiteName':{'$in':umtsSiteNameList}}]},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'UarfcnDl':True})))
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['lteSiteName'])>0:
            lteSiteNameList=siteNameDict['lteSiteName']
            if ('ALL' in lteSiteNameList)&('ALL' in tecList):
                lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))
            elif ('ALL' in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'^.{2}8L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'^.{2}6L'}},{'CellName':{'$regex':'^.{2}9L'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'^.{2}7L'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' in tecList):lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellStatus':True},{'lteSiteName':{'$in':lteSiteNameList}}]},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Azimuth':True,'PCI':True,'EarfcnDl':True,'CellID':True})))
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        siteNameList=[]
        if not gsmData_df.empty:
            siteNameList.extend(list(gsmData_df['gsmSiteName']))
            gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if not umtsData_df.empty:
            siteNameList.extend(list(umtsData_df['umtsSiteName']))
            umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'CellName':True,'CellID':True})))
        if not lteData_df.empty:siteNameList.extend(list(lteData_df['lteSiteName']))
        siteNameList=list(dict.fromkeys(list(siteNameList)))
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        if not siteData_df.empty:
            siteData_df=siteData_df[(siteData_df['Site'].str[-1]!='R')].copy()
            siteData_df.reset_index(inplace=True,drop=True)
        if not siteData_df.empty:
            gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','Azimuth','LAC','BSIC','BCCH900','BCCH1800'])
            gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
            gsmData_df=gsmData_df.drop_duplicates() 
            gsmData_df.reset_index(inplace=True,drop=True)
            gsmCellID_df=gsmCellID_df.reindex(columns=['CellName','CellID'])
            gsmCellID_df=gsmCellID_df.drop_duplicates() 
            gsmCellID_df.reset_index(inplace=True,drop=True)
            gsmData_df=gsmData_df.merge(gsmCellID_df,how='inner',on='CellName')
            umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','Azimuth','LAC','PSC','UarfcnDl'])
            umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)
            umtsCellID_df=umtsCellID_df.reindex(columns=['CellName','CellID'])
            umtsCellID_df=umtsCellID_df.drop_duplicates() 
            umtsCellID_df.reset_index(inplace=True,drop=True)
            umtsData_df=umtsData_df.merge(umtsCellID_df,how='inner',on='CellName')
            lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Azimuth','PCI','EarfcnDl','CellID'])
            lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
            lteData_df=lteData_df.drop_duplicates() 
            lteData_df.reset_index(inplace=True,drop=True)
            # nrData_df=nrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus'])
            # nrData_df=nrData_df.drop_duplicates()
            # nrData_df.reset_index(inplace=True,drop=True)
            if not gsmData_df.empty:
                gsmSiteData_df=gsmData_df.merge(siteData_df,how='inner',left_on='gsmSiteName',right_on='Site')
                gsmSiteData_df['type']='GSM_Site'
                gsmSiteData_df['CellName']=gsmSiteData_df['Site']
                gsmSiteData_df=gsmSiteData_df.reindex(columns=['type','Site','CellName','Longitude','Latitude'])
                gsmSiteData_df=gsmSiteData_df.drop_duplicates() 
                gsmSiteData_df.reset_index(inplace=True,drop=True)
                gsmCellData_df=gsmData_df.copy()
                gsmCellData_df[['type','60','mcc','mnc','emptyColumn','BCCH']]=['GSM_Cell','60','432','11','','']
                gsmCellData_df.loc[gsmCellData_df['BCCH900']!='','BCCH']=gsmCellData_df['BCCH900']
                gsmCellData_df.loc[gsmCellData_df['BCCH1800']!='','BCCH']=gsmCellData_df['BCCH1800']
                gsmCellData_df=gsmCellData_df.reindex(columns=['type','gsmSiteName','CellName','Azimuth','60','emptyColumn','BCCH','mcc','mnc','LAC','CellID','BSIC'])
                gsmCellData_df=gsmCellData_df.drop_duplicates() 
                gsmCellData_df.reset_index(inplace=True,drop=True)
            else:
                gsmSiteData_df=pd.DataFrame(columns=['type','Site','CellName','Longitude','Latitude'])
                gsmCellData_df=pd.DataFrame(columns=['type','gsmSiteName','CellName','Azimuth','60','emptyColumn','BCCH','mcc','mnc','LAC','CellID','BSIC'])
            if not umtsData_df.empty:
                umtsSiteData_df=umtsData_df.merge(siteData_df,how='inner',left_on='umtsSiteName',right_on='Site')
                umtsSiteData_df['type']='WCDMA_Site'
                umtsSiteData_df['CellName']=umtsSiteData_df['Site']
                umtsSiteData_df.loc[umtsSiteData_df['RNC'].str[-1]=='E','Vendor']='Ericsson'
                umtsSiteData_df.loc[umtsSiteData_df['RNC'].str[-1]=='H','Vendor']='Huawei'
                umtsSiteData_df.loc[umtsSiteData_df['RNC'].str[-1]=='N','Vendor']='Nokia'
                umtsSiteData_df=umtsSiteData_df.reindex(columns=['type','Site','CellName','Longitude','Latitude','Vendor','RNC'])
                umtsSiteData_df=umtsSiteData_df.drop_duplicates() 
                umtsSiteData_df.reset_index(inplace=True,drop=True)
                umtsCellData_df=umtsData_df.copy()
                umtsCellData_df[['type','60','mcc','mnc','11','emptyColumn']]=['WCDMA_Cell','60','432','11','11','']
                umtsCellData_df=umtsCellData_df.reindex(columns=['type','umtsSiteName','CellName','Azimuth','60','emptyColumn','PSC','mcc','mnc','LAC','CellID','UarfcnDl','11'])
                umtsCellData_df=umtsCellData_df.drop_duplicates() 
                umtsCellData_df.reset_index(inplace=True,drop=True)
            else:
                umtsSiteData_df=pd.DataFrame(columns=['type','Site','CellName','Longitude','Latitude','Vendor','RNC'])
                umtsCellData_df=pd.DataFrame(columns=['type','umtsSiteName','CellName','Azimuth','60','emptyColumn','PSC','mcc','mnc','LAC','CellID','UarfcnDl','11'])
            if not lteData_df.empty:
                lteSiteData_df=lteData_df.merge(siteData_df,how='inner',left_on='lteSiteName',right_on='Site')
                lteSiteData_df['type']='LTE_Site'
                lteSiteData_df['CellName']=lteSiteData_df['Site']
                lteSiteData_df=lteSiteData_df.reindex(columns=['type','Site','CellName','Longitude','Latitude'])
                lteSiteData_df=lteSiteData_df.drop_duplicates() 
                lteSiteData_df.reset_index(inplace=True,drop=True)
                lteCellData_df=lteData_df.copy()
                lteCellData_df[['type','60','mcc','mnc','emptyColumn']]=['LTE_Cell','60','432','11','']
                lteCellData_df['eNBId']=lteCellData_df['eNBId'].apply(lambda x:float(x) if isDecimal(x) else '')
                lteCellData_df['CellID']=lteCellData_df['CellID'].apply(lambda x:float(x) if isDecimal(x) else '')
                lteCellData_df=lteCellData_df[((lteCellData_df['eNBId']!='')&(lteCellData_df['CellID']!=''))].copy()
                lteCellData_df['LteCellIndex']=256*lteCellData_df['eNBId']+lteCellData_df['CellID']
                lteCellData_df['LteCellIndex']=lteCellData_df['LteCellIndex'].apply(lambda x:str(int(float(x))) if isInt(x) else '')
                lteCellData_df=lteCellData_df[(lteCellData_df['LteCellIndex']!='')].copy()
                lteCellData_df=lteCellData_df.reindex(columns=['type','lteSiteName','CellName','Azimuth','60','emptyColumn','EarfcnDl','PCI','mcc','mnc','LteCellIndex'])
                lteCellData_df=lteCellData_df.drop_duplicates() 
                lteCellData_df.reset_index(inplace=True,drop=True)
            else:
                lteSiteData_df=pd.DataFrame(columns=['type','Site','CellName','Longitude','Latitude'])
                lteCellData_df=pd.DataFrame(columns=['type','lteSiteName','CellName','Azimuth','60','emptyColumn','EarfcnDl','PCI','mcc','mnc','LteCellIndex'])
            gsmSiteData_df=gsmSiteData_df.sort_values(['CellName'])
            gsmSiteData_df.rename(columns={'type':'A','Site':'B','CellName':'C','Latitude':'D','Longitude':'E'},inplace=True)
            gsmSiteData_df[['F','G','H','I','J','K','L','M']]=['','','','','','','','']
            gsmSiteData_df=gsmSiteData_df.drop_duplicates()
            gsmSiteData_df.reset_index(inplace=True,drop=True)
            umtsSiteData_df=umtsSiteData_df.sort_values(['CellName'])
            umtsSiteData_df.rename(columns={'type':'A','Site':'B','CellName':'C','Latitude':'D','Longitude':'E','Vendor':'F','RNC':'G'},inplace=True)
            umtsSiteData_df[['H','I','J','K','L','M']]=['','','','','','']
            umtsSiteData_df=umtsSiteData_df.drop_duplicates()
            umtsSiteData_df.reset_index(inplace=True,drop=True)
            lteSiteData_df=lteSiteData_df.sort_values(['CellName'])
            lteSiteData_df.rename(columns={'type':'A','Site':'B','CellName':'C','Latitude':'D','Longitude':'E'},inplace=True)
            lteSiteData_df[['F','G','H','I','J','K','L','M']]=['','','','','','','','']
            lteSiteData_df=lteSiteData_df.drop_duplicates()
            lteSiteData_df.reset_index(inplace=True,drop=True)
            gsmCellData_df=gsmCellData_df.sort_values(['CellName'])
            gsmCellData_df.rename(columns={'type':'A','gsmSiteName':'B','CellName':'C','Azimuth':'D','60':'E','emptyColumn':'F','BCCH':'G','mcc':'H','mnc':'I','LAC':'J','CellID':'K','BSIC':'L'},inplace=True)
            gsmCellData_df['M']=''
            gsmCellData_df=gsmCellData_df.drop_duplicates()
            gsmCellData_df.reset_index(inplace=True,drop=True)
            umtsCellData_df=umtsCellData_df.sort_values(['CellName'])
            umtsCellData_df.rename(columns={'type':'A','umtsSiteName':'B','CellName':'C','Azimuth':'D','60':'E','emptyColumn':'F','PSC':'G','mcc':'H','mnc':'I','LAC':'J','CellID':'K','UarfcnDl':'L','11':'M'},inplace=True)
            umtsCellData_df=umtsCellData_df.drop_duplicates()
            umtsCellData_df.reset_index(inplace=True,drop=True)
            lteCellData_df=lteCellData_df.sort_values(['CellName'])
            lteCellData_df.rename(columns={'type':'A','lteSiteName':'B','CellName':'C','Azimuth':'D','60':'E','emptyColumn':'F','EarfcnDl':'G','PCI':'H','mcc':'I','mnc':'J','LteCellIndex':'K'},inplace=True)
            lteCellData_df[['L','M']]=['','']
            lteCellData_df=lteCellData_df.drop_duplicates()
            lteCellData_df.reset_index(inplace=True,drop=True)
            finalUmts_df=pd.DataFrame()
            finalUmts_df=pd.concat([finalUmts_df,umtsSiteData_df,umtsCellData_df],axis=0)
            finalUmts_df=finalUmts_df.sort_values(['B','C'])
            finalUmts_df=finalUmts_df.drop_duplicates()
            finalUmts_df.reset_index(inplace=True,drop=True)
            finalLte_df=pd.DataFrame()
            finalLte_df=pd.concat([finalLte_df,lteSiteData_df,lteCellData_df],axis=0)
            finalLte_df=finalLte_df.sort_values(['B','C'])
            finalLte_df=finalLte_df.drop_duplicates()
            finalLte_df.reset_index(inplace=True,drop=True)
            finalGsm_df=pd.DataFrame()
            finalGsm_df=pd.concat([finalGsm_df,gsmSiteData_df,gsmCellData_df],axis=0)
            finalGsm_df=finalGsm_df.sort_values(['B','C'])
            finalGsm_df=finalGsm_df.drop_duplicates()
            finalGsm_df.reset_index(inplace=True,drop=True)
            final_df=pd.DataFrame()
            final_df=pd.concat([final_df,finalUmts_df,finalLte_df,finalGsm_df],axis=0)
            final_df.reset_index(inplace=True,drop=True)
            siteData_df=siteData_df.sort_values('Site')
            final_df=siteData_df.merge(final_df,how='inner',left_on='Site',right_on='B')
            final_df=final_df.reindex(columns=['A','B','C','D','E','F','G','H','I','J','K','L','M'])
            final_df.to_csv(fileAddress,header=None,index=None,sep='\t',mode='w')
            with open(fileAddress,'r+') as file: 
                originalContent=file.read() 
                file.seek(0, 0)
                file.write('; #NetworkData - datafile\n')
                file.write(originalContent)
        return('ResponceOK')
    # except:return('ValueError')
# start_time=time.time()
# reqBody={'provinceName':'Tehran','vendor':['Ericsson']}
# reqBody={'provinceName':'Tehran'}
# print(cellRefDataExport('cellRefTest.txt','mongodb://localhost:27017/','Tehran',siteNameListExport('mongodb://localhost:27017/',reqBody)[1],reqBody))
# print(time.time()-start_time)
# epDataExport,cellFileDataExport,cellRefDataExport
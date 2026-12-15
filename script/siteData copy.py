import warnings,pymongo,os,time
warnings.filterwarnings('ignore')
import pandas as pd
from shapely.geometry import Point,shape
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
    except:return(str(s))
def to_float(s):
    try:return(float(s))
    except:return(str(s))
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
def callSourceDetection(callSourceDict:dict,dataDict:dict):
    data_df=pd.DataFrame(dataDict)
    data_df['SiteCallSource']=''
    for item in callSourceDict:
        callSourceName=item['callSourceName']
        polygonType=item['polygonType']
        coordinates=item['coordinates']
        element={}
        element['type']=polygonType
        element['coordinates']=coordinates
        sourceSectorPolygon=shape(element)
        data_df.loc[data_df['point'].apply(sourceSectorPolygon.contains),'SiteCallSource']=callSourceName
    outDataDict=data_df.to_dict(orient='records')
    return(outDataDict)
def uraDetection(uraDict:dict,dataDict:dict):
    data_df=pd.DataFrame(dataDict)
    data_df['SiteURA']=''
    for item in uraDict:
        uraName=item['uraName']
        polygonType=item['polygonType']
        coordinates=item['coordinates']
        element={}
        element['type']=polygonType
        element['coordinates']=coordinates
        sourceSectorPolygon=shape(element)
        data_df.loc[data_df['point'].apply(sourceSectorPolygon.contains),'SiteURA']=uraName
    outDataDict=data_df.to_dict(orient='records')
    return(outDataDict)
def lteLocalCellID(dataDict:dict):
    lte_df=pd.DataFrame(dataDict)
    lte_df.loc[(lte_df['CellName'].str[-2]=='A'),'LocalCellID']=1
    lte_df.loc[(lte_df['CellName'].str[-2]=='B'),'LocalCellID']=2
    lte_df.loc[(lte_df['CellName'].str[-2]=='C'),'LocalCellID']=3
    lte_df.loc[(lte_df['CellName'].str[-2]=='D'),'LocalCellID']=4
    lte_df.loc[(lte_df['CellName'].str[-2]=='E'),'LocalCellID']=5
    lte_df.loc[(lte_df['CellName'].str[-2]=='F'),'LocalCellID']=6
    lte_df.loc[(lte_df['CellName'].str[-2]=='G'),'LocalCellID']=7
    lte_df.loc[(lte_df['CellName'].str[-2]=='H'),'LocalCellID']=8
    lte_df.loc[(lte_df['CellName'].str[-2]=='I'),'LocalCellID']=9
    lte_df.loc[(lte_df['CellName'].str[-1:]=='2'),'LocalCellID']=lte_df['LocalCellID']+50
    lte_df.loc[(lte_df['CellName'].str[-1:]=='3'),'LocalCellID']=lte_df['LocalCellID']+100
    lte_df.loc[(lte_df['CellName'].str[-1:]=='4'),'LocalCellID']=lte_df['LocalCellID']+150
    lte_df.loc[(lte_df['CellName'].str[-1:]=='5'),'LocalCellID']=lte_df['LocalCellID']+200
    lte_df.loc[(lte_df['CellName'].str[2:4]=='1L'),'CellID']=lte_df['LocalCellID']
    lte_df.loc[(lte_df['CellName'].str[2:4]=='2L'),'CellID']=lte_df['LocalCellID']+10
    lte_df.loc[(lte_df['CellName'].str[2:4]=='3L'),'CellID']=lte_df['LocalCellID']+20
    lte_df.loc[(lte_df['CellName'].str[2:4]=='4L'),'CellID']=lte_df['LocalCellID']+30
    lte_df.loc[(lte_df['CellName'].str[2:4]=='5L'),'CellID']=lte_df['LocalCellID']+40
    del lte_df['LocalCellID']
    return lte_df.to_dict(orient='records')

def siteNameListExport(mongoDbDataBaseUrl:str,dataFilter:dict):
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


                            
    # except:return('ValueError','OperationError')
'''
def siteDataFileImport(fileAddress:str,mongoDbDataBaseUrl:str,ownerName:str,provinceName:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        changeDate=datetime.now()
        # changeDate=changeDate.strftime("%Y%m%d_%H:%M")
        ownerName=ownerName.lower()
        provinceName=provinceName.lower()
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        resStatus,resMsg='',''
        siteColumnsList=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments']
        gsmColumnsList=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        umtsColumnsList=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        lteColumnsList=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        nrColumnsList=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        neighbourColumnsList=['SourceCellName','DestinationCellName']
        repeaterColumnsList=['Name','Longitude','Latitude','Region','Province','City','SiteType','IndoorOutdoor','SiteName','TowerHeight','Address','SiteLocationStatus','Technology','NumberOfAntenna','BSC','RNC','Comments']
        sheetList=pd.ExcelFile(fileAddress).sheet_names
        if (('Site' in sheetList)&('2G' in sheetList)&('3G' in sheetList)&('4G' in sheetList)&('5G' in sheetList)&('Neighbour' in sheetList)&('Repeater' in sheetList)):
            siteMsg,gsmMsg,umtsMsg,lteMsg,nrMsg,neighbourMsg,repeaterMsg='','','','','','',''
            siteData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='Site'))
            gsmData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='2G'))
            umtsData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='3G'))
            lteData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='4G'))
            nrData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='5G'))
            neighbourData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='Neighbour'))
            repeaterData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='Repeater'))
            if len(siteData_df)>0:
                insertedSiteDataLen=0
                siteData_df.fillna('',inplace=True)
                primarySitedfLen=len(siteData_df)
                if (list(siteData_df.columns)==siteColumnsList):
                    siteData_df['Site']=siteData_df['Site'].str.upper().str.replace(' ', '')
                    siteData_df['SiteStatus']=siteData_df['SiteStatus'].str.lower().str.replace(' ', '')
                    siteData_df=siteData_df[(siteData_df['Site'].str.len()==6)|(siteData_df['Site'].str.len()==7)].copy()
                    siteData_df=siteData_df.drop_duplicates()
                    siteData_df.reset_index(inplace=True,drop=True)
                    if(len(siteData_df)>0):
                        siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        siteData_df['count']=siteData_df.groupby('Site')['Site'].transform('size')
                        siteData_df=siteData_df[(siteData_df['Site'].str[0:2]==provinceKey)&((siteData_df['Site'].str.len()==6)|((siteData_df['Site'].str.len()==7)&(siteData_df['Site'].str[-1]=='R')))&(siteData_df['Longitude']!='')&(siteData_df['Latitude']!='')&(pd.to_numeric(siteData_df['Site'].str[2:6],errors='coerce').notnull())&(siteData_df['count']==1)&(siteData_df['SiteStatus'].isin(['newsite','onair','offair']))].copy()
                        siteData_df=siteData_df.drop_duplicates()
                        siteData_df.reset_index(inplace=True,drop=True)
                        if len(siteData_df)>0:
                            siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments'])
                            siteData_df=siteData_df.drop_duplicates()
                            siteData_df.reset_index(inplace=True,drop=True)
                            oldSiteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(siteData_df['Site'])))}},{'_id':False})))
                            changedSiteData_df=pd.DataFrame()
                            replaceSiteData_df=pd.DataFrame()
                            if len(oldSiteData_df)>0:
                                for item in list(oldSiteData_df.columns):oldSiteData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                changedSiteData_df=siteData_df.merge(oldSiteData_df,how='left',left_on='Site',right_on='OldSite')
                                changedSiteData_df.fillna('',inplace=True)
                                for item in siteColumnsList:
                                    changedSiteData_df['{}State'.format(item)]=False
                                    changedSiteData_df.loc[changedSiteData_df[item]!=changedSiteData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                replaceSiteData_df=changedSiteData_df[((changedSiteData_df['SiteState']==False)&(changedSiteData_df['LongitudeState']==False)&(changedSiteData_df['LatitudeState']==False)&(changedSiteData_df['RegionState']==False)&(changedSiteData_df['ProvinceState']==False)&(changedSiteData_df['CityState']==False)&(changedSiteData_df['SiteTypeState']==False)&(changedSiteData_df['TowerTypeState']==False)&(changedSiteData_df['IndoorOutdoorState']==False)&(changedSiteData_df['SiteNameState']==False)&(changedSiteData_df['TowerHeightState']==False)&(changedSiteData_df['BuildTypeState']==False)&(changedSiteData_df['SiteAddressState']==False)&(changedSiteData_df['SiteStatusState']==False)&(changedSiteData_df['CommentsState']==False))].copy()
                                changedSiteData_df=changedSiteData_df[((changedSiteData_df['SiteState']==True)|(changedSiteData_df['LongitudeState']==True)|(changedSiteData_df['LatitudeState']==True)|(changedSiteData_df['RegionState']==True)|(changedSiteData_df['ProvinceState']==True)|(changedSiteData_df['CityState']==True)|(changedSiteData_df['SiteTypeState']==True)|(changedSiteData_df['TowerTypeState']==True)|(changedSiteData_df['IndoorOutdoorState']==True)|(changedSiteData_df['SiteNameState']==True)|(changedSiteData_df['TowerHeightState']==True)|(changedSiteData_df['BuildTypeState']==True)|(changedSiteData_df['SiteAddressState']==True)|(changedSiteData_df['SiteStatusState']==True)|(changedSiteData_df['CommentsState']==True))].copy()
                                mainSiteData_df=changedSiteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments'])
                                mainSiteData_df=mainSiteData_df.drop_duplicates()
                                mainSiteData_df.reset_index(inplace=True,drop=True)
                                mainSiteData_df['lastChangeBy'],mainSiteData_df['lastChangeDate'],mainSiteData_df['updateWithArasDate'],mainSiteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                reserveSiteData_df=changedSiteData_df[(changedSiteData_df['Site']).isin(list(oldSiteData_df['OldSite']))].copy()
                                reserveSiteData_df=reserveSiteData_df.reindex(columns=['OldSite','OldLongitude','OldLatitude','OldRegion','OldProvince','OldCity','OldSiteType','OldTowerType','OldIndoorOutdoor','OldSiteName','OldTowerHeight','OldBuildType','OldSiteAddress','OldSiteStatus','OldComments','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                for item in list(reserveSiteData_df.columns):reserveSiteData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                if len(reserveSiteData_df)>0:myclient[dbName]['ReserveSite'].insert_many(reserveSiteData_df.to_dict(orient='records'))
                                if len(mainSiteData_df)>0:
                                    myclient[dbName]['Site'].delete_many({'Site':{'$in':list(dict.fromkeys(mainSiteData_df['Site']))}})
                                    insertedSiteDataLenInfo=myclient[dbName]['Site'].insert_many(mainSiteData_df.to_dict(orient='records'))
                                    insertedSiteDataLen=len(list(insertedSiteDataLenInfo.inserted_ids))
                            else:
                                if len(siteData_df)>0:
                                    mainSiteData_df=siteData_df.copy()
                                    mainSiteData_df['lastChangeBy'],mainSiteData_df['lastChangeDate'],mainSiteData_df['updateWithArasDate'],mainSiteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                    insertedSiteDataLenInfo=myclient[dbName]['Site'].insert_many(mainSiteData_df.to_dict(orient='records'))
                                    insertedSiteDataLen=len(list(insertedSiteDataLenInfo.inserted_ids))
                            siteMsg='{} of {} item in Site sheet is import successfully.'.format(insertedSiteDataLen+len(replaceSiteData_df),primarySitedfLen)
                        else:siteMsg='No item of Site sheet is import successfully.Please check file'
                    else:siteMsg='No item of Site sheet is import successfully.Please check file'
                else:siteMsg='Error! Incorrect Site sheet(Site sheet columns not correct)'
            else:siteMsg='Site sheet is empty'
            if len(gsmData_df)>0:
                insertedGsmDataDfLen=0
                gsmData_df.fillna('',inplace=True)
                primaryGsmdfLen=len(gsmData_df)
                if (list(gsmData_df.columns)==gsmColumnsList):
                    gsmData_df['CellName']=gsmData_df['CellName'].str.upper()
                    gsmData_df['CellName']=gsmData_df['CellName'].str.replace(' ','')
                    gsmData_df['BSC']=gsmData_df['BSC'].str.upper()
                    gsmData_df['BSC']=gsmData_df['BSC'].str.replace(' ','')
                    gsmData_df=gsmData_df[(((gsmData_df['CellName'].str.len()==7)|(gsmData_df['CellName'].str.len()==8)|(gsmData_df['CellName'].str.len()==9)|(gsmData_df['CellName'].str.len()==10))&(gsmData_df['BSC'].str.len()>2))].copy()
                    gsmData_df=gsmData_df.drop_duplicates()
                    gsmData_df.reset_index(inplace=True,drop=True)
                    if (len(gsmData_df)>0):
                        gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['BSIC']=gsmData_df['BSIC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['MAL900']=gsmData_df['MAL900'].str.replace(' ','')
                        gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['MAL1800']=gsmData_df['MAL1800'].str.replace(' ','')
                        gsmData_df['HSN900']=gsmData_df['HSN900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['HSN1800']=gsmData_df['HSN1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['CellID']=''
                        gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        gsmData_df.loc[((gsmData_df['CellStatus']==True)|(gsmData_df['CellStatus']==1)),'CellStatus']=True
                        gsmData_df.loc[((gsmData_df['CellStatus']==False)|(gsmData_df['CellStatus']==0)),'CellStatus']=False
                        gsmData_df.loc[((gsmData_df['CellStatus']!=True)&(gsmData_df['CellStatus']!=1)&(gsmData_df['CellStatus']!=False)&(gsmData_df['CellStatus']!=0)),'CellStatus']=''
                        gsmData_df.loc[((gsmData_df['PlanStatus']==True)|(gsmData_df['PlanStatus']==1)),'PlanStatus']=True
                        gsmData_df.loc[((gsmData_df['PlanStatus']==False)|(gsmData_df['PlanStatus']==0)),'PlanStatus']=False
                        gsmData_df.loc[((gsmData_df['PlanStatus']!=True)&(gsmData_df['PlanStatus']!=1)&(gsmData_df['PlanStatus']!=False)&(gsmData_df['PlanStatus']!=0)),'PlanStatus']=''
                        gsmData_df['count']=gsmData_df.groupby('CellName')['CellName'].transform('size')
                        gsmData_df=gsmData_df[(gsmData_df['CellName'].str[0:2]==provinceKey)&((gsmData_df['CellName'].str.len()==7)|((gsmData_df['CellName'].str.len()==8)&(gsmData_df['CellName'].str[-2]=='R'))|(gsmData_df['CellName'].str.len()==9)|((gsmData_df['CellName'].str.len()==10)&(gsmData_df['CellName'].str[-2]=='R')))&(gsmData_df['BSC'].str[0]=='B')&((gsmData_df['BSC'].str[-1]=='E')|(gsmData_df['BSC'].str[-1]=='H')|(gsmData_df['BSC'].str[-1]=='N'))&(gsmData_df['count']==1)&((gsmData_df['CellStatus']==True)|(gsmData_df['CellStatus']==False))&((gsmData_df['PlanStatus']==True)|(gsmData_df['PlanStatus']==False))].copy()
                        gsmData_df=gsmData_df.drop_duplicates()
                        gsmData_df.reset_index(inplace=True,drop=True)
                        if len(gsmData_df)>0:
                            gsmData_df['gsmSiteName']=gsmData_df['CellName'].str[:-1]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                site_df['point']=[Point(xy) for xy in zip(site_df['siteLongitude'],site_df['siteLatitude'])]
                                siteDataDict=site_df.to_dict(orient='records')
                                callSourceDict=list(myclient[dbName]['CallSourceBorders'].find({},{'_id':False}))
                                finalSiteDataDict=callSourceDetection(callSourceDict,siteDataDict)
                                site_df=pd.DataFrame(finalSiteDataDict)
                                gsmData_df=gsmData_df.merge(site_df,how='inner',left_on='gsmSiteName',right_on='Site')
                                gsmData_df['CallSource']=gsmData_df['SiteCallSource']
                                changedGsmData_df=pd.DataFrame()
                                replaceGsmData_df=pd.DataFrame()
                                if (len(gsmData_df)>0):
                                    gsmData_df.loc[gsmData_df['Longitude']=='','Longitude']=gsmData_df['siteLongitude']
                                    gsmData_df.loc[gsmData_df['Latitude']=='','Latitude']=gsmData_df['siteLatitude']
                                    gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName'])
                                    gsmData_df=gsmData_df.drop_duplicates()
                                    gsmData_df.reset_index(inplace=True,drop=True)
                                    oldGsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellName':{'$in':list(dict.fromkeys(list(gsmData_df['CellName'])))}},{'_id':False})))
                                    changedGsmData_df=pd.DataFrame()
                                    replaceGsmData_df=pd.DataFrame()
                                    if len(oldGsmData_df)>0:
                                        for item in list(oldGsmData_df.columns):oldGsmData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedGsmData_df=gsmData_df.merge(oldGsmData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedGsmData_df.fillna('',inplace=True)
                                        for item in gsmColumnsList:
                                            changedGsmData_df['{}State'.format(item)]=False
                                            changedGsmData_df.loc[changedGsmData_df[item]!=changedGsmData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceGsmData_df=changedGsmData_df[((changedGsmData_df['CellNameState']==False)&(changedGsmData_df['BSCState']==False)&(changedGsmData_df['LongitudeState']==False)&(changedGsmData_df['LatitudeState']==False)&(changedGsmData_df['AzimuthState']==False)&(changedGsmData_df['AntennaHeightState']==False)&(changedGsmData_df['AntennaTypeState']==False)&(changedGsmData_df['LACState']==False)&(changedGsmData_df['BSICState']==False)&(changedGsmData_df['BCCH900State']==False)&(changedGsmData_df['BCCH1800State']==False)&(changedGsmData_df['MAL900State']==False)&(changedGsmData_df['MAL1800State']==False)&(changedGsmData_df['HSN900State']==False)&(changedGsmData_df['HSN1800State']==False)&(changedGsmData_df['MTiltState']==False)&(changedGsmData_df['ETiltState']==False)&(changedGsmData_df['CallSourceState']==False)&(changedGsmData_df['CellStatusState']==False)&(changedGsmData_df['PlanStatusState']==False))].copy()
                                        changedGsmData_df=changedGsmData_df[((changedGsmData_df['CellNameState']==True)|(changedGsmData_df['BSCState']==True)|(changedGsmData_df['LongitudeState']==True)|(changedGsmData_df['LatitudeState']==True)|(changedGsmData_df['AzimuthState']==True)|(changedGsmData_df['AntennaHeightState']==True)|(changedGsmData_df['AntennaTypeState']==True)|(changedGsmData_df['LACState']==True)|(changedGsmData_df['BSICState']==True)|(changedGsmData_df['BCCH900State']==True)|(changedGsmData_df['BCCH1800State']==True)|(changedGsmData_df['MAL900State']==True)|(changedGsmData_df['MAL1800State']==True)|(changedGsmData_df['HSN900State']==True)|(changedGsmData_df['HSN1800State']==True)|(changedGsmData_df['MTiltState']==True)|(changedGsmData_df['ETiltState']==True)|(changedGsmData_df['CallSourceState']==True)|(changedGsmData_df['CellStatusState']==True)|(changedGsmData_df['PlanStatusState']==True))].copy()
                                        mainGsmData_df=changedGsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName'])
                                        mainGsmData_df=mainGsmData_df.drop_duplicates()
                                        mainGsmData_df.reset_index(inplace=True,drop=True)
                                        mainGsmData_df['lastChangeBy'],mainGsmData_df['lastChangeDate'],mainGsmData_df['updateWithArasDate'],mainGsmData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reserveGsmData_df=changedGsmData_df[(changedGsmData_df['CellName']).isin(list(oldGsmData_df['OldCellName']))].copy()
                                        reserveGsmData_df=reserveGsmData_df.reindex(columns=['OldCellName','OldBSC','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldLAC','OldBSIC','OldBCCH900','OldBCCH1800','OldMAL900','OldMAL1800','OldHSN900','OldHSN1800','OldCellID','OldMTilt','OldETilt','OldCallSource','OldCellStatus','OldPlanStatus','OldgsmSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reserveGsmData_df=reserveGsmData_df.drop_duplicates()
                                        reserveGsmData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reserveGsmData_df.columns):reserveGsmData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reserveGsmData_df)>0:
                                            myclient[dbName]['ReserveGsm'].insert_many(reserveGsmData_df.to_dict(orient='records'))
                                        if len(mainGsmData_df)>0:
                                            myclient[dbName]['Gsm'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainGsmData_df['CellName']))}})
                                            insertedGsmDataDfLenInfo=myclient[dbName]['Gsm'].insert_many(mainGsmData_df.to_dict(orient='records'))
                                            insertedGsmDataDfLen=len(list(insertedGsmDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(gsmData_df)>0:
                                            mainGsmData_df=gsmData_df.copy()
                                            mainGsmData_df['lastChangeBy'],mainGsmData_df['lastChangeDate'],mainGsmData_df['updateWithArasDate'],mainGsmData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedGsmDataDfLenInfo=myclient[dbName]['Gsm'].insert_many(mainGsmData_df.to_dict(orient='records'))
                                            insertedGsmDataDfLen=len(list(insertedGsmDataDfLenInfo.inserted_ids))
                                gsmMsg='{} of {} item in 2G sheet is import successfully.'.format(insertedGsmDataDfLen+len(replaceGsmData_df),primaryGsmdfLen)
                            else:gsmMsg='Site is not define for any item'
                        else:gsmMsg='No item of 2G sheet is import successfully. Please check file'
                    else:gsmMsg='No item of 2G sheet is import successfully. Please check file'
                else:gsmMsg='Incorrect 2G sheet(2G sheet columns not correct)'
            else:gsmMsg='2G sheet is empty'
            if len(umtsData_df)>0:
                insertedUmtsDataDfLen=0
                umtsData_df.fillna('',inplace=True)
                primaryUmtsdfLen=len(umtsData_df)
                if (list(umtsData_df.columns)==umtsColumnsList):
                    umtsData_df=umtsData_df[(((umtsData_df['CellName'].str.len()==10)|(umtsData_df['CellName'].str.len()==11))&(umtsData_df['RNC'].str.len()>2))].copy()
                    umtsData_df=umtsData_df.drop_duplicates()
                    umtsData_df.reset_index(inplace=True,drop=True)
                    if (len(umtsData_df)>0):
                        umtsData_df['CellName']=umtsData_df['CellName'].str.upper()
                        umtsData_df['CellName']=umtsData_df['CellName'].str.replace(' ','')
                        umtsData_df['RNC']=umtsData_df['RNC'].str.upper()
                        umtsData_df['RNC']=umtsData_df['RNC'].str.replace(' ','')
                        umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        umtsData_df['URA']=umtsData_df['URA'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        umtsData_df['UarfcnDl']=umtsData_df['UarfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['UarfcnUl']=umtsData_df['UarfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        # فرکانس دادن درست میکنیم
                        umtsData_df['MaxPower']=umtsData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['PilotPower']=umtsData_df['PilotPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['CellRange']=umtsData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['CellID']=''
                        umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df.loc[((umtsData_df['CellStatus']==True)|(umtsData_df['CellStatus']==1)),'CellStatus']=True
                        umtsData_df.loc[((umtsData_df['CellStatus']==False)|(umtsData_df['CellStatus']==0)),'CellStatus']=False
                        umtsData_df.loc[((umtsData_df['CellStatus']!=True)&(umtsData_df['CellStatus']!=1)&(umtsData_df['CellStatus']!=False)&(umtsData_df['CellStatus']!=0)),'CellStatus']=''
                        umtsData_df.loc[((umtsData_df['PlanStatus']==True)|(umtsData_df['PlanStatus']==1)),'PlanStatus']=True
                        umtsData_df.loc[((umtsData_df['PlanStatus']==False)|(umtsData_df['PlanStatus']==0)),'PlanStatus']=False
                        umtsData_df.loc[((umtsData_df['PlanStatus']!=True)&(umtsData_df['PlanStatus']!=1)&(umtsData_df['PlanStatus']!=False)&(umtsData_df['PlanStatus']!=0)),'PlanStatus']=''
                        umtsData_df['count']=umtsData_df.groupby('CellName')['CellName'].transform('size')
                        umtsData_df=umtsData_df[(umtsData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(umtsData_df['CellName'].str[4:8],errors='coerce').notnull())&((umtsData_df['CellName'].str.len()==10)|((umtsData_df['CellName'].str.len()==11)&(umtsData_df['CellName'].str[-3]=='R')))&(umtsData_df['RNC'].str[0]=='R')&((umtsData_df['RNC'].str[-1]=='E')|(umtsData_df['RNC'].str[-1]=='H')|(umtsData_df['RNC'].str[-1]=='N'))&(umtsData_df['count']==1)&((umtsData_df['CellStatus']==True)|(umtsData_df['CellStatus']==False))&((umtsData_df['PlanStatus']==True)|(umtsData_df['PlanStatus']==False))].copy()
                        umtsData_df=umtsData_df.drop_duplicates()
                        umtsData_df.reset_index(inplace=True,drop=True)
                        if (len(umtsData_df)>0):
                            umtsData_df['umtsSiteName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-2]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                site_df['point']=[Point(xy) for xy in zip(site_df['siteLongitude'],site_df['siteLatitude'])]
                                siteDataDict=site_df.to_dict(orient='records')
                                callSourceDict=list(myclient[dbName]['CallSourceBorders'].find({},{'_id':False}))
                                uraDict=list(myclient[dbName]['UraBorders'].find({},{'_id':False}))
                                finalSiteDataDict=callSourceDetection(callSourceDict,siteDataDict)
                                finalSiteDataDict=uraDetection(uraDict,finalSiteDataDict)
                                site_df=pd.DataFrame(finalSiteDataDict)
                                umtsData_df=umtsData_df.merge(site_df,how='inner',left_on='umtsSiteName',right_on='Site')
                                umtsData_df['CallSource']=umtsData_df['SiteCallSource']
                                umtsData_df['URA']=umtsData_df['SiteURA']
                                changedUmtsData_df=pd.DataFrame()
                                replaceUmtsData_df=pd.DataFrame()
                                if len(umtsData_df)>0:
                                    umtsData_df.loc[umtsData_df['Longitude']=='','Longitude']=umtsData_df['siteLongitude']
                                    umtsData_df.loc[umtsData_df['Latitude']=='','Latitude']=umtsData_df['siteLatitude']
                                    umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName'])
                                    umtsData_df=umtsData_df.drop_duplicates()
                                    umtsData_df.reset_index(inplace=True,drop=True)
                                    oldumtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellName':{'$in':list(dict.fromkeys(list(umtsData_df['CellName'])))}},{'_id':False})))
                                    if len(oldumtsData_df)>0:
                                        for item in list(oldumtsData_df.columns):oldumtsData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedUmtsData_df=umtsData_df.merge(oldumtsData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedUmtsData_df.fillna('',inplace=True)
                                        for item in umtsColumnsList:
                                            changedUmtsData_df['{}State'.format(item)]=False
                                            changedUmtsData_df.loc[changedUmtsData_df[item]!=changedUmtsData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceUmtsData_df=changedUmtsData_df[((changedUmtsData_df['CellNameState']==False)&(changedUmtsData_df['RNCState']==False)&(changedUmtsData_df['LongitudeState']==False)&(changedUmtsData_df['LatitudeState']==False)&(changedUmtsData_df['AzimuthState']==False)&(changedUmtsData_df['AntennaHeightState']==False)&(changedUmtsData_df['AntennaTypeState']==False)&(changedUmtsData_df['LACState']==False)&(changedUmtsData_df['PSCState']==False)&(changedUmtsData_df['URAState']==False)&(changedUmtsData_df['UarfcnDlState']==False)&(changedUmtsData_df['UarfcnUlState']==False)&(changedUmtsData_df['MaxPowerState']==False)&(changedUmtsData_df['PilotPowerState']==False)&(changedUmtsData_df['CellRangeState']==False)&(changedUmtsData_df['MTiltState']==False)&(changedUmtsData_df['ETiltState']==False)&(changedUmtsData_df['CallSourceState']==False)&(changedUmtsData_df['CellStatusState']==False)&(changedUmtsData_df['PlanStatusState']==False))].copy()
                                        changedUmtsData_df=changedUmtsData_df[((changedUmtsData_df['CellNameState']==True)|(changedUmtsData_df['RNCState']==True)|(changedUmtsData_df['LongitudeState']==True)|(changedUmtsData_df['LatitudeState']==True)|(changedUmtsData_df['AzimuthState']==True)|(changedUmtsData_df['AntennaHeightState']==True)|(changedUmtsData_df['AntennaTypeState']==True)|(changedUmtsData_df['LACState']==True)|(changedUmtsData_df['PSCState']==True)|(changedUmtsData_df['URAState']==True)|(changedUmtsData_df['UarfcnDlState']==True)|(changedUmtsData_df['UarfcnUlState']==True)|(changedUmtsData_df['MaxPowerState']==True)|(changedUmtsData_df['PilotPowerState']==True)|(changedUmtsData_df['CellRangeState']==True)|(changedUmtsData_df['MTiltState']==True)|(changedUmtsData_df['ETiltState']==True)|(changedUmtsData_df['CallSourceState']==True)|(changedUmtsData_df['CellStatusState']==True)|(changedUmtsData_df['PlanStatusState']==True))].copy()
                                        mainUmtsData_df=changedUmtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName'])
                                        mainUmtsData_df=mainUmtsData_df.drop_duplicates()
                                        mainUmtsData_df.reset_index(inplace=True,drop=True)
                                        mainUmtsData_df['lastChangeBy'],mainUmtsData_df['lastChangeDate'],mainUmtsData_df['updateWithArasDate'],mainUmtsData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reserveUmtsData_df=changedUmtsData_df[(changedUmtsData_df['CellName']).isin(list(oldumtsData_df['OldCellName']))].copy()
                                        reserveUmtsData_df=reserveUmtsData_df.reindex(columns=['OldCellName','OldRNC','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldLAC','OldPSC','OldURA','OldUarfcnDl','OldUarfcnUl','OldMaxPower','OldPilotPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCallSource','OldCellStatus','OldPlanStatus','OldumtsSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reserveUmtsData_df=reserveUmtsData_df.drop_duplicates()
                                        reserveUmtsData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reserveUmtsData_df.columns):reserveUmtsData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reserveUmtsData_df)>0:myclient[dbName]['ReserveUmts'].insert_many(reserveUmtsData_df.to_dict(orient='records'))
                                        if len(mainUmtsData_df)>0:
                                            myclient[dbName]['Umts'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainUmtsData_df['CellName']))}})
                                            insertedUmtsDataDfLenInfo=myclient[dbName]['Umts'].insert_many(mainUmtsData_df.to_dict(orient='records'))
                                            insertedUmtsDataDfLen=len(list(insertedUmtsDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(umtsData_df)>0:
                                            mainUmtsData_df=umtsData_df.copy()
                                            mainUmtsData_df['lastChangeBy'],mainUmtsData_df['lastChangeDate'],mainUmtsData_df['updateWithArasDate'],mainUmtsData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedUmtsDataDfLenInfo=myclient[dbName]['Umts'].insert_many(mainUmtsData_df.to_dict(orient='records'))
                                            insertedUmtsDataDfLen=len(list(insertedUmtsDataDfLenInfo.inserted_ids))
                                    umtsMsg='{} of {} item in 3G sheet is import successfully.'.format(insertedUmtsDataDfLen+len(replaceUmtsData_df),primaryUmtsdfLen)
                                else:umtsMsg='No item of 3G sheet is import successfully. Please check file'
                            else:umtsMsg='Site is not define for any item'
                        else:umtsMsg='No item of 3G sheet is import successfully. Please check file'
                    else:umtsMsg='No item of 3G sheet is import successfully. Please check file'
                else:umtsMsg='Incorrect 3G sheet(3G sheet columns not correct)'
            else:umtsMsg='3G sheet is empty'
            if len(lteData_df)>0:
                insertedLteDataDfLen=0
                lteData_df.fillna('',inplace=True)
                primaryLtedfLen=len(lteData_df)
                if (list(lteData_df.columns)==lteColumnsList):
                    lteData_df=lteData_df[(((lteData_df['CellName'].str.len()==10)|(lteData_df['CellName'].str.len()==11))&(lteData_df['Vendor'].str.len()>0))].copy()
                    lteData_df=lteData_df.drop_duplicates()
                    lteData_df.reset_index(inplace=True,drop=True)
                    if (len(lteData_df)>0):
                        lteData_df['CellName']=lteData_df['CellName'].str.upper()
                        lteData_df['CellName']=lteData_df['CellName'].str.replace(' ','')
                        lteData_df['Vendor']=lteData_df['Vendor'].str.title()
                        lteData_df['Vendor']=lteData_df['Vendor'].str.replace(' ','')
                        lteData_df['eNBId']=lteData_df['eNBId'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['EarfcnDl']=lteData_df['EarfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['EarfcnUl']=lteData_df['EarfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        # فرکانس دادن درست میکنیم
                        lteData_df['Bandwidth']=lteData_df['Bandwidth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['MaxPower']=lteData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['CellRange']=lteData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteDataDict=lteData_df.to_dict(orient='records')
                        finalLteDataDict=lteLocalCellID(lteDataDict)
                        lteData_df=pd.DataFrame(finalLteDataDict)
                        lteData_df['CellID']=lteData_df['CellID'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df.loc[((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==1)),'CellStatus']=True
                        lteData_df.loc[((lteData_df['CellStatus']==False)|(lteData_df['CellStatus']==0)),'CellStatus']=False
                        lteData_df.loc[((lteData_df['CellStatus']!=True)&(lteData_df['CellStatus']!=1)&(lteData_df['CellStatus']!=False)&(lteData_df['CellStatus']!=0)),'CellStatus']=''
                        lteData_df.loc[((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==1)),'PlanStatus']=True
                        lteData_df.loc[((lteData_df['PlanStatus']==False)|(lteData_df['PlanStatus']==0)),'PlanStatus']=False
                        lteData_df.loc[((lteData_df['PlanStatus']!=True)&(lteData_df['PlanStatus']!=1)&(lteData_df['PlanStatus']!=False)&(lteData_df['PlanStatus']!=0)),'PlanStatus']=''
                        lteData_df['count']=lteData_df.groupby('CellName')['CellName'].transform('size')
                        lteData_df=lteData_df[(lteData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(lteData_df['CellName'].str[4:8],errors='coerce').notnull())&((lteData_df['CellName'].str.len()==10)|((lteData_df['CellName'].str.len()==11)&(lteData_df['CellName'].str[-3]=='R')))&(lteData_df['count']==1)&((lteData_df['Vendor']=='Ericsson')|(lteData_df['Vendor']=='Huawei')|(lteData_df['Vendor']=='Nokia'))&((lteData_df['DivisionDuplex']=='FDD')|(lteData_df['DivisionDuplex']=='TDD'))&((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==False))&((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==False))].copy()
                        lteData_df=lteData_df.drop_duplicates()
                        lteData_df.reset_index(inplace=True,drop=True)
                        if (len(lteData_df)>0):
                            lteData_df['lteSiteName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-2]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(lteData_df['lteSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                lteData_df=lteData_df.merge(site_df,how='inner',left_on='lteSiteName',right_on='Site')
                                changedLteData_df=pd.DataFrame()
                                replaceLteData_df=pd.DataFrame()
                                if (len(lteData_df)>0):
                                    lteData_df.loc[lteData_df['Longitude']=='','Longitude']=lteData_df['siteLongitude']
                                    lteData_df.loc[lteData_df['Latitude']=='','Latitude']=lteData_df['siteLatitude']
                                    lteData_df=lteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                                    oldlteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellName':{'$in':list(dict.fromkeys(list(lteData_df['CellName'])))}},{'_id':False})))
                                    if len(oldlteData_df)>0:
                                        for item in list(oldlteData_df.columns):oldlteData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedLteData_df=lteData_df.merge(oldlteData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedLteData_df.fillna('',inplace=True)
                                        for item in lteColumnsList:
                                            changedLteData_df['{}State'.format(item)]=False
                                            changedLteData_df.loc[changedLteData_df[item]!=changedLteData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceLteData_df=changedLteData_df[((changedLteData_df['CellNameState']==False)&(changedLteData_df['eNBIdState']==False)&(changedLteData_df['VendorState']==False)&(changedLteData_df['LongitudeState']==False)&(changedLteData_df['LatitudeState']==False)&(changedLteData_df['AzimuthState']==False)&(changedLteData_df['AntennaHeightState']==False)&(changedLteData_df['AntennaTypeState']==False)&(changedLteData_df['TACState']==False)&(changedLteData_df['PRACHState']==False)&(changedLteData_df['PCIState']==False)&(changedLteData_df['EarfcnDlState']==False)&(changedLteData_df['EarfcnUlState']==False)&(changedLteData_df['BandwidthState']==False)&(changedLteData_df['DivisionDuplexState']==False)&(changedLteData_df['MaxPowerState']==False)&(changedLteData_df['CellRangeState']==False)&(changedLteData_df['CellIDState']==False)&(changedLteData_df['MTiltState']==False)&(changedLteData_df['ETiltState']==False)&(changedLteData_df['CellStatusState']==False)&(changedLteData_df['PlanStatusState']==False))].copy()
                                        changedLteData_df=changedLteData_df[((changedLteData_df['CellNameState']==True)|(changedLteData_df['eNBIdState']==True)|(changedLteData_df['VendorState']==True)|(changedLteData_df['LongitudeState']==True)|(changedLteData_df['LatitudeState']==True)|(changedLteData_df['AzimuthState']==True)|(changedLteData_df['AntennaHeightState']==True)|(changedLteData_df['AntennaTypeState']==True)|(changedLteData_df['TACState']==True)|(changedLteData_df['PRACHState']==True)|(changedLteData_df['PCIState']==True)|(changedLteData_df['EarfcnDlState']==True)|(changedLteData_df['EarfcnUlState']==True)|(changedLteData_df['BandwidthState']==True)|(changedLteData_df['DivisionDuplexState']==True)|(changedLteData_df['MaxPowerState']==True)|(changedLteData_df['CellRangeState']==True)|(changedLteData_df['CellIDState']==True)|(changedLteData_df['MTiltState']==True)|(changedLteData_df['ETiltState']==True)|(changedLteData_df['CellStatusState']==True)|(changedLteData_df['PlanStatusState']==True))].copy()
                                        mainLteData_df=changedLteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                                        mainLteData_df=mainLteData_df.drop_duplicates()
                                        mainLteData_df.reset_index(inplace=True,drop=True)
                                        mainLteData_df['lastChangeBy'],mainLteData_df['lastChangeDate'],mainLteData_df['updateWithArasDate'],mainLteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reserveLteData_df=changedLteData_df[(changedLteData_df['CellName']).isin(list(oldlteData_df['OldCellName']))].copy()
                                        reserveLteData_df=reserveLteData_df.reindex(columns=['OldCellName','OldeNBId','OldVendor','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldTAC','OldPRACH','OldPCI','OldEarfcnDl','OldEarfcnUl','OldBandwidth','OldDivisionDuplex','OldMaxPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCellStatus','OldPlanStatus','OldlteSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reserveLteData_df=reserveLteData_df.drop_duplicates()
                                        reserveLteData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reserveLteData_df.columns):reserveLteData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reserveLteData_df)>0:
                                            myclient[dbName]['ReserveLte'].insert_many(reserveLteData_df.to_dict(orient='records'))
                                        if len(mainLteData_df)>0:
                                            myclient[dbName]['Lte'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainLteData_df['CellName']))}})
                                            insertedLteDataDfLenInfo=myclient[dbName]['Lte'].insert_many(mainLteData_df.to_dict(orient='records'))
                                            insertedLteDataDfLen=len(list(insertedLteDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(lteData_df)>0:
                                            mainLteData_df=lteData_df.copy()
                                            mainLteData_df['lastChangeBy'],mainLteData_df['lastChangeDate'],mainLteData_df['updateWithArasDate'],mainLteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedLteDataDfLenInfo=myclient[dbName]['Lte'].insert_many(mainLteData_df.to_dict(orient='records'))
                                            insertedLteDataDfLen=len(list(insertedLteDataDfLenInfo.inserted_ids))
                                    lteMsg='{} of {} item in 4G sheet is import successfully.'.format(insertedLteDataDfLen+len(replaceLteData_df),primaryLtedfLen)
                                else:lteMsg='No item of 4G sheet is import successfully. Please check file'
                            else:lteMsg='Site is not define for any item'
                        else:lteMsg='No item of 4G sheet is import successfully. Please check file'
                    else:lteMsg='No item of 4G sheet is import successfully. Please check file'
                else:lteMsg='Incorrect 4G sheet(4G sheet columns not correct)'
            else:lteMsg='4G sheet is empty'
            if len(nrData_df)>0:
                insertedNrDataDfLen=0
                nrData_df.fillna('',inplace=True)
                primaryNrdfLen=len(nrData_df)
                if (list(nrData_df.columns)==nrColumnsList):
                    nrData_df=nrData_df[(((nrData_df['CellName'].str.len()==11)|(nrData_df['CellName'].str.len()==12))&(nrData_df['Vendor'].str.len()>0))].copy()
                    # nrData_df=nrData_df[(((nrData_df['CellName'].str.len()==10)|(nrData_df['CellName'].str.len()==11))&(nrData_df['Vendor'].str.len()>0))].copy()
                    nrData_df=nrData_df.drop_duplicates()
                    nrData_df.reset_index(inplace=True,drop=True)
                    if (len(nrData_df)>0):
                        nrData_df['CellName']=nrData_df['CellName'].str.upper()
                        nrData_df['CellName']=nrData_df['CellName'].str.replace(' ','')
                        nrData_df['Vendor']=nrData_df['Vendor'].str.title()
                        nrData_df['Vendor']=nrData_df['Vendor'].str.replace(' ','')
                        nrData_df['gNBId']=nrData_df['gNBId'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['arfcnDl']=nrData_df['arfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['arfcnUl']=nrData_df['arfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['Bandwidth']=nrData_df['Bandwidth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['Technology']=nrData_df['Technology'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        nrData_df['MaxPower']=nrData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['CellRange']=nrData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['CellID']=nrData_df['CellID'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        nrData_df.loc[((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==1)),'CellStatus']=True
                        nrData_df.loc[((nrData_df['CellStatus']==False)|(nrData_df['CellStatus']==0)),'CellStatus']=False
                        nrData_df.loc[((nrData_df['CellStatus']!=True)&(nrData_df['CellStatus']!=1)&(nrData_df['CellStatus']!=False)&(nrData_df['CellStatus']!=0)),'CellStatus']=''
                        nrData_df.loc[((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==1)),'PlanStatus']=True
                        nrData_df.loc[((nrData_df['PlanStatus']==False)|(nrData_df['PlanStatus']==0)),'PlanStatus']=False
                        nrData_df.loc[((nrData_df['PlanStatus']!=True)&(nrData_df['PlanStatus']!=1)&(nrData_df['PlanStatus']!=False)&(nrData_df['PlanStatus']!=0)),'PlanStatus']=''
                        nrData_df['count']=nrData_df.groupby('CellName')['CellName'].transform('size')
                        nrData_df=nrData_df[(nrData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(nrData_df['CellName'].str[4:8],errors='coerce').notnull())&((nrData_df['CellName'].str.len()==11)|((nrData_df['CellName'].str.len()==12)&(nrData_df['CellName'].str[-4]=='R')))&(nrData_df['count']==1)&((nrData_df['Vendor']=='Ericsson')|(nrData_df['Vendor']=='Huawei')|(nrData_df['Vendor']=='Nokia'))&((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==False))&((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==False))].copy()
                        # nrData_df=nrData_df[(nrData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(nrData_df['CellName'].str[4:8],errors='coerce').notnull())&((nrData_df['CellName'].str.len()==10)|((nrData_df['CellName'].str.len()==11)&(nrData_df['CellName'].str[-3]=='R')))&(nrData_df['count']==1)&((nrData_df['Vendor']=='Ericsson')|(nrData_df['Vendor']=='Huawei')|(nrData_df['Vendor']=='Nokia'))&((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==False))&((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==False))].copy()
                        nrData_df=nrData_df.drop_duplicates()
                        nrData_df.reset_index(inplace=True,drop=True)
                        if (len(nrData_df)>0):
                            nrData_df['nrSiteName']=nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-3]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(nrData_df['nrSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                nrData_df=nrData_df.merge(site_df,how='inner',left_on='nrSiteName',right_on='Site')
                                changedNrData_df=pd.DataFrame()
                                replaceNrData_df=pd.DataFrame()
                                if (len(nrData_df)>0):
                                    nrData_df.loc[nrData_df['Longitude']=='','Longitude']=nrData_df['siteLongitude']
                                    nrData_df.loc[nrData_df['Latitude']=='','Latitude']=nrData_df['siteLatitude']
                                    nrData_df=nrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                                    oldnrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'CellName':{'$in':list(dict.fromkeys(list(nrData_df['CellName'])))}},{'_id':False})))
                                    
                                    if len(oldnrData_df)>0:
                                        for item in list(oldnrData_df.columns):oldnrData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedNrData_df=nrData_df.merge(oldnrData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedNrData_df.fillna('',inplace=True)
                                        for item in nrColumnsList:
                                            changedNrData_df['{}State'.format(item)]=False
                                            changedNrData_df.loc[changedNrData_df[item]!=changedNrData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceNrData_df=changedNrData_df[((changedNrData_df['CellNameState']==False)&(changedNrData_df['gNBIdState']==False)&(changedNrData_df['VendorState']==False)&(changedNrData_df['LongitudeState']==False)&(changedNrData_df['LatitudeState']==False)&(changedNrData_df['AzimuthState']==False)&(changedNrData_df['AntennaHeightState']==False)&(changedNrData_df['AntennaTypeState']==False)&(changedNrData_df['nRTACState']==False)&(changedNrData_df['PRACHState']==False)&(changedNrData_df['PCIState']==False)&(changedNrData_df['BandwidthState']==False)&(changedNrData_df['TechnologyState']==False)&(changedNrData_df['MaxPowerState']==False)&(changedNrData_df['CellRangeState']==False)&(changedNrData_df['CellIDState']==False)&(changedNrData_df['MTiltState']==False)&(changedNrData_df['ETiltState']==False)&(changedNrData_df['CellStatusState']==False)&(changedNrData_df['PlanStatusState']==False))].copy()
                                        changedNrData_df=changedNrData_df[((changedNrData_df['CellNameState']==True)|(changedNrData_df['gNBIdState']==True)|(changedNrData_df['VendorState']==True)|(changedNrData_df['LongitudeState']==True)|(changedNrData_df['LatitudeState']==True)|(changedNrData_df['AzimuthState']==True)|(changedNrData_df['AntennaHeightState']==True)|(changedNrData_df['AntennaTypeState']==True)|(changedNrData_df['nRTACState']==True)|(changedNrData_df['PRACHState']==True)|(changedNrData_df['PCIState']==True)|(changedNrData_df['BandwidthState']==True)|(changedNrData_df['TechnologyState']==True)|(changedNrData_df['MaxPowerState']==True)|(changedNrData_df['CellRangeState']==True)|(changedNrData_df['CellIDState']==True)|(changedNrData_df['MTiltState']==True)|(changedNrData_df['ETiltState']==True)|(changedNrData_df['CellStatusState']==True)|(changedNrData_df['PlanStatusState']==True))].copy()
                                        mainnrData_df=changedNrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                                        mainnrData_df=mainnrData_df.drop_duplicates()
                                        mainnrData_df.reset_index(inplace=True,drop=True)
                                        mainnrData_df['lastChangeBy'],mainnrData_df['lastChangeDate'],mainnrData_df['updateWithArasDate'],mainnrData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reservenrData_df=changedNrData_df[(changedNrData_df['CellName']).isin(list(oldnrData_df['OldCellName']))].copy()
                                        reservenrData_df=reservenrData_df.reindex(columns=['OldCellName','OldgNBId','OldVendor','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldnRTAC','OldPRACH','OldPCI','OldarfcnDl','OldarfcnUl','OldBandwidth','OldTechnology','OldMaxPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCellStatus','OldPlanStatus','OldnrSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reservenrData_df=reservenrData_df.drop_duplicates()
                                        reservenrData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reservenrData_df.columns):reservenrData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reservenrData_df)>0:
                                            myclient[dbName]['ReserveNr'].insert_many(reservenrData_df.to_dict(orient='records'))
                                        if len(mainnrData_df)>0:
                                            myclient[dbName]['Nr'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainnrData_df['CellName']))}})
                                            insertedNrDataDfLenInfo=myclient[dbName]['Nr'].insert_many(mainnrData_df.to_dict(orient='records'))
                                            insertedNrDataDfLen=len(list(insertedNrDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(nrData_df)>0:
                                            mainnrData_df=nrData_df.copy()
                                            mainnrData_df['lastChangeBy'],mainnrData_df['lastChangeDate'],mainnrData_df['updateWithArasDate'],mainnrData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedNrDataDfLenInfo=myclient[dbName]['Nr'].insert_many(mainnrData_df.to_dict(orient='records'))
                                            insertedNrDataDfLen=len(list(insertedNrDataDfLenInfo.inserted_ids))
                                    nrMsg='{} of {} item in 5G sheet is import successfully.'.format(insertedNrDataDfLen+len(replaceNrData_df),primaryNrdfLen)
                                else:nrMsg='No item of 5G sheet is import successfully. Please check file'
                            else:nrMsg='Site is not define for any item'
                        else:nrMsg='No item of 5G sheet is import successfully. Please check file'
                    else:nrMsg='No item of 5G sheet is import successfully. Please check file'
                else:nrMsg='Incorrect 5G sheet(5G sheet columns not correct)'
            else:nrMsg='5G sheet is empty'
            if len(neighbourData_df)>0:
                neighbourData_df.fillna('',inplace=True)
                if (list(neighbourData_df.columns)==neighbourColumnsList):
                    neighbourData_df=neighbourData_df[((neighbourData_df['SourceCellName'].str.len()==7)&(neighbourData_df['DestinationCellName'].str.len()==7))].copy()
                    neighbourData_df=neighbourData_df.drop_duplicates()
                    neighbourData_df.reset_index(inplace=True,drop=True)
                    if (len(neighbourData_df)>0):
                        neighbourData_df['SourceCellName']=neighbourData_df['SourceCellName'].str.upper()
                        neighbourData_df['SourceCellName']=neighbourData_df['SourceCellName'].str.replace(' ','')
                        neighbourData_df['DestinationCellName']=neighbourData_df['DestinationCellName'].str.upper()
                        neighbourData_df['DestinationCellName']=neighbourData_df['DestinationCellName'].str.replace(' ','')
                        neighbourData_df['SourceSite']=neighbourData_df['SourceCellName'].str[:-1]
                        neighbourData_df['DestinationSite']=neighbourData_df['DestinationCellName'].str[:-1]
                        CowSiteList=list(dict.fromkeys(list(neighbourData_df['SourceSite'])))
                        neighbourData_df=neighbourData_df.drop_duplicates()
                        neighbourData_df.reset_index(inplace=True,drop=True)
                        for item in CowSiteList:
                            CowCellList=list(dict.fromkeys(list(neighbourData_df.loc[neighbourData_df['SourceSite']==item,'SourceCellName'])))
                            for sourceItem in CowCellList:
                                for destinationItem in CowCellList:
                                    if sourceItem!=destinationItem:neighbourData_df.loc[len(neighbourData_df['SourceCellName']),['SourceCellName','DestinationCellName','SourceSite','DestinationSite']]=[sourceItem,destinationItem,item,item]
                            neighbourData_df=neighbourData_df.drop_duplicates()
                            neighbourData_df.reset_index(inplace=True,drop=True)
                        OtherNeighbourData_df=neighbourData_df.copy()
                        OtherNeighbourData_df.rename(columns={'SourceCellName':'DestinationCellName','DestinationCellName':'SourceCellName','SourceSite':'DestinationSite','DestinationSite':'SourceSite'},inplace=True)
                        lastNeighbourData_df=pd.concat([neighbourData_df,OtherNeighbourData_df],axis=0)
                        lastNeighbourData_df=lastNeighbourData_df.drop_duplicates()
                        lastNeighbourData_df.reset_index(inplace=True,drop=True)
                        if(len(lastNeighbourData_df)>0):                           
                            lastNeighbourData_df=lastNeighbourData_df.drop_duplicates()
                            lastNeighbourData_df.reset_index(inplace=True,drop=True)
                            lastNeighbourData_df['lastChangeBy']=ownerName
                            # myclient[dbName]['Neighbour'].delete_many({'SourceSite':{'$in':list(dict.fromkeys(CowSiteList))}})
                            # myclient[dbName]['Neighbour'].delete_many({'DestinationSite':{'$in':list(dict.fromkeys(CowSiteList))}})
                            insertedNeighbourDataDfLenInfo=myclient[dbName]['Neighbour'].insert_many(lastNeighbourData_df.to_dict(orient='records'))
                            insertedNeighbourDataDfLen=len(list(insertedNeighbourDataDfLenInfo.inserted_ids))
                            neighbourMsg='{} Neighbour is import successfully.'.format(insertedNeighbourDataDfLen)                      
                        else:neighbourMsg='No item of Neighbour sheet is import successfully.Please check file'
                    else:neighbourMsg='No item of Neighbour sheet is import successfully.Please check file'
                else:neighbourMsg='Incorrect Neighbour sheet(Neighbour sheet columns not correct)'
            else:neighbourMsg='Neighbour sheet is empty'
            if len(repeaterColumnsList)>0:
                repeaterData_df.fillna('',inplace=True)
                primaryRepeaterDfLen=len(repeaterData_df)
                if (list(repeaterData_df.columns)==repeaterColumnsList):
                    repeaterData_df=repeaterData_df[repeaterData_df['Name'].str.len()>6].copy()
                    repeaterData_df=repeaterData_df.drop_duplicates()
                    repeaterData_df.reset_index(inplace=True,drop=True)
                    if(len(repeaterData_df)>0):
                        repeaterData_df['Name']=repeaterData_df['Name'].str.upper()
                        repeaterData_df['Name']=repeaterData_df['Name'].str.replace(' ','')
                        repeaterData_df=repeaterData_df[(repeaterData_df['Name'].str.len()==7)].copy()
                        if(len(repeaterData_df)>0):
                            repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                            repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                            repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else 'No Tower')
                            repeaterData_df=repeaterData_df.drop_duplicates()
                            repeaterData_df.reset_index(inplace=True,drop=True)
                            repeaterData_df['count']=repeaterData_df.groupby('Name')['Name'].transform('size')
                            repeaterData_df=repeaterData_df[(repeaterData_df['Longitude']!='')&(repeaterData_df['Latitude']!='')&(repeaterData_df['Name'].str[0:3]=='THR')&(pd.to_numeric(repeaterData_df['Name'].str[3:7],errors='coerce').notnull())&(repeaterData_df['Name'].str.len()==7)&(repeaterData_df['count']==1)].copy()
                            repeaterData_df=repeaterData_df.drop_duplicates()
                            repeaterData_df.reset_index(inplace=True,drop=True)
                            if(len(repeaterData_df)>0):
                                repeaterData_df['History']=ownerName
                                del repeaterData_df['count']
                                myclient[dbName]['Repeater'].delete_many({'Name':{'$in':list(dict.fromkeys(repeaterData_df['Name']))}})
                                insertedRepeaterDataDfLenInfo=myclient[dbName]['Repeater'].insert_many(repeaterData_df.to_dict(orient='records'))
                                insertedRepeaterDataDfLen=len(list(insertedRepeaterDataDfLenInfo.inserted_ids))
                                repeaterMsg='{} of {} item in Repeater sheet is import successfully.'.format(insertedRepeaterDataDfLen,primaryRepeaterDfLen)
                            else:repeaterMsg='No item of Repeater sheet is import successfully.Please check file'
                        else:repeaterMsg='No item of Repeater sheet is import successfully.Please check file'
                    else:repeaterMsg='No item of Repeater sheet is import successfully.Please check file'
                else:repeaterMsg='Incorrect Repeater sheet(Repeater sheet columns not correct)'
            else:repeaterMsg='Repeater sheet is empty'
            resStatus,resMsg='ResponceOK','Site:{}\n2G:{}\n3G:{}\n4G:{}\n5G:{}\nNeighbour:{}\nRepeater:{}'.format(siteMsg,gsmMsg,umtsMsg,lteMsg,nrMsg,neighbourMsg,repeaterMsg)
        else:resStatus,resMsg='Error','Error! Incorrect file sheets'
        return(resStatus,resMsg)
    # except:return('ValueError','OperationError')
'''

def siteDataFileImport(fileAddress:str,mongoDbDataBaseUrl:str,ownerName:str,provinceName:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        changeDate=datetime.now()
        # changeDate=changeDate.strftime("%Y%m%d_%H:%M")
        ownerName=ownerName.lower()
        provinceName=provinceName.lower()
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        resStatus,resMsg='',''
        siteColumnsList=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments']
        gsmColumnsList=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        umtsColumnsList=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        lteColumnsList=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        nrColumnsList=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        neighbourColumnsList=['SourceCellName','DestinationCellName']
        repeaterColumnsList=['Name','Longitude','Latitude','Region','Province','City','SiteType','IndoorOutdoor','SiteName','TowerHeight','Address','SiteLocationStatus','Technology','NumberOfAntenna','BSC','RNC','Comments']
        sheetList=pd.ExcelFile(fileAddress).sheet_names
        if (('Site' in sheetList)&('2G' in sheetList)&('3G' in sheetList)&('4G' in sheetList)&('5G' in sheetList)&('Neighbour' in sheetList)&('Repeater' in sheetList)):
            siteMsg,gsmMsg,umtsMsg,lteMsg,nrMsg,neighbourMsg,repeaterMsg='','','','','','',''
            siteData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='Site'))
            gsmData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='2G'))
            umtsData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='3G'))
            lteData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='4G'))
            nrData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='5G'))
            neighbourData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='Neighbour'))
            repeaterData_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='Repeater'))
            if len(siteData_df)>0:
                insertedSiteDataLen=0
                siteData_df.fillna('',inplace=True)
                primarySitedfLen=len(siteData_df)
                if (list(siteData_df.columns)==siteColumnsList):
                    siteData_df['Site']=siteData_df['Site'].str.upper().str.replace(' ', '')
                    siteData_df['SiteStatus']=siteData_df['SiteStatus'].str.lower().str.replace(' ', '')
                    siteData_df=siteData_df[(siteData_df['Site'].str.len()==6)|(siteData_df['Site'].str.len()==7)].copy()
                    siteData_df=siteData_df.drop_duplicates()
                    siteData_df.reset_index(inplace=True,drop=True)
                    if(len(siteData_df)>0):
                        siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        siteData_df['count']=siteData_df.groupby('Site')['Site'].transform('size')
                        siteData_df=siteData_df[(siteData_df['Site'].str[0:2]==provinceKey)&((siteData_df['Site'].str.len()==6)|((siteData_df['Site'].str.len()==7)&(siteData_df['Site'].str[-1]=='R')))&(siteData_df['Longitude']!='')&(siteData_df['Latitude']!='')&(pd.to_numeric(siteData_df['Site'].str[2:6],errors='coerce').notnull())&(siteData_df['count']==1)&(siteData_df['SiteStatus'].isin(['newsite','onair','offair']))].copy()
                        siteData_df=siteData_df.drop_duplicates()
                        siteData_df.reset_index(inplace=True,drop=True)
                        if len(siteData_df)>0:
                            siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments'])
                            siteData_df=siteData_df.drop_duplicates()
                            siteData_df.reset_index(inplace=True,drop=True)
                            oldSiteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(siteData_df['Site'])))}},{'_id':False})))
                            changedSiteData_df=pd.DataFrame()
                            replaceSiteData_df=pd.DataFrame()
                            if len(oldSiteData_df)>0:
                                for item in list(oldSiteData_df.columns):oldSiteData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                changedSiteData_df=siteData_df.merge(oldSiteData_df,how='left',left_on='Site',right_on='OldSite')
                                changedSiteData_df.fillna('',inplace=True)
                                for item in siteColumnsList:
                                    changedSiteData_df['{}State'.format(item)]=False
                                    changedSiteData_df.loc[changedSiteData_df[item]!=changedSiteData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                replaceSiteData_df=changedSiteData_df[((changedSiteData_df['SiteState']==False)&(changedSiteData_df['LongitudeState']==False)&(changedSiteData_df['LatitudeState']==False)&(changedSiteData_df['RegionState']==False)&(changedSiteData_df['ProvinceState']==False)&(changedSiteData_df['CityState']==False)&(changedSiteData_df['SiteTypeState']==False)&(changedSiteData_df['TowerTypeState']==False)&(changedSiteData_df['IndoorOutdoorState']==False)&(changedSiteData_df['SiteNameState']==False)&(changedSiteData_df['TowerHeightState']==False)&(changedSiteData_df['BuildTypeState']==False)&(changedSiteData_df['SiteAddressState']==False)&(changedSiteData_df['SiteStatusState']==False)&(changedSiteData_df['CommentsState']==False))].copy()
                                changedSiteData_df=changedSiteData_df[((changedSiteData_df['SiteState']==True)|(changedSiteData_df['LongitudeState']==True)|(changedSiteData_df['LatitudeState']==True)|(changedSiteData_df['RegionState']==True)|(changedSiteData_df['ProvinceState']==True)|(changedSiteData_df['CityState']==True)|(changedSiteData_df['SiteTypeState']==True)|(changedSiteData_df['TowerTypeState']==True)|(changedSiteData_df['IndoorOutdoorState']==True)|(changedSiteData_df['SiteNameState']==True)|(changedSiteData_df['TowerHeightState']==True)|(changedSiteData_df['BuildTypeState']==True)|(changedSiteData_df['SiteAddressState']==True)|(changedSiteData_df['SiteStatusState']==True)|(changedSiteData_df['CommentsState']==True))].copy()
                                mainSiteData_df=changedSiteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments'])
                                mainSiteData_df=mainSiteData_df.drop_duplicates()
                                mainSiteData_df.reset_index(inplace=True,drop=True)
                                mainSiteData_df['lastChangeBy'],mainSiteData_df['lastChangeDate'],mainSiteData_df['updateWithArasDate'],mainSiteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                reserveSiteData_df=changedSiteData_df[(changedSiteData_df['Site']).isin(list(oldSiteData_df['OldSite']))].copy()
                                reserveSiteData_df=reserveSiteData_df.reindex(columns=['OldSite','OldLongitude','OldLatitude','OldRegion','OldProvince','OldCity','OldSiteType','OldTowerType','OldIndoorOutdoor','OldSiteName','OldTowerHeight','OldBuildType','OldSiteAddress','OldSiteStatus','OldComments','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                for item in list(reserveSiteData_df.columns):reserveSiteData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                if len(reserveSiteData_df)>0:myclient[dbName]['ReserveSite'].insert_many(reserveSiteData_df.to_dict(orient='records'))
                                if len(mainSiteData_df)>0:
                                    myclient[dbName]['Site'].delete_many({'Site':{'$in':list(dict.fromkeys(mainSiteData_df['Site']))}})
                                    insertedSiteDataLenInfo=myclient[dbName]['Site'].insert_many(mainSiteData_df.to_dict(orient='records'))
                                    insertedSiteDataLen=len(list(insertedSiteDataLenInfo.inserted_ids))
                            else:
                                if len(siteData_df)>0:
                                    mainSiteData_df=siteData_df.copy()
                                    mainSiteData_df['lastChangeBy'],mainSiteData_df['lastChangeDate'],mainSiteData_df['updateWithArasDate'],mainSiteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                    insertedSiteDataLenInfo=myclient[dbName]['Site'].insert_many(mainSiteData_df.to_dict(orient='records'))
                                    insertedSiteDataLen=len(list(insertedSiteDataLenInfo.inserted_ids))
                            siteMsg='{} of {} item in Site sheet is import successfully.'.format(insertedSiteDataLen+len(replaceSiteData_df),primarySitedfLen)
                        else:siteMsg='No item of Site sheet is import successfully.Please check file'
                    else:siteMsg='No item of Site sheet is import successfully.Please check file'
                else:siteMsg='Error! Incorrect Site sheet(Site sheet columns not correct)'
            else:siteMsg='Site sheet is empty'
            if len(gsmData_df)>0:
                insertedGsmDataDfLen=0
                gsmData_df.fillna('',inplace=True)
                primaryGsmdfLen=len(gsmData_df)
                if (list(gsmData_df.columns)==gsmColumnsList):
                    gsmData_df['CellName']=gsmData_df['CellName'].str.upper()
                    gsmData_df['CellName']=gsmData_df['CellName'].str.replace(' ','')
                    gsmData_df['BSC']=gsmData_df['BSC'].str.upper()
                    gsmData_df['BSC']=gsmData_df['BSC'].str.replace(' ','')
                    gsmData_df=gsmData_df[(((gsmData_df['CellName'].str.len()==7)|(gsmData_df['CellName'].str.len()==8)|(gsmData_df['CellName'].str.len()==9)|(gsmData_df['CellName'].str.len()==10))&(gsmData_df['BSC'].str.len()>2))].copy()
                    gsmData_df=gsmData_df.drop_duplicates()
                    gsmData_df.reset_index(inplace=True,drop=True)
                    if (len(gsmData_df)>0):
                        gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['BSIC']=gsmData_df['BSIC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['MAL900']=gsmData_df['MAL900'].str.replace(' ','')
                        gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['MAL1800']=gsmData_df['MAL1800'].str.replace(' ','')
                        gsmData_df['HSN900']=gsmData_df['HSN900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['HSN1800']=gsmData_df['HSN1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['CellID']=''
                        gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        
                        # gsmData_df['CellStatus']=gsmData_df['CellStatus'].apply(lambda x:True if (str(x).lower()=='true') else False  if ((str(x).lower()=='true')|(str(x).lower()=='false')) else False)
                        # gsmData_df['PlanStatus']=gsmData_df['PlanStatus'].apply(lambda x:True if (str(x).lower()=='true') else False  if ((str(x).lower()=='true')|(str(x).lower()=='false')) else False)
                        
                        gsmData_df.loc[((gsmData_df['CellStatus']==True)|(gsmData_df['CellStatus']==1)),'CellStatus']=True
                        gsmData_df.loc[((gsmData_df['CellStatus']==False)|(gsmData_df['CellStatus']==0)),'CellStatus']=False
                        gsmData_df.loc[((gsmData_df['CellStatus']!=True)&(gsmData_df['CellStatus']!=1)&(gsmData_df['CellStatus']!=False)&(gsmData_df['CellStatus']!=0)),'CellStatus']=''
                        gsmData_df.loc[((gsmData_df['PlanStatus']==True)|(gsmData_df['PlanStatus']==1)),'PlanStatus']=True
                        gsmData_df.loc[((gsmData_df['PlanStatus']==False)|(gsmData_df['PlanStatus']==0)),'PlanStatus']=False
                        gsmData_df.loc[((gsmData_df['PlanStatus']!=True)&(gsmData_df['PlanStatus']!=1)&(gsmData_df['PlanStatus']!=False)&(gsmData_df['PlanStatus']!=0)),'PlanStatus']=''
                        gsmData_df['count']=gsmData_df.groupby('CellName')['CellName'].transform('size')
                        gsmData_df=gsmData_df[(gsmData_df['CellName'].str[0:2]==provinceKey)&((gsmData_df['CellName'].str.len()==7)|((gsmData_df['CellName'].str.len()==8)&(gsmData_df['CellName'].str[-2]=='R'))|(gsmData_df['CellName'].str.len()==9)|((gsmData_df['CellName'].str.len()==10)&(gsmData_df['CellName'].str[-2]=='R')))&(gsmData_df['BSC'].str[0]=='B')&((gsmData_df['BSC'].str[-1]=='E')|(gsmData_df['BSC'].str[-1]=='H')|(gsmData_df['BSC'].str[-1]=='N'))&(gsmData_df['count']==1)&((gsmData_df['CellStatus']==True)|(gsmData_df['CellStatus']==False))&((gsmData_df['PlanStatus']==True)|(gsmData_df['PlanStatus']==False))].copy()
                        gsmData_df=gsmData_df.drop_duplicates()
                        gsmData_df.reset_index(inplace=True,drop=True)
                        if len(gsmData_df)>0:
                            gsmData_df['gsmSiteName']=gsmData_df['CellName'].str[:-1]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                site_df['point']=[Point(xy) for xy in zip(site_df['siteLongitude'],site_df['siteLatitude'])]
                                siteDataDict=site_df.to_dict(orient='records')
                                callSourceDict=list(myclient[dbName]['CallSourceBorders'].find({},{'_id':False}))
                                finalSiteDataDict=callSourceDetection(callSourceDict,siteDataDict)
                                site_df=pd.DataFrame(finalSiteDataDict)
                                gsmData_df=gsmData_df.merge(site_df,how='inner',left_on='gsmSiteName',right_on='Site')
                                gsmData_df['CallSource']=gsmData_df['SiteCallSource']
                                changedGsmData_df=pd.DataFrame()
                                replaceGsmData_df=pd.DataFrame()
                                if (len(gsmData_df)>0):
                                    gsmData_df.loc[gsmData_df['Longitude']=='','Longitude']=gsmData_df['siteLongitude']
                                    gsmData_df.loc[gsmData_df['Latitude']=='','Latitude']=gsmData_df['siteLatitude']
                                    gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName'])
                                    gsmData_df=gsmData_df.drop_duplicates()
                                    gsmData_df.reset_index(inplace=True,drop=True)
                                    oldGsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellName':{'$in':list(dict.fromkeys(list(gsmData_df['CellName'])))}},{'_id':False})))
                                    changedGsmData_df=pd.DataFrame()
                                    replaceGsmData_df=pd.DataFrame()
                                    if len(oldGsmData_df)>0:
                                        for item in list(oldGsmData_df.columns):oldGsmData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedGsmData_df=gsmData_df.merge(oldGsmData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedGsmData_df.fillna('',inplace=True)
                                        for item in gsmColumnsList:
                                            changedGsmData_df['{}State'.format(item)]=False
                                            changedGsmData_df.loc[changedGsmData_df[item]!=changedGsmData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceGsmData_df=changedGsmData_df[((changedGsmData_df['CellNameState']==False)&(changedGsmData_df['BSCState']==False)&(changedGsmData_df['LongitudeState']==False)&(changedGsmData_df['LatitudeState']==False)&(changedGsmData_df['AzimuthState']==False)&(changedGsmData_df['AntennaHeightState']==False)&(changedGsmData_df['AntennaTypeState']==False)&(changedGsmData_df['LACState']==False)&(changedGsmData_df['BSICState']==False)&(changedGsmData_df['BCCH900State']==False)&(changedGsmData_df['BCCH1800State']==False)&(changedGsmData_df['MAL900State']==False)&(changedGsmData_df['MAL1800State']==False)&(changedGsmData_df['HSN900State']==False)&(changedGsmData_df['HSN1800State']==False)&(changedGsmData_df['MTiltState']==False)&(changedGsmData_df['ETiltState']==False)&(changedGsmData_df['CallSourceState']==False)&(changedGsmData_df['CellStatusState']==False)&(changedGsmData_df['PlanStatusState']==False))].copy()
                                        changedGsmData_df=changedGsmData_df[((changedGsmData_df['CellNameState']==True)|(changedGsmData_df['BSCState']==True)|(changedGsmData_df['LongitudeState']==True)|(changedGsmData_df['LatitudeState']==True)|(changedGsmData_df['AzimuthState']==True)|(changedGsmData_df['AntennaHeightState']==True)|(changedGsmData_df['AntennaTypeState']==True)|(changedGsmData_df['LACState']==True)|(changedGsmData_df['BSICState']==True)|(changedGsmData_df['BCCH900State']==True)|(changedGsmData_df['BCCH1800State']==True)|(changedGsmData_df['MAL900State']==True)|(changedGsmData_df['MAL1800State']==True)|(changedGsmData_df['HSN900State']==True)|(changedGsmData_df['HSN1800State']==True)|(changedGsmData_df['MTiltState']==True)|(changedGsmData_df['ETiltState']==True)|(changedGsmData_df['CallSourceState']==True)|(changedGsmData_df['CellStatusState']==True)|(changedGsmData_df['PlanStatusState']==True))].copy()
                                        mainGsmData_df=changedGsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName'])
                                        mainGsmData_df=mainGsmData_df.drop_duplicates()
                                        mainGsmData_df.reset_index(inplace=True,drop=True)
                                        mainGsmData_df['lastChangeBy'],mainGsmData_df['lastChangeDate'],mainGsmData_df['updateWithArasDate'],mainGsmData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reserveGsmData_df=changedGsmData_df[(changedGsmData_df['CellName']).isin(list(oldGsmData_df['OldCellName']))].copy()
                                        reserveGsmData_df=reserveGsmData_df.reindex(columns=['OldCellName','OldBSC','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldLAC','OldBSIC','OldBCCH900','OldBCCH1800','OldMAL900','OldMAL1800','OldHSN900','OldHSN1800','OldCellID','OldMTilt','OldETilt','OldCallSource','OldCellStatus','OldPlanStatus','OldgsmSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reserveGsmData_df=reserveGsmData_df.drop_duplicates()
                                        reserveGsmData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reserveGsmData_df.columns):reserveGsmData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reserveGsmData_df)>0:
                                            myclient[dbName]['ReserveGsm'].insert_many(reserveGsmData_df.to_dict(orient='records'))
                                        if len(mainGsmData_df)>0:
                                            myclient[dbName]['Gsm'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainGsmData_df['CellName']))}})
                                            insertedGsmDataDfLenInfo=myclient[dbName]['Gsm'].insert_many(mainGsmData_df.to_dict(orient='records'))
                                            insertedGsmDataDfLen=len(list(insertedGsmDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(gsmData_df)>0:
                                            mainGsmData_df=gsmData_df.copy()
                                            mainGsmData_df['lastChangeBy'],mainGsmData_df['lastChangeDate'],mainGsmData_df['updateWithArasDate'],mainGsmData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedGsmDataDfLenInfo=myclient[dbName]['Gsm'].insert_many(mainGsmData_df.to_dict(orient='records'))
                                            insertedGsmDataDfLen=len(list(insertedGsmDataDfLenInfo.inserted_ids))
                                gsmMsg='{} of {} item in 2G sheet is import successfully.'.format(insertedGsmDataDfLen+len(replaceGsmData_df),primaryGsmdfLen)
                            else:gsmMsg='Site is not define for any item'
                        else:gsmMsg='No item of 2G sheet is import successfully. Please check file'
                    else:gsmMsg='No item of 2G sheet is import successfully. Please check file'
                else:gsmMsg='Incorrect 2G sheet(2G sheet columns not correct)'
            else:gsmMsg='2G sheet is empty'
            if len(umtsData_df)>0:
                insertedUmtsDataDfLen=0
                umtsData_df.fillna('',inplace=True)
                primaryUmtsdfLen=len(umtsData_df)
                if (list(umtsData_df.columns)==umtsColumnsList):
                    umtsData_df=umtsData_df[(((umtsData_df['CellName'].str.len()==10)|(umtsData_df['CellName'].str.len()==11))&(umtsData_df['RNC'].str.len()>2))].copy()
                    umtsData_df=umtsData_df.drop_duplicates()
                    umtsData_df.reset_index(inplace=True,drop=True)
                    if (len(umtsData_df)>0):
                        umtsData_df['CellName']=umtsData_df['CellName'].str.upper()
                        umtsData_df['CellName']=umtsData_df['CellName'].str.replace(' ','')
                        umtsData_df['RNC']=umtsData_df['RNC'].str.upper()
                        umtsData_df['RNC']=umtsData_df['RNC'].str.replace(' ','')
                        umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        umtsData_df['URA']=umtsData_df['URA'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        umtsData_df['UarfcnDl']=umtsData_df['UarfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else (x))
                        umtsData_df['UarfcnUl']=umtsData_df['UarfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        umtsData_df.loc[(umtsData_df['CellName'].str[2:4]=='2U')&(umtsData_df['CellName'].str[-1]=='1'),['UarfcnDl','UarfcnUl']]=['3021','2796']
                        umtsData_df.loc[(umtsData_df['CellName'].str[2:4]=='2U')&(umtsData_df['CellName'].str[-1]=='2'),['UarfcnDl','UarfcnUl']]=['3046','2821']
                        umtsData_df.loc[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='1'),['UarfcnDl','UarfcnUl']]=['10838','9888']
                        umtsData_df.loc[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='2'),['UarfcnDl','UarfcnUl']]=['10813','9863']
                        umtsData_df.loc[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='3'),['UarfcnDl','UarfcnUl']]=['10700','9750']
                        umtsData_df.loc[(umtsData_df['CellName'].str[2:4]=='1U')&(umtsData_df['CellName'].str[-1]=='4'),['UarfcnDl','UarfcnUl']]=['10725','9775']
                        umtsData_df['MaxPower']=umtsData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['PilotPower']=umtsData_df['PilotPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['CellRange']=umtsData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['CellID']=''
                        umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        # umtsData_df['CellStatus']=umtsData_df['CellStatus'].apply(lambda x:True if (str(x).lower()=='true') else False  if ((str(x).lower()=='true')|(str(x).lower()=='false')) else False)
                        # umtsData_df['PlanStatus']=umtsData_df['PlanStatus'].apply(lambda x:True if (str(x).lower()=='true') else False  if ((str(x).lower()=='true')|(str(x).lower()=='false')) else False)
                        umtsData_df.loc[((umtsData_df['CellStatus']==True)|(umtsData_df['CellStatus']==1)),'CellStatus']=True
                        umtsData_df.loc[((umtsData_df['CellStatus']==False)|(umtsData_df['CellStatus']==0)),'CellStatus']=False
                        umtsData_df.loc[((umtsData_df['CellStatus']!=True)&(umtsData_df['CellStatus']!=1)&(umtsData_df['CellStatus']!=False)&(umtsData_df['CellStatus']!=0)),'CellStatus']=''
                        umtsData_df.loc[((umtsData_df['PlanStatus']==True)|(umtsData_df['PlanStatus']=='True')|(umtsData_df['PlanStatus']==1)),'PlanStatus']=True
                        umtsData_df.loc[((umtsData_df['PlanStatus']==False)|(umtsData_df['PlanStatus']==0)),'PlanStatus']=False
                        umtsData_df.loc[((umtsData_df['PlanStatus']!=True)&(umtsData_df['PlanStatus']!=1)&(umtsData_df['PlanStatus']!=False)&(umtsData_df['PlanStatus']!=0)),'PlanStatus']=''
                        umtsData_df['count']=umtsData_df.groupby('CellName')['CellName'].transform('size')
                        umtsData_df=umtsData_df[(umtsData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(umtsData_df['CellName'].str[4:8],errors='coerce').notnull())&((umtsData_df['CellName'].str.len()==10)|((umtsData_df['CellName'].str.len()==11)&(umtsData_df['CellName'].str[-3]=='R')))&(umtsData_df['RNC'].str[0]=='R')&((umtsData_df['RNC'].str[-1]=='E')|(umtsData_df['RNC'].str[-1]=='H')|(umtsData_df['RNC'].str[-1]=='N'))&(umtsData_df['count']==1)&((umtsData_df['CellStatus']==True)|(umtsData_df['CellStatus']==False))&((umtsData_df['PlanStatus']==True)|(umtsData_df['PlanStatus']==False))].copy()
                        umtsData_df=umtsData_df.drop_duplicates()
                        umtsData_df.reset_index(inplace=True,drop=True)
                        if (len(umtsData_df)>0):
                            umtsData_df['umtsSiteName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-2]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                site_df['point']=[Point(xy) for xy in zip(site_df['siteLongitude'],site_df['siteLatitude'])]
                                siteDataDict=site_df.to_dict(orient='records')
                                callSourceDict=list(myclient[dbName]['CallSourceBorders'].find({},{'_id':False}))
                                uraDict=list(myclient[dbName]['UraBorders'].find({},{'_id':False}))
                                finalSiteDataDict=callSourceDetection(callSourceDict,siteDataDict)
                                finalSiteDataDict=uraDetection(uraDict,finalSiteDataDict)
                                site_df=pd.DataFrame(finalSiteDataDict)
                                umtsData_df=umtsData_df.merge(site_df,how='inner',left_on='umtsSiteName',right_on='Site')
                                umtsData_df['CallSource']=umtsData_df['SiteCallSource']
                                umtsData_df['URA']=umtsData_df['SiteURA']
                                changedUmtsData_df=pd.DataFrame()
                                replaceUmtsData_df=pd.DataFrame()
                                if len(umtsData_df)>0:
                                    umtsData_df.loc[umtsData_df['Longitude']=='','Longitude']=umtsData_df['siteLongitude']
                                    umtsData_df.loc[umtsData_df['Latitude']=='','Latitude']=umtsData_df['siteLatitude']
                                    umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName'])
                                    umtsData_df=umtsData_df.drop_duplicates()
                                    umtsData_df.reset_index(inplace=True,drop=True)
                                    oldumtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellName':{'$in':list(dict.fromkeys(list(umtsData_df['CellName'])))}},{'_id':False})))
                                    if len(oldumtsData_df)>0:
                                        for item in list(oldumtsData_df.columns):oldumtsData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedUmtsData_df=umtsData_df.merge(oldumtsData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedUmtsData_df.fillna('',inplace=True)
                                        for item in umtsColumnsList:
                                            changedUmtsData_df['{}State'.format(item)]=False
                                            changedUmtsData_df.loc[changedUmtsData_df[item]!=changedUmtsData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceUmtsData_df=changedUmtsData_df[((changedUmtsData_df['CellNameState']==False)&(changedUmtsData_df['RNCState']==False)&(changedUmtsData_df['LongitudeState']==False)&(changedUmtsData_df['LatitudeState']==False)&(changedUmtsData_df['AzimuthState']==False)&(changedUmtsData_df['AntennaHeightState']==False)&(changedUmtsData_df['AntennaTypeState']==False)&(changedUmtsData_df['LACState']==False)&(changedUmtsData_df['PSCState']==False)&(changedUmtsData_df['URAState']==False)&(changedUmtsData_df['UarfcnDlState']==False)&(changedUmtsData_df['UarfcnUlState']==False)&(changedUmtsData_df['MaxPowerState']==False)&(changedUmtsData_df['PilotPowerState']==False)&(changedUmtsData_df['CellRangeState']==False)&(changedUmtsData_df['MTiltState']==False)&(changedUmtsData_df['ETiltState']==False)&(changedUmtsData_df['CallSourceState']==False)&(changedUmtsData_df['CellStatusState']==False)&(changedUmtsData_df['PlanStatusState']==False))].copy()
                                        changedUmtsData_df=changedUmtsData_df[((changedUmtsData_df['CellNameState']==True)|(changedUmtsData_df['RNCState']==True)|(changedUmtsData_df['LongitudeState']==True)|(changedUmtsData_df['LatitudeState']==True)|(changedUmtsData_df['AzimuthState']==True)|(changedUmtsData_df['AntennaHeightState']==True)|(changedUmtsData_df['AntennaTypeState']==True)|(changedUmtsData_df['LACState']==True)|(changedUmtsData_df['PSCState']==True)|(changedUmtsData_df['URAState']==True)|(changedUmtsData_df['UarfcnDlState']==True)|(changedUmtsData_df['UarfcnUlState']==True)|(changedUmtsData_df['MaxPowerState']==True)|(changedUmtsData_df['PilotPowerState']==True)|(changedUmtsData_df['CellRangeState']==True)|(changedUmtsData_df['MTiltState']==True)|(changedUmtsData_df['ETiltState']==True)|(changedUmtsData_df['CallSourceState']==True)|(changedUmtsData_df['CellStatusState']==True)|(changedUmtsData_df['PlanStatusState']==True))].copy()
                                        mainUmtsData_df=changedUmtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName'])
                                        mainUmtsData_df=mainUmtsData_df.drop_duplicates()
                                        mainUmtsData_df.reset_index(inplace=True,drop=True)
                                        mainUmtsData_df['lastChangeBy'],mainUmtsData_df['lastChangeDate'],mainUmtsData_df['updateWithArasDate'],mainUmtsData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reserveUmtsData_df=changedUmtsData_df[(changedUmtsData_df['CellName']).isin(list(oldumtsData_df['OldCellName']))].copy()
                                        reserveUmtsData_df=reserveUmtsData_df.reindex(columns=['OldCellName','OldRNC','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldLAC','OldPSC','OldURA','OldUarfcnDl','OldUarfcnUl','OldMaxPower','OldPilotPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCallSource','OldCellStatus','OldPlanStatus','OldumtsSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reserveUmtsData_df=reserveUmtsData_df.drop_duplicates()
                                        reserveUmtsData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reserveUmtsData_df.columns):reserveUmtsData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reserveUmtsData_df)>0:myclient[dbName]['ReserveUmts'].insert_many(reserveUmtsData_df.to_dict(orient='records'))
                                        if len(mainUmtsData_df)>0:
                                            myclient[dbName]['Umts'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainUmtsData_df['CellName']))}})
                                            insertedUmtsDataDfLenInfo=myclient[dbName]['Umts'].insert_many(mainUmtsData_df.to_dict(orient='records'))
                                            insertedUmtsDataDfLen=len(list(insertedUmtsDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(umtsData_df)>0:
                                            mainUmtsData_df=umtsData_df.copy()
                                            mainUmtsData_df['lastChangeBy'],mainUmtsData_df['lastChangeDate'],mainUmtsData_df['updateWithArasDate'],mainUmtsData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedUmtsDataDfLenInfo=myclient[dbName]['Umts'].insert_many(mainUmtsData_df.to_dict(orient='records'))
                                            insertedUmtsDataDfLen=len(list(insertedUmtsDataDfLenInfo.inserted_ids))
                                    umtsMsg='{} of {} item in 3G sheet is import successfully.'.format(insertedUmtsDataDfLen+len(replaceUmtsData_df),primaryUmtsdfLen)
                                else:umtsMsg='No item of 3G sheet is import successfully. Please check file'
                            else:umtsMsg='Site is not define for any item'
                        else:umtsMsg='No item of 3G sheet is import successfully. Please check file..'
                    else:umtsMsg='No item of 3G sheet is import successfully. Please check file.'
                else:umtsMsg='Incorrect 3G sheet(3G sheet columns not correct)'
            else:umtsMsg='3G sheet is empty'
            if len(lteData_df)>0:
                insertedLteDataDfLen=0
                lteData_df.fillna('',inplace=True)
                primaryLtedfLen=len(lteData_df)
                if (list(lteData_df.columns)==lteColumnsList):
                    lteData_df=lteData_df[(((lteData_df['CellName'].str.len()==10)|(lteData_df['CellName'].str.len()==11))&(lteData_df['Vendor'].str.len()>0))].copy()
                    lteData_df=lteData_df.drop_duplicates()
                    lteData_df.reset_index(inplace=True,drop=True)
                    if (len(lteData_df)>0):
                        lteData_df['CellName']=lteData_df['CellName'].str.upper()
                        lteData_df['CellName']=lteData_df['CellName'].str.replace(' ','')
                        lteData_df['Vendor']=lteData_df['Vendor'].str.title()
                        lteData_df['Vendor']=lteData_df['Vendor'].str.replace(' ','')
                        lteData_df['eNBId']=lteData_df['eNBId'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                        lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['Bandwidth']=lteData_df['Bandwidth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['EarfcnDl']=lteData_df['EarfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['EarfcnUl']=lteData_df['EarfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='1L')&(lteData_df['CellName'].str[-1]=='1'),['EarfcnDl','EarfcnUl']]=['3300','21300']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='1L')&(lteData_df['CellName'].str[-1]=='2'),['EarfcnDl','EarfcnUl']]=['3102','21102']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='2L')&(lteData_df['CellName'].str[-1]=='1'),['EarfcnDl','EarfcnUl']]=['1500','19500']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='2L')&(lteData_df['CellName'].str[-1]=='2'),['EarfcnDl','EarfcnUl']]=['1329','19329']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='3L')&(lteData_df['CellName'].str[-1]=='1')&(lteData_df['Bandwidth']=='10000'),['EarfcnDl','EarfcnUl']]=['450','18450']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='3L')&(lteData_df['CellName'].str[-1]=='1')&(lteData_df['Bandwidth']=='15000'),['EarfcnDl','EarfcnUl']]=['500','18500']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='3L')&(lteData_df['CellName'].str[-1]=='1')&(lteData_df['Bandwidth']=='20000'),['EarfcnDl','EarfcnUl']]=['425','18425']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='5L')&(lteData_df['CellName'].str[-1]=='1')&((lteData_df['CellName'].str[:-1]+'3').isin(list(lteData_df['CellName']))),['EarfcnDl','EarfcnUl']]=['38750','']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='5L')&(lteData_df['CellName'].str[-1]=='1'),['EarfcnDl','EarfcnUl']]=['38752','']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='5L')&(lteData_df['CellName'].str[-1]=='2'),['EarfcnDl','EarfcnUl']]=['38950','']
                        lteData_df.loc[(lteData_df['CellName'].str[2:4]=='5L')&(lteData_df['CellName'].str[-1]=='3'),['EarfcnDl','EarfcnUl']]=['39525','']
                        lteData_df['MaxPower']=lteData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['CellRange']=lteData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteDataDict=lteData_df.to_dict(orient='records')
                        finalLteDataDict=lteLocalCellID(lteDataDict)
                        lteData_df=pd.DataFrame(finalLteDataDict)
                        lteData_df['CellID']=lteData_df['CellID'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        lteData_df.loc[((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==1)),'CellStatus']=True
                        lteData_df.loc[((lteData_df['CellStatus']==False)|(lteData_df['CellStatus']==0)),'CellStatus']=False
                        lteData_df.loc[((lteData_df['CellStatus']!=True)&(lteData_df['CellStatus']!=1)&(lteData_df['CellStatus']!=False)&(lteData_df['CellStatus']!=0)),'CellStatus']=''
                        lteData_df.loc[((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==1)),'PlanStatus']=True
                        lteData_df.loc[((lteData_df['PlanStatus']==False)|(lteData_df['PlanStatus']==0)),'PlanStatus']=False
                        lteData_df.loc[((lteData_df['PlanStatus']!=True)&(lteData_df['PlanStatus']!=1)&(lteData_df['PlanStatus']!=False)&(lteData_df['PlanStatus']!=0)),'PlanStatus']=''
                        lteData_df['count']=lteData_df.groupby('CellName')['CellName'].transform('size')
                        # lteData_df=lteData_df[(lteData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(lteData_df['CellName'].str[4:8],errors='coerce').notnull())&((lteData_df['CellName'].str.len()==10)|((lteData_df['CellName'].str.len()==11)&(lteData_df['CellName'].str[-3]=='R')))&(lteData_df['count']==1)&((lteData_df['Vendor']=='Ericsson')|(lteData_df['Vendor']=='Huawei')|(lteData_df['Vendor']=='Nokia'))&((lteData_df['DivisionDuplex']=='FDD')|(lteData_df['DivisionDuplex']=='TDD'))&((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==False))&((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==False))].copy()
                        lteData_df=lteData_df[(lteData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(lteData_df['CellName'].str[4:8],errors='coerce').notnull())&((lteData_df['CellName'].str.len()==10)|((lteData_df['CellName'].str.len()==11)&(lteData_df['CellName'].str[-3]=='R')))&(lteData_df['count']==1)&((lteData_df['DivisionDuplex']=='FDD')|(lteData_df['DivisionDuplex']=='TDD'))&((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==False))&((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==False))].copy()
                        lteData_df=lteData_df.drop_duplicates()
                        lteData_df.reset_index(inplace=True,drop=True)
                        if (len(lteData_df)>0):
                            lteData_df['lteSiteName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-2]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(lteData_df['lteSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                lteData_df=lteData_df.merge(site_df,how='inner',left_on='lteSiteName',right_on='Site')
                                changedLteData_df=pd.DataFrame()
                                replaceLteData_df=pd.DataFrame()
                                if (len(lteData_df)>0):
                                    lteData_df.loc[lteData_df['Longitude']=='','Longitude']=lteData_df['siteLongitude']
                                    lteData_df.loc[lteData_df['Latitude']=='','Latitude']=lteData_df['siteLatitude']
                                    lteData_df=lteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                                    oldlteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellName':{'$in':list(dict.fromkeys(list(lteData_df['CellName'])))}},{'_id':False})))
                                    if len(oldlteData_df)>0:
                                        for item in list(oldlteData_df.columns):oldlteData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedLteData_df=lteData_df.merge(oldlteData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedLteData_df.fillna('',inplace=True)
                                        for item in lteColumnsList:
                                            changedLteData_df['{}State'.format(item)]=False
                                            changedLteData_df.loc[changedLteData_df[item]!=changedLteData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceLteData_df=changedLteData_df[((changedLteData_df['CellNameState']==False)&(changedLteData_df['eNBIdState']==False)&(changedLteData_df['VendorState']==False)&(changedLteData_df['LongitudeState']==False)&(changedLteData_df['LatitudeState']==False)&(changedLteData_df['AzimuthState']==False)&(changedLteData_df['AntennaHeightState']==False)&(changedLteData_df['AntennaTypeState']==False)&(changedLteData_df['TACState']==False)&(changedLteData_df['PRACHState']==False)&(changedLteData_df['PCIState']==False)&(changedLteData_df['EarfcnDlState']==False)&(changedLteData_df['EarfcnUlState']==False)&(changedLteData_df['BandwidthState']==False)&(changedLteData_df['DivisionDuplexState']==False)&(changedLteData_df['MaxPowerState']==False)&(changedLteData_df['CellRangeState']==False)&(changedLteData_df['CellIDState']==False)&(changedLteData_df['MTiltState']==False)&(changedLteData_df['ETiltState']==False)&(changedLteData_df['CellStatusState']==False)&(changedLteData_df['PlanStatusState']==False))].copy()
                                        changedLteData_df=changedLteData_df[((changedLteData_df['CellNameState']==True)|(changedLteData_df['eNBIdState']==True)|(changedLteData_df['VendorState']==True)|(changedLteData_df['LongitudeState']==True)|(changedLteData_df['LatitudeState']==True)|(changedLteData_df['AzimuthState']==True)|(changedLteData_df['AntennaHeightState']==True)|(changedLteData_df['AntennaTypeState']==True)|(changedLteData_df['TACState']==True)|(changedLteData_df['PRACHState']==True)|(changedLteData_df['PCIState']==True)|(changedLteData_df['EarfcnDlState']==True)|(changedLteData_df['EarfcnUlState']==True)|(changedLteData_df['BandwidthState']==True)|(changedLteData_df['DivisionDuplexState']==True)|(changedLteData_df['MaxPowerState']==True)|(changedLteData_df['CellRangeState']==True)|(changedLteData_df['CellIDState']==True)|(changedLteData_df['MTiltState']==True)|(changedLteData_df['ETiltState']==True)|(changedLteData_df['CellStatusState']==True)|(changedLteData_df['PlanStatusState']==True))].copy()
                                        mainLteData_df=changedLteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                                        mainLteData_df=mainLteData_df.drop_duplicates()
                                        mainLteData_df.reset_index(inplace=True,drop=True)
                                        mainLteData_df['lastChangeBy'],mainLteData_df['lastChangeDate'],mainLteData_df['updateWithArasDate'],mainLteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reserveLteData_df=changedLteData_df[(changedLteData_df['CellName']).isin(list(oldlteData_df['OldCellName']))].copy()
                                        reserveLteData_df=reserveLteData_df.reindex(columns=['OldCellName','OldeNBId','OldVendor','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldTAC','OldPRACH','OldPCI','OldEarfcnDl','OldEarfcnUl','OldBandwidth','OldDivisionDuplex','OldMaxPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCellStatus','OldPlanStatus','OldlteSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reserveLteData_df=reserveLteData_df.drop_duplicates()
                                        reserveLteData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reserveLteData_df.columns):reserveLteData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reserveLteData_df)>0:
                                            myclient[dbName]['ReserveLte'].insert_many(reserveLteData_df.to_dict(orient='records'))
                                        if len(mainLteData_df)>0:
                                            myclient[dbName]['Lte'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainLteData_df['CellName']))}})
                                            insertedLteDataDfLenInfo=myclient[dbName]['Lte'].insert_many(mainLteData_df.to_dict(orient='records'))
                                            insertedLteDataDfLen=len(list(insertedLteDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(lteData_df)>0:
                                            mainLteData_df=lteData_df.copy()
                                            mainLteData_df['lastChangeBy'],mainLteData_df['lastChangeDate'],mainLteData_df['updateWithArasDate'],mainLteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedLteDataDfLenInfo=myclient[dbName]['Lte'].insert_many(mainLteData_df.to_dict(orient='records'))
                                            insertedLteDataDfLen=len(list(insertedLteDataDfLenInfo.inserted_ids))
                                    lteMsg='{} of {} item in 4G sheet is import successfully.'.format(insertedLteDataDfLen+len(replaceLteData_df),primaryLtedfLen)
                                else:lteMsg='No item of 4G sheet is import successfully. Please check file'
                            else:lteMsg='Site is not define for any item'
                        else:lteMsg='No item of 4G sheet is import successfully. Please check file'
                    else:lteMsg='No item of 4G sheet is import successfully. Please check file'
                else:lteMsg='Incorrect 4G sheet(4G sheet columns not correct)'
            else:lteMsg='4G sheet is empty'
            if len(nrData_df)>0:
                insertedNrDataDfLen=0
                nrData_df.fillna('',inplace=True)
                primaryNrdfLen=len(nrData_df)
                if (nrData_df.columns.tolist()==nrColumnsList):
                    nrData_df=nrData_df[(((nrData_df['CellName'].str.len()==11)|(nrData_df['CellName'].str.len()==12))&(nrData_df['Vendor'].str.len()>0))].copy()
                    # nrData_df=nrData_df[(((nrData_df['CellName'].str.len()==10)|(nrData_df['CellName'].str.len()==11))&(nrData_df['Vendor'].str.len()>0))].copy()
                    nrData_df=nrData_df.drop_duplicates()
                    nrData_df.reset_index(inplace=True,drop=True)
                    if (len(nrData_df)>0):
                        nrData_df['CellName']=nrData_df['CellName'].str.upper()
                        nrData_df['CellName']=nrData_df['CellName'].str.replace(' ','')
                        nrData_df['Vendor']=nrData_df['Vendor'].str.title()
                        nrData_df['Vendor']=nrData_df['Vendor'].str.replace(' ','')
                        nrData_df['gNBId']=nrData_df['gNBId'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        # nrData_df['arfcnDl']=nrData_df['arfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        # nrData_df['arfcnUl']=nrData_df['arfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df.loc[(nrData_df['CellName'].str[2:4]=='1N')&(nrData_df['CellName'].str[-1]=='1'),['arfcnDl','arfcnUl']]=['650000','']
                        # nrData_df.loc[(nrData_df['CellName'].str[2:4]=='1N')&(nrData_df['CellName'].str[-1]=='2'),['arfcnDl','arfcnUl']]=['643332','']
                        
                        nrData_df['Bandwidth']=nrData_df['Bandwidth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['Technology']=nrData_df['Technology'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                        nrData_df['MaxPower']=nrData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['CellRange']=nrData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['CellID']=nrData_df['CellID'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else str(x))
                        nrData_df.loc[((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==1)),'CellStatus']=True
                        nrData_df.loc[((nrData_df['CellStatus']==False)|(nrData_df['CellStatus']==0)),'CellStatus']=False
                        nrData_df.loc[((nrData_df['CellStatus']!=True)&(nrData_df['CellStatus']!=1)&(nrData_df['CellStatus']!=False)&(nrData_df['CellStatus']!=0)),'CellStatus']=''
                        nrData_df.loc[((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==1)),'PlanStatus']=True
                        nrData_df.loc[((nrData_df['PlanStatus']==False)|(nrData_df['PlanStatus']==0)),'PlanStatus']=False
                        nrData_df.loc[((nrData_df['PlanStatus']!=True)&(nrData_df['PlanStatus']!=1)&(nrData_df['PlanStatus']!=False)&(nrData_df['PlanStatus']!=0)),'PlanStatus']=''
                        nrData_df['count']=nrData_df.groupby('CellName')['CellName'].transform('size')
                        # nrData_df=nrData_df[(nrData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(nrData_df['CellName'].str[4:8],errors='coerce').notnull())&((nrData_df['CellName'].str.len()==11)|((nrData_df['CellName'].str.len()==12)&(nrData_df['CellName'].str[-4]=='R')))&(nrData_df['count']==1)&((nrData_df['Vendor']=='Ericsson')|(nrData_df['Vendor']=='Huawei')|(nrData_df['Vendor']=='Nokia'))&((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==False))&((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==False))].copy()
                        nrData_df=nrData_df[(nrData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(nrData_df['CellName'].str[4:8],errors='coerce').notnull())&((nrData_df['CellName'].str.len()==11)|((nrData_df['CellName'].str.len()==12)&(nrData_df['CellName'].str[-4]=='R')))&(nrData_df['count']==1)&((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==False))&((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==False))].copy()
                        nrData_df=nrData_df.drop_duplicates()
                        nrData_df.reset_index(inplace=True,drop=True)
                        if (len(nrData_df)>0):
                            nrData_df['nrSiteName']=nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-3]
                            site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(nrData_df['nrSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                            if len(site_df)>0:
                                site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                                nrData_df=nrData_df.merge(site_df,how='inner',left_on='nrSiteName',right_on='Site')
                                changedNrData_df=pd.DataFrame()
                                replaceNrData_df=pd.DataFrame()
                                if (len(nrData_df)>0):
                                    nrData_df.loc[nrData_df['Longitude']=='','Longitude']=nrData_df['siteLongitude']
                                    nrData_df.loc[nrData_df['Latitude']=='','Latitude']=nrData_df['siteLatitude']
                                    nrData_df=nrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                                    oldnrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'CellName':{'$in':list(dict.fromkeys(list(nrData_df['CellName'])))}},{'_id':False})))
                                    
                                    if len(oldnrData_df)>0:
                                        for item in list(oldnrData_df.columns):oldnrData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                        changedNrData_df=nrData_df.merge(oldnrData_df,how='left',left_on='CellName',right_on='OldCellName')
                                        changedNrData_df.fillna('',inplace=True)
                                        for item in nrColumnsList:
                                            changedNrData_df['{}State'.format(item)]=False
                                            changedNrData_df.loc[changedNrData_df[item]!=changedNrData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                        replaceNrData_df=changedNrData_df[((changedNrData_df['CellNameState']==False)&(changedNrData_df['gNBIdState']==False)&(changedNrData_df['VendorState']==False)&(changedNrData_df['LongitudeState']==False)&(changedNrData_df['LatitudeState']==False)&(changedNrData_df['AzimuthState']==False)&(changedNrData_df['AntennaHeightState']==False)&(changedNrData_df['AntennaTypeState']==False)&(changedNrData_df['nRTACState']==False)&(changedNrData_df['PRACHState']==False)&(changedNrData_df['PCIState']==False)&(changedNrData_df['BandwidthState']==False)&(changedNrData_df['TechnologyState']==False)&(changedNrData_df['MaxPowerState']==False)&(changedNrData_df['CellRangeState']==False)&(changedNrData_df['CellIDState']==False)&(changedNrData_df['MTiltState']==False)&(changedNrData_df['ETiltState']==False)&(changedNrData_df['CellStatusState']==False)&(changedNrData_df['PlanStatusState']==False))].copy()
                                        changedNrData_df=changedNrData_df[((changedNrData_df['CellNameState']==True)|(changedNrData_df['gNBIdState']==True)|(changedNrData_df['VendorState']==True)|(changedNrData_df['LongitudeState']==True)|(changedNrData_df['LatitudeState']==True)|(changedNrData_df['AzimuthState']==True)|(changedNrData_df['AntennaHeightState']==True)|(changedNrData_df['AntennaTypeState']==True)|(changedNrData_df['nRTACState']==True)|(changedNrData_df['PRACHState']==True)|(changedNrData_df['PCIState']==True)|(changedNrData_df['BandwidthState']==True)|(changedNrData_df['TechnologyState']==True)|(changedNrData_df['MaxPowerState']==True)|(changedNrData_df['CellRangeState']==True)|(changedNrData_df['CellIDState']==True)|(changedNrData_df['MTiltState']==True)|(changedNrData_df['ETiltState']==True)|(changedNrData_df['CellStatusState']==True)|(changedNrData_df['PlanStatusState']==True))].copy()
                                        mainnrData_df=changedNrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                                        mainnrData_df=mainnrData_df.drop_duplicates()
                                        mainnrData_df.reset_index(inplace=True,drop=True)
                                        mainnrData_df['lastChangeBy'],mainnrData_df['lastChangeDate'],mainnrData_df['updateWithArasDate'],mainnrData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                        reservenrData_df=changedNrData_df[(changedNrData_df['CellName']).isin(list(oldnrData_df['OldCellName']))].copy()
                                        reservenrData_df=reservenrData_df.reindex(columns=['OldCellName','OldgNBId','OldVendor','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldnRTAC','OldPRACH','OldPCI','OldarfcnDl','OldarfcnUl','OldBandwidth','OldTechnology','OldMaxPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCellStatus','OldPlanStatus','OldnrSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                        reservenrData_df=reservenrData_df.drop_duplicates()
                                        reservenrData_df.reset_index(inplace=True,drop=True)
                                        for item in list(reservenrData_df.columns):reservenrData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                        if len(reservenrData_df)>0:
                                            myclient[dbName]['ReserveNr'].insert_many(reservenrData_df.to_dict(orient='records'))
                                        if len(mainnrData_df)>0:
                                            myclient[dbName]['Nr'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainnrData_df['CellName']))}})
                                            insertedNrDataDfLenInfo=myclient[dbName]['Nr'].insert_many(mainnrData_df.to_dict(orient='records'))
                                            insertedNrDataDfLen=len(list(insertedNrDataDfLenInfo.inserted_ids))
                                    else:
                                        if len(nrData_df)>0:
                                            mainnrData_df=nrData_df.copy()
                                            mainnrData_df['lastChangeBy'],mainnrData_df['lastChangeDate'],mainnrData_df['updateWithArasDate'],mainnrData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                            insertedNrDataDfLenInfo=myclient[dbName]['Nr'].insert_many(mainnrData_df.to_dict(orient='records'))
                                            insertedNrDataDfLen=len(list(insertedNrDataDfLenInfo.inserted_ids))
                                    nrMsg='{} of {} item in 5G sheet is import successfully.'.format(insertedNrDataDfLen+len(replaceNrData_df),primaryNrdfLen)
                                else:nrMsg='No item of 5G sheet is import successfully. Please check file'
                            else:nrMsg='Site is not define for any item'
                        else:nrMsg='No item of 5G sheet is import successfully. Please check file'
                    else:nrMsg='No item of 5G sheet is import successfully. Please check file'
                else:nrMsg='Incorrect 5G sheet(5G sheet columns not correct)'
            else:nrMsg='5G sheet is empty'
            if len(neighbourData_df)>0:
                neighbourData_df.fillna('',inplace=True)
                if (list(neighbourData_df.columns)==neighbourColumnsList):
                    neighbourData_df=neighbourData_df[((neighbourData_df['SourceCellName'].str.len()==7)&(neighbourData_df['DestinationCellName'].str.len()==7))].copy()
                    neighbourData_df=neighbourData_df.drop_duplicates()
                    neighbourData_df.reset_index(inplace=True,drop=True)
                    if (len(neighbourData_df)>0):
                        neighbourData_df['SourceCellName']=neighbourData_df['SourceCellName'].str.upper()
                        neighbourData_df['SourceCellName']=neighbourData_df['SourceCellName'].str.replace(' ','')
                        neighbourData_df['DestinationCellName']=neighbourData_df['DestinationCellName'].str.upper()
                        neighbourData_df['DestinationCellName']=neighbourData_df['DestinationCellName'].str.replace(' ','')
                        neighbourData_df['SourceSite']=neighbourData_df['SourceCellName'].str[:-1]
                        neighbourData_df['DestinationSite']=neighbourData_df['DestinationCellName'].str[:-1]
                        CowSiteList=list(dict.fromkeys(list(neighbourData_df['SourceSite'])))
                        cowNeighbourData_df=pd.DataFrame()
                        for i in range(0,len(CowSiteList),20):
                            tempSiteNameList=CowSiteList[i:min(i+20,len(CowSiteList))]
                            temp_df=neighbourData_df.loc[(neighbourData_df['SourceSite']==neighbourData_df['DestinationSite'])&(neighbourData_df['SourceSite'].isin(tempSiteNameList)),['SourceCellName']].copy()
                            temp_df=temp_df.drop_duplicates()
                            temp_df.reset_index(inplace=True,drop=True)
                            tempCross_df=temp_df[['SourceCellName']].merge(temp_df[['SourceCellName']],how='cross',suffixes=('_left','_right')).rename(columns={'SourceCellName_left':'SourceCellName', 'SourceCellName_right':'DestinationCellName'})
                            tempCross_df['SourceSite']=tempCross_df['SourceCellName'].str[:-1]
                            tempCross_df['DestinationSite']=tempCross_df['DestinationCellName'].str[:-1]
                            tempCross_df=tempCross_df[(tempCross_df['SourceCellName']!=tempCross_df['DestinationCellName'])&(tempCross_df['SourceSite']==tempCross_df['DestinationSite'])].copy()
                            tempCross_df=tempCross_df.drop_duplicates()
                            tempCross_df.reset_index(inplace=True,drop=True)
                            cowNeighbourData_df=pd.concat([cowNeighbourData_df,tempCross_df],axis=0)
                        neighbourData_df=pd.concat([neighbourData_df,cowNeighbourData_df],axis=0)
                        neighbourData_df=neighbourData_df.drop_duplicates()
                        neighbourData_df.reset_index(inplace=True,drop=True)
                        OtherNeighbourData_df=neighbourData_df.copy()
                        OtherNeighbourData_df.rename(columns={'SourceCellName':'DestinationCellName','DestinationCellName':'SourceCellName','SourceSite':'DestinationSite','DestinationSite':'SourceSite'},inplace=True)
                        lastNeighbourData_df=pd.concat([neighbourData_df,OtherNeighbourData_df],axis=0)
                        lastNeighbourData_df=lastNeighbourData_df.drop_duplicates()
                        lastNeighbourData_df.reset_index(inplace=True,drop=True)
                        if(len(lastNeighbourData_df)>0):                           
                            lastNeighbourData_df=lastNeighbourData_df.drop_duplicates()
                            lastNeighbourData_df.reset_index(inplace=True,drop=True)
                            lastNeighbourData_df['lastChangeBy']=ownerName
                            # myclient[dbName]['Neighbour'].delete_many({'SourceSite':{'$in':list(dict.fromkeys(CowSiteList))}})
                            # myclient[dbName]['Neighbour'].delete_many({'DestinationSite':{'$in':list(dict.fromkeys(CowSiteList))}})
                            insertedNeighbourDataDfLenInfo=myclient[dbName]['Neighbour'].insert_many(lastNeighbourData_df.to_dict(orient='records'))
                            insertedNeighbourDataDfLen=len(list(insertedNeighbourDataDfLenInfo.inserted_ids))
                            neighbourMsg='{} Neighbour is import successfully.'.format(insertedNeighbourDataDfLen)                      
                        else:neighbourMsg='No item of Neighbour sheet is import successfully.Please check file'
                    else:neighbourMsg='No item of Neighbour sheet is import successfully.Please check file'
                else:neighbourMsg='Incorrect Neighbour sheet(Neighbour sheet columns not correct)'
            else:neighbourMsg='Neighbour sheet is empty'
            if len(repeaterColumnsList)>0:
                repeaterData_df.fillna('',inplace=True)
                primaryRepeaterDfLen=len(repeaterData_df)
                if (list(repeaterData_df.columns)==repeaterColumnsList):
                    repeaterData_df=repeaterData_df[repeaterData_df['Name'].str.len()>6].copy()
                    repeaterData_df=repeaterData_df.drop_duplicates()
                    repeaterData_df.reset_index(inplace=True,drop=True)
                    if(len(repeaterData_df)>0):
                        repeaterData_df['Name']=repeaterData_df['Name'].str.upper()
                        repeaterData_df['Name']=repeaterData_df['Name'].str.replace(' ','')
                        repeaterData_df=repeaterData_df[(repeaterData_df['Name'].str.len()==7)].copy()
                        if(len(repeaterData_df)>0):
                            repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                            repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                            repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else 'No Tower')
                            repeaterData_df=repeaterData_df.drop_duplicates()
                            repeaterData_df.reset_index(inplace=True,drop=True)
                            repeaterData_df['count']=repeaterData_df.groupby('Name')['Name'].transform('size')
                            repeaterData_df=repeaterData_df[(repeaterData_df['Longitude']!='')&(repeaterData_df['Latitude']!='')&(repeaterData_df['Name'].str[0:3]=='THR')&(pd.to_numeric(repeaterData_df['Name'].str[3:7],errors='coerce').notnull())&(repeaterData_df['Name'].str.len()==7)&(repeaterData_df['count']==1)].copy()
                            repeaterData_df=repeaterData_df.drop_duplicates()
                            repeaterData_df.reset_index(inplace=True,drop=True)
                            if(len(repeaterData_df)>0):
                                repeaterData_df['History']=ownerName
                                del repeaterData_df['count']
                                myclient[dbName]['Repeater'].delete_many({'Name':{'$in':list(dict.fromkeys(repeaterData_df['Name']))}})
                                insertedRepeaterDataDfLenInfo=myclient[dbName]['Repeater'].insert_many(repeaterData_df.to_dict(orient='records'))
                                insertedRepeaterDataDfLen=len(list(insertedRepeaterDataDfLenInfo.inserted_ids))
                                repeaterMsg='{} of {} item in Repeater sheet is import successfully.'.format(insertedRepeaterDataDfLen,primaryRepeaterDfLen)
                            else:repeaterMsg='No item of Repeater sheet is import successfully.Please check file'
                        else:repeaterMsg='No item of Repeater sheet is import successfully.Please check file'
                    else:repeaterMsg='No item of Repeater sheet is import successfully.Please check file'
                else:repeaterMsg='Incorrect Repeater sheet(Repeater sheet columns not correct)'
            else:repeaterMsg='Repeater sheet is empty'
            resStatus,resMsg='ResponceOK','Site:{}\n2G:{}\n3G:{}\n4G:{}\n5G:{}\nNeighbour:{}\nRepeater:{}'.format(siteMsg,gsmMsg,umtsMsg,lteMsg,nrMsg,neighbourMsg,repeaterMsg)
        else:resStatus,resMsg='Error','Error! Incorrect file sheets'
        return(resStatus,resMsg)
    # except:return('ValueError','OperationError')
# print(siteDataFileImport('tehranAll - Copy.xlsx','mongodb://172.27.114.59:27017/','amirreza','Tehran'))
def siteDataFileExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        siteData_df=pd.DataFrame()
        gsmData_df=pd.DataFrame()
        gsmCellID_df=pd.DataFrame()
        umtsData_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        lteData_df=pd.DataFrame()
        nrData_df=pd.DataFrame()
        neighbourData_df=pd.DataFrame()
        repeaterData_df=pd.DataFrame()
        siteColumnsList=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments']
        gsmColumnsList=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        umtsColumnsList=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        lteColumnsList=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        nrColumnsList=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        neighbourColumnsList=['SourceCellName','DestinationCellName']
        repeaterColumnsList=['Name','Longitude','Latitude','Region','Province','City','SiteType','IndoorOutdoor','SiteName','TowerHeight','Address','SiteLocationStatus','Technology','NumberOfAntenna','BSC','RNC','Comments']
        if len(siteNameDict['gsmSiteName'])>0:
            gsmSiteNameList=siteNameDict['gsmSiteName']
            if ('ALL' in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({},{'_id':False})))
            elif ('ALL' in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH900':{'$ne':''}},{'_id':False})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'BCCH1800':{'$ne':''}},{'_id':False})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' not in tecList):
                if ('G900' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH900':{'$ne':''}}]},{'_id':False})))],axis=0)
                if ('G1800' in tecList):gsmData_df=pd.concat([gsmData_df,pd.DataFrame(list(myclient[dbName]['Gsm'].find({'$and':[{'gsmSiteName':{'$in':gsmSiteNameList}},{'BCCH1800':{'$ne':''}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in gsmSiteNameList)&('ALL' in tecList):gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'gsmSiteName':{'$in':gsmSiteNameList}},{'_id':False})))
            gsmData_df=gsmData_df.drop_duplicates()
            gsmData_df.reset_index(inplace=True,drop=True)
        # if len(siteNameDict['umtsSiteName'])>0:
        #     umtsSiteNameList=siteNameDict['umtsSiteName']
        #     if ('ALL' in umtsSiteNameList)&('ALL' in tecList):umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({},{'_id':False})))
        #     elif ('ALL' in umtsSiteNameList)&('ALL' not in tecList):
        #         if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
        #         if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'4$'}}]},{'_id':False})))],axis=0)
        #     elif ('ALL' not in umtsSiteNameList)&('ALL' not in tecList):
        #         if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
        #         if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
        #         if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'4$'}}]},{'_id':False})))],axis=0)
        #     elif ('ALL' not in umtsSiteNameList)&('ALL' in tecList):umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':{'$in':umtsSiteNameList}},{'_id':False})))
        #     umtsData_df=umtsData_df.drop_duplicates()
        #     umtsData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['umtsSiteName'])>0:
            umtsSiteNameList=siteNameDict['umtsSiteName']
            if ('ALL' in umtsSiteNameList)&('ALL' in tecList):umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({},{'_id':False})))
            elif ('ALL' in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' not in tecList):
                if ('U900C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U900C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}2U'}},{'CellName':{'$regex':'^.{2}5U'}},{'CellName':{'$regex':'^.{2}8U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C1' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('U2100C2' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('U2100C3' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
                if ('U2100C4' in tecList):umtsData_df=pd.concat([umtsData_df,pd.DataFrame(list(myclient[dbName]['Umts'].find({'$and':[{'umtsSiteName':{'$in':umtsSiteNameList}},{'$or':[{'CellName':{'$regex':'^.{2}1U'}},{'CellName':{'$regex':'^.{2}4U'}},{'CellName':{'$regex':'^.{2}7U'}}]},{'CellName':{'$regex':'4$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in umtsSiteNameList)&('ALL' in tecList):umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':{'$in':umtsSiteNameList}},{'_id':False})))
            umtsData_df=umtsData_df.drop_duplicates()
            umtsData_df.reset_index(inplace=True,drop=True)

        if len(siteNameDict['lteSiteName'])>0:
            lteSiteNameList=siteNameDict['lteSiteName']
            if ('ALL' in lteSiteNameList)&('ALL' in tecList):lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({},{'_id':False})))
            elif ('ALL' in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' not in tecList):
                if ('L1800C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L1800C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}2L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('L2100C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L2100C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('L2100C3' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}3L'}},{'CellName':{'$regex':'3$'}}]},{'_id':False})))],axis=0)
                if ('L2300C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L2300C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}5L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
                if ('L2600C1' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('L2600C2' in tecList):lteData_df=pd.concat([lteData_df,pd.DataFrame(list(myclient[dbName]['Lte'].find({'$and':[{'lteSiteName':{'$in':lteSiteNameList}},{'CellName':{'$regex':'^.{2}1L'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in lteSiteNameList)&('ALL' in tecList):lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':{'$in':lteSiteNameList}},{'_id':False})))
            lteData_df=lteData_df.drop_duplicates()
            lteData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['nrSiteName'])>0:
            nrSiteNameList=siteNameDict['nrSiteName']
            if ('ALL' in nrSiteNameList)&('ALL' in tecList):
                nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False})))
            elif ('ALL' in nrSiteNameList)&('ALL' not in tecList):
                if ('N3500C1' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('N3500C2' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in nrSiteNameList)&('ALL' not in tecList):
                if ('N3500C1' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'lteSiteName':{'$in':nrSiteNameList}},{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'1$'}}]},{'_id':False})))],axis=0)
                if ('N3500C2' in tecList):nrData_df=pd.concat([nrData_df,pd.DataFrame(list(myclient[dbName]['Nr'].find({'$and':[{'lteSiteName':{'$in':nrSiteNameList}},{'CellName':{'$regex':'^.{2}1N'}},{'CellName':{'$regex':'2$'}}]},{'_id':False})))],axis=0)
            elif ('ALL' not in nrSiteNameList)&('ALL' in tecList):nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':nrSiteNameList}},{'_id':False})))
            nrData_df=nrData_df.drop_duplicates()
            nrData_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['repeaterName'])>0:
            repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({},{'_id':False})))
            repeaterData_df=repeaterData_df.drop_duplicates()
            repeaterData_df.reset_index(inplace=True,drop=True)
        siteNameList=[]
        if len(gsmData_df)>0:
            siteNameList.extend(list(gsmData_df['gsmSiteName']))
            gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False})))
        if len(umtsData_df)>0:
            siteNameList.extend(list(umtsData_df['umtsSiteName']))
            umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False})))
        if len(lteData_df)>0:siteNameList.extend(list(lteData_df['lteSiteName']))
        if len(nrData_df)>0:siteNameList.extend(list(nrData_df['nrSiteName']))
        siteNameList=list(dict.fromkeys(list(siteNameList)))
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'City':True,'SiteType':True,'TowerType':True,'SiteName':True,'TowerHeight':True,'SiteStatus':True,'Comments':True})))
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','City','SiteType','TowerType','SiteName','TowerHeight','SiteStatus','Comments'])
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        neighbourData_df=pd.DataFrame(list(myclient[dbName]['Neighbour'].find({'$or':[{'SourceSite':{'$in':siteNameList}},{'DestinationSite':{'$in':siteNameList}}]},{'_id':False,'SourceCellName':True,'DestinationCellName':True})))
        neighbourData_df=neighbourData_df.reindex(columns=['SourceCellName','DestinationCellName'])
        neighbourData_df=neighbourData_df.drop_duplicates()
        siteData_df=siteData_df.reindex(columns=siteColumnsList)
        gsmData_df=gsmData_df.reindex(columns=gsmColumnsList)
        umtsData_df=umtsData_df.reindex(columns=umtsColumnsList)
        lteData_df=lteData_df.reindex(columns=lteColumnsList)
        nrData_df=nrData_df.reindex(columns=nrColumnsList)
        neighbourData_df=neighbourData_df.reindex(columns=neighbourColumnsList)
        repeaterData_df=repeaterData_df.reindex(columns=repeaterColumnsList)
        siteData_df=siteData_df.sort_values('Site')
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        gsmData_df=gsmData_df.sort_values('CellName')
        gsmData_df=gsmData_df.drop_duplicates() 
        gsmData_df.reset_index(inplace=True,drop=True)
        umtsData_df=umtsData_df.sort_values('CellName')
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        lteData_df=lteData_df.sort_values('CellName')
        lteData_df=lteData_df.drop_duplicates() 
        lteData_df.reset_index(inplace=True,drop=True)
        nrData_df=nrData_df.sort_values('CellName')
        nrData_df=nrData_df.drop_duplicates()
        nrData_df.reset_index(inplace=True,drop=True)
        neighbourData_df=neighbourData_df.sort_values('SourceCellName')
        neighbourData_df=neighbourData_df.drop_duplicates() 
        neighbourData_df.reset_index(inplace=True,drop=True)
        repeaterData_df=repeaterData_df.sort_values('Name')
        repeaterData_df=repeaterData_df.drop_duplicates()
        repeaterData_df.reset_index(inplace=True,drop=True)
        
        siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:float(x) if isDecimal(x) else x)
        
        gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else x)
        gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:float(x) if isDecimal(x) else x)
        gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['BSIC']=gsmData_df['BSIC'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['HSN900']=gsmData_df['HSN900'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['HSN1800']=gsmData_df['HSN1800'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['CellID']=gsmData_df['CellID'].apply(lambda x:int(x) if isInt(x) else x)
        gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        
        umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['URA']=umtsData_df['URA'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['UarfcnDl']=umtsData_df['UarfcnDl'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['UarfcnUl']=umtsData_df['UarfcnUl'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['MaxPower']=umtsData_df['MaxPower'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['PilotPower']=umtsData_df['PilotPower'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['CellRange']=umtsData_df['CellRange'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['CellID']=umtsData_df['CellID'].apply(lambda x:int(x) if isInt(x) else x)
        umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        
        lteData_df['eNBId']=lteData_df['eNBId'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else x)
        lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:float(x) if isDecimal(x) else x)
        lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['EarfcnDl']=lteData_df['EarfcnDl'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['EarfcnUl']=lteData_df['EarfcnUl'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['Bandwidth']=lteData_df['Bandwidth'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['MaxPower']=lteData_df['MaxPower'].apply(lambda x:float(x) if isDecimal(x) else x)
        lteData_df['CellRange']=lteData_df['CellRange'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['CellID']=lteData_df['CellID'].apply(lambda x:int(x) if isInt(x) else x)
        lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        
        nrData_df['gNBId']=nrData_df['gNBId'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else x)
        nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:float(x) if isDecimal(x) else x)
        nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['Bandwidth']=nrData_df['Bandwidth'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['MaxPower']=nrData_df['MaxPower'].apply(lambda x:float(x) if isDecimal(x) else x)
        nrData_df['CellRange']=nrData_df['CellRange'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['CellID']=nrData_df['CellID'].apply(lambda x:int(x) if isInt(x) else x)
        nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:float(x) if isDecimal(x) else x)
        
        repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
        repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:float(x) if isDecimal(x) else x)
        with pd.ExcelWriter(fileAddress,engine='xlsxwriter') as writer:
            siteData_df.to_excel(writer,sheet_name='Site',index=False)
            gsmData_df.to_excel(writer,sheet_name='2G',index=False)
            umtsData_df.to_excel(writer,sheet_name='3G',index=False)
            lteData_df.to_excel(writer,sheet_name='4G',index=False)
            nrData_df.to_excel(writer,sheet_name='5G',index=False)
            neighbourData_df.to_excel(writer,sheet_name='Neighbour',index=False)
            repeaterData_df.to_excel(writer,sheet_name='Repeater',index=False)
        return('ResponceOK')
    # except:return('ValueError')
# start_time=time.time()
# reqBody={'provinceName':'Tehran','vendor':['Nokia']}
# reqBody={'provinceName':'Tehran'}
# print(siteDataFileExport('siteData.xlsx','mongodb://172.27.114.59:27017/','Tehran',siteNameListExport('mongodb://172.27.114.59:27017/',reqBody)[1],reqBody))
# print(time.time()-start_time)
# ['Main','Reserve','Deleted']
def cellDataRemove(mongoDbDataBaseUrl:str,cellName:list,provinceName:str):
    # try:
        resMsg=''
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        df=pd.DataFrame(cellName,columns=['CellName'])
        df['CellName']=df['CellName'].str.upper()
        siteNameList,gsmCellNameList,umtsCellNameList,lteCellNameList,nrCellNameList=[],[],[],[],[]
        siteNameList=list(df.loc[((df['CellName']=='ALL')|(df['CellName'].str.len()==6)|((df['CellName'].str.len()==7)&(df['CellName'].str[-1]=='R'))|((df['CellName'].str.len()==7)&(df['CellName'].str[2]=='R'))),'CellName'])
        gsmCellNameList=list(df.loc[((df['CellName'].str.len()==7)|((df['CellName'].str.len()==8)&(df['CellName'].str[-2]=='R'))|(df['CellName'].str.len()==9)|((df['CellName'].str.len()==10)&(df['CellName'].str[-2]=='R'))),'CellName'])
        umtsCellNameList=list(df.loc[(((df['CellName'].str.len()==10)&(df['CellName'].str[3]=='U'))|((df['CellName'].str.len()==11)&(df['CellName'].str[3]=='U')&(df['CellName'].str[-3]=='R'))),'CellName'])
        lteCellNameList=list(df.loc[(((df['CellName'].str.len()==10)&(df['CellName'].str[3]=='L'))|((df['CellName'].str.len()==11)&(df['CellName'].str[3]=='L')&(df['CellName'].str[-3]=='R'))),'CellName'])
        nrCellNameList=list(df.loc[(((df['CellName'].str.len()==10)&(df['CellName'].str[3]=='N'))|((df['CellName'].str.len()==11)&(df['CellName'].str[3]=='N')&(df['CellName'].str[-3]=='R'))),'CellName'])
        repeaterNameList=list(df.loc[((df['CellName'].str.len()==7)&(df['CellName'].str[2]=='R')),'CellName'])
        if ('ALL' in siteNameList):
            siteInfoDeletedCount=myclient[dbName]['Site'].count_documents({})
            siteDataList=list(myclient[dbName]['Site'].find({},{'_id':False}))
            if len(siteDataList)>0:
                myclient[dbName]['DeletedSite'].insert_many(siteDataList)
                myclient[dbName]['Site'].drop()
            gsmInfoDeletedCount=myclient[dbName]['Gsm'].count_documents({})
            gsmDataList=list(myclient[dbName]['Gsm'].find({},{'_id':False}))
            if len(gsmDataList)>0:
                myclient[dbName]['DeletedGsm'].insert_many(gsmDataList)
                myclient[dbName]['Gsm'].drop()
            umtsInfoDeletedCount=myclient[dbName]['Umts'].count_documents({})
            umtsDataList=list(myclient[dbName]['Umts'].find({},{'_id':False}))
            if len(umtsDataList)>0:
                myclient[dbName]['DeletedUmts'].insert_many(umtsDataList)
                myclient[dbName]['Umts'].drop()
            lteInfoDeletedCount=myclient[dbName]['Lte'].count_documents({})
            lteDataList=list(myclient[dbName]['Lte'].find({},{'_id':False}))
            if len(lteDataList)>0:
                myclient[dbName]['DeletedLte'].insert_many(lteDataList)
                myclient[dbName]['Lte'].drop()
            nrInfoDeletedCount=myclient[dbName]['Nr'].count_documents({})
            nrDataList=list(myclient[dbName]['Nr'].find({},{'_id':False}))
            if len(nrDataList)>0:
                myclient[dbName]['DeletedNr'].insert_many(nrDataList)
                myclient[dbName]['Nr'].drop()
            
            repeaterInfoDeletedCount=myclient[dbName]['Repeater'].count_documents({})
            repeaterDataList=list(myclient[dbName]['Repeater'].find({},{'_id':False}))
            if len(repeaterDataList)>0:
                myclient[dbName]['DeletedRepeater'].insert_many(repeaterDataList)
                myclient[dbName]['Repeater'].drop()
            
            resMsg='Site:{} item of List deleted Successfully\n2G:{} item of List deleted Successfully\n3G:{} item of List deleted Successfully\n4G:{} item of List deleted Successfully\n5G:{} item of List deleted Successfully\nRepeater:{} item of List deleted Successfully'.format(siteInfoDeletedCount,gsmInfoDeletedCount,umtsInfoDeletedCount,lteInfoDeletedCount,nrInfoDeletedCount,repeaterInfoDeletedCount)
        else:
            siteInfoDeletedCount,gsmInfoDeletedCount,gsmInfoBySiteDeletedCount,umtsInfoDeletedCount,umtsInfoBySiteDeletedCount,lteInfoDeletedCount,lteInfoBySiteDeletedCount,nrInfoDeletedCount,nrInfoBySiteDeletedCount,repeaterInfoDeletedCount=0,0,0,0,0,0,0,0,0,0
            siteDataList=list(myclient[dbName]['Site'].find({'Site':{'$in':siteNameList}},{'_id':False}))
            if len(siteDataList)>0:
                myclient[dbName]['DeletedSite'].insert_many(siteDataList)
                siteInfo=myclient[dbName]['Site'].delete_many({'Site':{'$in':siteNameList}})
                siteInfoDeletedCount=siteInfo.deleted_count
                gsmDataListBySite=list(myclient[dbName]['Gsm'].find({'gsmSiteName':{'$in':siteNameList}},{'_id':False}))
                if len(gsmDataListBySite):
                    myclient[dbName]['DeletedGsm'].insert_many(gsmDataListBySite)
                    gsmInfoBySite=myclient[dbName]['Gsm'].delete_many({'gsmSiteName':{'$in':siteNameList}})
                    gsmInfoBySiteDeletedCount=gsmInfoBySite.deleted_count
                umtsDataListBySite=list(myclient[dbName]['Umts'].find({'umtsSiteName':{'$in':siteNameList}},{'_id':False}))
                if len(umtsDataListBySite):
                    myclient[dbName]['DeletedUmts'].insert_many(umtsDataListBySite)
                    umtsInfoBySite=myclient[dbName]['Umts'].delete_many({'umtsSiteName':{'$in':siteNameList}})
                    umtsInfoBySiteDeletedCount=umtsInfoBySite.deleted_count
                lteDataListBySite=list(myclient[dbName]['Lte'].find({'lteSiteName':{'$in':siteNameList}},{'_id':False}))
                if len(lteDataListBySite):
                    myclient[dbName]['DeletedLte'].insert_many(lteDataListBySite)
                    lteInfoBySite=myclient[dbName]['Lte'].delete_many({'lteSiteName':{'$in':siteNameList}})
                    lteInfoBySiteDeletedCount=lteInfoBySite.deleted_count
                nrDataListBySite=list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False}))
                if len(nrDataListBySite):
                    myclient[dbName]['DeletedNr'].insert_many(nrDataListBySite)
                    nrInfoBySite=myclient[dbName]['Nr'].delete_many({'nrSiteName':{'$in':siteNameList}})
                    nrInfoBySiteDeletedCount=nrInfoBySite.deleted_count
                siteNameList=[]
            
            gsmDataList=list(myclient[dbName]['Gsm'].find({'CellName':{'$in':gsmCellNameList}},{'_id':False}))
            if len(gsmDataList):
                myclient[dbName]['DeletedGsm'].insert_many(gsmDataList)
                gsmInfo=myclient[dbName]['Gsm'].delete_many({'CellName':{'$in':gsmCellNameList}})
                gsmInfoDeletedCount=gsmInfo.deleted_count
                gsmCellNameList=[]
            
            umtsDataList=list(myclient[dbName]['Umts'].find({'CellName':{'$in':umtsCellNameList}},{'_id':False}))
            if len(umtsDataList):
                myclient[dbName]['DeletedUmts'].insert_many(umtsDataList)
                umtsInfo=myclient[dbName]['Umts'].delete_many({'CellName':{'$in':umtsCellNameList}})
                umtsInfoDeletedCount=umtsInfo.deleted_count
                umtsCellNameList=[]
            
            lteDataList=list(myclient[dbName]['Lte'].find({'CellName':{'$in':lteCellNameList}},{'_id':False}))
            if len(lteDataList):
                myclient[dbName]['DeletedLte'].insert_many(lteDataList)
                lteInfo=myclient[dbName]['Lte'].delete_many({'CellName':{'$in':lteCellNameList}})
                lteInfoDeletedCount=lteInfo.deleted_count
                lteCellNameList=[]
            
            nrDataList=list(myclient[dbName]['Nr'].find({'CellName':{'$in':nrCellNameList}},{'_id':False}))
            if len(nrDataList)>0:
                myclient[dbName]['DeletedNr'].insert_many(nrDataList)
                nrInfo=myclient[dbName]['Nr'].delete_many({'CellName':{'$in':nrCellNameList}})
                nrInfoDeletedCount=nrInfo.deleted_count
                nrCellNameList=[]
                
            repeaterDataList=list(myclient[dbName]['Repeater'].find({'Name':{'$in':repeaterNameList}},{'_id':False}))
            if len(repeaterDataList)>0:
                myclient[dbName]['DeletedRepeater'].insert_many(repeaterDataList)
                repeaterInfo=myclient[dbName]['Repeater'].delete_many({'Name':{'$in':repeaterNameList}})
                repeaterInfoDeletedCount=repeaterInfo.deleted_count
                repeaterNameList=[]

            resMsg='Site:{} item of List deleted Successfully\n2G:{} item of List deleted Successfully\n3G:{} item of List deleted Successfully\n4G:{} item of List deleted Successfully\n5G:{} item of List deleted Successfully\nRepeater:{} item of List deleted Successfully'.format(siteInfoDeletedCount,gsmInfoDeletedCount+gsmInfoBySiteDeletedCount,umtsInfoDeletedCount+umtsInfoBySiteDeletedCount,lteInfoDeletedCount+lteInfoBySiteDeletedCount,nrInfoDeletedCount+nrInfoBySiteDeletedCount,repeaterInfoDeletedCount)
        return('ResponceOK',resMsg)
    # except:return('ValueError','OperationError')
# print(cellDataRemove('mongodb://172.27.114.59:27017/',['th1053','th1053c','th1u1053C1','th1N1053B1','TH1L1053c1'],'Tehran'))
def cellDataModifi(mongoDbDataBaseUrl:str,ownerName:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        changeDate=datetime.now()
        cellDataDictList=dataFilter['cellData']
        layerType=str(dataFilter['layerType']).lower()
        ownerName=ownerName.lower()
        provinceName=provinceName.lower()
        dbName=dbNameExport(provinceName)
        provinceKey=dbName[0:2]
        resStatus,resMsg='',''
        siteColumnsList=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate']
        gsmColumnsList=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate']
        umtsColumnsList=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate']
        lteColumnsList=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate']
        nrColumnsList=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName','lastChangeBy','lastChangeDate','updateWithArasDate','updateWithDumpDate']
        repeaterColumnsList=['Name','Longitude','Latitude','Region','Province','City','SiteType','IndoorOutdoor','SiteName','TowerHeight','Address','SiteLocationStatus','Technology','NumberOfAntenna','BSC','RNC','Comments','History']
        if (layerType=='site'):
            insertedSiteDataLen=0
            siteData_df=pd.DataFrame(cellDataDictList)
            if all(item in siteColumnsList for item in list(siteData_df.columns)):
                siteData_df.fillna('',inplace=True)
                siteData_df['Site']=siteData_df['Site'].str.upper().str.replace(' ','')
                siteData_df['SiteStatus']=siteData_df['SiteStatus'].str.lower().str.replace(' ','')
                siteData_df=siteData_df[(siteData_df['Site'].str.len()==6)|(siteData_df['Site'].str.len()==7)].copy()
                siteData_df=siteData_df.drop_duplicates()
                siteData_df.reset_index(inplace=True,drop=True)
                if(len(siteData_df)>0):
                    siteData_df['Longitude']=siteData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    siteData_df['Latitude']=siteData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    siteData_df['TowerHeight']=siteData_df['TowerHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else 'No Tower')
                    siteData_df['count']=siteData_df.groupby('Site')['Site'].transform('size')
                    siteData_df=siteData_df[(siteData_df['Site'].str[0:2]==provinceKey)&((siteData_df['Site'].str.len()==6)|((siteData_df['Site'].str.len()==7)&(siteData_df['Site'].str[-1]=='R')))&(siteData_df['Longitude']!='')&(siteData_df['Latitude']!='')&(pd.to_numeric(siteData_df['Site'].str[2:6],errors='coerce').notnull())&(siteData_df['count']==1)&(siteData_df['SiteStatus'].isin(['newsite','onair','offair']))].copy()
                    siteData_df=siteData_df.drop_duplicates()
                    siteData_df.reset_index(inplace=True,drop=True)
                    if len(siteData_df)>0:
                        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments'])
                        siteData_df=siteData_df.drop_duplicates()
                        siteData_df.reset_index(inplace=True,drop=True)
                        oldSiteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(siteData_df['Site'])))}},{'_id':False})))
                        changedSiteData_df=pd.DataFrame()
                        notChangedSiteData_df=pd.DataFrame()
                        if len(oldSiteData_df)>0:
                            for item in list(oldSiteData_df.columns):oldSiteData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                            changedSiteData_df=siteData_df.merge(oldSiteData_df,how='left',left_on='Site',right_on='OldSite')
                            changedSiteData_df.fillna('',inplace=True)
                            for item in siteColumnsList[:-4]:
                                changedSiteData_df['{}State'.format(item)]=False
                                changedSiteData_df.loc[changedSiteData_df[item]!=changedSiteData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                            notChangedSiteData_df=changedSiteData_df[((changedSiteData_df['SiteState']==False)&(changedSiteData_df['LongitudeState']==False)&(changedSiteData_df['LatitudeState']==False)&(changedSiteData_df['RegionState']==False)&(changedSiteData_df['ProvinceState']==False)&(changedSiteData_df['CityState']==False)&(changedSiteData_df['SiteTypeState']==False)&(changedSiteData_df['TowerTypeState']==False)&(changedSiteData_df['IndoorOutdoorState']==False)&(changedSiteData_df['SiteNameState']==False)&(changedSiteData_df['TowerHeightState']==False)&(changedSiteData_df['BuildTypeState']==False)&(changedSiteData_df['SiteAddressState']==False)&(changedSiteData_df['SiteStatusState']==False)&(changedSiteData_df['CommentsState']==False))].copy()
                            changedSiteData_df=changedSiteData_df[((changedSiteData_df['SiteState']==True)|(changedSiteData_df['LongitudeState']==True)|(changedSiteData_df['LatitudeState']==True)|(changedSiteData_df['RegionState']==True)|(changedSiteData_df['ProvinceState']==True)|(changedSiteData_df['CityState']==True)|(changedSiteData_df['SiteTypeState']==True)|(changedSiteData_df['TowerTypeState']==True)|(changedSiteData_df['IndoorOutdoorState']==True)|(changedSiteData_df['SiteNameState']==True)|(changedSiteData_df['TowerHeightState']==True)|(changedSiteData_df['BuildTypeState']==True)|(changedSiteData_df['SiteAddressState']==True)|(changedSiteData_df['SiteStatusState']==True)|(changedSiteData_df['CommentsState']==True))].copy()
                            mainSiteData_df=changedSiteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments'])
                            mainSiteData_df=mainSiteData_df.drop_duplicates()
                            mainSiteData_df.reset_index(inplace=True,drop=True)
                            mainSiteData_df['lastChangeBy'],mainSiteData_df['lastChangeDate'],mainSiteData_df['updateWithArasDate'],mainSiteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                            reserveSiteData_df=changedSiteData_df[(changedSiteData_df['Site']).isin(list(oldSiteData_df['OldSite']))].copy()
                            reserveSiteData_df=reserveSiteData_df.reindex(columns=['OldSite','OldLongitude','OldLatitude','OldRegion','OldProvince','OldCity','OldSiteType','OldTowerType','OldIndoorOutdoor','OldSiteName','OldTowerHeight','OldBuildType','OldSiteAddress','OldSiteStatus','OldComments','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                            for item in list(reserveSiteData_df.columns):reserveSiteData_df.rename(columns={item:str(item)[3:]},inplace=True)
                            if len(reserveSiteData_df)>0:myclient[dbName]['ReserveSite'].insert_many(reserveSiteData_df.to_dict(orient='records'))
                            if len(mainSiteData_df)>0:
                                myclient[dbName]['Site'].delete_many({'Site':{'$in':list(dict.fromkeys(mainSiteData_df['Site']))}})
                                insertedSiteDataLenInfo=myclient[dbName]['Site'].insert_many(mainSiteData_df.to_dict(orient='records'))
                                insertedSiteDataLen=len(list(insertedSiteDataLenInfo.inserted_ids))
                        resStatus,resMsg='ResponceOK','{} item changed successfully.'.format(insertedSiteDataLen+len(notChangedSiteData_df))
                    else:resStatus,resMsg='Error','Error! Incorrect data.'
                else:resStatus,resMsg='Error','Error! Incorrect data.'
            else:resStatus,resMsg='Error','Error! Incorrect data.'
        elif (layerType=='gsm'):
            insertedGsmDataDfLen=0
            gsmData_df=pd.DataFrame(cellDataDictList)
            if all(item in gsmColumnsList for item in list(gsmData_df.columns)):
                gsmData_df.fillna('',inplace=True)
                gsmData_df['CellName']=gsmData_df['CellName'].str.upper()
                gsmData_df['CellName']=gsmData_df['CellName'].str.replace(' ','')
                gsmData_df['BSC']=gsmData_df['BSC'].str.upper()
                gsmData_df['BSC']=gsmData_df['BSC'].str.replace(' ','')
                gsmData_df=gsmData_df[(((gsmData_df['CellName'].str.len()==7)|(gsmData_df['CellName'].str.len()==8)|(gsmData_df['CellName'].str.len()==9)|(gsmData_df['CellName'].str.len()==10))&(gsmData_df['BSC'].str.len()>2))].copy()
                gsmData_df=gsmData_df.drop_duplicates()
                gsmData_df.reset_index(inplace=True,drop=True)
                if (len(gsmData_df)>0):
                    gsmData_df['Longitude']=gsmData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    gsmData_df['Latitude']=gsmData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    gsmData_df['Azimuth']=gsmData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['AntennaHeight']=gsmData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['LAC']=gsmData_df['LAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['BSIC']=gsmData_df['BSIC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['BCCH900']=gsmData_df['BCCH900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['BCCH1800']=gsmData_df['BCCH1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['MAL900']=gsmData_df['MAL900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                    gsmData_df['MAL900']=gsmData_df['MAL900'].str.replace(' ','')
                    gsmData_df['MAL1800']=gsmData_df['MAL1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                    gsmData_df['MAL1800']=gsmData_df['MAL1800'].str.replace(' ','')
                    gsmData_df['HSN900']=gsmData_df['HSN900'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['HSN1800']=gsmData_df['HSN1800'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['CellID']=''
                    gsmData_df['MTilt']=gsmData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df['ETilt']=gsmData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    gsmData_df.loc[((gsmData_df['CellStatus']==True)|(gsmData_df['CellStatus']==1)),'CellStatus']=True
                    gsmData_df.loc[((gsmData_df['CellStatus']==False)|(gsmData_df['CellStatus']==0)),'CellStatus']=False
                    gsmData_df.loc[((gsmData_df['CellStatus']!=True)&(gsmData_df['CellStatus']!=1)&(gsmData_df['CellStatus']!=False)&(gsmData_df['CellStatus']!=0)),'CellStatus']=''
                    gsmData_df.loc[((gsmData_df['PlanStatus']==True)|(gsmData_df['PlanStatus']==1)),'PlanStatus']=True
                    gsmData_df.loc[((gsmData_df['PlanStatus']==False)|(gsmData_df['PlanStatus']==0)),'PlanStatus']=False
                    gsmData_df.loc[((gsmData_df['PlanStatus']!=True)&(gsmData_df['PlanStatus']!=1)&(gsmData_df['PlanStatus']!=False)&(gsmData_df['PlanStatus']!=0)),'PlanStatus']=''
                    gsmData_df['count']=gsmData_df.groupby('CellName')['CellName'].transform('size')
                    gsmData_df=gsmData_df[(gsmData_df['CellName'].str[0:2]==provinceKey)&((gsmData_df['CellName'].str.len()==7)|((gsmData_df['CellName'].str.len()==8)&(gsmData_df['CellName'].str[-2]=='R'))|(gsmData_df['CellName'].str.len()==9)|((gsmData_df['CellName'].str.len()==10)&(gsmData_df['CellName'].str[-2]=='R')))&(gsmData_df['BSC'].str[0]=='B')&((gsmData_df['BSC'].str[-1]=='E')|(gsmData_df['BSC'].str[-1]=='H')|(gsmData_df['BSC'].str[-1]=='N'))&(gsmData_df['count']==1)&((gsmData_df['CellStatus']==True)|(gsmData_df['CellStatus']==False))&((gsmData_df['PlanStatus']==True)|(gsmData_df['PlanStatus']==False))].copy()
                    gsmData_df=gsmData_df.drop_duplicates()
                    gsmData_df.reset_index(inplace=True,drop=True)
                    if len(gsmData_df)>0:
                        gsmData_df['gsmSiteName']=gsmData_df['CellName'].str[:-1]
                        site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(gsmData_df['gsmSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                        if len(site_df)>0:
                            site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                            site_df['point']=[Point(xy) for xy in zip(site_df['siteLongitude'],site_df['siteLatitude'])]
                            siteDataDict=site_df.to_dict(orient='records')
                            callSourceDict=list(myclient[dbName]['CallSourceBorders'].find({},{'_id':False}))
                            finalSiteDataDict=callSourceDetection(callSourceDict,siteDataDict)
                            site_df=pd.DataFrame(finalSiteDataDict)
                            gsmData_df=gsmData_df.merge(site_df,how='inner',left_on='gsmSiteName',right_on='Site')
                            gsmData_df['CallSource']=gsmData_df['SiteCallSource']
                            changedGsmData_df=pd.DataFrame()
                            notChangedGsmData_df=pd.DataFrame()
                            if (len(gsmData_df)>0):
                                gsmData_df.loc[gsmData_df['Longitude']=='','Longitude']=gsmData_df['siteLongitude']
                                gsmData_df.loc[gsmData_df['Latitude']=='','Latitude']=gsmData_df['siteLatitude']
                                gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName'])
                                gsmData_df=gsmData_df.drop_duplicates()
                                gsmData_df.reset_index(inplace=True,drop=True)
                                oldGsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellName':{'$in':list(dict.fromkeys(list(gsmData_df['CellName'])))}},{'_id':False})))
                                changedGsmData_df=pd.DataFrame()
                                notChangedGsmData_df=pd.DataFrame()
                                if len(oldGsmData_df)>0:
                                    for item in list(oldGsmData_df.columns):oldGsmData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                    changedGsmData_df=gsmData_df.merge(oldGsmData_df,how='left',left_on='CellName',right_on='OldCellName')
                                    changedGsmData_df.fillna('',inplace=True)
                                    for item in gsmColumnsList[:-5]:
                                        changedGsmData_df['{}State'.format(item)]=False
                                        changedGsmData_df.loc[changedGsmData_df[item]!=changedGsmData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                    notChangedGsmData_df=changedGsmData_df[((changedGsmData_df['CellNameState']==False)&(changedGsmData_df['BSCState']==False)&(changedGsmData_df['LongitudeState']==False)&(changedGsmData_df['LatitudeState']==False)&(changedGsmData_df['AzimuthState']==False)&(changedGsmData_df['AntennaHeightState']==False)&(changedGsmData_df['AntennaTypeState']==False)&(changedGsmData_df['LACState']==False)&(changedGsmData_df['BSICState']==False)&(changedGsmData_df['BCCH900State']==False)&(changedGsmData_df['BCCH1800State']==False)&(changedGsmData_df['MAL900State']==False)&(changedGsmData_df['MAL1800State']==False)&(changedGsmData_df['HSN900State']==False)&(changedGsmData_df['HSN1800State']==False)&(changedGsmData_df['MTiltState']==False)&(changedGsmData_df['ETiltState']==False)&(changedGsmData_df['CallSourceState']==False)&(changedGsmData_df['CellStatusState']==False)&(changedGsmData_df['PlanStatusState']==False))].copy()
                                    changedGsmData_df=changedGsmData_df[((changedGsmData_df['CellNameState']==True)|(changedGsmData_df['BSCState']==True)|(changedGsmData_df['LongitudeState']==True)|(changedGsmData_df['LatitudeState']==True)|(changedGsmData_df['AzimuthState']==True)|(changedGsmData_df['AntennaHeightState']==True)|(changedGsmData_df['AntennaTypeState']==True)|(changedGsmData_df['LACState']==True)|(changedGsmData_df['BSICState']==True)|(changedGsmData_df['BCCH900State']==True)|(changedGsmData_df['BCCH1800State']==True)|(changedGsmData_df['MAL900State']==True)|(changedGsmData_df['MAL1800State']==True)|(changedGsmData_df['HSN900State']==True)|(changedGsmData_df['HSN1800State']==True)|(changedGsmData_df['MTiltState']==True)|(changedGsmData_df['ETiltState']==True)|(changedGsmData_df['CallSourceState']==True)|(changedGsmData_df['CellStatusState']==True)|(changedGsmData_df['PlanStatusState']==True))].copy()
                                    mainGsmData_df=changedGsmData_df.reindex(columns=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','gsmSiteName'])
                                    mainGsmData_df=mainGsmData_df.drop_duplicates()
                                    mainGsmData_df.reset_index(inplace=True,drop=True)
                                    mainGsmData_df['lastChangeBy'],mainGsmData_df['lastChangeDate'],mainGsmData_df['updateWithArasDate'],mainGsmData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                    reserveGsmData_df=changedGsmData_df[(changedGsmData_df['CellName']).isin(list(oldGsmData_df['OldCellName']))].copy()
                                    reserveGsmData_df=reserveGsmData_df.reindex(columns=['OldCellName','OldBSC','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldLAC','OldBSIC','OldBCCH900','OldBCCH1800','OldMAL900','OldMAL1800','OldHSN900','OldHSN1800','OldCellID','OldMTilt','OldETilt','OldCallSource','OldCellStatus','OldPlanStatus','OldgsmSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                    reserveGsmData_df=reserveGsmData_df.drop_duplicates()
                                    reserveGsmData_df.reset_index(inplace=True,drop=True)
                                    for item in list(reserveGsmData_df.columns):reserveGsmData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                    if len(reserveGsmData_df)>0:myclient[dbName]['ReserveGsm'].insert_many(reserveGsmData_df.to_dict(orient='records'))
                                    if len(mainGsmData_df)>0:
                                        myclient[dbName]['Gsm'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainGsmData_df['CellName']))}})
                                        insertedGsmDataDfLenInfo=myclient[dbName]['Gsm'].insert_many(mainGsmData_df.to_dict(orient='records'))
                                        insertedGsmDataDfLen=len(list(insertedGsmDataDfLenInfo.inserted_ids))
                                resStatus,resMsg='ResponceOK','{} item changed successfully.'.format(insertedGsmDataDfLen+len(notChangedGsmData_df))
                            else:resMsg='Error! data not changed.'
                        else:resStatus,resMsg='Error','Error! Site is not define.'
                    else:resStatus,resMsg='Error','Error! Incorrect data.'
                else:resStatus,resMsg='Error','Error! Incorrect data.'
            else:resStatus,resMsg='Error','Error! Incorrect data.'
        elif (layerType=='umts'):
            insertedUmtsDataDfLen=0
            umtsData_df=pd.DataFrame(cellDataDictList)
            if all(item in umtsColumnsList for item in list(umtsData_df.columns)):
                umtsData_df.fillna('',inplace=True)
                umtsData_df=umtsData_df[(((umtsData_df['CellName'].str.len()==10)|(umtsData_df['CellName'].str.len()==11))&(umtsData_df['RNC'].str.len()>2))].copy()
                umtsData_df=umtsData_df.drop_duplicates()
                umtsData_df.reset_index(inplace=True,drop=True)
                if (len(umtsData_df)>0):
                    umtsData_df['CellName']=umtsData_df['CellName'].str.upper()
                    umtsData_df['CellName']=umtsData_df['CellName'].str.replace(' ','')
                    umtsData_df['RNC']=umtsData_df['RNC'].str.upper()
                    umtsData_df['RNC']=umtsData_df['RNC'].str.replace(' ','')
                    umtsData_df['Longitude']=umtsData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    umtsData_df['Latitude']=umtsData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    umtsData_df['Azimuth']=umtsData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['AntennaHeight']=umtsData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['LAC']=umtsData_df['LAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['PSC']=umtsData_df['PSC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['URA']=umtsData_df['URA'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['UarfcnDl']=umtsData_df['UarfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['UarfcnUl']=umtsData_df['UarfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['MaxPower']=umtsData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['PilotPower']=umtsData_df['PilotPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['CellRange']=umtsData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['CellID']=''
                    umtsData_df['MTilt']=umtsData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df['ETilt']=umtsData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    umtsData_df.loc[((umtsData_df['CellStatus']==True)|(umtsData_df['CellStatus']==1)),'CellStatus']=True
                    umtsData_df.loc[((umtsData_df['CellStatus']==False)|(umtsData_df['CellStatus']==0)),'CellStatus']=False
                    umtsData_df.loc[((umtsData_df['CellStatus']!=True)&(umtsData_df['CellStatus']!=1)&(umtsData_df['CellStatus']!=False)&(umtsData_df['CellStatus']!=0)),'CellStatus']=''
                    umtsData_df.loc[((umtsData_df['PlanStatus']==True)|(umtsData_df['PlanStatus']==1)),'PlanStatus']=True
                    umtsData_df.loc[((umtsData_df['PlanStatus']==False)|(umtsData_df['PlanStatus']==0)),'PlanStatus']=False
                    umtsData_df.loc[((umtsData_df['PlanStatus']!=True)&(umtsData_df['PlanStatus']!=1)&(umtsData_df['PlanStatus']!=False)&(umtsData_df['PlanStatus']!=0)),'PlanStatus']=''
                    umtsData_df['count']=umtsData_df.groupby('CellName')['CellName'].transform('size')
                    umtsData_df=umtsData_df[(umtsData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(umtsData_df['CellName'].str[4:8],errors='coerce').notnull())&((umtsData_df['CellName'].str.len()==10)|((umtsData_df['CellName'].str.len()==11)&(umtsData_df['CellName'].str[-3]=='R')))&(umtsData_df['RNC'].str[0]=='R')&((umtsData_df['RNC'].str[-1]=='E')|(umtsData_df['RNC'].str[-1]=='H')|(umtsData_df['RNC'].str[-1]=='N'))&(umtsData_df['count']==1)&((umtsData_df['CellStatus']==True)|(umtsData_df['CellStatus']==False))&((umtsData_df['PlanStatus']==True)|(umtsData_df['PlanStatus']==False))].copy()
                    umtsData_df=umtsData_df.drop_duplicates()
                    umtsData_df.reset_index(inplace=True,drop=True)
                    if (len(umtsData_df)>0):
                        umtsData_df['umtsSiteName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-2]
                        site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(umtsData_df['umtsSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                        if len(site_df)>0:
                            site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                            site_df['point']=[Point(xy) for xy in zip(site_df['siteLongitude'],site_df['siteLatitude'])]
                            siteDataDict=site_df.to_dict(orient='records')
                            callSourceDict=list(myclient[dbName]['CallSourceBorders'].find({},{'_id':False}))
                            uraDict=list(myclient[dbName]['UraBorders'].find({},{'_id':False}))
                            finalSiteDataDict=callSourceDetection(callSourceDict,siteDataDict)
                            finalSiteDataDict=uraDetection(uraDict,finalSiteDataDict)
                            site_df=pd.DataFrame(finalSiteDataDict)
                            umtsData_df=umtsData_df.merge(site_df,how='inner',left_on='umtsSiteName',right_on='Site')
                            umtsData_df['CallSource']=umtsData_df['SiteCallSource']
                            umtsData_df['URA']=umtsData_df['SiteURA']
                            changedUmtsData_df=pd.DataFrame()
                            notChangedUmtsData_df=pd.DataFrame()
                            if len(umtsData_df)>0:
                                umtsData_df.loc[umtsData_df['Longitude']=='','Longitude']=umtsData_df['siteLongitude']
                                umtsData_df.loc[umtsData_df['Latitude']=='','Latitude']=umtsData_df['siteLatitude']
                                umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName'])
                                umtsData_df=umtsData_df.drop_duplicates()
                                umtsData_df.reset_index(inplace=True,drop=True)
                                oldumtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellName':{'$in':list(dict.fromkeys(list(umtsData_df['CellName'])))}},{'_id':False})))
                                if len(oldumtsData_df)>0:
                                    for item in list(oldumtsData_df.columns):oldumtsData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                    changedUmtsData_df=umtsData_df.merge(oldumtsData_df,how='left',left_on='CellName',right_on='OldCellName')
                                    changedUmtsData_df.fillna('',inplace=True)
                                    for item in umtsColumnsList[:-5]:
                                        changedUmtsData_df['{}State'.format(item)]=False
                                        changedUmtsData_df.loc[changedUmtsData_df[item]!=changedUmtsData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                    notChangedUmtsData_df=changedUmtsData_df[((changedUmtsData_df['CellNameState']==False)&(changedUmtsData_df['RNCState']==False)&(changedUmtsData_df['LongitudeState']==False)&(changedUmtsData_df['LatitudeState']==False)&(changedUmtsData_df['AzimuthState']==False)&(changedUmtsData_df['AntennaHeightState']==False)&(changedUmtsData_df['AntennaTypeState']==False)&(changedUmtsData_df['LACState']==False)&(changedUmtsData_df['PSCState']==False)&(changedUmtsData_df['URAState']==False)&(changedUmtsData_df['UarfcnDlState']==False)&(changedUmtsData_df['UarfcnUlState']==False)&(changedUmtsData_df['MaxPowerState']==False)&(changedUmtsData_df['PilotPowerState']==False)&(changedUmtsData_df['CellRangeState']==False)&(changedUmtsData_df['MTiltState']==False)&(changedUmtsData_df['ETiltState']==False)&(changedUmtsData_df['CallSourceState']==False)&(changedUmtsData_df['CellStatusState']==False)&(changedUmtsData_df['PlanStatusState']==False))].copy()
                                    changedUmtsData_df=changedUmtsData_df[((changedUmtsData_df['CellNameState']==True)|(changedUmtsData_df['RNCState']==True)|(changedUmtsData_df['LongitudeState']==True)|(changedUmtsData_df['LatitudeState']==True)|(changedUmtsData_df['AzimuthState']==True)|(changedUmtsData_df['AntennaHeightState']==True)|(changedUmtsData_df['AntennaTypeState']==True)|(changedUmtsData_df['LACState']==True)|(changedUmtsData_df['PSCState']==True)|(changedUmtsData_df['URAState']==True)|(changedUmtsData_df['UarfcnDlState']==True)|(changedUmtsData_df['UarfcnUlState']==True)|(changedUmtsData_df['MaxPowerState']==True)|(changedUmtsData_df['PilotPowerState']==True)|(changedUmtsData_df['CellRangeState']==True)|(changedUmtsData_df['MTiltState']==True)|(changedUmtsData_df['ETiltState']==True)|(changedUmtsData_df['CallSourceState']==True)|(changedUmtsData_df['CellStatusState']==True)|(changedUmtsData_df['PlanStatusState']==True))].copy()
                                    mainUmtsData_df=changedUmtsData_df.reindex(columns=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus','umtsSiteName'])
                                    mainUmtsData_df=mainUmtsData_df.drop_duplicates()
                                    mainUmtsData_df.reset_index(inplace=True,drop=True)
                                    mainUmtsData_df['lastChangeBy'],mainUmtsData_df['lastChangeDate'],mainUmtsData_df['updateWithArasDate'],mainUmtsData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                    reserveUmtsData_df=changedUmtsData_df[(changedUmtsData_df['CellName']).isin(list(oldumtsData_df['OldCellName']))].copy()
                                    reserveUmtsData_df=reserveUmtsData_df.reindex(columns=['OldCellName','OldRNC','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldLAC','OldPSC','OldURA','OldUarfcnDl','OldUarfcnUl','OldMaxPower','OldPilotPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCallSource','OldCellStatus','OldPlanStatus','OldumtsSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                    reserveUmtsData_df=reserveUmtsData_df.drop_duplicates()
                                    reserveUmtsData_df.reset_index(inplace=True,drop=True)
                                    for item in list(reserveUmtsData_df.columns):reserveUmtsData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                    if len(reserveUmtsData_df)>0:myclient[dbName]['ReserveUmts'].insert_many(reserveUmtsData_df.to_dict(orient='records'))
                                    if len(mainUmtsData_df)>0:
                                        myclient[dbName]['Umts'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainUmtsData_df['CellName']))}})
                                        insertedUmtsDataDfLenInfo=myclient[dbName]['Umts'].insert_many(mainUmtsData_df.to_dict(orient='records'))
                                        insertedUmtsDataDfLen=len(list(insertedUmtsDataDfLenInfo.inserted_ids))
                                resStatus,resMsg='ResponceOK','{} item changed successfully.'.format(insertedUmtsDataDfLen+len(notChangedUmtsData_df))
                            else:resMsg='Error! data not changed.'
                        else:resStatus,resMsg='Error','Error! Site is not define.'
                    else:resStatus,resMsg='Error','Error! Incorrect data.'
                else:resStatus,resMsg='Error','Error! Incorrect data.'
            else:resStatus,resMsg='Error','Error! Incorrect data.'
        elif (layerType=='lte'):
            insertedLteDataDfLen=0
            lteData_df=pd.DataFrame(cellDataDictList)
            if all(item in lteColumnsList for item in list(lteData_df.columns)):
                lteData_df.fillna('',inplace=True)
                lteData_df=lteData_df[(((lteData_df['CellName'].str.len()==10)|(lteData_df['CellName'].str.len()==11))&(lteData_df['Vendor'].str.len()>0))].copy()
                lteData_df=lteData_df.drop_duplicates()
                lteData_df.reset_index(inplace=True,drop=True)
                if (len(lteData_df)>0):
                    lteData_df['CellName']=lteData_df['CellName'].str.upper()
                    lteData_df['CellName']=lteData_df['CellName'].str.replace(' ','')
                    lteData_df['Vendor']=lteData_df['Vendor'].str.title()
                    lteData_df['Vendor']=lteData_df['Vendor'].str.replace(' ','')
                    lteData_df['eNBId']=lteData_df['eNBId'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['Longitude']=lteData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    lteData_df['Latitude']=lteData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                    lteData_df['Azimuth']=lteData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['AntennaHeight']=lteData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['TAC']=lteData_df['TAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['PRACH']=lteData_df['PRACH'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['EarfcnDl']=lteData_df['EarfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['EarfcnUl']=lteData_df['EarfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['Bandwidth']=lteData_df['Bandwidth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['MaxPower']=lteData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['CellRange']=lteData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteDataDict=lteData_df.to_dict(orient='records')
                    finalLteDataDict=lteLocalCellID(lteDataDict)
                    lteData_df=pd.DataFrame(finalLteDataDict)
                    lteData_df['CellID']=lteData_df['CellID'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['MTilt']=lteData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df['ETilt']=lteData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                    lteData_df.loc[((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==1)),'CellStatus']=True
                    lteData_df.loc[((lteData_df['CellStatus']==False)|(lteData_df['CellStatus']==0)),'CellStatus']=False
                    lteData_df.loc[((lteData_df['CellStatus']!=True)&(lteData_df['CellStatus']!=1)&(lteData_df['CellStatus']!=False)&(lteData_df['CellStatus']!=0)),'CellStatus']=''
                    lteData_df.loc[((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==1)),'PlanStatus']=True
                    lteData_df.loc[((lteData_df['PlanStatus']==False)|(lteData_df['PlanStatus']==0)),'PlanStatus']=False
                    lteData_df.loc[((lteData_df['PlanStatus']!=True)&(lteData_df['PlanStatus']!=1)&(lteData_df['PlanStatus']!=False)&(lteData_df['PlanStatus']!=0)),'PlanStatus']=''
                    lteData_df['count']=lteData_df.groupby('CellName')['CellName'].transform('size')
                    lteData_df=lteData_df[(lteData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(lteData_df['CellName'].str[4:8],errors='coerce').notnull())&((lteData_df['CellName'].str.len()==10)|((lteData_df['CellName'].str.len()==11)&(lteData_df['CellName'].str[-3]=='R')))&(lteData_df['count']==1)&((lteData_df['Vendor']=='Ericsson')|(lteData_df['Vendor']=='Huawei')|(lteData_df['Vendor']=='Nokia'))&((lteData_df['DivisionDuplex']=='FDD')|(lteData_df['DivisionDuplex']=='TDD'))&((lteData_df['CellStatus']==True)|(lteData_df['CellStatus']==False))&((lteData_df['PlanStatus']==True)|(lteData_df['PlanStatus']==False))].copy()
                    lteData_df=lteData_df.drop_duplicates()
                    lteData_df.reset_index(inplace=True,drop=True)
                    if (len(lteData_df)>0):
                        lteData_df['lteSiteName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-2]
                        site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(lteData_df['lteSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                        if len(site_df)>0:
                            site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                            lteData_df=lteData_df.merge(site_df,how='inner',left_on='lteSiteName',right_on='Site')
                            changedLteData_df=pd.DataFrame()
                            notChangedLteData_df=pd.DataFrame()
                            if (len(lteData_df)>0):
                                lteData_df.loc[lteData_df['Longitude']=='','Longitude']=lteData_df['siteLongitude']
                                lteData_df.loc[lteData_df['Latitude']=='','Latitude']=lteData_df['siteLatitude']
                                lteData_df=lteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                                oldlteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellName':{'$in':list(dict.fromkeys(list(lteData_df['CellName'])))}},{'_id':False})))
                                if len(oldlteData_df)>0:
                                    for item in list(oldlteData_df.columns):oldlteData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                    changedLteData_df=lteData_df.merge(oldlteData_df,how='left',left_on='CellName',right_on='OldCellName')
                                    changedLteData_df.fillna('',inplace=True)
                                    for item in lteColumnsList[:-5]:
                                        changedLteData_df['{}State'.format(item)]=False
                                        changedLteData_df.loc[changedLteData_df[item]!=changedLteData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                    notChangedLteData_df=changedLteData_df[((changedLteData_df['CellNameState']==False)&(changedLteData_df['eNBIdState']==False)&(changedLteData_df['VendorState']==False)&(changedLteData_df['LongitudeState']==False)&(changedLteData_df['LatitudeState']==False)&(changedLteData_df['AzimuthState']==False)&(changedLteData_df['AntennaHeightState']==False)&(changedLteData_df['AntennaTypeState']==False)&(changedLteData_df['TACState']==False)&(changedLteData_df['PRACHState']==False)&(changedLteData_df['PCIState']==False)&(changedLteData_df['EarfcnDlState']==False)&(changedLteData_df['EarfcnUlState']==False)&(changedLteData_df['BandwidthState']==False)&(changedLteData_df['DivisionDuplexState']==False)&(changedLteData_df['MaxPowerState']==False)&(changedLteData_df['CellRangeState']==False)&(changedLteData_df['CellIDState']==False)&(changedLteData_df['MTiltState']==False)&(changedLteData_df['ETiltState']==False)&(changedLteData_df['CellStatusState']==False)&(changedLteData_df['PlanStatusState']==False))].copy()
                                    changedLteData_df=changedLteData_df[((changedLteData_df['CellNameState']==True)|(changedLteData_df['eNBIdState']==True)|(changedLteData_df['VendorState']==True)|(changedLteData_df['LongitudeState']==True)|(changedLteData_df['LatitudeState']==True)|(changedLteData_df['AzimuthState']==True)|(changedLteData_df['AntennaHeightState']==True)|(changedLteData_df['AntennaTypeState']==True)|(changedLteData_df['TACState']==True)|(changedLteData_df['PRACHState']==True)|(changedLteData_df['PCIState']==True)|(changedLteData_df['EarfcnDlState']==True)|(changedLteData_df['EarfcnUlState']==True)|(changedLteData_df['BandwidthState']==True)|(changedLteData_df['DivisionDuplexState']==True)|(changedLteData_df['MaxPowerState']==True)|(changedLteData_df['CellRangeState']==True)|(changedLteData_df['CellIDState']==True)|(changedLteData_df['MTiltState']==True)|(changedLteData_df['ETiltState']==True)|(changedLteData_df['CellStatusState']==True)|(changedLteData_df['PlanStatusState']==True))].copy()
                                    mainLteData_df=changedLteData_df.reindex(columns=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','lteSiteName'])
                                    mainLteData_df=mainLteData_df.drop_duplicates()
                                    mainLteData_df.reset_index(inplace=True,drop=True)
                                    mainLteData_df['lastChangeBy'],mainLteData_df['lastChangeDate'],mainLteData_df['updateWithArasDate'],mainLteData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                    reserveLteData_df=changedLteData_df[(changedLteData_df['CellName']).isin(list(oldlteData_df['OldCellName']))].copy()
                                    reserveLteData_df=reserveLteData_df.reindex(columns=['OldCellName','OldeNBId','OldVendor','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldTAC','OldPRACH','OldPCI','OldEarfcnDl','OldEarfcnUl','OldBandwidth','OldDivisionDuplex','OldMaxPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCellStatus','OldPlanStatus','OldlteSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                    reserveLteData_df=reserveLteData_df.drop_duplicates()
                                    reserveLteData_df.reset_index(inplace=True,drop=True)
                                    for item in list(reserveLteData_df.columns):reserveLteData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                    if len(reserveLteData_df)>0:myclient[dbName]['ReserveLte'].insert_many(reserveLteData_df.to_dict(orient='records'))
                                    if len(mainLteData_df)>0:
                                        myclient[dbName]['Lte'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainLteData_df['CellName']))}})
                                        insertedLteDataDfLenInfo=myclient[dbName]['Lte'].insert_many(mainLteData_df.to_dict(orient='records'))
                                        insertedLteDataDfLen=len(list(insertedLteDataDfLenInfo.inserted_ids))
                                resStatus,resMsg='ResponceOK','{} item changed successfully.'.format(insertedLteDataDfLen+len(notChangedLteData_df))
                            else:resMsg='Error! data not changed.'
                        else:resStatus,resMsg='Error','Error! Site is not define.'
                    else:resStatus,resMsg='Error','Error! Incorrect data.'
                else:resStatus,resMsg='Error','Error! Incorrect data.'
            else:resStatus,resMsg='Error','Error! Incorrect data.'
        elif (layerType=='nr'):
            insertedNrDataDfLen=0
            nrData_df=pd.DataFrame(cellDataDictList)
            if all(item in nrColumnsList for item in list(nrData_df.columns)):
                nrData_df.fillna('',inplace=True)
                nrData_df['CellName']=nrData_df['CellName'].str.upper()
                nrData_df['CellName']=nrData_df['CellName'].str.replace(' ','')
                nrData_df['Vendor']=nrData_df['Vendor'].str.title()
                nrData_df['Vendor']=nrData_df['Vendor'].str.replace(' ','')
                nrData_df['gNBId']=nrData_df['gNBId'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['Longitude']=nrData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                nrData_df['Latitude']=nrData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                nrData_df['Azimuth']=nrData_df['Azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['AntennaHeight']=nrData_df['AntennaHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['nRTAC']=nrData_df['nRTAC'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['PRACH']=nrData_df['PRACH'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['PCI']=nrData_df['PCI'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['arfcnDl']=nrData_df['arfcnDl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['arfcnUl']=nrData_df['arfcnUl'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['Bandwidth']=nrData_df['Bandwidth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['Technology']=nrData_df['Technology'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
                nrData_df['MaxPower']=nrData_df['MaxPower'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['CellRange']=nrData_df['CellRange'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['CellID']=nrData_df['CellID'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['MTilt']=nrData_df['MTilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df['ETilt']=nrData_df['ETilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else '')
                nrData_df.loc[((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==1)),'CellStatus']=True
                nrData_df.loc[((nrData_df['CellStatus']==False)|(nrData_df['CellStatus']==0)),'CellStatus']=False
                nrData_df.loc[((nrData_df['CellStatus']!=True)&(nrData_df['CellStatus']!=1)&(nrData_df['CellStatus']!=False)&(nrData_df['CellStatus']!=0)),'CellStatus']=''
                nrData_df.loc[((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==1)),'PlanStatus']=True
                nrData_df.loc[((nrData_df['PlanStatus']==False)|(nrData_df['PlanStatus']==0)),'PlanStatus']=False
                nrData_df.loc[((nrData_df['PlanStatus']!=True)&(nrData_df['PlanStatus']!=1)&(nrData_df['PlanStatus']!=False)&(nrData_df['PlanStatus']!=0)),'PlanStatus']=''
                nrData_df['count']=nrData_df.groupby('CellName')['CellName'].transform('size')
                nrData_df=nrData_df[(nrData_df['CellName'].str[0:2]==provinceKey)&(pd.to_numeric(nrData_df['CellName'].str[4:8],errors='coerce').notnull())&((nrData_df['CellName'].str.len()==11)|((nrData_df['CellName'].str.len()==12)&(nrData_df['CellName'].str[-4]=='R')))&(nrData_df['count']==1)&((nrData_df['Vendor']=='Ericsson')|(nrData_df['Vendor']=='Huawei')|(nrData_df['Vendor']=='Nokia'))&((nrData_df['CellStatus']==True)|(nrData_df['CellStatus']==False))&((nrData_df['PlanStatus']==True)|(nrData_df['PlanStatus']==False))].copy()
                nrData_df=nrData_df.drop_duplicates()
                nrData_df.reset_index(inplace=True,drop=True)
                if (len(nrData_df)>0):
                    nrData_df['nrSiteName']=nrData_df['CellName'].str[0:2]+nrData_df['CellName'].str[4:-3]
                    site_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(list(nrData_df['nrSiteName'])))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
                    if len(site_df)>0:
                        site_df.rename(columns={'Longitude':'siteLongitude','Latitude':'siteLatitude'},inplace=True)
                        nrData_df=nrData_df.merge(site_df,how='inner',left_on='nrSiteName',right_on='Site')
                        changedNrData_df=pd.DataFrame()
                        notChangedNrData_df=pd.DataFrame()
                        if (len(nrData_df)>0):
                            nrData_df.loc[nrData_df['Longitude']=='','Longitude']=nrData_df['siteLongitude']
                            nrData_df.loc[nrData_df['Latitude']=='','Latitude']=nrData_df['siteLatitude']
                            nrData_df=nrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                            oldnrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'CellName':{'$in':list(dict.fromkeys(list(nrData_df['CellName'])))}},{'_id':False})))
                            if len(oldnrData_df)>0:
                                for item in list(oldnrData_df.columns):oldnrData_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                changedNrData_df=nrData_df.merge(oldnrData_df,how='left',left_on='CellName',right_on='OldCellName')
                                changedNrData_df.fillna('',inplace=True)
                                for item in nrColumnsList[:-5]:
                                    changedNrData_df['{}State'.format(item)]=False
                                    changedNrData_df.loc[changedNrData_df[item]!=changedNrData_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                notChangedNrData_df=changedNrData_df[((changedNrData_df['CellNameState']==False)&(changedNrData_df['gNBIdState']==False)&(changedNrData_df['VendorState']==False)&(changedNrData_df['LongitudeState']==False)&(changedNrData_df['LatitudeState']==False)&(changedNrData_df['AzimuthState']==False)&(changedNrData_df['AntennaHeightState']==False)&(changedNrData_df['AntennaTypeState']==False)&(changedNrData_df['nRTACState']==False)&(changedNrData_df['PRACHState']==False)&(changedNrData_df['PCIState']==False)&(changedNrData_df['BandwidthState']==False)&(changedNrData_df['TechnologyState']==False)&(changedNrData_df['MaxPowerState']==False)&(changedNrData_df['CellRangeState']==False)&(changedNrData_df['CellIDState']==False)&(changedNrData_df['MTiltState']==False)&(changedNrData_df['ETiltState']==False)&(changedNrData_df['CellStatusState']==False)&(changedNrData_df['PlanStatusState']==False))].copy()
                                changedNrData_df=changedNrData_df[((changedNrData_df['CellNameState']==True)|(changedNrData_df['gNBIdState']==True)|(changedNrData_df['VendorState']==True)|(changedNrData_df['LongitudeState']==True)|(changedNrData_df['LatitudeState']==True)|(changedNrData_df['AzimuthState']==True)|(changedNrData_df['AntennaHeightState']==True)|(changedNrData_df['AntennaTypeState']==True)|(changedNrData_df['nRTACState']==True)|(changedNrData_df['PRACHState']==True)|(changedNrData_df['PCIState']==True)|(changedNrData_df['BandwidthState']==True)|(changedNrData_df['TechnologyState']==True)|(changedNrData_df['MaxPowerState']==True)|(changedNrData_df['CellRangeState']==True)|(changedNrData_df['CellIDState']==True)|(changedNrData_df['MTiltState']==True)|(changedNrData_df['ETiltState']==True)|(changedNrData_df['CellStatusState']==True)|(changedNrData_df['PlanStatusState']==True))].copy()
                                mainnrData_df=changedNrData_df.reindex(columns=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDl','arfcnUl','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus','nrSiteName'])
                                mainnrData_df=mainnrData_df.drop_duplicates()
                                mainnrData_df.reset_index(inplace=True,drop=True)
                                mainnrData_df['lastChangeBy'],mainnrData_df['lastChangeDate'],mainnrData_df['updateWithArasDate'],mainnrData_df['updateWithDumpDate']=ownerName,changeDate,'',''
                                reservenrData_df=changedNrData_df[(changedNrData_df['CellName']).isin(list(oldnrData_df['OldCellName']))].copy()
                                reservenrData_df=reservenrData_df.reindex(columns=['OldCellName','OldgNBId','OldVendor','OldLongitude','OldLatitude','OldAzimuth','OldAntennaHeight','OldAntennaType','OldnRTAC','OldPRACH','OldPCI','OldarfcnDl','OldarfcnUl','OldBandwidth','OldTechnology','OldMaxPower','OldCellRange','OldCellID','OldMTilt','OldETilt','OldCellStatus','OldPlanStatus','OldnrSiteName','OldlastChangeBy','OldlastChangeDate','OldupdateWithArasDate','OldupdateWithDumpDate'])
                                reservenrData_df=reservenrData_df.drop_duplicates()
                                reservenrData_df.reset_index(inplace=True,drop=True)
                                for item in list(reservenrData_df.columns):reservenrData_df.rename(columns={item:str(item)[3:]},inplace=True)
                                if len(reservenrData_df)>0:myclient[dbName]['ReserveNr'].insert_many(reservenrData_df.to_dict(orient='records'))
                                if len(mainnrData_df)>0:
                                    myclient[dbName]['Nr'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainnrData_df['CellName']))}})
                                    insertedNrDataDfLenInfo=myclient[dbName]['Nr'].insert_many(mainnrData_df.to_dict(orient='records'))
                                    insertedNrDataDfLen=len(list(insertedNrDataDfLenInfo.inserted_ids))
                            resStatus,resMsg='ResponceOK','{} item changed successfully.'.format(insertedNrDataDfLen+len(notChangedNrData_df))
                        else:resStatus,resMsg='Error','Error! Site is not define.'
                    else:resStatus,resMsg='Error','Error! Incorrect data.'
                else:resStatus,resMsg='Error','Error! Incorrect data.'
            else:resStatus,resMsg='Error','Error! Incorrect data.'
        elif (layerType=='repeater'):
            insertedRepeaterDataDfLen=0
            repeaterData_df=pd.DataFrame(cellDataDictList)
            if all(item in repeaterColumnsList for item in list(repeaterData_df.columns)):
                repeaterData_df.fillna('',inplace=True)
                repeaterData_df=repeaterData_df[repeaterData_df['Name'].str.len()>6].copy()
                repeaterData_df=repeaterData_df.drop_duplicates()
                repeaterData_df.reset_index(inplace=True,drop=True)
                if(len(repeaterData_df)>0):
                    repeaterData_df['Name']=repeaterData_df['Name'].str.upper()
                    repeaterData_df['Name']=repeaterData_df['Name'].str.replace(' ','')
                    repeaterData_df=repeaterData_df[(repeaterData_df['Name'].str.len()==7)].copy()
                    if(len(repeaterData_df)>0):
                        repeaterData_df['Longitude']=repeaterData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        repeaterData_df['Latitude']=repeaterData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
                        repeaterData_df['TowerHeight']=repeaterData_df['TowerHeight'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else 'No Tower')
                        repeaterData_df=repeaterData_df.drop_duplicates()
                        repeaterData_df.reset_index(inplace=True,drop=True)
                        repeaterData_df['count']=repeaterData_df.groupby('Name')['Name'].transform('size')
                        repeaterData_df=repeaterData_df[(repeaterData_df['Longitude']!='')&(repeaterData_df['Latitude']!='')&(repeaterData_df['Name'].str[0:3]=='THR')&(pd.to_numeric(repeaterData_df['Name'].str[3:7],errors='coerce').notnull())&(repeaterData_df['Name'].str.len()==7)&(repeaterData_df['count']==1)].copy()
                        repeaterData_df=repeaterData_df.drop_duplicates()
                        repeaterData_df.reset_index(inplace=True,drop=True)
                        if(len(repeaterData_df)>0):
                            repeaterData_df['History']=ownerName
                            del repeaterData_df['count']
                            myclient[dbName]['Repeater'].delete_many({'Name':{'$in':list(dict.fromkeys(repeaterData_df['Name']))}})
                            insertedRepeaterDataDfLenInfo=myclient[dbName]['Repeater'].insert_many(repeaterData_df.to_dict(orient='records'))
                            insertedRepeaterDataDfLen=len(list(insertedRepeaterDataDfLenInfo.inserted_ids))
                            resStatus,resMsg='ResponceOK','{} item changed successfully.'.format(insertedRepeaterDataDfLen)
                        else:resStatus,resMsg='Error','Error! Site is not define.'
                    else:resStatus,resMsg='Error','Error! Incorrect data.'
                else:resStatus,resMsg='Error','Error! Incorrect data.'
            else:resStatus,resMsg='Error','Error! Incorrect data.'
        else:resStatus,resMsg='Error','Error! Incorrect data.'
        return(resStatus,resMsg)
    # except:return('ValueError','OperationError')

# ***************************************************************************************************************************************************
def cellIdFileImport(fileAddress:str,mongoDbDataBaseUrl:str,ownerName:str,provinceName:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        changeDate=datetime.now()
        # changeDate=changeDate.strftime("%Y%m%d_%H:%M")
        ownerName=ownerName.lower()
        provinceName=provinceName.lower()
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        resStatus,resMsg='',''
        gsmCellIDColumnsList=['SiteName','CellName','CellID']
        umtsCellIDColumnsList=['SiteName','CellName','CellID']
        sheetList=pd.ExcelFile(fileAddress).sheet_names
        if (('2G' in sheetList)&('3G' in sheetList)):
            gsmMsg,umtsMsg='',''
            gsmCellID_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='2G'))
            umtsCellID_df=pd.DataFrame(pd.read_excel(fileAddress,sheet_name='3G'))
            if len(gsmCellID_df)>0:
                insertedGsmCellIDDfLen=0
                gsmCellID_df.fillna('',inplace=True)
                primaryGsmCellIDdfLen=len(gsmCellID_df)
                if (list(gsmCellID_df.columns)==gsmCellIDColumnsList):
                    gsmCellID_df['SiteName']=gsmCellID_df['SiteName'].str.upper()
                    gsmCellID_df['SiteName']=gsmCellID_df['SiteName'].str.replace(' ','')
                    gsmCellID_df['CellName']=gsmCellID_df['CellName'].str.upper()
                    gsmCellID_df['CellName']=gsmCellID_df['CellName'].str.replace(' ','')
                    gsmCellID_df=gsmCellID_df[(gsmCellID_df['SiteName'].str.len()==6)&((gsmCellID_df['CellName'].str.len()==7)|(gsmCellID_df['CellName'].str.len()==9))].copy()
                    gsmCellID_df=gsmCellID_df.drop_duplicates()
                    gsmCellID_df.reset_index(inplace=True,drop=True)
                    if (len(gsmCellID_df)>0):
                        gsmCellID_df['CellID']=gsmCellID_df['CellID'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                        gsmCellID_df['count']=gsmCellID_df.groupby('CellName')['CellName'].transform('size')
                        gsmCellID_df=gsmCellID_df[(gsmCellID_df['CellName'].str[:-1]==gsmCellID_df['SiteName'])&(gsmCellID_df['CellName'].str[0:2]==provinceKey)&(gsmCellID_df['CellID']!='')&(gsmCellID_df['count']==1)].copy()
                        gsmCellID_df=gsmCellID_df.reindex(columns=['SiteName','CellName','CellID'])
                        gsmCellID_df=gsmCellID_df.drop_duplicates()
                        gsmCellID_df.reset_index(inplace=True,drop=True)
                        if (len(gsmCellID_df)>0):
                            oldGsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'CellName':{'$in':list(dict.fromkeys(list(gsmCellID_df['CellName'])))}},{'_id':False})))
                            changedGsmCellID_df=pd.DataFrame()
                            replaceGsmCellID_df=pd.DataFrame()
                            if (len(oldGsmCellID_df)>0):
                                for item in list(oldGsmCellID_df.columns):oldGsmCellID_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                changedGsmCellID_df=gsmCellID_df.merge(oldGsmCellID_df,how='left',left_on='CellName',right_on='OldCellName')
                                changedGsmCellID_df.fillna('',inplace=True)
                                for item in gsmCellIDColumnsList:
                                    changedGsmCellID_df['{}State'.format(item)]=False
                                    changedGsmCellID_df.loc[changedGsmCellID_df[item]!=changedGsmCellID_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                replaceGsmCellID_df=changedGsmCellID_df[((changedGsmCellID_df['SiteNameState']==False)&(changedGsmCellID_df['CellNameState']==False)&(changedGsmCellID_df['CellIDState']==False))].copy()
                                changedGsmCellID_df=changedGsmCellID_df[((changedGsmCellID_df['SiteNameState']==True)|(changedGsmCellID_df['CellNameState']==True)|(changedGsmCellID_df['CellIDState']==True))].copy()
                                mainGsmCellID_df=changedGsmCellID_df.reindex(columns=['SiteName','CellName','CellID'])
                                mainGsmCellID_df=mainGsmCellID_df.drop_duplicates()
                                mainGsmCellID_df.reset_index(inplace=True,drop=True)
                                mainGsmCellID_df['lastChangeBy'],mainGsmCellID_df['lastChangeDate']=ownerName,changeDate
                                reserveGsmCellID_df=changedGsmCellID_df[(changedGsmCellID_df['CellName']).isin(list(oldGsmCellID_df['OldCellName']))].copy()
                                reserveGsmCellID_df=reserveGsmCellID_df.reindex(columns=['OldSiteName','OldCellName','OldCellID','OldlastChangeBy','OldlastChangeDate'])
                                reserveGsmCellID_df=reserveGsmCellID_df.drop_duplicates()
                                reserveGsmCellID_df.reset_index(inplace=True,drop=True)
                                for item in list(reserveGsmCellID_df.columns):reserveGsmCellID_df.rename(columns={item:str(item)[3:]},inplace=True)
                                if len(reserveGsmCellID_df)>0:
                                    myclient[dbName]['ReserveGsmCellID'].insert_many(reserveGsmCellID_df.to_dict(orient='records'))
                                if len(mainGsmCellID_df)>0:
                                    myclient[dbName]['GsmCellID'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainGsmCellID_df['CellName']))}})
                                    insertedGsmCellIDDfLenInfo=myclient[dbName]['GsmCellID'].insert_many(mainGsmCellID_df.to_dict(orient='records'))
                                    insertedGsmCellIDDfLen=len(list(insertedGsmCellIDDfLenInfo.inserted_ids))
                            else:
                                if len(gsmCellID_df)>0:
                                    mainGsmCellID_df=gsmCellID_df.copy()
                                    mainGsmCellID_df['lastChangeBy'],mainGsmCellID_df['lastChangeDate']=ownerName,changeDate
                                    insertedGsmCellIDDfLenInfo=myclient[dbName]['GsmCellID'].insert_many(mainGsmCellID_df.to_dict(orient='records'))
                                    insertedGsmCellIDDfLen=len(list(insertedGsmCellIDDfLenInfo.inserted_ids))
                            gsmMsg='{} of {} item in Site sheet is import successfully.'.format(insertedGsmCellIDDfLen+len(replaceGsmCellID_df),primaryGsmCellIDdfLen)
                        else:gsmMsg='No item of 2G sheet is import successfully. Please check file'
                    else:gsmMsg='No item of 2G sheet is import successfully. Please check file'
                else:gsmMsg='Error! Incorrect 2G sheet(2G sheet columns not correct)'
            else:gsmMsg='2G sheet is empty'
            if len(umtsCellID_df)>0:
                insertedUmtsCellIDDfLen=0
                umtsCellID_df.fillna('',inplace=True)
                primaryGsmCellIDdfLen=len(umtsCellID_df)
                if (list(umtsCellID_df.columns)==umtsCellIDColumnsList):
                    umtsCellID_df['SiteName']=umtsCellID_df['SiteName'].str.upper()
                    umtsCellID_df['SiteName']=umtsCellID_df['SiteName'].str.replace(' ','')
                    umtsCellID_df['CellName']=umtsCellID_df['CellName'].str.upper()
                    umtsCellID_df['CellName']=umtsCellID_df['CellName'].str.replace(' ','')
                    umtsCellID_df=umtsCellID_df[(umtsCellID_df['SiteName'].str.len()==6)&(umtsCellID_df['CellName'].str.len()==10)].copy()
                    umtsCellID_df=umtsCellID_df.drop_duplicates()
                    umtsCellID_df.reset_index(inplace=True,drop=True)
                    if (len(umtsCellID_df)>0):
                        umtsCellID_df['CellID']=umtsCellID_df['CellID'].apply(lambda x:str(int(float(x))) if isDecimal(x) else '')
                        umtsCellID_df['count']=umtsCellID_df.groupby('CellName')['CellName'].transform('size')
                        umtsCellID_df=umtsCellID_df[(umtsCellID_df['CellName'].str[0:2]+umtsCellID_df['CellName'].str[4:8]==umtsCellID_df['SiteName'])&(umtsCellID_df['CellName'].str[0:2]==provinceKey)&(umtsCellID_df['CellID']!='')&(umtsCellID_df['count']==1)].copy()
                        umtsCellID_df=umtsCellID_df.reindex(columns=['SiteName','CellName','CellID'])
                        umtsCellID_df=umtsCellID_df.drop_duplicates()
                        umtsCellID_df.reset_index(inplace=True,drop=True)
                        if (len(umtsCellID_df)>0):
                            oldUmtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'CellName':{'$in':list(dict.fromkeys(list(umtsCellID_df['CellName'])))}},{'_id':False})))
                            changedUmtsCellID_df=pd.DataFrame()
                            replaceUmtsCellID_df=pd.DataFrame()
                            if (len(oldUmtsCellID_df)>0):
                                for item in list(oldUmtsCellID_df.columns):oldUmtsCellID_df.rename(columns={item:'Old{}'.format(item)},inplace=True)
                                changedUmtsCellID_df=umtsCellID_df.merge(oldUmtsCellID_df,how='left',left_on='CellName',right_on='OldCellName')
                                changedUmtsCellID_df.fillna('',inplace=True)
                                for item in gsmCellIDColumnsList:
                                    changedUmtsCellID_df['{}State'.format(item)]=False
                                    changedUmtsCellID_df.loc[changedUmtsCellID_df[item]!=changedUmtsCellID_df['Old{}'.format(item)],'{}State'.format(item)]=True
                                replaceUmtsCellID_df=changedUmtsCellID_df[((changedUmtsCellID_df['SiteNameState']==False)&(changedUmtsCellID_df['CellNameState']==False)&(changedUmtsCellID_df['CellIDState']==False))].copy()
                                changedUmtsCellID_df=changedUmtsCellID_df[((changedUmtsCellID_df['SiteNameState']==True)|(changedUmtsCellID_df['CellNameState']==True)|(changedUmtsCellID_df['CellIDState']==True))].copy()
                                mainumtsCellID_df=changedUmtsCellID_df.reindex(columns=['SiteName','CellName','CellID'])
                                mainumtsCellID_df=mainumtsCellID_df.drop_duplicates()
                                mainumtsCellID_df.reset_index(inplace=True,drop=True)
                                mainumtsCellID_df['lastChangeBy'],mainumtsCellID_df['lastChangeDate']=ownerName,changeDate
                                reserveumtsCellID_df=changedUmtsCellID_df[(changedUmtsCellID_df['CellName']).isin(list(oldUmtsCellID_df['OldCellName']))].copy()
                                reserveumtsCellID_df=reserveumtsCellID_df.reindex(columns=['OldSiteName','OldCellName','OldCellID','OldlastChangeBy','OldlastChangeDate'])
                                reserveumtsCellID_df=reserveumtsCellID_df.drop_duplicates()
                                reserveumtsCellID_df.reset_index(inplace=True,drop=True)
                                for item in list(reserveumtsCellID_df.columns):reserveumtsCellID_df.rename(columns={item:str(item)[3:]},inplace=True)
                                if len(reserveumtsCellID_df)>0:
                                    myclient[dbName]['ReserveUmtsCellID'].insert_many(reserveumtsCellID_df.to_dict(orient='records'))
                                if len(mainumtsCellID_df)>0:
                                    myclient[dbName]['UmtsCellID'].delete_many({'CellName':{'$in':list(dict.fromkeys(mainumtsCellID_df['CellName']))}})
                                    insertedUmtsCellIDDfLenInfo=myclient[dbName]['UmtsCellID'].insert_many(mainumtsCellID_df.to_dict(orient='records'))
                                    insertedUmtsCellIDDfLen=len(list(insertedUmtsCellIDDfLenInfo.inserted_ids))
                            else:
                                if len(umtsCellID_df)>0:
                                    mainumtsCellID_df=umtsCellID_df.copy()
                                    mainumtsCellID_df['lastChangeBy'],mainumtsCellID_df['lastChangeDate']=ownerName,changeDate
                                    insertedUmtsCellIDDfLenInfo=myclient[dbName]['UmtsCellID'].insert_many(mainumtsCellID_df.to_dict(orient='records'))
                                    insertedUmtsCellIDDfLen=len(list(insertedUmtsCellIDDfLenInfo.inserted_ids))
                            umtsMsg='{} of {} item in Site sheet is import successfully.'.format(insertedUmtsCellIDDfLen+len(replaceUmtsCellID_df),primaryGsmCellIDdfLen)
                        else:umtsMsg='No item of 3G sheet is import successfully. Please check file'
                    else:umtsMsg='No item of 3G sheet is import successfully. Please check file'
                else:umtsMsg='Error! Incorrect 3G sheet(3G sheet columns not correct)'
            else:umtsMsg='3G sheet is empty'
            resStatus,resMsg='ResponceOK','2G:{}\n3G:{}'.format(gsmMsg,umtsMsg)
        else:resStatus,resMsg='Error','Error! Incorrect file sheets'
        return(resStatus,resMsg)
    # except:return('ValueError','OperationError')
# print(cellIdFileImport('THcellId.xlsx','mongodb://172.27.114.59:27017/','amirreza','Tehran'))
# def cellIdFileExport(fileAddress:str,mongoDbDataBaseUrl:str,siteName:list,provinceName:str):
# (folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict)
def cellIdFileExport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,siteNameDict:dict,dataFilter:dict):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=str(dataFilter['provinceName']).lower()
        dbName=dbNameExport(provinceName)
        gsmCellIDColumnsList=['SiteName','CellName','CellID']
        umtsCellIDColumnsList=['SiteName','CellName','CellID']
        if 'tec' in list(dataFilter.keys()):tecList=dataFilter['tec']
        else:tecList=['ALL']
        gsmCellID_df=pd.DataFrame()
        umtsCellID_df=pd.DataFrame()
        if len(siteNameDict['gsmSiteName'])>0:
            gsmSiteNameList=siteNameDict['gsmSiteName']
            if ('ALL' in gsmSiteNameList):gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({},{'_id':False})))
            else:gsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({'SiteName':{'$in':gsmSiteNameList}},{'_id':False})))
            gsmCellID_df=gsmCellID_df.drop_duplicates()
            gsmCellID_df.reset_index(inplace=True,drop=True)
        if len(siteNameDict['umtsSiteName'])>0:
            umtsSiteNameList=siteNameDict['umtsSiteName']
            if ('ALL' in umtsSiteNameList):umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({},{'_id':False})))
            else:umtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':umtsSiteNameList}},{'_id':False})))
            umtsCellID_df=umtsCellID_df.drop_duplicates()
            umtsCellID_df.reset_index(inplace=True,drop=True)
        gsmCellID_df=gsmCellID_df.reindex(columns=gsmCellIDColumnsList)
        umtsCellID_df=umtsCellID_df.reindex(columns=umtsCellIDColumnsList)
        gsmCellID_df=gsmCellID_df.sort_values('CellName')
        gsmCellID_df=gsmCellID_df.drop_duplicates() 
        gsmCellID_df.reset_index(inplace=True,drop=True)
        umtsCellID_df=umtsCellID_df.sort_values('CellName')
        umtsCellID_df=umtsCellID_df.drop_duplicates() 
        umtsCellID_df.reset_index(inplace=True,drop=True)
        gsmCellID_df['CellID']=gsmCellID_df['CellID'].apply(lambda x:float(x) if isDecimal(x) else x)
        umtsCellID_df['CellID']=umtsCellID_df['CellID'].apply(lambda x:float(x) if isDecimal(x) else x)        
        with pd.ExcelWriter(fileAddress,engine='xlsxwriter') as writer:
            gsmCellID_df.to_excel(writer,sheet_name='2G',index=False)
            umtsCellID_df.to_excel(writer,sheet_name='3G',index=False)
        return('ResponceOK')
    # except:return('ValueError')
# start_time=time.time()
# reqBody={'provinceName':'Tehran','vendor':['Nokia']}
# # reqBody={'provinceName':'Tehran'}
# print(cellIdFileExport('CellID.xlsx','mongodb://172.27.114.59:27017/','Tehran',siteNameListExport('mongodb://172.27.114.59:27017/',reqBody)[1],reqBody))
# print(time.time()-start_time)
def cellIDDataRemove(mongoDbDataBaseUrl:str,cellName:list,provinceName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        msg=''
        gsmInfoBySiteDeletedCount,gsmInfoDeletedCount,umtsInfoBySiteDeletedCount,umtsInfoDeletedCount=0,0,0,0
        # CellNameList=[str(element).upper() for element in cellName]
        cellName=cellName[0]
        cellName=cellName.split('\n')
        df=pd.DataFrame(cellName,columns=['CellName'])
        df['CellName']=df['CellName'].str.upper()
        # print(cellName)
        siteNameList=list(df.loc[((df['CellName']=='ALL')|(df['CellName'].str.len()==6)),'CellName'])
        gsmCellNameList=list(df.loc[(df['CellName'].str.len()==7),'CellName'])
        umtsCellNameList=list(df.loc[(((df['CellName'].str.len()==10)&(df['CellName'].str[3]=='U'))),'CellName'])
        # print(umtsCellNameList)
        if ('ALL' in siteNameList):
            gsmInfoDeletedCount=myclient[dbName]['GsmCellID'].count_documents({})
            gsmCellIDList=list(myclient[dbName]['GsmCellID'].find({},{'_id':False}))
            if len(gsmCellIDList):
                # myclient[dbName]['DeletedGsmCellID'].insert_many(gsmCellIDList)
                myclient[dbName]['GsmCellID'].drop()
            umtsInfoDeletedCount=myclient[dbName]['UmtsCellID'].count_documents({})
            umtsCellIDList=list(myclient[dbName]['UmtsCellID'].find({},{'_id':False}))
            if len(umtsCellIDList):
                # myclient[dbName]['DeletedUmtsCellID'].insert_many(umtsCellIDList)
                myclient[dbName]['UmtsCellID'].drop()
            msg='2GcellID:{} item of List deleted Successfully\n3GcellID:{} item of List deleted Successfully'.format(gsmInfoDeletedCount,umtsInfoDeletedCount)
        else:
            if len(siteNameList)>0:
                gsmCellIDListBySite=list(myclient[dbName]['Gsm'].find({'gsmSiteName':{'$in':siteNameList}},{'_id':False}))
                if len(gsmCellIDListBySite):
                    # myclient[dbName]['DeletedGsmCellID'].insert_many(gsmCellIDListBySite)
                    gsmInfoBySite=myclient[dbName]['GsmCellID'].delete_many({'SiteName':{'$in':siteNameList}})
                    gsmInfoBySiteDeletedCount=gsmInfoBySite.deleted_count
                umtsCellIDListBySite=list(myclient[dbName]['UmtsCellID'].find({'SiteName':{'$in':siteNameList}},{'_id':False}))
                if len(umtsCellIDListBySite):
                    # myclient[dbName]['DeletedUmtsCellID'].insert_many(umtsCellIDListBySite)
                    umtsInfoBySite=myclient[dbName]['UmtsCellID'].delete_many({'SiteName':{'$in':siteNameList}})
                    umtsInfoBySiteDeletedCount=umtsInfoBySite.deleted_count
            gsmCellIDList=list(myclient[dbName]['GsmCellID'].find({'CellName':{'$in':gsmCellNameList}},{'_id':False}))
            if len(gsmCellIDList):
                # myclient[dbName]['DeletedGsmCellID'].insert_many(gsmCellIDList)
                gsmInfo=myclient[dbName]['GsmCellID'].delete_many({'CellName':{'$in':gsmCellNameList}})
                gsmInfoDeletedCount=gsmInfo.deleted_count
            umtsCellIDList=list(myclient[dbName]['UmtsCellID'].find({'CellName':{'$in':umtsCellNameList}},{'_id':False}))
            if len(umtsCellIDList):
                # myclient[dbName]['DeletedUmtsCellID'].insert_many(umtsCellIDList)
                umtsInfo=myclient[dbName]['UmtsCellID'].delete_many({'CellName':{'$in':umtsCellNameList}})
                umtsInfoDeletedCount=umtsInfo.deleted_count
            msg='2GcellID:{} item of List deleted Successfully\n3GcellID:{} item of List deleted Successfully\n'.format(gsmInfoBySiteDeletedCount+gsmInfoDeletedCount,umtsInfoBySiteDeletedCount+umtsInfoDeletedCount)
        return('ResponceOK',msg)
    except:return('ValueError','OperationError')
# print(cellIDDataRemove('mongodb://172.27.114.59:27017/',['TH1053'],'tehran'))

def cellNeighbourDataRemove(mongoDbDataBaseUrl:str,cellName:list,provinceName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=provinceName.lower()
        provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
        provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
        province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        msg=''
        neighbourInfoBySiteDeletedCount,neighbourInfoDeletedCount=0,0
        df=pd.DataFrame(cellName,columns=['CellName'])
        df['CellName']=df['CellName'].str.upper()
        siteNameList=list(df.loc[((df['CellName']=='ALL')|(df['CellName'].str.len()==6)),'CellName'])
        cellNameList=list(df.loc[(df['CellName'].str.len()==7),'CellName'])
        if ('ALL' in siteNameList):
            neighbourInfoBySiteDeletedCount=myclient[dbName]['Neighbour'].count_documents({})
            neighbourCellIDList=list(myclient[dbName]['Neighbour'].find({},{'_id':False}))
            if len(neighbourCellIDList):
                myclient[dbName]['DeletedNeighbour'].insert_many(neighbourCellIDList)
                myclient[dbName]['Neighbour'].drop()
        else:
            if len(siteNameList)>0:
                neighbourListBySite=list(myclient[dbName]['Neighbour'].find({'$or':[{'SourceSite':{'$in':siteNameList}},{'DestinationSite':{'$in':siteNameList}}]},{'_id':False}))
                if len(neighbourListBySite):
                    myclient[dbName]['DeletedNeighbour'].insert_many(neighbourListBySite)
                    neighbourInfoBySite=myclient[dbName]['Neighbour'].delete_many({'$or':[{'SourceSite':{'$in':siteNameList}},{'DestinationSite':{'$in':siteNameList}}]})
                    neighbourInfoBySiteDeletedCount=neighbourInfoBySite.deleted_count
            neighbourList=list(myclient[dbName]['Neighbour'].find({'$or':[{'SourceCellName':{'$in':cellNameList}},{'DestinationCellName':{'$in':cellNameList}}]},{'_id':False}))
            if len(neighbourList):
                myclient[dbName]['DeletedNeighbour'].insert_many(neighbourList)
                neighbourInfo=myclient[dbName]['Neighbour'].delete_many({'$or':[{'SourceCellName':{'$in':cellNameList}},{'DestinationCellName':{'$in':cellNameList}}]})
                neighbourInfoDeletedCount=neighbourInfo.deleted_count
            msg='{} item deleted Successfully'.format(neighbourInfoBySiteDeletedCount+neighbourInfoDeletedCount)
        return('ResponceOK',msg)
    except:return('ValueError','OperationError')
# print(cellNeighbourDataRemove('mongodb://localhost:27017/',['TH1906'],'tehran'))
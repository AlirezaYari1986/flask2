import math,os,time,pymongo,zipfile
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
import numpy as np
import pandas as pd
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
start_time=time.time()
earthRadius,BeamW,poygonNode=6371000,60,11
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
def calculateAzimuthDiff(Lat1,Long1,Lat2,Long2):
    azimuth=math.degrees(math.atan2(math.sin(math.radians(Long2)-math.radians(Long1))*math.cos(math.radians(Lat2)),math.cos(math.radians(Lat1))*math.sin(math.radians(Lat2))-math.sin(math.radians(Lat1))*math.cos(math.radians(Lat2))*math.cos(math.radians(Long2)-math.radians(Long1))))
    return (azimuth+360)%360
def polygonNode(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    latList,longList=[],[]
    latList.append(Lat)
    longList.append(Long)
    for q in range(1,(poygonNode+1),1):
        latList.append(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180))
        longList.append(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180))
    latList.append(Lat)
    longList.append(Long)
    return np.column_stack((longList,latList))
def targetPolygonNode(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    latList,longList=[],[]
    latList.append(Lat)
    longList.append(Long)
    for q in range(1,(poygonNode+1),1):
        latList.append(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180))
        longList.append(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180))
    latList.append(Lat)
    longList.append(Long)
    return np.column_stack((longList,latList))

def nrAnchering(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        while '' in siteNameList:
                if '' in siteNameList:siteNameList.remove('')
        while ' ' in siteNameList:
            if ' ' in siteNameList:siteNameList.remove(' ')
        if len(siteNameList)>0:
            nrData_df=pd.DataFrame()
            lteData_df=pd.DataFrame()
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'SiteStatus':'newsite'},{'_id':False,'Site':True,'NewSite':True})))
            if 'ALL' in siteNameList:nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            else:nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False,'nrSiteName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'lteSiteName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if len(siteData_df)>0:
                siteData_df=siteData_df[['Site','SiteStatus']].copy()
                siteData_df=siteData_df.drop_duplicates()
                siteData_df.reset_index(inplace=True,drop=True)
            if (len(nrData_df)>0)&(len(siteData_df)>0):
                nrSiteData_df=nrData_df.loc[~nrData_df['nrSiteName'].isin(list(dict.fromkeys(list(siteData_df['Site'])))),['nrSiteName','Longitude','Latitude']].copy()
                nrSiteData_df['Longitude']=nrSiteData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
                nrSiteData_df['Latitude']=nrSiteData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
                nrSiteData_df=nrSiteData_df.drop_duplicates()
                nrSiteData_df.reset_index(inplace=True,drop=True)
            if (len(lteData_df)>0)&(len(siteData_df)>0):
                lteSiteData_df=lteData_df.loc[~lteData_df['lteSiteName'].isin(list(dict.fromkeys(list(siteData_df['Site'])))),['lteSiteName','Longitude','Latitude']].copy()
                lteSiteData_df['Longitude']=lteSiteData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
                lteSiteData_df['Latitude']=lteSiteData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
                lteSiteData_df=lteSiteData_df.drop_duplicates()
                lteSiteData_df.reset_index(inplace=True,drop=True)
            if (len(nrSiteData_df)>0)&(len(lteSiteData_df)>0)&(len(siteData_df)>0):
                nrSiteData_df['point']=[Point(xy) for xy in zip(nrSiteData_df['Longitude'], nrSiteData_df['Latitude'])]
                lteSiteData_df['point']=[Point(xy) for xy in zip(lteSiteData_df['Longitude'], lteSiteData_df['Latitude'])]
                allRelation_df=pd.DataFrame()
                for item in list(dict.fromkeys(list(nrSiteData_df['nrSiteName']))):
                    destinationSiteInfo=nrSiteData_df.loc[nrSiteData_df['nrSiteName']==str(item),['nrSiteName','Latitude','Longitude']].to_dict(orient='records')
                    destinationSiteName,destinationSiteLat,destinationSiteLong=destinationSiteInfo[0]['nrSiteName'],destinationSiteInfo[0]['Latitude'],destinationSiteInfo[0]['Longitude']
                    mainList=[]
                    for j in range(0,int((360/BeamW)),1):
                        temp_df=lteSiteData_df[Polygon(polygonNode((destinationSiteLat),(destinationSiteLong),(BeamW/2)+(j*BeamW),2500)).contains(lteSiteData_df['point'])].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df):
                            temp_df['distance_m']=temp_df.apply(lambda row: geodesic((destinationSiteLat,destinationSiteLong),(row['Latitude'],row['Longitude'])).m, axis=1)
                            temp_df=temp_df.sort_values('distance_m')
                            temp_df.reset_index(inplace=True,drop=True)
                            temp_df=temp_df.loc[0:5,:].copy()
                            counter,flag=0,False
                            for q in range(0,len(temp_df),1):
                                mainDict,sourceSiteName,sourceLat,sourceLong,sourceDistance={},temp_df.loc[q,'lteSiteName'],temp_df.loc[q,'Latitude'],temp_df.loc[q,'Longitude'],temp_df.loc[q,'distance_m']
                                if ((sourceSiteName[2]=='0')|(sourceSiteName[2]=='1')|(sourceSiteName[2]=='2')|(sourceSiteName[2]=='3')):
                                    if flag==False:
                                        tempPolygonAz=calculateAzimuthDiff(destinationSiteLat,destinationSiteLong,sourceLat,sourceLong)
                                        targetPolygon1,targetPolygon2=Polygon(polygonNode((sourceLat),(sourceLong),tempPolygonAz-90,500)),Polygon(polygonNode((sourceLat),(sourceLong),tempPolygonAz+90,500))
                                        mainDict['nrSiteName'],mainDict['lteSiteName'],mainDict['Latitude'],mainDict['Longitude'],mainDict['Distance']=item,sourceSiteName,sourceLat,sourceLong,sourceDistance
                                        mainList.append(mainDict)
                                        counter+=1
                                        flag=True
                                    else:
                                        if (targetPolygon1.contains(Point(sourceLong,sourceLat)))|(targetPolygon2.contains(Point(sourceLong,sourceLat))):
                                            mainDict['nrSiteName'],mainDict['lteSiteName'],mainDict['Latitude'],mainDict['Longitude'],mainDict['Distance']=item,sourceSiteName,sourceLat,sourceLong,sourceDistance
                                            mainList.append(mainDict)
                                            counter+=1
                                elif (sourceSiteName[2]=='4')&(sourceDistance<900):
                                    mainDict['nrSiteName'],mainDict['lteSiteName'],mainDict['Latitude'],mainDict['Longitude'],mainDict['Distance']=item,sourceSiteName,sourceLat,sourceLong,sourceDistance
                                    mainList.append(mainDict)
                                elif (sourceSiteName[2]=='5')&(sourceDistance<500):
                                    mainDict['nrSiteName'],mainDict['lteSiteName'],mainDict['Latitude'],mainDict['Longitude'],mainDict['Distance']=item,sourceSiteName,sourceLat,sourceLong,sourceDistance
                                    mainList.append(mainDict)
                                if counter>1:break
                    # df=pd.DataFrame(mainList)
                    if destinationSiteName in list(lteSiteData_df['lteSiteName']):mainList.append({'nrSiteName':destinationSiteName,'lteSiteName':destinationSiteName,'Latitude':destinationSiteLat,'Longitude':destinationSiteLong,'Distance':0})
                    if len(mainList):allRelation_df=pd.concat([allRelation_df,pd.DataFrame(mainList)],axis=0)
                allRelation_df=allRelation_df.drop_duplicates()
                allRelation_df.reset_index(inplace=True,drop=True)
                allRelation_df.to_csv('{}/relation.csv'.format(folderAddress),index=False)
                if len(allRelation_df):
                    dbNameList=myclient.list_database_names()
                    cmDate,dumpDbName='',''
                    for item in dbNameList:
                        if (str(item)[0:9]=='Huawei_20'):
                            if cmDate=='':
                                try:cmDate=int(str(item)[7:])
                                except:continue
                            else:
                                try:
                                    if int(str(item)[7:])>cmDate:cmDate=int(str(item)[7:])
                                except:continue
                    dumpDbName='Huawei_{}'.format(cmDate)
                    if dumpDbName!='':
                        allRelation_df=allRelation_df[['nrSiteName','lteSiteName','Latitude','Longitude','Distance']].copy()
                        huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({'siteName':{'$in':(list(dict.fromkeys(list(allRelation_df['lteSiteName'])))+list(dict.fromkeys(list(allRelation_df['nrSiteName']))))}},{'_id':False,'MO':True,'siteName':True,'CellName':True,'LocalCellId':True,'DlEarfcn':True,'FddTddInd':True}))
                        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
                        else:huaweiLteCellMO_df=pd.DataFrame(columns=['MO','siteName','CellName','LocalCellId','DlEarfcn','FddTddInd'])
                        allRelation_df=allRelation_df.merge(huaweiLteCellMO_df,how='inner',left_on='lteSiteName',right_on='siteName')
                        huaweiNrDuCellMODictList=list(myclient[dumpDbName]['LTE_NRDUCELL'].find({'siteName':{'$in':(list(dict.fromkeys(list(allRelation_df['nrSiteName']))))}},{'_id':False,'MO':True,'siteName':True,'NrDuCellName':True,'NrDuCellId':True,'FrequencyBand':True,'DlNarfcn':True,'PhysicalCellId':True}))
                        if len(huaweiNrDuCellMODictList):huaweiNrDuCellMO_df=pd.DataFrame(huaweiNrDuCellMODictList)
                        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['MO','siteName','NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId'])
                        huaweiNrGNodeBFunctionMODictList=list(myclient[dumpDbName]['LTE_GNODEBFUNCTION'].find({'siteName':{'$in':(list(dict.fromkeys(list(allRelation_df['nrSiteName']))))}},{'_id':False,'MO':True,'siteName':True,'gNodeBFunctionName':True,'gNBId':True}))
                        if len(huaweiNrGNodeBFunctionMODictList):huaweiNrGNodeBFunctionMO_df=pd.DataFrame(huaweiNrGNodeBFunctionMODictList)
                        else:huaweiNrGNodeBFunctionMO_df=pd.DataFrame(columns=['MO','siteName','gNodeBFunctionName','gNBId'])
                        huaweiNrGNodeBTrackingAreaMODictList=list(myclient[dumpDbName]['LTE_GNBTRACKINGAREA'].find({'siteName':{'$in':(list(dict.fromkeys(list(allRelation_df['nrSiteName']))))}},{'_id':False,'MO':True,'siteName':True,'Tac':True}))
                        if len(huaweiNrGNodeBTrackingAreaMODictList):huaweiNrGNodeBTrackingAreaMO_df=pd.DataFrame(huaweiNrGNodeBTrackingAreaMODictList)
                        else:huaweiNrGNodeBTrackingAreaMO_df=pd.DataFrame(columns=['MO','siteName','Tac'])
                        huaweiNrSiteDumpData_df=huaweiNrDuCellMO_df.merge(huaweiNrGNodeBFunctionMO_df,how='inner',on='siteName')
                        huaweiNrSiteDumpData_df=huaweiNrSiteDumpData_df.merge(huaweiNrGNodeBTrackingAreaMO_df,how='inner',on='siteName')
                        huaweiNrSiteDumpData_df=huaweiNrSiteDumpData_df[['siteName','NrDuCellName','gNBId','NrDuCellId','Tac','PhysicalCellId','DlNarfcn','FrequencyBand']].copy()
                        allRelation_df=allRelation_df.merge(huaweiNrSiteDumpData_df,how='inner',left_on='nrSiteName',right_on='siteName')
                        allRelation_df=allRelation_df[['nrSiteName','NrDuCellName','gNBId','NrDuCellId','Tac','PhysicalCellId','DlNarfcn','FrequencyBand','lteSiteName','Latitude','Longitude','Distance','LocalCellId','CellName','DlEarfcn','FddTddInd']].copy()
                        command1_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command1_df=command1_df.drop_duplicates()
                        command1_df.reset_index(inplace=True,drop=True)
                        command1_df['LocalCellIdindex']=command1_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command1_df=command1_df.sort_values('LocalCellIdindex')
                        command1_df.reset_index(inplace=True,drop=True)
                        command1_df['command']='MOD NSADCMGMTCONFIG:LOCALCELLID='+command1_df['LocalCellId']+',NSADCALGOSWITCHNSA_DC_Capability_Switch-1&NSA_PCC_ANCHORING_SWITCH-1&NSA_DC_FLEXIBLE_PCC_ANCHOR_SW-1;'
                        command2_df=allRelation_df[['lteSiteName','LocalCellId','DlNarfcn']].copy()
                        command2_df=command2_df.drop_duplicates()
                        command2_df.reset_index(inplace=True,drop=True)
                        command2_df['LocalCellIdindex']=command2_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command2_df=command2_df.sort_values('LocalCellIdindex')
                        command2_df.reset_index(inplace=True,drop=True)
                        command2_df['command']='ADD NRNFREQ:LOCALCELLID='+command2_df['LocalCellId']+',DLARFCN='+command2_df['DlNarfcn']+',ULARFCNCONFIGIND=NOT_CFG,CONNFREQPRIORITY=7,NRFREQRESELPRIORITY=7;'
                        command3_df=allRelation_df[['lteSiteName','LocalCellId','DlEarfcn','DlNarfcn']].copy()
                        command3_df=command3_df.drop_duplicates()
                        command3_df.reset_index(inplace=True,drop=True)
                        command3_df['LocalCellIdindex']=command3_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command3_df=command3_df.sort_values('LocalCellIdindex')
                        command3_df.reset_index(inplace=True,drop=True)
                        command3_df['command']='ADD NRSCGFREQCONFIG:PCCDLEARFCN='+command3_df['DlEarfcn']+',SCGDLARFCN='+command3_df['DlNarfcn']+',SCGDLARFCNPRIORITY=1,NSADCB1THLDRSRP=-120,NSADCSULB1THLDRSRP=-120;'
                        command4_df=allRelation_df[['lteSiteName','gNBId','NrDuCellId','DlNarfcn','PhysicalCellId','Tac','FrequencyBand']].copy()
                        command4_df=command4_df.drop_duplicates()
                        command4_df.reset_index(inplace=True,drop=True)
                        command4_df['NrDuCellIdindex']=command4_df['NrDuCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command4_df=command4_df.sort_values('NrDuCellId')
                        command4_df.reset_index(inplace=True,drop=True)
                        command4_df['command']='ADD NREXTERNALCELL:MCC="432",MNC="11",GNODEBID='+command4_df['gNBId']+',CELLID='+command4_df['NrDuCellId']+',DLARFCN='+command4_df['DlNarfcn']+',ULARFCNCONFIGIND=NOT_CFG,PHYCELLID='+command4_df['PhysicalCellId']+',TAC='+command4_df['Tac']+',FREQUENCYBAND='+command4_df['FrequencyBand']+';'
                        command5_df=allRelation_df[['lteSiteName','LocalCellId','gNBId','NrDuCellId']].copy()
                        command5_df=command5_df.drop_duplicates()
                        command5_df.reset_index(inplace=True,drop=True)
                        command5_df['LocalCellIdindex']=command5_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command5_df=command5_df.sort_values('LocalCellIdindex')
                        command5_df.reset_index(inplace=True,drop=True)
                        command5_df['command']='ADD NRNRELATIONSHIP:LOCALCELLID='+command5_df['LocalCellId']+',MCC="432",MNC="11",GNODEBID='+command5_df['gNBId']+',CELLID='+command5_df['NrDuCellId']+';'
                        command6_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command6_df=command6_df.drop_duplicates()
                        command6_df.reset_index(inplace=True,drop=True)
                        command6_df['LocalCellIdindex']=command6_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command6_df=command6_df.sort_values('LocalCellIdindex')
                        command6_df.reset_index(inplace=True,drop=True)
                        command6_df['command']='MOD NSADCMGMTCONFIG:LOCALCELLID='+command6_df['LocalCellId']+',VOLTEUESCGMGMTSTRATEGY=VOLTE_SCG_COEXISTENCE;'
                        command7_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command7_df=command7_df.drop_duplicates()
                        command7_df.reset_index(inplace=True,drop=True)
                        command7_df['LocalCellIdindex']=command7_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command7_df=command7_df.sort_values('LocalCellIdindex')
                        command7_df.reset_index(inplace=True,drop=True)
                        command7_df['command']='MOD NSADCMGMTCONFIG:LOCALCELLID='+command7_df['LocalCellId']+',NSADCUEMCGULAMBRRATIO=255;'
                        command8_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command8_df=command8_df.drop_duplicates()
                        command8_df.reset_index(inplace=True,drop=True)
                        command8_df['LocalCellIdindex']=command8_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command8_df=command8_df.sort_values('LocalCellIdindex')
                        command8_df.reset_index(inplace=True,drop=True)
                        command8_df['command']='MOD NSADCMGMTCONFIG:LOCALCELLID='+command8_df['LocalCellId']+',ULQUALITYTHLDFORSCGRELEASE=30;'
                        command9_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command9_df=command9_df.drop_duplicates()
                        command9_df.reset_index(inplace=True,drop=True)
                        command9_df['LocalCellIdindex']=command9_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command9_df=command9_df.sort_values('LocalCellIdindex')
                        command9_df.reset_index(inplace=True,drop=True)
                        command9_df['command']='MOD NSADCMGMTCONFIG:LOCALCELLID='+command9_df['LocalCellId']+',NSADCPCCANCHORA1RSRPTHLD=-85;'
                        command10_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command10_df=command10_df.drop_duplicates()
                        command10_df.reset_index(inplace=True,drop=True)
                        command10_df['LocalCellIdindex']=command10_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command10_df=command10_df.sort_values('LocalCellIdindex')
                        command10_df.reset_index(inplace=True,drop=True)
                        command10_df['command']='MOD NSADCMGMTCONFIG:LOCALCELLID='+command9_df['LocalCellId']+',NSADCALGOSWITCHNSA_DC_FLEXIBLE_PCC_ANCHOR_SW-1;'
                        command11_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command11_df=command11_df.drop_duplicates()
                        command11_df.reset_index(inplace=True,drop=True)
                        command11_df['LocalCellIdindex']=command11_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command11_df=command11_df.sort_values('LocalCellIdindex')
                        command11_df.reset_index(inplace=True,drop=True)
                        command11_df['command']='MOD CELLMLBHO:LOCALCELLID='+command9_df['LocalCellId']+',MLBMATCHOTHERFEATUREMODE=HoAdmitSwitch-0;'
                        command12_df=allRelation_df[['lteSiteName','LocalCellId']].copy()
                        command12_df=command12_df.drop_duplicates()
                        command12_df.reset_index(inplace=True,drop=True)
                        command12_df['LocalCellIdindex']=command12_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                        command12_df=command12_df.sort_values('LocalCellIdindex')
                        command12_df.reset_index(inplace=True,drop=True)
                        command12_df['command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=HoWithSccCfgSwitch-1;'
                        allSiteNameList=list(dict.fromkeys(list(allRelation_df['lteSiteName'])))
                        allSiteNameList.sort()
                        finalCommand_df=pd.DataFrame(columns=['lteSiteName','command'])
                        for item in allSiteNameList:
                            tempCommand1_df=command1_df.loc[command1_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand2_df=command2_df.loc[command2_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand3_df=command3_df.loc[command3_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand4_df=command4_df.loc[command4_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand5_df=command5_df.loc[command5_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand6_df=command6_df.loc[command6_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand7_df=command7_df.loc[command7_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand8_df=command8_df.loc[command8_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand9_df=command9_df.loc[command9_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand10_df=command10_df.loc[command10_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand11_df=command11_df.loc[command11_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            tempCommand12_df=command12_df.loc[command12_df['lteSiteName']==item,['lteSiteName','command']].copy()
                            finalCommand_df=pd.concat([finalCommand_df,tempCommand1_df,tempCommand2_df,tempCommand3_df,tempCommand4_df,tempCommand5_df,tempCommand6_df,tempCommand7_df,tempCommand8_df,tempCommand9_df,tempCommand10_df,tempCommand11_df,tempCommand12_df],axis=0)
                            finalCommand_df.reset_index(inplace=True,drop=True)
                        finalCommand_df=finalCommand_df.drop_duplicates()
                        finalCommand_df.reset_index(inplace=True,drop=True)
                        if len(list(dict.fromkeys(list(finalCommand_df['lteSiteName']))))>1:finalCommand_df['command']=finalCommand_df['command']+'{'+finalCommand_df['lteSiteName']+'}'
                        finalCommand_df['command'].fillna('',inplace=True)
                        finalCommand_df=finalCommand_df.loc[finalCommand_df['command']!='',['command']].copy()
                        finalCommand_df.to_csv('{}/finalCommand.csv'.format(folderAddress),index=False)
                        finalCommand_df.reset_index(inplace=True,drop=True)                        
                        finalCommand_df.to_csv('{}/finalCommand.txt'.format(folderAddress),header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
                        with zipfile.ZipFile('Export/CM/Huawei/NrAnchoring/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        return('ResponceOK','ResponceOK')
                    else:return('NoData','Dump is not exist')
                else:return('NoData','NoData')
            else:return('NoData','NoData')
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th2634','all']}
# print(nrAnchoring('Export/nrAnchoring','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-start_time)
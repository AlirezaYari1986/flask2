from app.utils.workers import offload
import math,os,time,pymongo,zipfile,json,io
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Geod
geod=Geod(ellps='WGS84')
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
        sectorSize=macroSectorSize[sizeNo]
        coordinatesList.append([Longitude,Latitude])
        for az in np.arange(Azimuth-20,Azimuth+30,10):
            endPoinTuple=geod.fwd(lats=Latitude,lons=Longitude,az=az,dist=sectorSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        coordinatesList.append([Longitude,Latitude])
    elif (SiteName[2]=='4')|(SiteName[2]=='7'):
        sectorSize=microSectorSize[sizeNo]
        coordinatesList.append([Longitude,Latitude])
        for az in np.arange(Azimuth-20,Azimuth+30,10):
            endPoinTuple=geod.fwd(lats=Latitude,lons=Longitude,az=az,dist=sectorSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        coordinatesList.append([Longitude,Latitude])                         
    elif (str(SiteName)[2]=='5'):
        sectorSize=ibsSectorSize[sizeNo]
        for az in np.arange(0,370,10):
            endPoinTuple=geod.fwd(lats=Latitude,lons=Longitude,az=az,dist=sectorSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
    elif (str(SiteName)[2]=='6'):
        sectorSize=subwaySectorSize[sizeNo]
        for az in np.arange(0,370,120):
            endPoinTuple=geod.fwd(lats=Latitude,lons=Longitude,az=az,dist=sectorSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]]) 
    returnList.append(coordinatesList)
    return(returnList)
'''
def nrAnchoring(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteNameList=[str(element).upper() for element in reqBody['SiteName']]
        lteCell_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        if not lteCell_df.empty:
            lteCell_df['Longitude']=lteCell_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            lteCell_df['Latitude']=lteCell_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            lteCell_df['Azimuth']=lteCell_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            lteCell_df=lteCell_df[(lteCell_df['Longitude']!='')&(lteCell_df['Latitude']!='')&(lteCell_df['Azimuth']!='')].copy()
            lteCell_df=lteCell_df.drop_duplicates()
            lteCell_df.reset_index(inplace=True,drop=True)
        lteDataGeoJson={}
        if not lteCell_df.empty:
            lteCell_df['color']="#00ffff"
            lteCell_df['LteSector']=lteCell_df['CellName'].str[0:2]+lteCell_df['CellName'].str[4:9]
            lteCell_df=lteCell_df[['LteSector','Longitude','Latitude','Azimuth','color']].copy()
            lteCell_df=lteCell_df.drop_duplicates(subset=['Longitude','Latitude','Azimuth'],keep='first')
            lteCell_df.reset_index(inplace=True,drop=True)
            featuresDictList=[]
            for item in lteCell_df.to_dict(orient='records'):
                endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=60)
                featuresDictList.append({'type':'Feature','properties':{'SectorName':item['LteSector'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]]},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['LteSector'],3,item['Latitude'],item['Longitude'],item['Azimuth'])}})
            lteDataGeoJson={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Lte','requestID':requestID,'features':featuresDictList}
        nrCell_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        if not nrCell_df.empty:
            nrCell_df['Longitude']=nrCell_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            nrCell_df['Latitude']=nrCell_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            nrCell_df['Azimuth']=nrCell_df['Azimuth'].apply(lambda x:to_int(to_float(x)) if isDecimal(x) else '')
            nrCell_df=nrCell_df[(nrCell_df['Longitude']!='')&(nrCell_df['Latitude']!='')&(nrCell_df['Azimuth']!='')].copy()
            nrCell_df=nrCell_df.drop_duplicates()
            nrCell_df.reset_index(inplace=True,drop=True)
        nrDataGeoJson={}
        if not nrCell_df.empty:
            if 'ALL' in siteNameList:finalAnchorPlanList=list(myclient[dbName]['AnchoringRelation'].find({},{'_id':False}))
            else:finalAnchorPlanList=list(myclient[dbName]['AnchoringRelation'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False}))
            if len(finalAnchorPlanList)>0:finalAnchorPlan_df=pd.DataFrame(finalAnchorPlanList)
            else:finalAnchorPlan_df=pd.DataFrame(columns=['nrSectorName','lteSectorNameList'])
            nrCell_df['color']="#ffff00"
            nrCell_df['nrSector']=nrCell_df['CellName'].str[0:2]+nrCell_df['CellName'].str[4:9]
            nrCell_df=nrCell_df[['nrSector','Longitude','Latitude','Azimuth','color']].copy()
            nrCell_df=nrCell_df.drop_duplicates(subset=['Longitude','Latitude','Azimuth'],keep='first')
            nrCell_df=nrCell_df.sort_values('nrSector')
            nrCell_df.reset_index(inplace=True,drop=True)
            # print(finalAnchorPlan_df)
            featuresDictList=[]
            for item in nrCell_df.to_dict(orient='records'):
                endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
                lteAnchoringSector=finalAnchorPlan_df.loc[finalAnchorPlan_df['nrSectorName']==str(item['nrSector']),'lteSectorNameList'].values
                lteAnchoringSectorList=[]
                for element in lteAnchoringSector:
                    lteSectorList=str(element).split(',')
                    lteAnchoringSectorList.extend(lteSectorList)
                featuresDictList.append({'type':'Feature','properties':{'SectorName':item['nrSector'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]],'targetLteSectorNameList':lteAnchoringSectorList},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['nrSector'],5,item['Latitude'],item['Longitude'],item['Azimuth'])}})
            nrDataGeoJson={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Nr','requestID':requestID,'features':featuresDictList}
        finalJsonDict={'Lte':lteDataGeoJson,'Nr':nrDataGeoJson}
        finalJsonDataDict={'Export.json':finalJsonDict}
        # zipBuffer=io.BytesIO()
        # with zipfile.ZipFile(zipBuffer,'w',zipfile.ZIP_DEFLATED) as zip_file:
        #     for filename,content in finalJsonDataDict.items():zip_file.writestr(filename,json.dumps(content,ensure_ascii=False).encode('utf-8'))
        # zipBuffer.seek(0)
        with open('{}/Export.json'.format(folderAddress),'w',encoding='utf-8') as outfile:json.dump(finalJsonDict,outfile,indent=4)
        with zipfile.ZipFile('Export/CM/Huawei/NrAnchoring/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        # with zipfile.ZipFile('{}/{}.zip'.format(folderAddress,requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
        #     for root,dirs,files in os.walk(folderAddress):
        #         for file in files:
        #             fullPath=os.path.join(root,file)
        #             relativePath=os.path.relpath(fullPath,folderAddress)
        #             zipf.write(fullPath,relativePath)
        return('ResponceOK','zipBuffer')
    # except:return('ValueError','OperationError')

def nrAnchoringFileExport(folderAddress:str,mongoDbDataBaseUrl:str,geoJsonData:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName='Tehran'
        dbName=dbNameExport(provinceName)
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
        dataList=geoJsonData['features']
        # dataList=[]
        data_df=pd.DataFrame(columns=['nrSectorName','LteSectorName'])
        if len(dataList)>0:
            data_gdf=gpd.GeoDataFrame.from_features(dataList)
            data_gdf=data_gdf.drop(columns='geometry')
            data_df=pd.DataFrame(data_gdf)
            data_df['nrSectorName']=data_df['SectorName']
            data_df=data_df[['nrSectorName','targetLteSectorNameList']].copy()
            data_df=data_df.assign(LteSectorName=data_df['targetLteSectorNameList']).explode('LteSectorName').reset_index(drop=True)
            data_df.fillna('',inplace=True)
            data_df=data_df[(data_df['nrSectorName']!='')&(data_df['LteSectorName']!='')].copy()
            data_df=data_df[['nrSectorName','LteSectorName']].copy()
            data_df['Key']=data_df['nrSectorName']+'_'+data_df['LteSectorName']
            data_df=data_df.drop_duplicates()
            data_df.reset_index(inplace=True,drop=True)
        finalAnchorPlanList=list(myclient[dbName]['AnchoringRelation'].find({},{'_id':False}))
        if len(finalAnchorPlanList)>0:finalAnchorPlan_df=pd.DataFrame(finalAnchorPlanList)
        else:finalAnchorPlan_df=pd.DataFrame(columns=['nrSectorName','lteSectorNameList'])
        if len(finalAnchorPlan_df)>0:
            finalAnchorPlan_df=finalAnchorPlan_df.assign(LteSectorName=finalAnchorPlan_df['lteSectorNameList'].str.split(',')).explode('LteSectorName').reset_index(drop=True)
            finalAnchorPlan_df.fillna('',inplace=True)
            finalAnchorPlan_df=finalAnchorPlan_df[(finalAnchorPlan_df['nrSectorName']!='')&(finalAnchorPlan_df['LteSectorName']!='')].copy()
            finalAnchorPlan_df=finalAnchorPlan_df[['nrSectorName','LteSectorName']].copy()
            finalAnchorPlan_df['Key']=finalAnchorPlan_df['nrSectorName']+'_'+finalAnchorPlan_df['LteSectorName']
        addition_df=pd.DataFrame(columns=['nrSectorName','LteSectorName'])
        if ((len(data_df)>0)&(len(finalAnchorPlan_df)>0)):
            addition_df=data_df[~(data_df['Key'].isin(list(dict.fromkeys(list(finalAnchorPlan_df['Key'])))))].copy()
            addition_df=addition_df[['nrSectorName','LteSectorName']].copy()
            addition_df=addition_df.drop_duplicates()
            addition_df.reset_index(inplace=True,drop=True)
        delition_df=pd.DataFrame(columns=['nrSectorName','LteSectorName'])
        if ((len(data_df)>0)&(len(finalAnchorPlan_df)>0)):
            finalAnchorPlan_df=finalAnchorPlan_df[(finalAnchorPlan_df['nrSectorName']!='')&(finalAnchorPlan_df['LteSectorName']!='')&(finalAnchorPlan_df['nrSectorName'].isin(list(dict.fromkeys(list(data_df['nrSectorName'])))))].copy()
            delition_df=finalAnchorPlan_df[~(finalAnchorPlan_df['Key'].isin(list(dict.fromkeys(list(data_df['Key'])))))].copy()
            delition_df=delition_df[['nrSectorName','LteSectorName']].copy()
            delition_df=delition_df.drop_duplicates()
            delition_df.reset_index(inplace=True,drop=True)
        addition_df.to_csv('{}/Addition.csv'.format(folderAddress),index=False)
        delition_df.to_csv('{}/Delition.csv'.format(folderAddress),index=False)
        # addition_df=pd.read_csv('Addition.csv')
        # delition_df=pd.read_csv('Delition.csv')
        addition_df=addition_df.reindex(columns=['nrSectorName','LteSectorName'])
        delition_df=delition_df.reindex(columns=['nrSectorName','LteSectorName'])
        addition_df['nrSiteName']=addition_df['nrSectorName'].str[:-1]
        addition_df['lteSiteName']=addition_df['LteSectorName'].str[:-1]
        delition_df['nrSiteName']=delition_df['nrSectorName'].str[:-1]
        delition_df['lteSiteName']=delition_df['LteSectorName'].str[:-1]
        siteNameList=[]
        if not addition_df.empty:siteNameList+=list(dict.fromkeys(addition_df['nrSiteName'].values.tolist()+addition_df['lteSiteName'].values.tolist()))
        if not delition_df.empty:siteNameList+=list(dict.fromkeys(delition_df['nrSiteName'].values.tolist()+delition_df['lteSiteName'].values.tolist()))
        huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'CellName':True,'LocalCellId':True,'DlEarfcn':True,'FddTddInd':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['CellName','LocalCellId','DlEarfcn','FddTddInd'])
        if not huaweiLteCellMO_df.empty:
            huaweiLteCellMO_df=huaweiLteCellMO_df.dropna(subset=['LocalCellId','CellName','DlEarfcn','FddTddInd'])
            huaweiLteCellMO_df=huaweiLteCellMO_df.drop_duplicates()
            huaweiLteCellMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiLteCellMO_df,how='inner',left_on='LteSectorName',right_on=huaweiLteCellMO_df['CellName'].str[0:2]+huaweiLteCellMO_df['CellName'].str[4:9])
        delition_df=delition_df.merge(huaweiLteCellMO_df,how='inner',left_on='LteSectorName',right_on=huaweiLteCellMO_df['CellName'].str[0:2]+huaweiLteCellMO_df['CellName'].str[4:9])
        huaweiNrDuCellMODictList=list(myclient[dumpDbName]['LTE_NRDUCELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'NrDuCellName':True,'NrDuCellId':True,'FrequencyBand':True,'DlNarfcn':True,'PhysicalCellId':True}))
        if len(huaweiNrDuCellMODictList):huaweiNrDuCellMO_df=pd.DataFrame(huaweiNrDuCellMODictList)
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId'])
        if not huaweiNrDuCellMO_df.empty:
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.dropna(subset=['NrDuCellId','NrDuCellName','FrequencyBand','DlNarfcn','PhysicalCellId'])
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.drop_duplicates()
            huaweiNrDuCellMO_df.reset_index(inplace=True,drop=True)
            huaweiNrDuCellMO_df['dumpNrSectorName']=huaweiNrDuCellMO_df['NrDuCellName'].str[0:2]+huaweiNrDuCellMO_df['NrDuCellName'].str[4:9]
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId','dumpNrSectorName'])
        addition_df=addition_df.merge(huaweiNrDuCellMO_df,how='inner',left_on='nrSectorName',right_on='dumpNrSectorName')
        delition_df=delition_df.merge(huaweiNrDuCellMO_df,how='inner',left_on='nrSectorName',right_on='dumpNrSectorName')
        huaweiNrGNodeBFunctionMODictList=list(myclient[dumpDbName]['LTE_GNODEBFUNCTION'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'gNodeBFunctionName':True,'gNBId':True}))
        if len(huaweiNrGNodeBFunctionMODictList):huaweiNrGNodeBFunctionMO_df=pd.DataFrame(huaweiNrGNodeBFunctionMODictList)
        else:huaweiNrGNodeBFunctionMO_df=pd.DataFrame(columns=['siteName','gNodeBFunctionName','gNBId'])
        if not huaweiNrGNodeBFunctionMO_df.empty:
            huaweiNrGNodeBFunctionMO_df=huaweiNrGNodeBFunctionMO_df.dropna(subset='gNBId')
            huaweiNrGNodeBFunctionMO_df=huaweiNrGNodeBFunctionMO_df.drop_duplicates()
            huaweiNrGNodeBFunctionMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiNrGNodeBFunctionMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        delition_df=delition_df.merge(huaweiNrGNodeBFunctionMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        huaweiNrGNodeBTrackingAreaMODictList=list(myclient[dumpDbName]['LTE_GNBTRACKINGAREA'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'Tac':True}))
        if len(huaweiNrGNodeBTrackingAreaMODictList):huaweiNrGNodeBTrackingAreaMO_df=pd.DataFrame(huaweiNrGNodeBTrackingAreaMODictList)
        else:huaweiNrGNodeBTrackingAreaMO_df=pd.DataFrame(columns=['siteName','Tac'])
        if not huaweiNrGNodeBTrackingAreaMO_df.empty:
            huaweiNrGNodeBTrackingAreaMO_df=huaweiNrGNodeBTrackingAreaMO_df.dropna(subset='Tac')
            huaweiNrGNodeBTrackingAreaMO_df=huaweiNrGNodeBTrackingAreaMO_df.drop_duplicates()
            huaweiNrGNodeBTrackingAreaMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiNrGNodeBTrackingAreaMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        delition_df=delition_df.merge(huaweiNrGNodeBTrackingAreaMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        if not delition_df.empty:
            delition_df['lteSectorName']=delition_df['LteSectorName']
            delition_df['lteCellName']=delition_df['CellName']
            delition_df['command']='RMV NRNRELATIONSHIP:LOCALCELLID='+delition_df['LocalCellId']+',MCC="432",MNC="11",GNODEBID='+delition_df['gNBId']+',CELLID='+delition_df['NrDuCellId']+';'
            delition_df=delition_df[['nrSiteName','nrSectorName','lteSiteName','lteCellName','LteSectorName','command']].copy()
            delition_df=delition_df.drop_duplicates()
            delition_df.reset_index(inplace=True,drop=True)
            if len(list(dict.fromkeys(delition_df['lteSiteName'].values.tolist())))>1:delition_df['command']=delition_df['command']+'{'+delition_df['lteSiteName']+'}'
            delition_df['cmDate']=cmDate
            delition_df=delition_df[['cmDate','nrSectorName','LteSectorName','command']].copy()
            delition_df.to_csv('{}/DelitionCommand.csv'.format(folderAddress),index=False)
        else:
            delition_df=pd.DataFrame(columns=['cmDate','nrSectorName','LteSectorName','command'])
            delition_df.to_csv('{}/DelitionCommand.csv'.format(folderAddress),index=False)
        if not addition_df.empty:
            addition_df['lteSectorName']=addition_df['LteSectorName']
            addition_df['lteCellName']=addition_df['CellName']
            index_df=pd.DataFrame({'lteCellName':sorted(list(dict.fromkeys(list(addition_df['lteCellName']))))})
            command1_df=addition_df.copy()
            command1_df['command']='ADD NRNFREQ:LOCALCELLID='+command1_df['LocalCellId']+',DLARFCN='+command1_df['DlNarfcn']+',ULARFCNCONFIGIND=NOT_CFG,CONNFREQPRIORITY=7,NRFREQRESELPRIORITY=7;'
            command2_df=addition_df.copy()
            command2_df['command']='ADD NRSCGFREQCONFIG:PCCDLEARFCN='+command2_df['DlEarfcn']+',SCGDLARFCN='+command2_df['DlNarfcn']+',SCGDLARFCNPRIORITY=1;'
            command3_df=addition_df.copy()
            command3_df['command']='ADD NREXTERNALCELL:MCC="432",MNC="11",GNODEBID='+command3_df['gNBId']+',CELLID='+command3_df['NrDuCellId']+',DLARFCN='+command3_df['DlNarfcn']+',ULARFCNCONFIGIND=NOT_CFG,PHYCELLID='+command3_df['PhysicalCellId']+',TAC='+command3_df['Tac']+',FREQUENCYBAND='+command3_df['FrequencyBand']+';'
            command4_df=addition_df.copy()
            command4_df['command']='ADD NRNRELATIONSHIP:LOCALCELLID='+command3_df['LocalCellId']+',MCC="432",MNC="11",GNODEBID='+command3_df['gNBId']+',CELLID='+command3_df['NrDuCellId']+';'
            addition_df=pd.concat([command1_df,command2_df,command3_df,command4_df],axis=0)
            addition_df=addition_df[['nrSiteName','nrSectorName','lteSiteName','lteCellName','LteSectorName','command']].copy()
            addition_df=addition_df.drop_duplicates()
            addition_df.reset_index(inplace=True,drop=True)
            addition_df=index_df.merge(addition_df,how='left',on='lteCellName')
            if len(list(dict.fromkeys(addition_df['lteSiteName'].values.tolist())))>1:addition_df['command']=addition_df['command']+'{'+addition_df['lteSiteName']+'}'
            addition_df['cmDate']=cmDate
            addition_df=addition_df[['cmDate','nrSectorName','LteSectorName','command']].copy()
            addition_df.to_csv('{}/AdditionCommand.csv'.format(folderAddress),index=False)
        else:
            addition_df=pd.DataFrame(columns=['cmDate','nrSectorName','LteSectorName','command'])
            addition_df.to_csv('{}/AdditionCommand.csv'.format(folderAddress),index=False)
        with zipfile.ZipFile('Export/CM/Huawei/NrAnchoring/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError','OperationError')
'''
def dumpDBNameExport(mongoDbDataBaseUrl:str):
    try:
        if os.path.exists('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json'):
            with open('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json','r',encoding='utf-8') as outfile:dumpDateKeyDict=json.load(outfile)
            huaweiCmDate=dumpDateKeyDict.get('HuaweiCfgmmlDump','')
            huaweiDumpDbName='Huawei_{}'.format(huaweiCmDate)
            ericssonCmDate=dumpDateKeyDict.get('EricssonENMDump','')
            ericssonDumpDbName='Ericsson_{}'.format(ericssonCmDate)
            nokiaCmDate=dumpDateKeyDict.get('NokiaXmlDump','')
            nokiaDumpDbName='Nokia_{}'.format(nokiaCmDate)
            ericssonGsmCmDate=dumpDateKeyDict.get('EricssonGsmDump','')
            ericssonGsmDumpDbName='EricssonGSM_{}'.format(ericssonGsmCmDate)
            return (huaweiDumpDbName,ericssonDumpDbName,nokiaDumpDbName,ericssonGsmDumpDbName)
        else:return ('Huawei_','Ericsson_','Nokia_','EricssonGSM_')
    except:return ('Huawei_','Ericsson_','Nokia_','EricssonGSM_')
@offload
def nrAnchoringFileExport(folderAddress:str,mongoDbDataBaseUrl:str,geoJsonData:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName='Tehran'
        dbName=dbNameExport(provinceName)
        dbNameList=myclient.list_database_names()
        '''
        cmDate,huaweiDbName='',''
        for item in dbNameList:
            if (str(item)[0:9]=='Huawei_20'):
                if cmDate=='':
                    try:cmDate=int(str(item)[7:])
                    except:continue
                else:
                    try:
                        if int(str(item)[7:])>cmDate:cmDate=int(str(item)[7:])
                    except:continue
        huaweiDbName='Huawei_{}'.format(cmDate)
        cmDate,ericssonDbName='',''
        for item in dbNameList:
            if (str(item)[0:11]=='Ericsson_20'):
                if cmDate=='':
                    try:cmDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>cmDate:cmDate=int(str(item)[-8:])
                    except:continue
        ericssonDbName='Ericsson_{}'.format(cmDate)
        # ericssonDbName='Ericsson_202501215'
        # huaweiDbName='Huawei_202501215'
        '''
        huaweiDumpDbName,ericssonDumpDbName,nokiaDumpDbName,ericssonGsmDumpDbName=dumpDBNameExport(mongoDbDataBaseUrl)
        # print(huaweiDumpDbName,ericssonDumpDbName,nokiaDumpDbName,ericssonGsmDumpDbName)
        ericssonDbName=ericssonDumpDbName
        huaweiDbName=huaweiDumpDbName
        cmDate=huaweiDumpDbName.replace('Huawei_','')
        dataList=geoJsonData['features']
        # dataList=[]
        data_df=pd.DataFrame(columns=['nrSectorName','LteSectorName'])
        if len(dataList)>0:
            data_gdf=gpd.GeoDataFrame.from_features(dataList)
            data_gdf=data_gdf.drop(columns='geometry')
            data_df=pd.DataFrame(data_gdf)
            data_df['nrSectorName']=data_df['SectorName']
            data_df=data_df[['nrSectorName','targetLteSectorNameList']].copy()
            data_df=data_df.assign(LteSectorName=data_df['targetLteSectorNameList']).explode('LteSectorName').reset_index(drop=True)
            data_df.fillna('',inplace=True)
            data_df=data_df[(data_df['nrSectorName']!='')&(data_df['LteSectorName']!='')].copy()
            data_df=data_df[['nrSectorName','LteSectorName']].copy()
            data_df['Key']=data_df['nrSectorName']+'_'+data_df['LteSectorName']
            data_df=data_df.drop_duplicates()
            data_df.reset_index(inplace=True,drop=True)
        finalAnchorPlanList=list(myclient[dbName]['AnchoringRelation'].find({},{'_id':False}))
        if len(finalAnchorPlanList)>0:finalAnchorPlan_df=pd.DataFrame(finalAnchorPlanList)
        else:finalAnchorPlan_df=pd.DataFrame(columns=['nrSectorName','lteSectorNameList'])
        if len(finalAnchorPlan_df)>0:
            finalAnchorPlan_df=finalAnchorPlan_df.assign(LteSectorName=finalAnchorPlan_df['lteSectorNameList'].str.split(',')).explode('LteSectorName').reset_index(drop=True)
            finalAnchorPlan_df.fillna('',inplace=True)
            finalAnchorPlan_df=finalAnchorPlan_df[(finalAnchorPlan_df['nrSectorName']!='')&(finalAnchorPlan_df['LteSectorName']!='')].copy()
            finalAnchorPlan_df=finalAnchorPlan_df[['nrSectorName','LteSectorName']].copy()
            finalAnchorPlan_df['Key']=finalAnchorPlan_df['nrSectorName']+'_'+finalAnchorPlan_df['LteSectorName']
        addition_df=pd.DataFrame(columns=['nrSectorName','LteSectorName'])
        if ((len(data_df)>0)&(len(finalAnchorPlan_df)>0)):
            addition_df=data_df[~(data_df['Key'].isin(list(dict.fromkeys(list(finalAnchorPlan_df['Key'])))))].copy()
            addition_df=addition_df[['nrSectorName','LteSectorName']].copy()
            addition_df=addition_df.drop_duplicates()
            addition_df.reset_index(inplace=True,drop=True)
        delition_df=pd.DataFrame(columns=['nrSectorName','LteSectorName'])
        if ((len(data_df)>0)&(len(finalAnchorPlan_df)>0)):
            finalAnchorPlan_df=finalAnchorPlan_df[(finalAnchorPlan_df['nrSectorName']!='')&(finalAnchorPlan_df['LteSectorName']!='')&(finalAnchorPlan_df['nrSectorName'].isin(list(dict.fromkeys(list(data_df['nrSectorName'])))))].copy()
            delition_df=finalAnchorPlan_df[~(finalAnchorPlan_df['Key'].isin(list(dict.fromkeys(list(data_df['Key'])))))].copy()
            delition_df=delition_df[['nrSectorName','LteSectorName']].copy()
            delition_df=delition_df.drop_duplicates()
            delition_df.reset_index(inplace=True,drop=True)
        addition_df.to_csv('{}/Addition.csv'.format(folderAddress),index=False)
        delition_df.to_csv('{}/Delition.csv'.format(folderAddress),index=False)
        
        addition_df=pd.read_csv('{}/Addition.csv'.format(folderAddress))
        delition_df=pd.read_csv('{}/Delition.csv'.format(folderAddress))
        addition_df=addition_df.reindex(columns=['nrSectorName','LteSectorName'])
        delition_df=delition_df.reindex(columns=['nrSectorName','LteSectorName'])
        addition_df['nrSiteName']=addition_df['nrSectorName'].str[:-1]
        addition_df['lteSiteName']=addition_df['LteSectorName'].str[:-1]
        delition_df['nrSiteName']=delition_df['nrSectorName'].str[:-1]
        delition_df['lteSiteName']=delition_df['LteSectorName'].str[:-1]
        siteNameList=[]
        if not addition_df.empty:siteNameList+=list(dict.fromkeys(addition_df['nrSiteName'].values.tolist()+addition_df['lteSiteName'].values.tolist()))
        if not delition_df.empty:siteNameList+=list(dict.fromkeys(delition_df['nrSiteName'].values.tolist()+delition_df['lteSiteName'].values.tolist()))
        huaweiLteCellMODictList=list(myclient[huaweiDbName]['LTE_CELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'CellName':True,'LocalCellId':True,'DlEarfcn':True,'FddTddInd':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['CellName','LocalCellId','DlEarfcn','FddTddInd'])
        if not huaweiLteCellMO_df.empty:
            huaweiLteCellMO_df=huaweiLteCellMO_df.dropna(subset=['LocalCellId','CellName','DlEarfcn','FddTddInd'])
            huaweiLteCellMO_df=huaweiLteCellMO_df.drop_duplicates()
            huaweiLteCellMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiLteCellMO_df,how='inner',left_on='LteSectorName',right_on=huaweiLteCellMO_df['CellName'].str[0:2]+huaweiLteCellMO_df['CellName'].str[4:9])
        delition_df=delition_df.merge(huaweiLteCellMO_df,how='inner',left_on='LteSectorName',right_on=huaweiLteCellMO_df['CellName'].str[0:2]+huaweiLteCellMO_df['CellName'].str[4:9])
        huaweiNrDuCellMODictList=list(myclient[huaweiDbName]['LTE_NRDUCELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'NrDuCellName':True,'NrDuCellId':True,'FrequencyBand':True,'DlNarfcn':True,'PhysicalCellId':True}))
        if len(huaweiNrDuCellMODictList):huaweiNrDuCellMO_df=pd.DataFrame(huaweiNrDuCellMODictList)
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId'])
        if not huaweiNrDuCellMO_df.empty:
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.dropna(subset=['NrDuCellId','NrDuCellName','FrequencyBand','DlNarfcn','PhysicalCellId'])
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.drop_duplicates()
            huaweiNrDuCellMO_df.reset_index(inplace=True,drop=True)
            huaweiNrDuCellMO_df['dumpNrSectorName']=huaweiNrDuCellMO_df['NrDuCellName'].str[0:2]+huaweiNrDuCellMO_df['NrDuCellName'].str[4:9]
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId','dumpNrSectorName'])
        addition_df=addition_df.merge(huaweiNrDuCellMO_df,how='inner',left_on='nrSectorName',right_on='dumpNrSectorName')
        delition_df=delition_df.merge(huaweiNrDuCellMO_df,how='inner',left_on='nrSectorName',right_on='dumpNrSectorName')
        huaweiNrGNodeBFunctionMODictList=list(myclient[huaweiDbName]['LTE_GNODEBFUNCTION'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'gNodeBFunctionName':True,'gNBId':True}))
        if len(huaweiNrGNodeBFunctionMODictList):huaweiNrGNodeBFunctionMO_df=pd.DataFrame(huaweiNrGNodeBFunctionMODictList)
        else:huaweiNrGNodeBFunctionMO_df=pd.DataFrame(columns=['siteName','gNodeBFunctionName','gNBId'])
        if not huaweiNrGNodeBFunctionMO_df.empty:
            huaweiNrGNodeBFunctionMO_df=huaweiNrGNodeBFunctionMO_df.dropna(subset='gNBId')
            huaweiNrGNodeBFunctionMO_df=huaweiNrGNodeBFunctionMO_df.drop_duplicates()
            huaweiNrGNodeBFunctionMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiNrGNodeBFunctionMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        delition_df=delition_df.merge(huaweiNrGNodeBFunctionMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        huaweiNrGNodeBTrackingAreaMODictList=list(myclient[huaweiDbName]['LTE_GNBTRACKINGAREA'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'Tac':True}))
        if len(huaweiNrGNodeBTrackingAreaMODictList):huaweiNrGNodeBTrackingAreaMO_df=pd.DataFrame(huaweiNrGNodeBTrackingAreaMODictList)
        else:huaweiNrGNodeBTrackingAreaMO_df=pd.DataFrame(columns=['siteName','Tac'])
        if not huaweiNrGNodeBTrackingAreaMO_df.empty:
            huaweiNrGNodeBTrackingAreaMO_df=huaweiNrGNodeBTrackingAreaMO_df.dropna(subset='Tac')
            huaweiNrGNodeBTrackingAreaMO_df=huaweiNrGNodeBTrackingAreaMO_df.drop_duplicates()
            huaweiNrGNodeBTrackingAreaMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiNrGNodeBTrackingAreaMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        delition_df=delition_df.merge(huaweiNrGNodeBTrackingAreaMO_df,how='inner',left_on='nrSiteName',right_on='siteName')
        if not delition_df.empty:
            delition_df['lteSectorName']=delition_df['LteSectorName']
            delition_df['lteCellName']=delition_df['CellName']
            delition_df['command']='RMV NRNRELATIONSHIP:LOCALCELLID='+delition_df['LocalCellId']+',MCC="432",MNC="11",GNODEBID='+delition_df['gNBId']+',CELLID='+delition_df['NrDuCellId']+';'
            delition_df=delition_df[['nrSiteName','nrSectorName','lteSiteName','lteCellName','LteSectorName','command']].copy()
            delition_df=delition_df.drop_duplicates()
            delition_df.reset_index(inplace=True,drop=True)
            if len(list(dict.fromkeys(delition_df['lteSiteName'].values.tolist())))>1:delition_df['command']=delition_df['command']+'{'+delition_df['lteSiteName']+'}'
            delition_df['cmDate']=cmDate
            delition_df=delition_df[['cmDate','nrSectorName','LteSectorName','command']].copy()
            delition_df.to_csv('{}/DelitionCommand.csv'.format(folderAddress),index=False)
        else:
            delition_df=pd.DataFrame(columns=['cmDate','nrSectorName','LteSectorName','command'])
            delition_df.to_csv('{}/DelitionCommand.csv'.format(folderAddress),index=False)
        if not addition_df.empty:
            addition_df['lteSectorName']=addition_df['LteSectorName']
            addition_df['lteCellName']=addition_df['CellName']
            index_df=pd.DataFrame({'lteCellName':sorted(list(dict.fromkeys(list(addition_df['lteCellName']))))})
            command1_df=addition_df.copy()
            command1_df['command']='ADD NRNFREQ:LOCALCELLID='+command1_df['LocalCellId']+',DLARFCN='+command1_df['DlNarfcn']+',ULARFCNCONFIGIND=NOT_CFG,CONNFREQPRIORITY=7,NRFREQRESELPRIORITY=7;'
            command2_df=addition_df.copy()
            command2_df['command']='ADD NRSCGFREQCONFIG:PCCDLEARFCN='+command2_df['DlEarfcn']+',SCGDLARFCN='+command2_df['DlNarfcn']+',SCGDLARFCNPRIORITY=1;'
            command3_df=addition_df.copy()
            command3_df['command']='ADD NREXTERNALCELL:MCC="432",MNC="11",GNODEBID='+command3_df['gNBId']+',CELLID='+command3_df['NrDuCellId']+',DLARFCN='+command3_df['DlNarfcn']+',ULARFCNCONFIGIND=NOT_CFG,PHYCELLID='+command3_df['PhysicalCellId']+',TAC='+command3_df['Tac']+',FREQUENCYBAND='+command3_df['FrequencyBand']+';'
            command4_df=addition_df.copy()
            command4_df['command']='ADD NRNRELATIONSHIP:LOCALCELLID='+command3_df['LocalCellId']+',MCC="432",MNC="11",GNODEBID='+command3_df['gNBId']+',CELLID='+command3_df['NrDuCellId']+';'
            addition_df=pd.concat([command1_df,command2_df,command3_df,command4_df],axis=0)
            addition_df=addition_df[['nrSiteName','nrSectorName','lteSiteName','lteCellName','LteSectorName','command']].copy()
            addition_df=addition_df.drop_duplicates()
            addition_df.reset_index(inplace=True,drop=True)
            addition_df=index_df.merge(addition_df,how='left',on='lteCellName')
            if len(list(dict.fromkeys(addition_df['lteSiteName'].values.tolist())))>1:addition_df['command']=addition_df['command']+'{'+addition_df['lteSiteName']+'}'
            addition_df['cmDate']=cmDate
            addition_df=addition_df[['cmDate','nrSectorName','LteSectorName','command']].copy()
            addition_df.to_csv('{}/AdditionCommand.csv'.format(folderAddress),index=False)
        else:
            addition_df=pd.DataFrame(columns=['cmDate','nrSectorName','LteSectorName','command'])
            addition_df.to_csv('{}/AdditionCommand.csv'.format(folderAddress),index=False)
        
        addition_df=pd.read_csv('{}/Addition.csv'.format(folderAddress))
        delition_df=pd.read_csv('{}/Delition.csv'.format(folderAddress))
        
        ericssonEutranCellFddMODictList=list(myclient[ericssonDbName]['EUTRANCELLFDD'].find({},{'_id':False,'MeContext':True,'MO':True}))
        if len(ericssonEutranCellFddMODictList):ericssonEutranCellFddMO_df=pd.DataFrame(ericssonEutranCellFddMODictList)
        else:ericssonEutranCellFddMO_df=pd.DataFrame(columns=['MeContext','MO'])
        ericssonEutranCellFddMO_df['CellType']='EUtranCellFDD'
        ericssonEutranCellTddMODictList=list(myclient[ericssonDbName]['EUTRANCELLTDD'].find({},{'_id':False,'MeContext':True,'MO':True}))
        if len(ericssonEutranCellTddMODictList):ericssonEutranCellTddMO_df=pd.DataFrame(ericssonEutranCellTddMODictList)
        else:ericssonEutranCellTddMO_df=pd.DataFrame(columns=['MeContext','MO'])
        ericssonEutranCellTddMO_df['CellType']='EUtranCellTDD'
        ericssonEutranCell_df=pd.concat([ericssonEutranCellFddMO_df,ericssonEutranCellTddMO_df],axis=0)
        if not ericssonEutranCell_df.empty:
            ericssonEutranCell_df['LteCellName']=ericssonEutranCell_df['MO'].str.split(',').str[-1].str.split('=').str[-1]
            ericssonEutranCell_df['SectorName']=ericssonEutranCell_df['LteCellName'].str[0:2]+ericssonEutranCell_df['LteCellName'].str[4:9]
            ericssonEutranCell_df=ericssonEutranCell_df.drop_duplicates()
            ericssonEutranCell_df.reset_index(inplace=True,drop=True)
        ericssonENodeBFunctionMODictList=list(myclient[ericssonDbName]['ENODEBFUNCTION'].find({},{'_id':False,'MeContext':True,'eNBId':True}))
        if len(ericssonENodeBFunctionMODictList):ericssonENodeBFunctionMO_df=pd.DataFrame(ericssonENodeBFunctionMODictList)
        else:ericssonENodeBFunctionMO_df=pd.DataFrame(columns=['MeContext','eNBId'])
        ericssonCell_df=ericssonEutranCell_df.merge(ericssonENodeBFunctionMO_df,how='inner',on='MeContext')
        ericssonManagedElementMODictList=list(myclient[ericssonDbName]['MANAGEDELEMENT'].find({},{'_id':False,'MeContext':True,'swVersion':True}))
        if len(ericssonManagedElementMODictList):ericssonManagedElementMO_df=pd.DataFrame(ericssonManagedElementMODictList)
        else:ericssonManagedElementMO_df=pd.DataFrame(columns=['MeContext','swVersion'])
        ericssonCell_df=ericssonEutranCell_df.merge(ericssonManagedElementMO_df,how='inner',on='MeContext')
        addition_df=addition_df.merge(ericssonCell_df,how='inner',left_on='LteSectorName',right_on='SectorName')
        huaweiNrDuCellMODictList=list(myclient[huaweiDbName]['LTE_NRDUCELL'].find({},{'_id':False,'siteName':True,'NrDuCellName':True,'NrDuCellId':True,'FrequencyBand':True,'DlNarfcn':True,'PhysicalCellId':True}))
        if len(huaweiNrDuCellMODictList):huaweiNrDuCellMO_df=pd.DataFrame(huaweiNrDuCellMODictList)
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['siteName','NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId'])
        if not huaweiNrDuCellMO_df.empty:
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.dropna(subset=['siteName','NrDuCellId','NrDuCellName','FrequencyBand','DlNarfcn','PhysicalCellId'])
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.drop_duplicates()
            huaweiNrDuCellMO_df.reset_index(inplace=True,drop=True)
            huaweiNrDuCellMO_df['dumpNrSectorName']=huaweiNrDuCellMO_df['NrDuCellName'].str[0:2]+huaweiNrDuCellMO_df['NrDuCellName'].str[4:9]
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['siteName','NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId','dumpNrSectorName'])
        huaweiNrGNodeBFunctionMODictList=list(myclient[huaweiDbName]['LTE_GNODEBFUNCTION'].find({},{'_id':False,'siteName':True,'gNodeBFunctionName':True,'gNBId':True}))
        if len(huaweiNrGNodeBFunctionMODictList):huaweiNrGNodeBFunctionMO_df=pd.DataFrame(huaweiNrGNodeBFunctionMODictList)
        else:huaweiNrGNodeBFunctionMO_df=pd.DataFrame(columns=['siteName','gNodeBFunctionName','gNBId'])
        if not huaweiNrGNodeBFunctionMO_df.empty:
            huaweiNrGNodeBFunctionMO_df=huaweiNrGNodeBFunctionMO_df.dropna(subset='gNBId')
            huaweiNrGNodeBFunctionMO_df=huaweiNrGNodeBFunctionMO_df.drop_duplicates()
            huaweiNrGNodeBFunctionMO_df.reset_index(inplace=True,drop=True)
        addition_df=addition_df.merge(huaweiNrDuCellMO_df,how='inner',left_on='nrSectorName',right_on='dumpNrSectorName')
        addition_df=addition_df.merge(huaweiNrGNodeBFunctionMO_df,how='inner',on='siteName')
        baseBandList=list(dict.fromkeys(addition_df['MeContext'].values.tolist()))
        for item in baseBandList:
            temp_df=addition_df[addition_df['MeContext']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(inplace=True,drop=True)
            siteCode=temp_df.loc[0,'gNBId']
            siteCode=siteCode[-4:]
            # print(item)
            baseBandSwVersion=temp_df.loc[0,'swVersion']
            nrDlNarfcn=temp_df.loc[0,'DlNarfcn']
            initTxt='confb+\ns+\n//Read eNodeBid\nget ENodeBFunction=1 eNBId > $eNodeBid \n$eNodeBid = `! echo $nodename |tail -c 5`\nget 0 ^managedElementId > $ManagedElement\n//Command to get IP to add on Huawei side\nget Router=S1CP,InterfaceIPv4=TN_A_S1CP,AddressIPv4=1       usedAddress\n//Before X2 addition on Huawei and Ericsson side\nset . endcX2IpAddrViaS1Active 1\nset . sctpEndcX2Ref SctpEndpoint=S1CP\n//Basic intelligent connectivity\nset CXC4012218 featurestate 1\n//ENDC triggered HO during setup \nset CXC4012381 featurestate 1 \n//ENDC triggered HO during connected mode mobility\nset CXC4012504 featurestate 1 \n//Once X2 is UP and externalGUtranCells are created by X2, run below commands\nSET . primaryUpperLayerInd 0\n\n\n'
            commandTemp_df=temp_df.copy()
            if baseBandSwVersion=='23.Q4':commandTemp_df['command']='CR ManagedElement=$ManagedElement,ENodeBFunction=1,'+commandTemp_df['CellType']+'='+commandTemp_df['LteCellName']+',GUtranFreqRelation='+commandTemp_df['DlNarfcn']+'-30\nManagedElement=$ManagedElement,ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency='+commandTemp_df['DlNarfcn']+'-30\n'
            else:commandTemp_df['command']='CR ManagedElement=$ManagedElement,ENodeBFunction=1,'+commandTemp_df['CellType']+'='+commandTemp_df['LteCellName']+',GUtranFreqRelation='+commandTemp_df['DlNarfcn']+'-30-20-0-1\nManagedElement=$ManagedElement,ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency='+commandTemp_df['DlNarfcn']+'-30-20-0-1\n'
            initTxt+=''.join(commandTemp_df['command'].astype(str))
            if baseBandSwVersion=='23.Q4':initTxt+='SET ,GUtranFreqRelation={}-30 endcB1MeasPriority 7\n'.format(nrDlNarfcn)
            else:initTxt+='SET ,GUtranFreqRelation={}-30-20-0-1 endcB1MeasPriority 7\n'.format(nrDlNarfcn)
            commandTemp_df=temp_df.copy()
            if baseBandSwVersion=='23.Q4':commandTemp_df['command']='CR ManagedElement=THDL$eNodeBid,ENodeBFunction=1,'+commandTemp_df['CellType']+'='+commandTemp_df['LteCellName']+',GUtranFreqRelation='+commandTemp_df['DlNarfcn']+'-30,GUtranCellRelation=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\nManagedElement=THDL$eNodeBid,ENodeBFunction=1,GUtraNetwork=1,ExternalGNodeBFunction=TH1N'+commandTemp_df['gNBId'].str[-4:]+',ExternalGUtranCell=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\n'
            else:commandTemp_df['command']='CR ManagedElement=THDL$eNodeBid,ENodeBFunction=1,'+commandTemp_df['CellType']+'='+commandTemp_df['LteCellName']+',GUtranFreqRelation='+commandTemp_df['DlNarfcn']+'-30-20-0-1,GUtranCellRelation=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\nManagedElement=THDL$eNodeBid,ENodeBFunction=1,GUtraNetwork=1,ExternalGNodeBFunction=TH1N'+commandTemp_df['gNBId'].str[-4:]+',ExternalGUtranCell=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\n'
            # if baseBandSwVersion=='23.Q4':commandTemp_df['command']='CR ManagedElement=THDL$eNodeBid,ENodeBFunction=1,'+commandTemp_df['CellType']+'='+commandTemp_df['LteCellName']+',GUtranFreqRelation='+commandTemp_df['DlNarfcn']+'-30,GUtranCellRelation=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\nManagedElement=THDL$eNodeBid,ENodeBFunction=1,GUtraNetwork=1,ExternalGNodeBFunction=TH1N'+siteCode+',ExternalGUtranCell=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\n'
            # else:commandTemp_df['command']='CR ManagedElement=THDL$eNodeBid,ENodeBFunction=1,'+commandTemp_df['CellType']+'='+commandTemp_df['LteCellName']+',GUtranFreqRelation='+commandTemp_df['DlNarfcn']+'-30-20-0-1,GUtranCellRelation=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\nManagedElement=THDL$eNodeBid,ENodeBFunction=1,GUtraNetwork=1,ExternalGNodeBFunction=TH1N'+siteCode+',ExternalGUtranCell=43211-0000000000'+commandTemp_df['gNBId']+'-'+commandTemp_df['NrDuCellId']+'\n'
            initTxt+=''.join(commandTemp_df['command'].astype(str))
            initTxt+='\n\nSET ,EUtranFreqRelation=1500 endcHoFreqPriority 6\nSET ,EUtranFreqRelation=1329 endcHoFreqPriority 6\nSET ,EUtranFreqRelation=450 endcHoFreqPriority 5\nSET ,EUtranFreqRelation=500 endcHoFreqPriority 5\nSET ,EUtranFreqRelation=3300 endcHoFreqPriority 5\nSET ,EUtranFreqRelation=3102 endcHoFreqPriority 5\nSET ,EUtranFreqRelation=38750 endcHoFreqPriority 4\nSET ,EUtranFreqRelation=38950 endcHoFreqPriority 4\nSET ,EUtranFreqRelation=39525 endcHoFreqPriority 4\nset ^enodebfunction inhibitEndcFr2Volte true\nset ^enodebfunction endcSplitAllowedMoVoice false\nset ENodeBFunction=1 endcDataUsageReportEnabled true\nset ^eutrancell.dd endcAllowedPlmnList mcc=432,mnc=11,mnclength=2\ncr ENodeBFunction=1,EndcProfile=1\nSET EndcProfile=1 meNbS1TermReqArpLev 0\nSET EndcProfile=1 splitNotAllowedUeArpLev 0\ncr eNodeBfunction=1,endcUserProfile=qci1\nset ENodeBFunction=1,EndcUserProfile=qci1 endcAllowedOverride false\ncr eNodebFunction=1,subscriberGroupProfile=qci1\nset SubscriberGroupProfile=qci1 bearerTriggerList qci=1\nsetm SubscriberGroupProfile=qci1 profilePriority 10 dlHarqBlerTarget 5\nset SubscriberGroupProfile=qci1 endcUserProfileRef endcUserProfile=qci1\nset rcs=1 tInactivityTimer 4\nset ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci9 endcProfileRef EndcProfile=1\nset ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci1 endcProfileRef EndcProfile=1\nset ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci5 endcProfileRef EndcProfile=1\nsetm EutranCell.dd=TH.*,UemeasControl=1,ReportConfigB1GUtra=1 b1ThresholdRsrp -115 hysteresisB1 2 timeToTriggerB1 40\nset . extgutrancellref\nset ExternalGNodeBFunction=TH1N'+siteCode+',ExternalGUtranCell=43211-.* isRemoveAllowed false\n//Should be set after X2 addition\nSET ANRFUNCTIONNR ANRSTATENR 0'
            # print(folderAddress)
            # print('{}/EricssonCommandFiles'.format(folderAddress))
            os.makedirs('{}/EricssonCommandFiles'.format(folderAddress),exist_ok=True)
            with open('{}/EricssonCommandFiles/{}.txt'.format(folderAddress,item),'w',encoding='UTF-8') as file:file.write(initTxt)
        with zipfile.ZipFile('Export/CM/Huawei/NrAnchoring/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError','OperationError')
def masterData(tec:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        masterDate,masterCollectionName='',''
        dbList=myclient['TH_MasterDB'].list_collection_names()
        dbList.sort()
        if tec in ['5G']:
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
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CellName'])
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
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CellName'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            master_df.reset_index(inplace=True,drop=True)
        elif tec in ['4G']:
            masterDate,masterCollectionName='',''
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('HuaweiLteMasterDB'):
                    if masterDate=='':
                        try:masterDate=int(str(item)[-8:])
                        except:continue
                    else:
                        try:
                            if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                        except:continue
            masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CellName'])
            masterDate,masterCollectionName='',''
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('EricssonLteMasterDB'):
                    if masterDate=='':
                        try:masterDate=int(str(item)[-8:])
                        except:continue
                    else:
                        try:
                            if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                        except:continue
            masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CellName'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            master_df.reset_index(inplace=True,drop=True)
        else:master_df=pd.DataFrame(['CellName'])
        return(200,master_df)
    except:return(500,pd.DataFrame(['CellName']))
# print(masterData('5G'))
# print(masterData('4G'))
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
@offload
def nrAnchoring(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteNameList=[str(element).upper() for element in reqBody['SiteName']]
        dbName='TH_Planning'
        aras_df=arasDbRead()
        lteCell_df:pd.DataFrame=masterData('4G')[1]
        lteCell_df=lteCell_df[lteCell_df['CellName'].str.startswith('TH',na=False)].copy()
        lteCell_df=lteCell_df.drop_duplicates()
        lteCell_df.reset_index(inplace=True,drop=True)
        lteCell_df['SectorName']=lteCell_df['CellName'].str[0:2]+lteCell_df['CellName'].str[4:9]
        lteCell_df=pd.merge(lteCell_df,aras_df,how='inner',on='SectorName')
        lteCell_df=lteCell_df.drop_duplicates()
        lteCell_df.reset_index(inplace=True,drop=True)
        if not lteCell_df.empty:
            lteCell_df['color']="#00ffff"
            lteCell_df.rename(columns={'LONGITUDE':'Longitude','LATITUDE':'Latitude','AZIMUTH':'Azimuth','SectorName':'LteSector'},inplace=True)
            lteCell_df=lteCell_df[['LteSector','Longitude','Latitude','Azimuth','color']].copy()
            lteCell_df=lteCell_df.drop_duplicates(subset=['Longitude','Latitude','Azimuth'],keep='first')
            lteCell_df.reset_index(inplace=True,drop=True)
            featuresDictList=[]
            for item in lteCell_df.to_dict(orient='records'):
                endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=60)
                featuresDictList.append({'type':'Feature','properties':{'SectorName':item['LteSector'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]]},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['LteSector'],3,item['Latitude'],item['Longitude'],item['Azimuth'])}})
            lteDataGeoJson={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Lte','requestID':requestID,'features':featuresDictList}
        
        nrCell_df:pd.DataFrame=masterData('5G')[1]
        nrCell_df=nrCell_df[nrCell_df['CellName'].str.startswith('TH',na=False)].copy()
        nrCell_df=nrCell_df.drop_duplicates()
        nrCell_df.reset_index(inplace=True,drop=True)
        nrCell_df['SectorName']=nrCell_df['CellName'].str[0:2]+nrCell_df['CellName'].str[4:9]
        nrCell_df=pd.merge(nrCell_df,aras_df,how='inner',on='SectorName')
        nrCell_df=nrCell_df.drop_duplicates()
        nrCell_df.reset_index(inplace=True,drop=True)
        if not nrCell_df.empty:
            if 'ALL' in siteNameList:finalAnchorPlanList=list(myclient[dbName]['AnchoringRelation'].find({},{'_id':False}))
            else:finalAnchorPlanList=list(myclient[dbName]['AnchoringRelation'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False}))
            if len(finalAnchorPlanList)>0:finalAnchorPlan_df=pd.DataFrame(finalAnchorPlanList)
            else:finalAnchorPlan_df=pd.DataFrame(columns=['nrSectorName','lteSectorNameList'])
            nrCell_df['color']="#ffff00"
            nrCell_df.rename(columns={'LONGITUDE':'Longitude','LATITUDE':'Latitude','AZIMUTH':'Azimuth','SectorName':'nrSector'},inplace=True)
            nrCell_df=nrCell_df[['nrSector','Longitude','Latitude','Azimuth','color']].copy()
            nrCell_df=nrCell_df.drop_duplicates(subset=['Longitude','Latitude','Azimuth'],keep='first')
            nrCell_df=nrCell_df.sort_values('nrSector')
            nrCell_df.reset_index(inplace=True,drop=True)
            featuresDictList=[]
            for item in nrCell_df.to_dict(orient='records'):
                endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
                lteAnchoringSector=finalAnchorPlan_df.loc[finalAnchorPlan_df['nrSectorName']==str(item['nrSector']),'lteSectorNameList'].values
                lteAnchoringSectorList=[]
                for element in lteAnchoringSector:
                    lteSectorList=str(element).split(',')
                    lteAnchoringSectorList.extend(lteSectorList)
                featuresDictList.append({'type':'Feature','properties':{'SectorName':item['nrSector'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]],'targetLteSectorNameList':lteAnchoringSectorList},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['nrSector'],5,item['Latitude'],item['Longitude'],item['Azimuth'])}})
            nrDataGeoJson={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Nr','requestID':requestID,'features':featuresDictList}
        
        finalJsonDict={'Lte':lteDataGeoJson,'Nr':nrDataGeoJson}
        finalJsonDataDict={'Export.json':finalJsonDict}
        with open('{}/Export.json'.format(folderAddress),'w',encoding='utf-8') as outfile:json.dump(finalJsonDict,outfile,indent=4)
        with zipfile.ZipFile('Export/CM/Huawei/NrAnchoring/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK','zipBuffer')
    # except:return('ValueError','OperationError')
# nrAnchoring('D:/Backend/Backend_V1.1/Export/CM/Huawei/NrAnchoring/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':['all']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b')

# startTime=time.time()
# reqBody={'dataList':[{'nrSectorName':'TH0004A','targetLteSectorNameList':['TH0004A','TH0004B','TH0004C']},{'nrSectorName':'TH0004B','targetLteSectorNameList':[]}]}
# print(nrAnchoringFileExport('Export/NrAnchoring/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://localhost:27017/',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-start_time)
def nrAnchoringRelationSetToDatabase(mongoDbDataBaseUrl:str,provinceName:str):
    myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
    dbName=dbNameExport(provinceName)
    nrCell_df=pd.read_csv('C:/Users/ghasem.yari/Desktop/nrSectorName.csv')
    lteCell_df=pd.read_csv('C:/Users/ghasem.yari/Desktop/lteCell.csv')
    lteCell_df['siteName']=lteCell_df['Sector'].str[:-1]
    finalCoRelation_df=pd.DataFrame()
    for item in list(dict.fromkeys(lteCell_df['siteName'].values.tolist())):
        sectorList=lteCell_df.loc[lteCell_df['siteName']==str(item),'Sector'].copy()
        temp_df=pd.DataFrame({'sector':sectorList})
        temp_df=temp_df.drop_duplicates()
        temp_df.reset_index(inplace=True,drop=True)
        tempCross_df=temp_df[['sector']].merge(temp_df[['sector']],how='cross',suffixes=('_left','_right'))
        # tempCross_df=tempCross_df[tempCross_df['sector_left']!=tempCross_df['sector_right']].copy()
        tempCross_df=tempCross_df.drop_duplicates()
        tempCross_df.reset_index(inplace=True,drop=True)
        finalCoRelation_df=pd.concat([finalCoRelation_df,tempCross_df],axis=0)
    finalCoRelation_df=finalCoRelation_df.drop_duplicates()
    finalCoRelation_df.reset_index(inplace=True,drop=True)
    finalCoRelation_df.rename(columns={'sector_left':'sourceSectorName','sector_right':'targetSectorName'},inplace=True)
    finalAnchorPlan_df=pd.read_csv('C:/Users/ghasem.yari/Desktop/FinalAnchorPlan.csv')
    finalAnchorPlan_df=pd.concat([finalCoRelation_df,finalAnchorPlan_df],axis=0)
    finalAnchorPlan_df=finalAnchorPlan_df.drop_duplicates()
    finalAnchorPlan_df.reset_index(inplace=True,drop=True)
    finalAnchorPlan_df['targetSectorName']=finalAnchorPlan_df.groupby('sourceSectorName')['targetSectorName'].transform(lambda x: ','.join(sorted(set(filter(lambda v: v.startswith('TH'),x)))))
    finalAnchorPlan_df=finalAnchorPlan_df.loc[finalAnchorPlan_df['sourceSectorName'].isin(list(nrCell_df['Sector'])),['sourceSectorName','targetSectorName']].copy()
    finalAnchorPlan_df=finalAnchorPlan_df.drop_duplicates()
    finalAnchorPlan_df.reset_index(inplace=True,drop=True)
    finalAnchorPlan_df.rename(columns={'sourceSectorName':'nrSectorName','targetSectorName':'lteSectorNameList'},inplace=True)
    finalAnchorPlan_df['nrSiteName']=finalAnchorPlan_df['nrSectorName'].str[:-1]
    myclient[dbName]['AnchoringRelation'].insert_many(finalAnchorPlan_df.to_dict(orient='records'))
    print(finalAnchorPlan_df)
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th2634','all']}
# print(nrAnchoringRelationSetToDatabase('mongodb://localhost:27017/','Tehran'))
# print(time.time()-start_time)





def test():
    mongoDbDataBaseUrl='mongodb://localhost:27017/'
    if True:
        addition_df=pd.read_csv('Addition.csv')
        delition_df=pd.read_csv('Delition.csv')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName='Tehran'
        dbName=dbNameExport(provinceName)
        dbNameList=myclient.list_database_names()
        cmDate,dumpDbName='',''
        for item in dbNameList:
            if (item[:11]=='Ericsson_20'):
                if cmDate=='':
                    try:cmDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>cmDate:cmDate=int(str(item)[-8:])
                    except:continue
        ericssonDumpDbName='Ericsson_20{}'.format(cmDate)
        addition_df=addition_df.reindex(columns=['nrSectorName','LteSectorName'])
        delition_df=delition_df.reindex(columns=['nrSectorName','LteSectorName'])
        addition_df['nrSiteName']=addition_df['nrSectorName'].str[:-1]
        addition_df['lteSiteName']=addition_df['LteSectorName'].str[:-1]
        delition_df['nrSiteName']=delition_df['nrSectorName'].str[:-1]
        delition_df['lteSiteName']=delition_df['LteSectorName'].str[:-1]
        siteNameList=[]
        if not addition_df.empty:siteNameList+=list(dict.fromkeys(addition_df['nrSiteName'].values.tolist()+addition_df['lteSiteName'].values.tolist()))
        if not delition_df.empty:siteNameList+=list(dict.fromkeys(delition_df['nrSiteName'].values.tolist()+delition_df['lteSiteName'].values.tolist()))
        huaweiNrDuCellMODictList=list(myclient[dumpDbName]['LTE_NRDUCELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'NrDuCellName':True,'NrDuCellId':True,'FrequencyBand':True,'DlNarfcn':True,'PhysicalCellId':True}))
        if len(huaweiNrDuCellMODictList):huaweiNrDuCellMO_df=pd.DataFrame(huaweiNrDuCellMODictList)
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId'])
        if not huaweiNrDuCellMO_df.empty:
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.dropna(subset=['NrDuCellId','NrDuCellName','FrequencyBand','DlNarfcn','PhysicalCellId'])
            huaweiNrDuCellMO_df=huaweiNrDuCellMO_df.drop_duplicates()
            huaweiNrDuCellMO_df.reset_index(inplace=True,drop=True)
            huaweiNrDuCellMO_df['dumpNrSectorName']=huaweiNrDuCellMO_df['NrDuCellName'].str[0:2]+huaweiNrDuCellMO_df['NrDuCellName'].str[4:9]
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['NrDuCellName','NrDuCellId','FrequencyBand','DlNarfcn','PhysicalCellId','dumpNrSectorName'])
        print(addition_df)


# test()
# mongoDbDataBaseUrl='mongodb://localhost:27017/'
# myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
# finalAnchorPlanList=list(myclient['TH_Planning']['AnchoringRelation'].find({},{'_id':False}))
# if len(finalAnchorPlanList)>0:finalAnchorPlan_df=pd.DataFrame(finalAnchorPlanList)
# else:finalAnchorPlan_df=pd.DataFrame(columns=['nrSectorName','lteSectorNameList'])
# if len(finalAnchorPlan_df)>0:
#     finalAnchorPlan_df=finalAnchorPlan_df.assign(LteSectorName=finalAnchorPlan_df['lteSectorNameList'].str.split(',')).explode('LteSectorName').reset_index(drop=True)
#     finalAnchorPlan_df.fillna('',inplace=True)
#     finalAnchorPlan_df=finalAnchorPlan_df[(finalAnchorPlan_df['nrSectorName']!='')&(finalAnchorPlan_df['LteSectorName']!='')].copy()
#     finalAnchorPlan_df=finalAnchorPlan_df[['nrSectorName','LteSectorName']].copy()
# print(finalAnchorPlan_df)
# finalAnchorPlan_df.to_csv('Export.csv',index=False)


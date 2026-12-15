from app.utils.workers import offload
import math,os,time,pymongo,zipfile,json,io
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
import geopandas as gpd
from itertools import combinations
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
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')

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
@offload
def nrToNrRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        dbName='{}_Planning'.format(provinceKey)
        siteNameList=[str(element).upper() for element in reqBody['SiteName']]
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
            nrCell_df['color']="#ffff00"
            nrCell_df['nrSector']=nrCell_df['CellName'].str[0:2]+nrCell_df['CellName'].str[4:9]
            nrCell_df=nrCell_df[['nrSector','Longitude','Latitude','Azimuth','color']].copy()
            nrCell_df=nrCell_df.drop_duplicates(subset=['Longitude','Latitude','Azimuth'],keep='first')
            nrCell_df=nrCell_df.sort_values('nrSector')
            nrCell_df.reset_index(inplace=True,drop=True)
            if 'ALL' in siteNameList:nrToNrRelationDictList=list(myclient[dbName]['AnchoringRelation'].find({},{'_id':False}))
            else:nrToNrRelationDictList=list(myclient[dbName]['AnchoringRelation'].find({'nrSiteName':{'$in':siteNameList}},{'_id':False}))
            if len(nrToNrRelationDictList)>0:anchoringRelation_df=pd.DataFrame(nrToNrRelationDictList)
            else:anchoringRelation_df=pd.DataFrame(columns=['nrSectorName','lteSectorNameList'])
            if not anchoringRelation_df.empty:
                anchoringRelation_df['lteSectorNameList']=anchoringRelation_df['lteSectorNameList'].str.split(',')
                anchoringRelation_df=anchoringRelation_df.explode('lteSectorNameList').reset_index(drop=True).rename(columns={'lteSectorNameList':'lteSectorName'})
                anchoringRelation_df=anchoringRelation_df[['lteSectorName','nrSectorName']]
                lteToNrs=anchoringRelation_df.groupby('lteSectorName')['nrSectorName'].apply(set).to_dict()
                pairList1,pairList2=set(),set()
                for nrSet in lteToNrs.values():
                    if len(nrSet)>1:
                        for a,b in combinations(sorted(nrSet),2):
                            pairList1.add((a,b))
                            pairList2.add((b,a))
                result_df=pd.concat([pd.DataFrame(pairList1,columns=['Source','Target']),pd.DataFrame(pairList2,columns=['Source','Target'])]).drop_duplicates().reset_index(drop=True)
                # result_df.to_csv('NrToNrRelation0.csv',index=False,encoding='utf-8-sig')
                result_df['TargetList']=result_df.groupby('Source')['Target'].transform(lambda x: ','.join(sorted(set(filter(lambda v: v.startswith(provinceKey),x)))))
                result_df=result_df[['Source','TargetList']].copy()
                result_df=result_df.drop_duplicates()
                result_df.reset_index(inplace=True,drop=True)
                finalResult_df=nrCell_df.merge(result_df,how='left',left_on='nrSector',right_on='Source')
                # finalResult_df.to_csv('NrToNrRelation.csv',index=False,encoding='utf-8-sig')
                # finalResult_df.to_csv('NrToNrRelation.csv',index=False,encoding='utf-8-sig')
                featuresDictList=[]
                for item in finalResult_df.to_dict(orient='records'):
                    endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
                    nrRelationSectorList=str(item['TargetList']).split(',')
                    if len(nrRelationSectorList)==0:
                        print('lllllllll')
                    featuresDictList.append({'type':'Feature','properties':{'SectorName':item['nrSector'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]],'relationSectorNameList':nrRelationSectorList},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['nrSector'],3,item['Latitude'],item['Longitude'],item['Azimuth'])}})
                nrDataGeoJson={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Nr','requestID':requestID,'features':featuresDictList}
        finalJsonDict=nrDataGeoJson
        with open('{}/{}.json'.format(folderAddress,requestID),'w',encoding='utf-8') as outfile:json.dump(nrDataGeoJson,outfile,indent=4)
        with zipfile.ZipFile('Export/NrToNrRelation/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK','zipBuffer')
    # except:return('ValueError','OperationError')

# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['all']}
# print(nrToNrRelation('Export/NrToNrRelation/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-start_time)
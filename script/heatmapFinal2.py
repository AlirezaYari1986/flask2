import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
from datetime import datetime,timezone
import pandas as pd
import numpy as np
from shapely.geometry import Polygon
import geopandas as gpd
from scipy.spatial import KDTree
from scipy.sparse import csc_matrix,save_npz,load_npz
from decimal import Decimal
from urllib.parse import quote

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
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')
def polygonPoint(SiteName:str,Latitude:float,Longitude:float,Azimuth:float):
    earthRadius=6371000
    coordinatesList=[]
    returnList=[]
    macroSectorSize,microSectorSize,ibsSectorSize,subwaySectorSize=100,75,50,50
    Longitude,Latitude,Azimuth=float(Longitude),float(Latitude),float(Azimuth)
    if ((SiteName[2]=='0')|(SiteName[2]=='1')|(SiteName[2]=='2')|(SiteName[2]=='3')):
        sectorSize,az=macroSectorSize,Azimuth+20
        coordinatesList.append([Longitude,Latitude])
        for q in range(1,6,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(coordinatesList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)
            coordinatesList.append([long,lat])
        coordinatesList.append([Longitude,Latitude])
    elif (SiteName[2]=='4')|(SiteName[2]=='7')|(SiteName[2]=='8')|(SiteName[2]=='9'):
        sectorSize,az=microSectorSize,Azimuth+20
        coordinatesList.append([Longitude,Latitude])
        for q in range(1,6,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(coordinatesList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)
            coordinatesList.append([long,lat]) 
        coordinatesList.append([Longitude,Latitude])                         
    elif (str(SiteName)[2]=='5'):
        sectorSize,az=ibsSectorSize,Azimuth
        for q in range(0,37,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(lat*math.pi/180)))*math.sin(math.pi*(az-(10*(q)))/180)
            coordinatesList.append([long,lat])
    elif (str(SiteName)[2]=='6'):
        sectorSize,az=subwaySectorSize,Azimuth
        for q in range(0,3,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(120*(q)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(lat*math.pi/180)))*math.sin(math.pi*(az-(120*(q)))/180)
            coordinatesList.append([long,lat])
        coordinatesList.append(coordinatesList[0]) 
    returnList.append(coordinatesList)
    return(returnList)
ANGULAR_DISTANCE=50 *1.E-3
SPHERE_RADIUS=6371
ONE_KM=1/111194.9 *1.E3
PIXEL_SIZE=1.5E-3
SEARCH_AREA=1.5
def calculate_bounds(newLat,newLon,search_area):
    bounds=[]
    for i,value in enumerate([newLat.min(),newLat.max(),newLon.min(),newLon.max()]):
        if i % 2 == 0:
            bounds.append(value-ONE_KM *search_area)
        else:
            bounds.append(value+ONE_KM *search_area)
    return bounds
def create_grid(newLat,newLon):
    Yleft,Yright,Xleft,Xright=calculate_bounds(newLat,newLon,SEARCH_AREA)
    xi,yi=np.meshgrid(np.arange(Xleft,Xright,PIXEL_SIZE),np.arange(Yleft,Yright,PIXEL_SIZE))
    return xi.reshape(-1),yi.reshape(-1)
def arasDbRead(mongoDbDataBaseUrl:str,provinceName:str):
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
        # arasCollectionName='TehranArasData_20251222'
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        # arasData_df=pd.DataFrame(list(myclient['ArasData']['ArasRawData'].find({},{'_id':False})))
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
        arasSectorData_df=arasSectorData_df[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        arasSectorData_df.fillna('',inplace=True)
        arasSectorData_df=arasSectorData_df[(arasSectorData_df['LONGITUDE']!='')&(arasSectorData_df['LATITUDE']!='')&(arasSectorData_df['AZIMUTH']!='')].copy()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        # arasSectorData_df.to_csv('aras.csv',index=False,encoding='utf-8-sig')
        return(arasSectorData_df)
    except:return(pd.DataFrame())

def reciveData(kpiName:str,aggType:str,provincekey:str,startDate:str,endDate:str,startTime:str,endTime:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        kpiName=quote(kpiName)
        # print(kpiName,aggType,provincekey,startDate,endDate,startTime,endTime)
        apiUser,apiPass='a.azari','23we45ty'
        url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(kpiName,aggType,provincekey,startDate,endDate,startTime,endTime)
        res=requests.get(url,auth=(apiUser,apiPass),verify=False)
        if res.status_code==200:return {'resStatusCode':res.status_code,'dataList':json.loads(res.content)}
        else:return {'resStatusCode':res.status_code,'dataList':[]}
    except:return {'resStatusCode':500,'dataList':[]}

# def CellLevellLteHeatmap(folderPath:str,dataFilter:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
def cellLevelHourlyKpiProccess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provinceName.title()!='Tehran':return('NoData')
        if (bandName=='G900'):bandKey,tecKey='1G','2G'
        elif (bandName=='G1800'):bandKey,tecKey='2G','2G'
        elif (bandName=='U900'):bandKey,tecKey='2U','3G'
        elif (bandName=='U2100'):bandKey,tecKey='1U','3G'
        elif (bandName=='L2600'):bandKey,tecKey='1L','4G'
        elif (bandName=='L1800'):bandKey,tecKey='2L','4G'
        elif (bandName=='L2100'):bandKey,tecKey='3L','4G'
        elif (bandName=='L2300'):bandKey,tecKey='5L','4G'
        elif (bandName=='N3500'):bandKey,tecKey='1N','5G'
        else:bandKey,tecKey='',''
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}-{}-{}'.format(kpiName,bandKey,','.join(carrierList),kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        # *******************************
        kpiQuery=reciveData(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
        if kpiQuery['resStatusCode']==200:kpiData_df=pd.DataFrame(kpiQuery['dataList'])
        # kpiData_df['NE_NAME']=kpiData_df['ne_name']
        # kpiData_df['VALUE']=kpiData_df['value']
        kpiData_df=kpiData_df[kpiData_df['KPI_NAME']==kpiName].copy()
        kpiData_df:pd.DataFrame=kpiData_df[['NE_NAME','VALUE']]
        # print(kpiData_df)
        if kpiData_df.empty:return('NoData')
        kpiData_df['KPI_NAME']=kpiName
        kpiData_df.fillna('',inplace=True)
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        
        # print(kpiData_df)
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='TransmitterName',right_on='SectorName')
        # print(bandKey)
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        if bandKey in ['1G','2G']:kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4')|(kpiData_df['Site'].str[2]=='9'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        else:kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4')|(kpiData_df['Site'].str[2]=='9'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)&((kpiData_df['NE_NAME'].str[-1]).isin(carrierList))&(kpiData_df['NE_NAME'].str[2:4]==bandKey)].copy()
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        # kpiData_df.to_csv('xxxxxxxxxxxxxxxxxx.csv')
        if kpiData_df.empty:return('NoData')
        # heatmap Create
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegendsFinal'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # print(kpiData_df)
        if len(heatmapLegendsList)==0:return('NoData')
        heatmapLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        heatmapLayerColorList=heatmapLegendsList[0]['colorList']
        kpiType=heatmapLegendsList[0]['direction']
        initLat=np.deg2rad(kpiData_df['LATITUDE'])
        initLon=np.deg2rad(kpiData_df['LONGITUDE'])
        azimuth=np.deg2rad(kpiData_df['AZIMUTH'].astype(float).astype(int))
        kpi=kpiData_df['VALUE'].astype(float)
        newLat=np.rad2deg(np.arcsin(np.sin(initLat)*np.cos(ANGULAR_DISTANCE/SPHERE_RADIUS)+np.cos(initLat)*np.sin(ANGULAR_DISTANCE/SPHERE_RADIUS)*np.cos(azimuth)))
        newLon=np.rad2deg(initLon+np.arctan((np.sin(azimuth)*np.sin(ANGULAR_DISTANCE/SPHERE_RADIUS)*np.cos(initLat))/(np.cos(ANGULAR_DISTANCE/SPHERE_RADIUS)- np.sin(initLat)*np.sin(np.deg2rad(newLat)))))
        xi,yi=create_grid(newLat,newLon)
        KD_Tree_Grid=KDTree(np.vstack((xi,yi)).T)
        KD_Tree_Ant=KDTree(np.vstack((newLon,newLat)).T)
        distance=ONE_KM *SEARCH_AREA
        Distance_Matrix=KD_Tree_Grid.sparse_distance_matrix(KD_Tree_Ant,distance)
        Distance_Boolean=Distance_Matrix.astype(np.bool8)
        row,column=Distance_Boolean.nonzero()
        clip_distance=distance-PIXEL_SIZE
        Index_clip=KD_Tree_Grid.sparse_distance_matrix(KD_Tree_Ant,clip_distance).sum(axis=1).flatten().astype(np.bool_).A[0]
        Sparce_First =csc_matrix((kpi[column]/Distance_Matrix.power(2)[Distance_Boolean].A[0],(row,column)),shape=Distance_Matrix.shape).sum(axis=1).flatten()
        Sparce_Second=csc_matrix((1/Distance_Matrix.power(2)[Distance_Boolean].A[0],(row,column)),shape=Distance_Matrix.shape).sum(axis=1).flatten()
        iResults=(Sparce_First/Sparce_Second)
        Results=iResults.A[0][Index_clip]
        featuresList=[]
        for val,lon,lat in zip(Results,xi[Index_clip],yi[Index_clip]):featuresList.append({'type':'Feature','properties':{'pointValue':float(val)},'geometry':{'type':'Point','coordinates':[float(lon),float(lat)]}})
        if len(featuresList)<1:return('NoData')
        geoJsonData_gdf=gpd.GeoDataFrame.from_features(featuresList)
        if kpiType=='N':
            for i in range(0,len(heatmapLayerColorList),1):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(heatmapLayerColorList),1):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']>heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']<=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileId
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False,indent=4)
        # KML Create
        kmlLegendsList=list(myclient['KPILegends']['KMLLegendsFinal'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','NE_NAME','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        huaweiHWData_df=pd.DataFrame(list(myclient['{}_OPT'.format(provincekey)]['HuaweiAntennaPort'].find({},{'_id':False,'Date':True,'CellName':True,'Comment':True,'Comments':True})))
        # print(huaweiHWData_df)
        if huaweiHWData_df.empty:huaweiHWData_df=pd.DataFrame(columns=['CellName','Comment','Date','Comments'])
        kmlData_df=kmlData_df.merge(huaweiHWData_df,how='left',left_on='NE_NAME',right_on='CellName')
        kmlData_df.fillna('',inplace=True)
        kmlData_df['HWStatus']=''
        kmlData_df.loc[kmlData_df['Comments']!='','HWStatus']=kmlData_df['Comments']+'('+kmlData_df['Date']+')'
        kmlData_df=kmlData_df[['Site','TransmitterName','NE_NAME','LATITUDE','LONGITUDE','AZIMUTH','VALUE','HWStatus']].copy()
        # print(kmlData_df[kmlData_df['NE_NAME']=='TH1L0620C1'])
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        # print(kmlData_df)
        if len(bandName):namdName=int(float(bandName[1:]))
        else:namdName=''
        # eieasData_df=pd.DataFrame(list(myclient['{}_OPT'.format(provincekey)]['EIEAS'].find({'Tec':tecKey,'Band':namdName},{'_id':False})))
        # eieasData_df=eieasData_df.sort_values('EieasTicketDateGeorgian',ascending=False)
        # eieasData_df=eieasData_df.drop_duplicates()
        # eieasData_df.reset_index(inplace=True,drop=True)
        # eieasDataMainSite_df:pd.DataFrame=eieasData_df[['ProvinceName','SiteName','Tec','Band','TicketNo','TicketRegistrar','Importance','EieasTicketState','CraTicketState','EieasTicketDateShamsi','CraTicketDateShamsi','ActionTaker','Comment','EieasTicketDateGeorgian','CraTicketDateGeorgian']].copy()
        # eieasDataMainSite_df=eieasDataMainSite_df.sort_values('EieasTicketDateGeorgian',ascending=False)
        # eieasDataMainSite_df=eieasDataMainSite_df.drop_duplicates()
        # eieasDataMainSite_df.reset_index(inplace=True,drop=True)
        # eieasDataAffectedSite_df:pd.DataFrame=eieasData_df.loc[eieasData_df['AffectedSitesName']!='',['ProvinceName','AffectedSitesName','Tec','Band','TicketNo','TicketRegistrar','Importance','EieasTicketState','CraTicketState','EieasTicketDateShamsi','CraTicketDateShamsi','ActionTaker','Comment','EieasTicketDateGeorgian','CraTicketDateGeorgian']].copy()
        # eieasDataAffectedSite_df['AffectedSitesNameList']=eieasDataAffectedSite_df['AffectedSitesName'].str.split(',')
        # eieasDataAffectedSite_df=eieasDataAffectedSite_df.explode('AffectedSitesNameList').reset_index(drop=True).rename(columns={'AffectedSitesNameList':'SiteName'})
        # eieasDataAffectedSite_df=eieasDataAffectedSite_df.loc[~eieasDataAffectedSite_df['SiteName'].isin(eieasDataMainSite_df['SiteName'].unique()),['ProvinceName','SiteName','Tec','Band','TicketNo','TicketRegistrar','Importance','EieasTicketState','CraTicketState','EieasTicketDateShamsi','CraTicketDateShamsi','ActionTaker','Comment','EieasTicketDateGeorgian','CraTicketDateGeorgian']].copy()
        # eieasDataAffectedSite_df=eieasDataAffectedSite_df.sort_values('EieasTicketDateGeorgian',ascending=False)
        # eieasDataAffectedSite_df=eieasDataAffectedSite_df.drop_duplicates()
        # eieasDataAffectedSite_df.reset_index(inplace=True,drop=True)
        # finalEieasData_df=pd.concat([eieasDataMainSite_df,eieasDataAffectedSite_df])
        # finalEieasData_df=finalEieasData_df.drop_duplicates()
        # finalEieasData_df.reset_index(inplace=True,drop=True)
        # kmlData_df=kmlData_df.merge(finalEieasData_df,how='left',left_on='Site',right_on='SiteName')
        
        # print(finalEieasData_df)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        kmlData_df.fillna('',inplace=True)
        # print(kmlData_df)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        
        kmlData_df.to_csv('data1.csv',index=False,encoding='utf-8-sig')
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append(
            {
                'type':'Feature',
                'properties':{
                    'CellName':item['NE_NAME'],
                    'PolygonValue':item['VALUE'],
                    # 'HWStatus':item['HWStatus'],
                    # # 'NPOComment':item['NPOComment'],
                    # 'Tec':item['Tec'],
                    # 'Band':item['Band'],
                    # 'TicketNo':item['TicketNo'],
                    # 'TicketRegistrar':item['TicketRegistrar'],
                    # 'Importance':item['Importance'],
                    # 'EieasTicketState':item['EieasTicketState'],
                    # 'CraTicketState':item['CraTicketState'],
                    # 'EieasTicketDate':item['EieasTicketDateShamsi'],
                    # 'CraTicketDate':item['CraTicketDateShamsi'],
                    # 'EieasComment':item['EieasTicketDateShamsi'],
                    'color':item['color']
                    },
                'geometry':{
                    'type':'Polygon',
                    'coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])
                    }
                }
            )
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')


# provinceName='tehran'
# kpiName='Total_Traffic(GB)(Hu_Cell)'
# agg='Hourly'
# dateKey='20260704'
# timeKey='09'
# # # print(cellKpiProcessTest('Export/','mongodb://localhost:27017/',{'provinceName':provinceName,'kpiName':kpiName,'agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey},'03e6151f-cf95-4999-afaf-be73c8f61440'))
# print(cellLevelHourlyKpiProccess('Export/xxx','mongodb://localhost:27017/',{'provinceName':provinceName,'kpiName':kpiName,'agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey},'03e6151f-cf95-4999-afaf-be73c8f61440'))


# start=time.time()
# provinceName='tehran'
# agg='Hourly'
# dateKey='20260704'
# timeKey='09'
# # # ['RSSI_PUCCH(Huawei_LTE_Cell)','RSSI_PUSCH(Huawei_LTE_Cell)','RSSI_PUCCH(EUCell_Eric)','RSSI_PUSCH(EUCell_Eric)']
# # # reqDict={'provinceName':provinceName,'kpiName':'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','agg':agg,'band':'N3500','carrier':['1'],'date':dateKey,'time':timeKey}
# reqDict={'provinceName':provinceName,'kpiName':'Total_Traffic(GB)(Hu_Cell)','agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey}
# # # reqDict={'provinceName':provinceName,'kpiName':'RSSI_PUSCH(Huawei_LTE_Cell)','agg':agg,'band':'L2300','carrier':['1'],'date':dateKey,'time':timeKey}
# # reqDict={'provinceName':provinceName,'kpiName':'RSSI_PUCCH(EUCell_Eric)','agg':agg,'band':'L2600','carrier':['1','2'],'date':dateKey,'time':timeKey}
# # # reqDict={'provinceName':provinceName,'kpiName':'RSSI_PUSCH(EUCell_Eric)','agg':agg,'band':'L2600','carrier':['1','2'],'date':dateKey,'time':timeKey}
# # # print(cellKpiProcessTest('Export/','mongodb://localhost:27017/',{'provinceName':provinceName,'kpiName':kpiName,'agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey},'03e6151f-cf95-4999-afaf-be73c8f61440'))
# print(cellLevelHourlyKpiProccess('Export/Heatmap',reqDict,'03e6151f-cf95-4999-afaf-be73c8f61440'))
# print(time.time()-start)

def sectorLevelHourlyKpiProccess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provinceName.title()!='Tehran':return('NoData')
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}-{}-{}-{}'.format(kpiName,aggType,'sector','all',kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        # *******************************
        # if kpiName in ['Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','Total_Traffic(GB)(Hu_Cell)','Total_Traffic(UL+DL)(GB)(EUCell_Eric)','3G_VOICE_TRAFFIC(Huawei_Cell)','Voice_Traffic(UCell_Eric)','TCH_Traffic(HU_Cell)']:
        if kpiName in ['Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','Total_Traffic(GB)(Hu_Cell)','3G_VOICE_TRAFFIC(Huawei_Cell)','Voice_Traffic(UCell_Eric)','TCH_Traffic(HU_Cell)']:
            print(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
            kpiQuery=reciveData(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
            kpiData_df=pd.DataFrame()
            if kpiQuery['resStatusCode']==200:kpiData_df=pd.DataFrame(kpiQuery['dataList'])
            if kpiName=='Total_Traffic_GB_RLC_Layer(HU_5G_CELL)':
                erickpiData_df=pd.read_csv('kpi/RLC_5G_Total_Traffic_GB(Ericsson_5G_NRCell).csv'.format(kpiName))
                if not erickpiData_df.empty:
                    erickpiData_df=erickpiData_df[erickpiData_df['VALUE']!=''].copy()
                    erickpiData_df.reset_index(inplace=True,drop=True)
                    erickpiData_df['KPI_NAME']='Total_Traffic_GB_RLC_Layer(HU_5G_CELL)'
                    if aggType=='HOURLY':erickpiData_df=erickpiData_df[(erickpiData_df['DATE_KEY']==int(kpiDate))&(erickpiData_df['TIME_KEY']==int(kpiTime))].copy()
                    if aggType=='DAILY':
                        erickpiData_df=erickpiData_df[(erickpiData_df['DATE_KEY']==int(kpiDate))].copy()
                    erickpiData_df=erickpiData_df[['NE_NAME','KPI_NAME','VALUE']]
                else:erickpiData_df=pd.DataFrame(columns=['NE_NAME','KPI_NAME','VALUE'])
                kpiData_df=pd.concat([erickpiData_df,kpiData_df])
                kpiData_df.reset_index(inplace=True,drop=True)
            if (kpiData_df.empty)&(aggType=='DAILY')&(f'{kpiName}_{kpiDate}.csv' in os.listdir('kpi/')):
                kpiData_df=pd.read_csv(f'kpi/{kpiName}_{kpiDate}.csv')
            elif kpiData_df.empty:return('NoData')
            kpiData_df=kpiData_df[kpiData_df['KPI_NAME']==kpiName].copy()
            kpiData_df.fillna('',inplace=True)
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
            kpiData_df['NE_NAME']=kpiData_df['TransmitterName']
            kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            kpiData_df=kpiData_df[kpiData_df['VALUE']!=''].copy()
            kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('sum')
            kpiData_df:pd.DataFrame=kpiData_df[['Site','TransmitterName','NE_NAME','VALUE']].copy()
            kpiData_df['KPI_NAME']=kpiName
            kpiData_df=kpiData_df.drop_duplicates()
            kpiData_df.reset_index(inplace=True,drop=True)
        elif kpiName in ['Total_Traffic(UL+DL)(GB)(EUCell_Eric)']:
            kpiData_df=pd.DataFrame()
            if (aggType=='DAILY'):
                kpiData_df=pd.read_csv('kpi/Total_Traffic(UL+DL)(GB)(EUCell_Eric)20261117.csv')
                kpiData_df=kpiData_df[kpiData_df['DATE_KEY']==int(kpiDate)].copy()
                kpiData_df.drop_duplicates(subset='NE_NAME',keep='first',inplace=True)
                kpiData_df.reset_index(inplace=True,drop=True)
            if kpiData_df.empty:return('NoData')
            kpiData_df=kpiData_df[kpiData_df['KPI_NAME']==kpiName].copy()
            kpiData_df.fillna('',inplace=True)
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
            kpiData_df['NE_NAME']=kpiData_df['TransmitterName']
            kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            kpiData_df=kpiData_df[kpiData_df['VALUE']!=''].copy()
            kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('sum')
            kpiData_df:pd.DataFrame=kpiData_df[['Site','TransmitterName','NE_NAME','VALUE']].copy()
            kpiData_df['KPI_NAME']=kpiName
            kpiData_df=kpiData_df.drop_duplicates()
            kpiData_df.reset_index(inplace=True,drop=True)
        elif kpiName in ['Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','Average_UE_DL_Throughput(Mbps)(EUCell_Eric)']:
            kpiQuery=reciveData(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
            if kpiQuery['resStatusCode']==200:kpiData_df=pd.DataFrame(kpiQuery['dataList'])
            if kpiData_df.empty:return('NoData')
            if kpiName=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)':num_df=kpiData_df.loc[kpiData_df['KPI_NAME']=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)(Numerator)',['NE_NAME','VALUE']].copy()
            elif kpiName=='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)':num_df=kpiData_df.loc[kpiData_df['KPI_NAME']=='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Numerator)',['NE_NAME','VALUE']].copy()
            num_df.rename(columns={'VALUE':'num_VALUE'},inplace=True)
            num_df=num_df.drop_duplicates()
            num_df.reset_index(inplace=True,drop=True)
            if kpiName=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)':denum_df=kpiData_df.loc[kpiData_df['KPI_NAME']=='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)(Denominator)',['NE_NAME','VALUE']].copy()
            elif kpiName=='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)':denum_df=kpiData_df.loc[kpiData_df['KPI_NAME']=='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)(Denominator)',['NE_NAME','VALUE']].copy()
            denum_df.rename(columns={'VALUE':'denum_VALUE'},inplace=True)
            denum_df=denum_df.drop_duplicates()
            denum_df.reset_index(inplace=True,drop=True)
            kpiData_df=pd.merge(num_df,denum_df,how='inner',on='NE_NAME')
            kpiData_df.fillna('',inplace=True)
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
            kpiData_df['NE_NAME']=kpiData_df['TransmitterName']
            kpiData_df['num_VALUE']=kpiData_df['num_VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            kpiData_df['denum_VALUE']=kpiData_df['denum_VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            kpiData_df=kpiData_df[(kpiData_df['num_VALUE']!='')&(kpiData_df['denum_VALUE']!='')&(kpiData_df['denum_VALUE']!=0)].copy()
            kpiData_df=kpiData_df.drop_duplicates()
            kpiData_df.reset_index(inplace=True,drop=True)
            kpiData_df['num_VALUE']=kpiData_df.groupby(['TransmitterName'])['num_VALUE'].transform('sum')
            kpiData_df['denum_VALUE']=kpiData_df.groupby(['TransmitterName'])['denum_VALUE'].transform('sum')
            kpiData_df['VALUE']=kpiData_df['num_VALUE']/kpiData_df['denum_VALUE']
            kpiData_df=kpiData_df[['Site','TransmitterName','NE_NAME','VALUE']].copy()
            kpiData_df['KPI_NAME']=kpiName
            kpiData_df=kpiData_df.drop_duplicates()
            kpiData_df.reset_index(inplace=True,drop=True)
        elif kpiName in ['Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)']:
            print(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
            kpiQuery=reciveData(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
            if kpiQuery['resStatusCode']==200:kpiData_df=pd.DataFrame(kpiQuery['dataList'])
            if kpiData_df.empty:return('NoData')
            kpiData_df=kpiData_df[kpiData_df['KPI_NAME']==kpiName].copy()
            kpiData_df.fillna('',inplace=True)
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
            kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
            kpiData_df['NE_NAME']=kpiData_df['TransmitterName']
            kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            kpiData_df=kpiData_df[kpiData_df['VALUE']!=''].copy()
            kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('sum')
            # kpiData_df:pd.DataFrame=kpiData_df[['NE_NAME','VALUE']]
            kpiData_df:pd.DataFrame=kpiData_df[['Site','TransmitterName','NE_NAME','VALUE']].copy()
            kpiData_df['KPI_NAME']=kpiName
            kpiData_df=kpiData_df.drop_duplicates()
            kpiData_df.reset_index(inplace=True,drop=True)
        # kpiData_df.to_csv('Export/Heatmap/xxx/{}_{}.csv'.format(kpiDate,kpiTime))
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='TransmitterName',right_on='SectorName')
        # print(bandKey)
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4')|(kpiData_df['Site'].str[2]=='9'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        # print(kpiData_df)
        # # print(kpiData_df)
        if kpiData_df.empty:return('NoData')
        # heatmap Create
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegendsFinal'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # # heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # print(aggType)
        if len(heatmapLegendsList)==0:return('NoData')
        heatmapLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        heatmapLayerColorList=heatmapLegendsList[0]['colorList']
        kpiType=heatmapLegendsList[0]['direction']
        initLat=np.deg2rad(kpiData_df['LATITUDE'])
        initLon=np.deg2rad(kpiData_df['LONGITUDE'])
        azimuth=np.deg2rad(kpiData_df['AZIMUTH'].astype(float).astype(int))
        kpi=kpiData_df['VALUE'].astype(float)
        newLat=np.rad2deg(np.arcsin(np.sin(initLat)*np.cos(ANGULAR_DISTANCE/SPHERE_RADIUS)+np.cos(initLat)*np.sin(ANGULAR_DISTANCE/SPHERE_RADIUS)*np.cos(azimuth)))
        newLon=np.rad2deg(initLon+np.arctan((np.sin(azimuth)*np.sin(ANGULAR_DISTANCE/SPHERE_RADIUS)*np.cos(initLat))/(np.cos(ANGULAR_DISTANCE/SPHERE_RADIUS)- np.sin(initLat)*np.sin(np.deg2rad(newLat)))))
        xi,yi=create_grid(newLat,newLon)
        KD_Tree_Grid=KDTree(np.vstack((xi,yi)).T)
        KD_Tree_Ant=KDTree(np.vstack((newLon,newLat)).T)
        distance=ONE_KM *SEARCH_AREA
        Distance_Matrix=KD_Tree_Grid.sparse_distance_matrix(KD_Tree_Ant,distance)
        Distance_Boolean=Distance_Matrix.astype(np.bool8)
        row,column=Distance_Boolean.nonzero()
        clip_distance=distance-PIXEL_SIZE
        Index_clip=KD_Tree_Grid.sparse_distance_matrix(KD_Tree_Ant,clip_distance).sum(axis=1).flatten().astype(np.bool_).A[0]
        Sparce_First =csc_matrix((kpi[column]/Distance_Matrix.power(2)[Distance_Boolean].A[0],(row,column)),shape=Distance_Matrix.shape).sum(axis=1).flatten()
        Sparce_Second=csc_matrix((1/Distance_Matrix.power(2)[Distance_Boolean].A[0],(row,column)),shape=Distance_Matrix.shape).sum(axis=1).flatten()
        iResults=(Sparce_First/Sparce_Second)
        Results=iResults.A[0][Index_clip]
        featuresList=[]
        for val,lon,lat in zip(Results,xi[Index_clip],yi[Index_clip]):featuresList.append({'type':'Feature','properties':{'pointValue':float(val)},'geometry':{'type':'Point','coordinates':[float(lon),float(lat)]}})
        if len(featuresList)<1:return('NoData')
        geoJsonData_gdf=gpd.GeoDataFrame.from_features(featuresList)
        if kpiType=='N':
            for i in range(0,len(heatmapLayerColorList),1):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(heatmapLayerColorList),1):geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']>heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']<=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileId
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False,indent=4)
        # KML Create
        kmlLegendsList=list(myclient['KPILegends']['KMLLegendsFinal'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','NE_NAME','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        # print(huaweiHWData_df)
        kmlData_df.fillna('',inplace=True)
        kmlData_df=kmlData_df[['Site','TransmitterName','NE_NAME','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        # print(kmlData_df[kmlData_df['NE_NAME']=='TH1L0620C1'])
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        # print(kmlData_df)
        # print(finalEieasData_df)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        kmlData_df.fillna('',inplace=True)
        # print(kmlData_df)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        kmlData_df.to_csv('data1.csv',index=False,encoding='utf-8-sig')
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append(
            {
                'type':'Feature',
                'properties':{
                    'CellName':item['NE_NAME'],
                    'PolygonValue':item['VALUE'],
                    'color':item['color']
                    },
                'geometry':{
                    'type':'Polygon',
                    'coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])
                    }
                }
            )
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')
# for item in ['00','01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23']:
# start=time.time()
# provinceName='tehran'
# agg='daily'
# dateKey='20260701'
# # timeKey='23'
# hhh='Total_Traffic_GB_RLC_Layer(HU_5G_CELL)'
# timeKey='00'
# # timeKey=item
# # # ['RSSI_PUCCH(Huawei_LTE_Cell)','RSSI_PUSCH(Huawei_LTE_Cell)','RSSI_PUCCH(EUCell_Eric)','RSSI_PUSCH(EUCell_Eric)']
# # # reqDict={'provinceName':provinceName,'kpiName':'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_','agg':agg,'band':'N3500','carrier':['1'],'date':dateKey,'time':timeKey}
# reqDict={'provinceName':provinceName,'kpiName':hhh,'agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey}
# # reqDict={'provinceName':provinceName,'kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey}
# # # reqDict={'provinceName':provinceName,'kpiName':'RSSI_PUSCH(Huawei_LTE_Cell)','agg':agg,'band':'L2300','carrier':['1'],'date':dateKey,'time':timeKey}
# # reqDict={'provinceName':provinceName,'kpiName':'RSSI_PUCCH(EUCell_Eric)','agg':agg,'band':'L2600','carrier':['1','2'],'date':dateKey,'time':timeKey}
# # # reqDict={'provinceName':provinceName,'kpiName':'RSSI_PUSCH(EUCell_Eric)','agg':agg,'band':'L2600','carrier':['1','2'],'date':dateKey,'time':timeKey}
# # # print(cellKpiProcessTest('Export/','mongodb://localhost:27017/',{'provinceName':provinceName,'kpiName':kpiName,'agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey},'03e6151f-cf95-4999-afaf-be73c8f61440'))
# print(sectorLevelHourlyKpiProccess('Export/Heatmap','mongodb://localhost:27017/',reqDict,'03e6151f-cf95-4999-afaf-be73c8f61440'))
# print(time.time()-start)

# myclient=pymongo.MongoClient('mongodb://localhost:27017/')
# df=pd.DataFrame(list(myclient['KPILegends']['HeatmapLegendsFinal'].find({},{'_id':False})))
# finalDict=[]
# for i in range(0,len(df)):
#     temp={'kpiName':df.loc[i,'kpiName'],'kpiLevel':df.loc[i,'kpiLevel'],'direction':df.loc[i,'direction'],'agg':df.loc[i,'agg'],'bandKey':df.loc[i,'bandKey']}
#     thresholdList=df.loc[i,'thresholdList']
#     colorList=df.loc[i,'colorList']
#     print(thresholdList)
#     for j in range(0,len(thresholdList)):
#         main=temp.copy()
#         main['threshold1']=thresholdList[j][0]
#         main['threshold2']=thresholdList[j][1]
#         main['colorList']=colorList[j]
#         print(main)
#         finalDict.append(main)
#     # break
# data_df= pd.DataFrame(finalDict)
# data_df=data_df.drop_duplicates()
# data_df.reset_index(inplace=True,drop=True)
# data_df.to_csv('data.csv',index=False)
# # print(type(finalDict))
# # for item in finalDict:print(item)
# # # print(finalDict)
import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
import pandas as pd
import numpy as np
from shapely.geometry import Polygon
import geopandas as gpd
from scipy.spatial import KDTree
from scipy.sparse import csc_matrix,save_npz,load_npz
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
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')
def polygonPoint(SiteName:str,Latitude:float,Longitude:float,Azimuth:float):
    earthRadius=6371000
    coordinatesList=[]
    returnList=[]
    macroSectorSize,microSectorSize,ibsSectorSize,subwaySectorSize=100,75,50,50
    Longitude,Latitude,Azimuth=float(Longitude),float(Latitude),float(Azimuth)
    if ((SiteName[2]=='0')|(SiteName[2]=='1')|(SiteName[2]=='2')|(SiteName[2]=='3')|(SiteName[2]=='8')|(SiteName[2]=='9')):
        sectorSize,az=macroSectorSize,Azimuth+20
        coordinatesList.append([Longitude,Latitude])
        for q in range(1,6,1):
            lat=Latitude+(180*sectorSize/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180)
            long=Longitude+(180*sectorSize/(math.pi*earthRadius*math.cos(coordinatesList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)
            coordinatesList.append([long,lat])
        coordinatesList.append([Longitude,Latitude])
    elif (SiteName[2]=='4')|(SiteName[2]=='7'):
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

def kpiProcess1(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiNameList,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        print(provinceName,kpiNameList,aggType,bandName,carrierList,kpiDate,kpiTime)
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provincekey=='':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        # if (bandName=='G900'):bandKey='2U'
        # if (bandName=='1800'):bandKey='1U'
        if (bandName=='U900'):bandKey='2U'
        if (bandName=='U2100'):bandKey='1U'
        # if (bandName=='L900'):bandKey='4L'
        if (bandName=='L2600'):bandKey='2L'
        if (bandName=='L1800'):bandKey='2L'
        if (bandName=='L2100'):bandKey='3L'
        if (bandName=='L2300'):bandKey='5L'
        # print(kpiNameList)
        # kpiNameList=['Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','User_Throughput_DL_mbps(Nokia_LTE_sector)']
        kpiNameList=['RSSI_PUCCH(EUCell_Eric)','RSSI_PUCCH(Huawei_LTE_Cell)','Average_RSSI_for_PUCCH(Nokia_LTE_CELL)']
        # bandKey='1L'
        dataList=[]
        for item in kpiNameList:
            url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(item,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
            print(url)
            res=requests.get(url,auth=(apiUser,apiPass),verify=False)
            if res.status_code==200:dataList=dataList+json.loads(res.content)
        # for item in kpiNameList:dataList+=list(myclient[kpiDate][item].find({'HOUR_KEY':kpiTime},{'_id':False}))
        print('Recived')
        if len(dataList)==0:return('NoData')
        fileId='{}-{}-{}{}'.format(provincekey,bandKey,kpiDate,kpiTime)
        heatmapFilePath='{}/HeatmapLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlLayerFilePath='{}/SectorLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlFilePath='{}/kml.kml'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        csvFilePath='{}/Data.csv'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # heatmapFilePath='{}/{}{}_{}{}(heatmapLayer).json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # kmlLayerFilePath='{}/{}{}_{}{}(sectorLayer).json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # kmlFilePath='{}/{}{}_{}{}.kml'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # csvFilePath='{}/{}{}_{}{}.csv'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kpiData_df=pd.DataFrame(dataList)
        kpiData_df.fillna('',inplace=True)
        kpiData_df['TransmitterName']=''
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        data_df=kpiData_df.copy()
        data_df['LATITUDE']=data_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['LONGITUDE']=data_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['AZIMUTH']=data_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['VALUE']=data_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&((data_df['NE_NAME'].str[-1]).isin(carrierList))&(data_df['NE_NAME'].str[2:4]==bandKey)&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&((data_df['KPI_NAME']).isin(kpiNameList))].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return('NoData')
        data_df['VALUE']=data_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        kpiNameValue=kpiNameList[0]
        heatmapLegendsList=list(myclient['KPILegends']['Heatmap'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        heatmapLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        heatmapLayerColorList=heatmapLegendsList[0]['colorList']
        kpiType=heatmapLegendsList[0]['direction']
        heatmapLegendsList=list(myclient['KPILegends']['KML'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        kmlLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        kmlLayerColorList=heatmapLegendsList[0]['colorList']
        data_df=data_df.loc[(~pd.to_numeric(data_df['AZIMUTH'],errors='coerce').isna())&(~pd.to_numeric(data_df['VALUE'],errors='coerce').isna())]
        data_df=data_df.drop_duplicates(subset='TransmitterName',keep='first').reset_index(drop=True)
        data_df.to_csv(csvFilePath,index=False)
        initLat=np.deg2rad(data_df['LATITUDE'])
        initLon=np.deg2rad(data_df['LONGITUDE'])
        azimuth=np.deg2rad(data_df['AZIMUTH'].astype(float).astype(int))
        kpi=data_df['VALUE'].astype(float)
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
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']>heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']<=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        geoJsonData_gdf.to_file(heatmapFilePath)
        kmlData_df=data_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','provinceName':provinceName,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        # if os.path.exists(csvFilePath):os.remove(csvFilePath)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')

def kpiProcess_20250830(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiNameList,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        print(provinceName,kpiNameList,aggType,bandName,carrierList,kpiDate,kpiTime)
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provincekey=='':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        if (bandName=='G900'):bandKey='2G'
        # if (bandName=='1800'):bandKey='1U'
        if (bandName=='U900'):bandKey='2U'
        if (bandName=='U2100'):bandKey='1U'
        # if (bandName=='L900'):bandKey='4L'
        if (bandName=='L2600'):bandKey='2L'
        if (bandName=='L1800'):bandKey='2L'
        if (bandName=='L2100'):bandKey='3L'
        if (bandName=='L2300'):bandKey='5L'
        # print(kpiNameList)
        # print(bandKey)
        # kpiNameList=['Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','User_Throughput_DL_mbps(Nokia_LTE_sector)']
        # bandKey='1L'
        dataList=[]
        url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(kpiNameList,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
        res=requests.get(url,auth=(apiUser,apiPass),verify=False)
        # print(res.status_code)
        if res.status_code==200:dataList=dataList+json.loads(res.content)
        # for item in kpiNameList:dataList+=list(myclient[kpiDate][item].find({'HOUR_KEY':kpiTime},{'_id':False}))
        print('**{}**'.format(kpiNameList))
        # if (len(dataList)==0)|(kpiNameList in ['2G_Voice_Call_Drop_Rate(Eric_Cell)','TCH_Availability']):return('NoData')
        fileId='{}_{}_{}_{}{}'.format(provincekey,bandKey,kpiNameList,kpiDate,kpiTime)
        # print(fileId)
        heatmapFilePath='{}/HeatmapLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlLayerFilePath='{}/SectorLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlFilePath='{}/kml.kml'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        csvFilePath='{}/Data.csv'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        rawKpiCsvFilePath='Export/RawKPI/{}_{}_{}_{}.csv'.format(provincekey,bandKey,kpiDate,kpiTime)
        # heatmapFilePath='{}/{}{}_{}{}(heatmapLayer).json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # kmlLayerFilePath='{}/{}{}_{}{}(sectorLayer).json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # kmlFilePath='{}/{}{}_{}{}.kml'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # csvFilePath='{}/{}{}_{}{}.csv'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kpiData_df=pd.DataFrame(dataList)
        print('******************************************************kpiData/{}/{}_{}.csv'.format(aggType,kpiNameList,kpiDate))
        if (kpiNameList=='2G_Voice_Call_Drop_Rate(Eric_Cell)')|(kpiNameList=='TCH_Availability'):kpiData_df=pd.read_csv('kpiData/{}/{}_{}.csv'.format(aggType,kpiNameList,kpiDate))
        # print(len(dataList))
        # print(kpiData_df)
        kpiData_df.fillna('',inplace=True)
        kpiData_df.to_csv(rawKpiCsvFilePath,index=False)
        # print(kpiData_df)
        kpiData_df['TransmitterName']=''
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        # aras_df=pd.DataFrame(list(myclient['Kashef']['{}Aras'.format(provinceName)].find({},{'_id':False,'Site':True,'SectorName':True,'ArasLongitude':True,'ArasLatitude':True,'ArasAzimuth':True,'ArasAntennaHeight':True,'ArasMTilt':True})))
        # data_df=kpiData_df.merge(aras_df,how='inner',on='SectorName')
        data_df=kpiData_df.copy()
        data_df['AZIMUTH']=data_df['AZIMUTH'].apply(str)
        data_df['AZIMUTH']=data_df['AZIMUTH'].str.split('/').str[0]
        data_df['LATITUDE']=data_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['LONGITUDE']=data_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['AZIMUTH']=data_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['VALUE']=data_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        if bandKey!='2G':
            if kpiNameList in ['DL_Traffic(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']:data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&(data_df['KPI_NAME']==str(kpiNameList))].copy()
            else:data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&((data_df['NE_NAME'].str[-1]).isin(carrierList))&(data_df['NE_NAME'].str[2:4]==bandKey)&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&(data_df['KPI_NAME']==str(kpiNameList))].copy()
        else:
            if kpiNameList in ['2G_Voice_Call_Drop_Rate(Eric_Cell)','TCH_Availability']:
            # if kpiNameList in ['2G_Voice_Call_Drop_Rate(Eric_Cell)']:
                data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&(data_df['KPI_NAME']==str(kpiNameList))&(data_df['BSC'].str[-1]=='E')].copy()
            else:
                data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&(data_df['KPI_NAME']==str(kpiNameList))].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        # print(data_df[data_df['VALUE']==''])
        if data_df.empty:return('NoData')
        if kpiNameList in ['DL_Traffic(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']:data_df['VALUE']=data_df.groupby(['TransmitterName'])['VALUE'].transform('sum')
        else:data_df['VALUE']=data_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        kpiNameValue=kpiNameList
        legendsList=list(myclient['KPILegends']['Heatmap1'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # print(legendsList)
        heatmapLayerThresholdList=legendsList[0]['thresholdList']
        heatmapLayerColorList=legendsList[0]['colorList']
        kpiType=legendsList[0]['direction']
        # heatmapLayerThresholdList=[[0,-50],[-50,-65],[-65,-75],[-75,-80],[-80,-85],[-85,-88],[-88,-89.5],[-89.5,-91],[-91,-92],[-92,-93],[-93,-94],[-94,-95],[-95,-96],[-96,-98],[-98,-99],[-99,-101],[-101,-103],[-103,-106],[-106,-110],[-110,-200]]
        # heatmapLayerColorList=['#000000',"#6b0210","#880012","#b83700","#df5115","#ff6f00","#ffa600","#ffd000","#e5ff00","#c8ff00","#aaff00","#48ff00","#5eff00","#00ffb3","#00ffdd","#00b3ff","#00a2ff","#3558e4","#2222b4","#0000ff"]
        # kpiType='desirableReduction'
        heatmapLegendsList=list(myclient['KPILegends']['KML1'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        kmlLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        kmlLayerColorList=heatmapLegendsList[0]['colorList']
        # kmlLayerThresholdList=[[0,-79],[-79,-85],[-85,-90],[-90,-95],[-95,-101],[-101,-200]]
        # kmlLayerColorList=['#000000',"#ff0000","#ffc000","#ffff00","#00ff00","#0000ff"]
        data_df=data_df.loc[(~pd.to_numeric(data_df['AZIMUTH'],errors='coerce').isna())&(~pd.to_numeric(data_df['VALUE'],errors='coerce').isna())]
        data_df=data_df.drop_duplicates(subset='TransmitterName',keep='first').reset_index(drop=True)
        data_df.to_csv(csvFilePath,index=False)
        # data_df.to_csv(csvFilePath,index=False)
        initLat=np.deg2rad(data_df['LATITUDE'])
        initLon=np.deg2rad(data_df['LONGITUDE'])
        azimuth=np.deg2rad(data_df['AZIMUTH'].astype(float).astype(int))
        kpi=data_df['VALUE'].astype(float)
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
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']>heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']<=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        # print(geoJsonData_gdf)
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileId
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False,indent=4)
        # geoJsonData_gdf.to_file(heatmapFilePath)
        kmlData_df=data_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        # if os.path.exists(csvFilePath):os.remove(csvFilePath)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')

def parsReciveKpi(mongoDbDataBaseUrl:str,provinceName:str,kpiName:str,aggType:str,startDate:str,endDate:str,startTime:str,endTime:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        dataList=[]
        url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(kpiName,aggType,provincekey,startDate,endDate,startTime,endTime)
        res=requests.get(url,auth=('a.azari','23we45ty'),verify=False)
        if res.status_code==200:dataList=json.loads(res.content)
        data_df=pd.DataFrame()
        if dataList:
            data_df=pd.DataFrame(dataList)
            data_df.fillna('',inplace=True)
            # data_df=data_df[data_df['KPI_NAME']==kpiName].copy()
            data_df=data_df.drop_duplicates().reset_index(drop=True)
            # print(data_df)
            # print(list(dict.fromkeys(data_df['KPI_NAME'].values.tolist())))
        if not data_df.empty:
            data_df['SectorName']=''
            data_df['VALUE']=data_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
            data_df['CellName'],data_df['KPIName'],data_df['Value'],data_df['Date']=data_df['NE_NAME'],data_df['KPI_NAME'],data_df['VALUE'],data_df['DATE_KEY']
            data_df.loc[data_df['NE_NAME'].str.len()==11,'Site']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:8]
            data_df.loc[data_df['NE_NAME'].str.len()==11,'SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:-2]
            data_df.loc[data_df['NE_NAME'].str.len()==10,'Site']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:8]
            data_df.loc[data_df['NE_NAME'].str.len()==10,'SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:-1]
            data_df.loc[data_df['NE_NAME'].str.len()==7,'Site']=data_df['CellName'].str[:-1]
            data_df.loc[data_df['NE_NAME'].str.len()==7,'SectorName']=data_df['CellName']
            arasList=list(myclient['ArasData'][provinceName.title()].find({},{'_id':False,'SectorName':True,'CellsLatitude':True,'CellsLongitude':True,'CellsAzimuth':True}))
            if arasList:
                aras_df=pd.DataFrame(arasList)
                aras_df.fillna('',inplace=True)
                aras_df['CellsLatitude']=aras_df['CellsLatitude'].apply(lambda x:float(x) if isDecimal(x) else 0) 
                aras_df['CellsLongitude']=aras_df['CellsLongitude'].apply(lambda x:float(x) if isDecimal(x) else 0) 
                aras_df['CellsAzimuth']=aras_df['CellsAzimuth'].apply(str)
                aras_df['CellsAzimuth']=aras_df['CellsAzimuth'].str.split('/').str[0]
                aras_df['CellsAzimuth']=aras_df['CellsAzimuth'].apply(lambda x:float(x) if isDecimal(x) else 0)
            else:aras_df=pd.DataFrame(columns=['SectorName','CellsLatitude','CellsLongitude','CellsAzimuth'])
            aras_df=aras_df.drop_duplicates(subset='SectorName',keep='first').reset_index(drop=True)
            data_df=data_df.merge(aras_df,how='inner',on='SectorName')
            if 'HOUR_KEY' in list(data_df.columns):data_df['Hour']=data_df['HOUR_KEY']
            else:data_df['Hour']=''
            data_df=data_df[['Date','Hour','Site','SectorName','CellName','KPIName','Value','CellsLatitude','CellsLongitude','CellsAzimuth']].copy()
        else:data_df=pd.DataFrame()
        return(data_df)
    # except:return('ValueError')
# # print(parsReciveKpi('mongodb://localhost:27017/','tehran','Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)','DAILY','20250901','20250901','00','01'))
# df=parsReciveKpi('mongodb://localhost:27017/','tehran','Average_RRC_Connected_Users(EUCell_Eric)','HOURLY','20260411','20260415','00','23')
# df=df[['Date','Hour','CellName','KPIName','Value']].copy()
# df.to_json('\\\\dfs\\fs\\NPO\\New Project\\3. Radio Optimization\\CMBackup(Ghasem)\\maryam\\kpi\\Average_RRC_Connected_Users.json')
# df=parsReciveKpi('mongodb://localhost:27017/','tehran','Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','HOURLY','20260411','20260415','00','23')
# df=df[['Date','Hour','CellName','KPIName','Value']].copy()
# df.to_json('\\\\dfs\\fs\\NPO\\New Project\\3. Radio Optimization\\CMBackup(Ghasem)\\maryam\\kpi\\Average_UE_DL_Throughput.json')
# Average_RRC_Connected_Users(EUCell_Eric)
# df.to_json('\\\\dfs\\fs\\NPO\\New Project\\3. Radio Optimization\\CMBackup(Ghasem)\\maryam\\kpi\\Total_Traffic_20260221.json')
# for item in range:
#     df=parsReciveKpi('mongodb://localhost:27017/','tehran','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','HOURLY',item,item,'00','23')
#     df=df[['Date','Hour','CellName','KPIName','Value']].copy()
#     df.to_json('\\\\dfs\\fs\\NPO\\New Project\\3. Radio Optimization\\CMBackup(Ghasem)\\maryam\\kpi\\Average_Downlink_User_Throughput_{}.json'.format(item))
# # df.to_csv('\\\\dfs\\fs\\NPO\\New Project\\3. Radio Optimization\\CMBackup(Ghasem)\\maryam\\kpi\\Average_Downlink_User_Throughput.csv',index=False)
# print(df)
# # parsReciveKpi('mongodb://localhost:27017/','tehran','ID_1911816643','HOURLY','20250901','20250901','00','01')

def heatMapGenerator(data_df:pd.DataFrame):
    # try:
        initLat=np.deg2rad(data_df['CellsLatitude'])
        initLon=np.deg2rad(data_df['CellsLongitude'])
        azimuth=np.deg2rad(data_df['CellsAzimuth'].astype(float).astype(int))
        kpi=data_df['Value'].astype(float)
        newLat=np.rad2deg(np.arcsin(np.sin(initLat)*np.cos(ANGULAR_DISTANCE/SPHERE_RADIUS)+np.cos(initLat)*np.sin(ANGULAR_DISTANCE/SPHERE_RADIUS)*np.cos(azimuth)))
        newLon=np.rad2deg(initLon+np.arctan((np.sin(azimuth)*np.sin(ANGULAR_DISTANCE/SPHERE_RADIUS)*np.cos(initLat))/(np.cos(ANGULAR_DISTANCE/SPHERE_RADIUS)-np.sin(initLat)*np.sin(np.deg2rad(newLat)))))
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
        return(featuresList)
    # except:return('ValueError')
'''
def kpiProcess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        # print(provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime)
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provincekey=='':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        # if (bandName=='G900'):bandKey='2U'
        # if (bandName=='1800'):bandKey='1U'
        if (bandName=='U900'):bandKey='2U'
        if (bandName=='U2100'):bandKey='1U'
        # if (bandName=='L900'):bandKey='4L'
        if (bandName=='L2600'):bandKey='2L'
        if (bandName=='L1800'):bandKey='2L'
        if (bandName=='L2100'):bandKey='3L'
        if (bandName=='L2300'):bandKey='5L'
        if (bandName=='N3500'):bandKey='1N'
        dataList=[]
        url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
        # print(url)
        res=requests.get(url,auth=(apiUser,apiPass),verify=False)
        if res.status_code==200:dataList=dataList+json.loads(res.content)
        if len(dataList)==0:return('NoData')
        fileId='{}-{}-{}{}'.format(provincekey,bandKey,kpiDate,kpiTime)
        heatmapFilePath='{}/HeatmapLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlLayerFilePath='{}/SectorLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlFilePath='{}/kml.kml'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # heatmapFilePath='{}/{}.json'.format(folderPath,fileId)
        # kmlLayerFilePath='{}/{}.json'.format(folderPath,fileId)
        # kmlFilePath='{}/{}.kml'.format(folderPath,fileId)
        csvFilePath='{}/Data.csv'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kpiData_df=pd.DataFrame(dataList)
        kpiData_df.fillna('',inplace=True)
        # print(kpiData_df)
        kpiData_df['TransmitterName']=''
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        data_df=kpiData_df.copy()
        data_df['LATITUDE']=data_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['LONGITUDE']=data_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['AZIMUTH']=data_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['VALUE']=data_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        NrData=pd.DataFrame(list(myclient['TH_Planning']['Nr'].find({},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        # NrData.loc[NrData['CellName'].str.len()==11,'Site']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:8]
        NrData.loc[NrData['CellName'].str.len()==11,'TransmitterName']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:9]
        # NrData.loc[NrData['CellName'].str.len()==10,'Site']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:8]
        NrData.loc[NrData['CellName'].str.len()==10,'TransmitterName']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:9]
        # NrData.loc[NrData['CellName'].str.len()==7,'Site']=NrData['CellName'].str[:-1]
        NrData.loc[NrData['CellName'].str.len()==7,'TransmitterName']=NrData['CellName']
        data_df=data_df.merge(NrData,how='inner',on='TransmitterName')
        data_df['LONGITUDE']=data_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else '')
        data_df['LATITUDE']=data_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else '')
        data_df['AZIMUTH']=data_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else '')
        data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&((data_df['NE_NAME'].str[-1]).isin(carrierList))&(data_df['NE_NAME'].str[2:4]==bandKey)&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&(data_df['KPI_NAME']==kpiName)].copy()
        # print(data_df)
        # print(kpiNameValue,bandKey,aggType)
        
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return('NoData')
        data_df['VALUE']=data_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        kpiNameValue=kpiName
        heatmapLegendsList=list(myclient['KPILegends']['Heatmap6'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey},{'agg':aggType}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # print(heatmapLegendsList)
        heatmapLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        heatmapLayerColorList=heatmapLegendsList[0]['colorList']
        kpiType=heatmapLegendsList[0]['direction']
        heatmapLegendsList=list(myclient['KPILegends']['KML6'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey},{'agg':aggType}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        kmlLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        kmlLayerColorList=heatmapLegendsList[0]['colorList']
        data_df=data_df.loc[(~pd.to_numeric(data_df['AZIMUTH'],errors='coerce').isna())&(~pd.to_numeric(data_df['VALUE'],errors='coerce').isna())]
        data_df=data_df.drop_duplicates(subset='TransmitterName',keep='first').reset_index(drop=True)
        data_df.to_csv(csvFilePath,index=False)
        # data_df.to_csv(csvFilePath,index=False)
        initLat=np.deg2rad(data_df['LATITUDE'])
        initLon=np.deg2rad(data_df['LONGITUDE'])
        azimuth=np.deg2rad(data_df['AZIMUTH'].astype(float).astype(int))
        kpi=data_df['VALUE'].astype(float)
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
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']>heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']<=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        # print(geoJsonData_gdf)
        # geoJsonData_gdf.to_file(heatmapFilePath)
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileId
        heatmapFilePath='{}/HeatmapLayer.json'.format(folderPath)
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False,indent=4)
        kmlData_df=data_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        kmlLayerFilePath='{}/SectorLayer.json'.format(folderPath)
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        
        # mainDict={'type':'FeatureCollection','provinceName':provinceName,'requestID':requestID,'features':featuresDictList}
        # with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        # if os.path.exists(csvFilePath):os.remove(csvFilePath)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')
'''
def kpiProcess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(provinceName.lower())
        if provincekey=='':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        # if (bandName=='G900'):bandKey='2U'
        # if (bandName=='1800'):bandKey='1U'
        if (bandName=='U900'):bandKey='2U'
        if (bandName=='U2100'):bandKey='1U'
        # if (bandName=='L900'):bandKey='4L'
        if (bandName=='L2600'):bandKey='1L'
        if (bandName=='L1800'):bandKey='2L'
        if (bandName=='L2100'):bandKey='3L'
        if (bandName=='L2300'):bandKey='5L'
        if (bandName=='N3500'):bandKey='1N'
        # bandKey='1L'
        # kpiName='RSSI_PUCCH(EUCell_Eric)'
        # provinceName='TH'
        # aggType='HOURLY'
        print(provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime)
        # carrierList=[]
        # dataList=[]
        # url='https://pars.nak-mci.ir/external-api/kashef/?kpi_names={}&agg_type={}&ne_names={}&start_date={}&end_date={}&start_hour={}&end_hour={}'.format(kpiName,aggType,provincekey,kpiDate,kpiDate,kpiTime,kpiTime)
        # # print(url)
        # res=requests.get(url,auth=(apiUser,apiPass),verify=False)
        # if res.status_code==200:dataList=dataList+json.loads(res.content)
        # if len(dataList)==0:return('NoData')
        if len(carrierList)>1:x=','.join(carrierList)
        else:x=str(carrierList[0])
        fileId='{}-{}-{}-{}{}-{}'.format(provincekey,bandKey,x,kpiDate,kpiTime,kpiName)
        heatmapFilePath='{}/HeatmapLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlLayerFilePath='{}/SectorLayer.json'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        kmlFilePath='{}/kml.kml'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # heatmapFilePath='{}/{}.json'.format(folderPath,fileId)
        # kmlLayerFilePath='{}/{}.json'.format(folderPath,fileId)
        # kmlFilePath='{}/{}.kml'.format(folderPath,fileId)
        csvFilePath='{}/Data.csv'.format(folderPath,provincekey,bandKey,kpiDate,kpiTime)
        # kpiData_df=pd.DataFrame(dataList)
        
        # kpiData_df=pd.read_csv('Data.csv')

        # if not os.path.exists('HeatmapDataImport/{}_{}_{}-{}.csv'.format(kpiName,aggType.title(),kpiDate,kpiTime)):return('NoData')
        # kpiData_df=pd.read_csv('HeatmapDataImport/{}_{}_{}-{}.csv'.format(kpiName,aggType.title(),kpiDate,kpiTime))
        print('{}_{}_{}-{}.csv'.format(kpiName,aggType.title(),kpiDate,kpiTime))
        if not os.path.exists(os.path.join('//dfs/fs/NPO/New Project/3. Radio Optimization/CMBackup(Ghasem)/KPI','{}_{}_{}-{}.csv'.format(kpiName,aggType.title(),kpiDate,kpiTime))):
            print('kpiData_df')
            return('NoData')
        kpiData_df=pd.read_csv(os.path.join('//dfs/fs/NPO/New Project/3. Radio Optimization/CMBackup(Ghasem)/KPI','{}_{}_{}-{}.csv'.format(kpiName,aggType.title(),kpiDate,kpiTime)))
        print(kpiData_df)
        if kpiData_df.empty:return('NoData')
        kpiData_df.fillna('',inplace=True)
        # print(kpiData_df)
        kpiData_df['TransmitterName']=''
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        # print(kpiData_df)
        data_df=kpiData_df.copy()
        data_df['LATITUDE']=data_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['LONGITUDE']=data_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['AZIMUTH']=data_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['VALUE']=data_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        # NrData=pd.DataFrame(list(myclient['TH_Planning']['Nr'].find({},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        # # NrData=pd.DataFrame(list(myclient['TH_Planning']['Lte'].find({},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        # # NrData.loc[NrData['CellName'].str.len()==11,'Site']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:8]
        # NrData.loc[NrData['CellName'].str.len()==11,'TransmitterName']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:9]
        # # NrData.loc[NrData['CellName'].str.len()==10,'Site']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:8]
        # NrData.loc[NrData['CellName'].str.len()==10,'TransmitterName']=NrData['CellName'].str[0:2]+NrData['CellName'].str[4:9]
        # # NrData.loc[NrData['CellName'].str.len()==7,'Site']=NrData['CellName'].str[:-1]
        # NrData.loc[NrData['CellName'].str.len()==7,'TransmitterName']=NrData['CellName']
        # # print(NrData)
        # data_df=data_df.merge(NrData,how='inner',on='TransmitterName')
        # data_df['LONGITUDE']=data_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else '')
        # data_df['LATITUDE']=data_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else '')
        # data_df['AZIMUTH']=data_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else '')
        # print(data_df)
        data_df=data_df[((data_df['Site'].str[2]=='0')|(data_df['Site'].str[2]=='1')|(data_df['Site'].str[2]=='2')|(data_df['Site'].str[2]=='3')|(data_df['Site'].str[2]=='4'))&((data_df['NE_NAME'].str[-1]).isin(carrierList))&(data_df['NE_NAME'].str[2:4]==bandKey)&(data_df['VALUE']!='')&(data_df['LATITUDE']!=0)&(data_df['LATITUDE']!='')&(data_df['LONGITUDE']!=0)&(data_df['LONGITUDE']!='')&(data_df['AZIMUTH']!='')&(data_df['TransmitterName']!='')&(data_df['KPI_NAME']==kpiName)].copy()
        # print(data_df)
        # print(kpiNameValue,bandKey,aggType)
        
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return('NoData')
        data_df['VALUE']=data_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        kpiNameValue=kpiName
        print([{'kpiName':kpiNameValue},{'bandKey':bandKey},{'agg':aggType}])
        heatmapLegendsList=list(myclient['KPILegends']['Heatmap6'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey},{'agg':aggType}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        # print(heatmapLegendsList)
        heatmapLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        heatmapLayerColorList=heatmapLegendsList[0]['colorList']
        kpiType=heatmapLegendsList[0]['direction']
        heatmapLegendsList=list(myclient['KPILegends']['KML6'].find({'$and':[{'kpiName':kpiNameValue},{'bandKey':bandKey},{'agg':aggType}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        kmlLayerThresholdList=heatmapLegendsList[0]['thresholdList']
        kmlLayerColorList=heatmapLegendsList[0]['colorList']
        data_df=data_df.loc[(~pd.to_numeric(data_df['AZIMUTH'],errors='coerce').isna())&(~pd.to_numeric(data_df['VALUE'],errors='coerce').isna())]
        data_df=data_df.drop_duplicates(subset='TransmitterName',keep='first').reset_index(drop=True)
        data_df.to_csv(csvFilePath,index=False)
        # data_df.to_csv(csvFilePath,index=False)
        initLat=np.deg2rad(data_df['LATITUDE'])
        initLon=np.deg2rad(data_df['LONGITUDE'])
        azimuth=np.deg2rad(data_df['AZIMUTH'].astype(float).astype(int))
        kpi=data_df['VALUE'].astype(float)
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
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']<heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']>=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(heatmapLayerColorList),1):
                geoJsonData_gdf.loc[((geoJsonData_gdf['pointValue']>heatmapLayerThresholdList[i][0])&(geoJsonData_gdf['pointValue']<=heatmapLayerThresholdList[i][1])),'color']=heatmapLayerColorList[i]
        # print(geoJsonData_gdf)
        # geoJsonData_gdf.to_file(heatmapFilePath)
        geojsoDict=geoJsonData_gdf.__geo_interface__
        geojsoDict['fileName']=fileId
        heatmapFilePath='{}/HeatmapLayer.json'.format(folderPath)
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False,indent=4) 
        kmlData_df=data_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        kmlLayerFilePath='{}/SectorLayer.json'.format(folderPath)
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        
        # mainDict={'type':'FeatureCollection','provinceName':provinceName,'requestID':requestID,'features':featuresDictList}
        # with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        # if os.path.exists(csvFilePath):os.remove(csvFilePath)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')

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
'''
def sectorKpiProcess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        if provinceName.title()!='Tehran':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}'.format(kpiName,kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        kpiData_df=pd.DataFrame(list(myclient['ParsKPIData'][kpiDate[:-2]].find({'$and':[{'DATE_KEY':kpiDate},{'KPI_NAME':kpiName}]},{'_id':False})))
        if kpiData_df.empty:return('NoData')
        if kpiData_df.empty:return('NoData')
        kpiData_df.fillna('',inplace=True)
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='NE_NAME',right_on='SectorName')
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['DATE_KEY','NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        if kpiData_df.empty:return('NoData')
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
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
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        kmlLegendsList=list(myclient['KPILegends']['KMLLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')  
'''

def cellKpiProcess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        # kpiName='TCH_Traffic(HU_Cell)'
        # bandName='G900'
        print('ghasem.yari')
        if provinceName.title()!='Tehran':return('NoData')
        if (bandName=='G900'):bandKey='1G'
        elif (bandName=='G1800'):bandKey='2G'
        elif (bandName=='U900'):bandKey='2U'
        elif (bandName=='U2100'):bandKey='1U'
        elif (bandName=='L2600'):bandKey='1L'
        elif (bandName=='L1800'):bandKey='2L'
        elif (bandName=='L2100'):bandKey='3L'
        elif (bandName=='L2300'):bandKey='5L'
        elif (bandName=='N3500'):bandKey='1N'
        else:bandKey=''
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}-{}-{}'.format(kpiName,bandKey,','.join(carrierList),kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        kpiData_df=pd.DataFrame(list(myclient['ParsKPIData']['cellLevel_'+kpiDate[:-2]].find({'$and':[{'DATE_KEY':kpiDate},{'KPI_NAME':kpiName}]},{'_id':False})))
        print(provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime)
        print(kpiData_df)
        if kpiData_df.empty:return('NoData')
        kpiData_df.fillna('',inplace=True)
        print(kpiData_df)
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='TransmitterName',right_on='SectorName')
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['DATE_KEY','NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        if bandKey in ['1G','2G']:kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        else:kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)&((kpiData_df['NE_NAME'].str[-1]).isin(carrierList))&(kpiData_df['NE_NAME'].str[2:4]==bandKey)].copy()
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        print(kpiData_df)
        if kpiData_df.empty:return('NoData')
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegendsx'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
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
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        kmlLegendsList=list(myclient['KPILegends']['KMLLegendsx'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')

def sectorKpiProcess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        provinceName,kpiName,aggType,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        print('ghasem.yari')
        if provinceName.title()!='Tehran':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}'.format(kpiName,kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        kpiData_df=pd.DataFrame(list(myclient['ParsKPIData'][kpiDate[:-2]].find({'$and':[{'DATE_KEY':kpiDate},{'KPI_NAME':kpiName}]},{'_id':False})))
        if kpiData_df.empty:return('NoData')
        if kpiData_df.empty:return('NoData')
        kpiData_df.fillna('',inplace=True)
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='NE_NAME',right_on='SectorName')
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['DATE_KEY','NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        if kpiData_df.empty:return('NoData')
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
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
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        kmlLegendsList=list(myclient['KPILegends']['KMLLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')  

def cellKpiProcessTest(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('band',''),dataFilter.get('carrier',''),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        # kpiName='TCH_Traffic(HU_Cell)'
        # bandName='G900'
        print('ghasem.yari')
        if provinceName.title()!='Tehran':return('NoData')
        if (bandName=='G900'):bandKey='1G'
        elif (bandName=='G1800'):bandKey='2G'
        elif (bandName=='U900'):bandKey='2U'
        elif (bandName=='U2100'):bandKey='1U'
        elif (bandName=='L2600'):bandKey='1L'
        elif (bandName=='L1800'):bandKey='2L'
        elif (bandName=='L2100'):bandKey='3L'
        elif (bandName=='L2300'):bandKey='5L'
        elif (bandName=='N3500'):bandKey='1N'
        else:bandKey=''
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}-{}-{}'.format(kpiName,bandKey,','.join(carrierList),kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        kpiData_df=pd.DataFrame(list(myclient['ParsKPIData']['cellLevel_'+kpiDate[:-2]].find({'$and':[{'DATE_KEY':kpiDate},{'KPI_NAME':kpiName}]},{'_id':False})))
        # print(provinceName,kpiName,aggType,bandName,carrierList,kpiDate,kpiTime)
        if kpiData_df.empty:return('NoData')
        kpiData_df.fillna('',inplace=True)
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        # print(arasDbRead)
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='TransmitterName',right_on='SectorName')
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['DATE_KEY','NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        if bandKey in ['1G','2G']:kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        else:kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)&((kpiData_df['NE_NAME'].str[-1]).isin(carrierList))&(kpiData_df['NE_NAME'].str[2:4]==bandKey)].copy()
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        if kpiData_df.empty:return('NoData')
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegendsx'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        print(kpiData_df)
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
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        kmlLegendsList=list(myclient['KPILegends']['KMLLegendsx'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'cellLevel'},{'bandKey':bandKey}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')


# provinceName='tehran'
# kpiName='E-RAB_Drop_Rate_QCI1(cell_HuLTE)'
# agg='Daily'
# dateKey='20251130'
# timeKey='00'
# print(cellKpiProcessTest('Export/','mongodb://localhost:27017/',{'provinceName':provinceName,'kpiName':kpiName,'agg':agg,'band':'L2600','carrier':['1'],'date':dateKey,'time':timeKey},'03e6151f-cf95-4999-afaf-be73c8f61440'))

def sectorKpiProcessTest(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,kpiName,aggType,kpiDate,kpiTime=dataFilter.get('provinceName',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('date',''),dataFilter.get('time','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        print('ghasem.yari')
        if provinceName.title()!='Tehran':return('NoData')
        apiUser,apiPass='a.azari','23we45ty'
        fileId,heatmapFilePath,kmlLayerFilePath='TH-{}-{}-{}'.format(kpiName,kpiDate,kpiTime),'{}/HeatmapLayer.json'.format(folderPath),'{}/SectorLayer.json'.format(folderPath)
        kpiData_df=pd.DataFrame(list(myclient['ParsKPIData'][kpiDate[:-2]].find({'$and':[{'DATE_KEY':kpiDate},{'KPI_NAME':kpiName}]},{'_id':False})))
        if kpiData_df.empty:return('NoData')
        if kpiData_df.empty:return('NoData')
        kpiData_df.fillna('',inplace=True)
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==11,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'Site']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:8]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==10,'TransmitterName']=kpiData_df['NE_NAME'].str[0:2]+kpiData_df['NE_NAME'].str[4:9]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'Site']=kpiData_df['NE_NAME'].str[:-1]
        kpiData_df.loc[kpiData_df['NE_NAME'].str.len()==7,'TransmitterName']=kpiData_df['NE_NAME']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if aras_df.empty:return('NoData')
        kpiData_df=kpiData_df.merge(aras_df,how='inner',left_on='NE_NAME',right_on='SectorName')
        if kpiData_df.empty:return('NoData')
        else:kpiData_df=kpiData_df[['DATE_KEY','NE_NAME','KPI_NAME','VALUE','Site','TransmitterName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        kpiData_df['LATITUDE']=kpiData_df['LATITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['LONGITUDE']=kpiData_df['LONGITUDE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['AZIMUTH']=kpiData_df['AZIMUTH'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df['VALUE']=kpiData_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        kpiData_df:pd.DataFrame=kpiData_df[((kpiData_df['Site'].str[2]=='0')|(kpiData_df['Site'].str[2]=='1')|(kpiData_df['Site'].str[2]=='2')|(kpiData_df['Site'].str[2]=='3')|(kpiData_df['Site'].str[2]=='4'))&(kpiData_df['LATITUDE']!=0)&(kpiData_df['LATITUDE']!='')&(kpiData_df['LONGITUDE']!=0)&(kpiData_df['LONGITUDE']!='')&(kpiData_df['AZIMUTH']!='')&(~pd.to_numeric(kpiData_df['AZIMUTH'],errors='coerce').isna())&(kpiData_df['VALUE']!='')&(~pd.to_numeric(kpiData_df['VALUE'],errors='coerce').isna())&(kpiData_df['TransmitterName']!='')&(kpiData_df['KPI_NAME']==kpiName)].copy()
        kpiData_df=kpiData_df.drop_duplicates(subset='TransmitterName',keep='first')
        kpiData_df.reset_index(inplace=True,drop=True)
        if kpiData_df.empty:return('NoData')
        kpiData_df['VALUE']=kpiData_df.groupby(['TransmitterName'])['VALUE'].transform('mean')
        heatmapLegendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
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
        with open(heatmapFilePath,'w',encoding='utf-8') as f:json.dump(geojsoDict,f,ensure_ascii=False)
        kmlLegendsList=list(myclient['KPILegends']['KMLLegends'].find({'$and':[{'kpiName':kpiName},{'agg':aggType},{'kpiLevel':'sectorLevel'}]},{'_id':False,'thresholdList':True,'colorList':True,'direction':True}))
        if len(kmlLegendsList)==0:return('NoData')
        kmlLayerThresholdList=kmlLegendsList[0]['thresholdList']
        kmlLayerColorList=kmlLegendsList[0]['colorList']
        kpiType=kmlLegendsList[0]['direction']
        kmlData_df=kpiData_df[['Site','TransmitterName','LATITUDE','LONGITUDE','AZIMUTH','VALUE']].copy()
        kmlData_df.rename(columns={'TransmitterName':'SectorName'},inplace=True)
        kmlData_df=kmlData_df.drop_duplicates()
        kmlData_df.reset_index(inplace=True,drop=True)
        if kpiType=='N':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']<kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']>=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        if kpiType=='P':
            for i in range(0,len(kmlLayerThresholdList),1):kmlData_df.loc[((kmlData_df['VALUE']>kmlLayerThresholdList[i][0])&(kmlData_df['VALUE']<=kmlLayerThresholdList[i][1])),'color']=kmlLayerColorList[i]
        featuresDictList=[]
        for item in kmlData_df.to_dict(orient='records'):featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'PolygonValue':item['VALUE'],'color':item['color']},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainDict={'type':'FeatureCollection','fileName':fileId,'requestID':requestID,'features':featuresDictList}
        with open(kmlLayerFilePath,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile)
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
# agg='Daily'
# dateKey='20251130'
# timeKey='00'
# print(sectorKpiProcess('Export/','mongodb://localhost:27017/',{'provinceName':provinceName,'kpiName':kpiName,'agg':agg,'date':dateKey,'time':timeKey},'03e6151f-cf95-4999-afaf-be73c8f61440'))


def heatmapKpiList(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        if dataFilter['kpiLevel']=='sector':
            legendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'kpiLevel':'sectorLevel','agg':dataFilter['agg']},{'_id':False,'kpiName':True}))
            if len(legendsList)>0:
                kpiName_df=pd.DataFrame(legendsList)
                kpiNameList=list(dict.fromkeys(kpiName_df['kpiName'].values.tolist()))
            else:kpiNameList=[]
            return('ResponceOK',{'KPIName':kpiNameList})
        else:
            bandName=dataFilter.get('band','')
            if (bandName=='G900'):bandKey='1G'
            elif (bandName=='G1800'):bandKey='2G'
            elif (bandName=='U900'):bandKey='2U'
            elif (bandName=='U2100'):bandKey='1U'
            # elif (bandName=='L900'):bandKey='4L'
            elif (bandName=='L2600'):bandKey='1L'
            elif (bandName=='L1800'):bandKey='2L'
            elif (bandName=='L2100'):bandKey='3L'
            elif (bandName=='L2300'):bandKey='5L'
            elif (bandName=='N3500'):bandKey='1N'
            else:bandKey=''
            legendsList=list(myclient['KPILegends']['HeatmapLegends'].find({'$and':[{'bandKey':bandKey},{'kpiLevel':'cellLevel'}]},{'_id':False,'kpiName':True}))
            if len(legendsList)>0:
                kpiName_df=pd.DataFrame(legendsList)
                kpiNameList=list(dict.fromkeys(kpiName_df['kpiName'].values.tolist()))
            else:kpiNameList=[]
            return('ResponceOK',{'KPIName':kpiNameList})
    except:return('ValueError','ValueError')
# heatmapKpiList('mongodb://localhost:27017/','requestID')

def parsKpiNameList(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        legendsList=list(myclient['KPIData']['KPINameInfo'].find({'$and':[{'Vendor':dataFilter['Vendor']},{'Tec':dataFilter['Tec']}]},{'_id':False,'kpiName':True}))
        if len(legendsList)>0:
            kpiName_df=pd.DataFrame(legendsList)
            kpiNameList=list(dict.fromkeys(kpiName_df['kpiName'].values.tolist()))
        else:kpiNameList=[]
        return('ResponceOK',{'KPIName':kpiNameList})
    except:return('ValueError','ValueError')

# (mongoDbDataBaseUrl,reqBody,requestID)
def heatmapKmlSetLegend(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=dataFilter['provinceName']
        provincekey=provinceKeyExport(provinceName.lower())
        legendDataList=dataFilter['legendData']
        if len(legendDataList):
            for item in legendDataList:
                # print(item)
                if item['legendType']=='heatmap':
                    myclient['KPILegends']['Heatmap3'].delete_one({'$and':[{'provincekey':provincekey},{'kpiName':item['kpiName']},{'aggType':item['aggType']},{'bandKey':item['bandKey']}]})
                    thresholdList=[]
                    for i in range(1,10,1):
                        if i<=8:thresholdList.append([item['thresholdList_{}'.format(i-1)],item['thresholdList_{}'.format(i)]])
                        else:thresholdList.append([item['thresholdList_{}'.format(i-1)],str(10*float(item['thresholdList_{}'.format(i-1)]))])
                    dataDict={'provincekey':provincekey,'kpiName':item['kpiName'],'aggType':item['aggType'],'bandKey':item['bandKey'],'thresholdList':thresholdList,'colorList':['#000000','#6b0210','#df5115','#ffe600','#aaff00','#00ff00','#00ff80','#006eff','#0000ff']}
                    # colorList=['#000000','#6b0210','#df5115','#ffe600','#aaff00','#00ff00','#00ff80','#006eff','#0000ff']
                    myclient['KPILegends']['Heatmap4'].insert_one(dataDict)
                    # print(thresholdList)
                if item['legendType']=='kml':
                    myclient['KPILegends']['KML3'].delete_one({'$and':[{'provincekey':provincekey},{'kpiName':item['kpiName']},{'aggType':item['aggType']},{'bandKey':item['bandKey']}]})
                    thresholdList=[]
                    for i in range(1,7,1):
                        if i<=5:thresholdList.append([item['thresholdList_{}'.format(i-1)],item['thresholdList_{}'.format(i)]])
                        else:thresholdList.append([item['thresholdList_{}'.format(i-1)],str(10*float(item['thresholdList_{}'.format(i-1)]))])
                    dataDict={'provincekey':provincekey,'kpiName':item['kpiName'],'aggType':item['aggType'],'bandKey':item['bandKey'],'thresholdList':thresholdList,'colorList':['#000000','#ff0000','#ffc000','#ffff00','#00ff00','#00b0ff']}
                    # colorList=['#000000','#6b0210','#df5115','#ffe600','#aaff00','#00ff00','#00ff80','#006eff','#0000ff']
                    myclient['KPILegends']['KML4'].insert_one(dataDict)
                    # print(thresholdList)
        return('ResponceOK','Set legend')
        # print(dataFilter)
    # except:return('ValueError','ValueError')
        

# print(heatmapKmlSetLegend('mongodb://localhost:27017/',{'provinceName':'tehran','legendData':[{'legendType':'heatmap','kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','aggType':'H','bandKey':'1L','direction':'P','thresholdList_0':'-1','thresholdList_1':'2','thresholdList_2':'3','thresholdList_3':'4','thresholdList_4':'5','thresholdList_5':'7','thresholdList_6':'10','thresholdList_7':'20','thresholdList_8':'100','thresholdList_9':'10000'},{'legendType':'kml','kpiName':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','aggType':'H','bandKey':'1L','direction':'P','thresholdList_0':'-1','thresholdList_1':'3','thresholdList_2':'5','thresholdList_3':'6','thresholdList_4':'7','thresholdList_5':'10','thresholdList_6':'10000'}]},'requestID'))


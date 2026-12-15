import warnings
warnings.filterwarnings('ignore')
from datetime import datetime,timezone,timedelta
import sys,os,pymongo,time,zipfile,json
from geopy.distance import geodesic
from datetime import datetime,timezone,timedelta
import pandas as pd
import numpy as np
import geopandas as gpd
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
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')
earthRadius=6371000
earthRadius=6371000
polygonStep=2.5
def polygonGeneretor(latitude:float,longitude:float,minSize:float,maxSize:float,minAngel:float,maxAngel:float):
    coordinatesList,returnList=[],[]
    if minSize==0:
        coordinatesList.append([longitude,latitude])
        for az in np.arange(minAngel,maxAngel+polygonStep,polygonStep):
            endPoinTuple=geod.fwd(lats=latitude,lons=longitude,az=az,dist=maxSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        coordinatesList.append([longitude,latitude])
    else:
        for az in np.arange(minAngel,maxAngel+polygonStep,polygonStep):
            endPoinTuple=geod.fwd(lats=latitude,lons=longitude,az=az,dist=minSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        for az in np.arange(maxAngel,minAngel-polygonStep,-polygonStep):
            endPoinTuple=geod.fwd(lats=latitude,lons=longitude,az=az,dist=maxSize)
            coordinatesList.append([endPoinTuple[0],endPoinTuple[1]])
        startPoint=coordinatesList[0]
        coordinatesList.append(startPoint)
    returnList.append(coordinatesList)
    return(returnList)
def arasDbRead(mongoDbDataBaseUrl:str='mongodb://localhost:27017/',provinceName:str='tehran'):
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
def tzInfo(dateKey:str,timeKey:str):
    try:return(datetime(int(dateKey[:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(timeKey),0,tzinfo=timezone.utc))
    except:return('')
def getDbList(start_ts,end_ts):
    result=[]
    y,m=start_ts.year,start_ts.month
    end_y,end_m=end_ts.year,end_ts.month
    while (y<end_y)|((y==end_y)&(m<=end_m)):
        result.append(f'{y}{m:02d}')
        m+=1
        if m>12:
            m=1
            y+=1
    return result
def exportCellLevelDailyKpi(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        kpiName,startDate,startTime,endDate,endTime=dataFilter.get('kpiName',''),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CellLevel_Daily_{}'.format(item))
        pipeline=[{'$match':{'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        rows = [
            {'CellName': item['_id'],'value': record['y'],'datetime': record['x'],'DateKey': record['x'].strftime('%Y%m%d'),'TimeKey': record['x'].hour}
            for item in all_docs
            for record in item['data']
        ]
        df=pd.DataFrame(rows)[['DateKey','TimeKey','CellName','value']]
        return(df)
    except:return(pd.DataFrame(columns=['DateKey','TimeKey','CellName','value']))
# data_df=exportCellLevelDailyKpi({'kpiName':'L_RA_TA_UE_Index0(Hu_Cell)','startDate':'20260501','startTime':'0','endDate':'20260501','endTime':'0'})
def huaweiTAJsonData(folderPath:str,mongoDbDataBaseUrl:str,dataDict:dict,requestID:str):
    # try:
        # print(arasDbRead())
        kpiDate,siteName=dataDict['date'],str(dataDict['siteName']).upper()
        polygonSize=[[0,156],[156,312],[312,624],[624,1092],[1092,2000],[2000,3500],[3500,6700],[6700,14500],[14500,30000]]
        colorList=['#00ff00','#1fdf00','#3fc000','#5f9f00','#7f7f00','#9f5f00','#c03f00','#df1f00','#ff0000']
        colorList=['#00ff00',"#9bfc00","#96c000","#eeff01","#ffc400","#ff9900","#d14600","#ff2200",'#ff0000']
        kpiData_df=pd.DataFrame()
        for kpiName in [
            'L_RA_TA_UE_Index0(Hu_Cell)',
            'L_RA_TA_UE_Index1(Hu_Cell)',
            'L_RA_TA_UE_Index2(Hu_Cell)',
            'L_RA_TA_UE_Index3(Hu_Cell)',
            'L_RA_TA_UE_Index4(Hu_Cell)',
            'L_RA_TA_UE_Index5(Hu_Cell)',
            'L_RA_TA_UE_Index6(Hu_Cell)',
            'L_RA_TA_UE_Index7(Hu_Cell)',
            'L_RA_TA_UE_Index8(Hu_Cell)',
            # 'L_RA_TA_UE_Index9(Hu_Cell)',
            # 'L_RA_TA_UE_Index10(Hu_Cell)',
            # 'L_RA_TA_UE_Index11(Hu_Cell)'
            ]:
            data_df=exportCellLevelDailyKpi({'kpiName':kpiName,'startDate':kpiDate,'startTime':'0','endDate':kpiDate,'endTime':'0'})
            if data_df.empty:return(404,'Not found data.')
            data_df['siteName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:8]
            data_df['SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:9]
            data_df['kpiName']=kpiName
            data_df=data_df.loc[data_df['siteName']==siteName,['DateKey','siteName','SectorName','CellName','kpiName','value']].copy()
            data_df:pd.DataFrame=data_df.drop_duplicates()
            data_df.reset_index(inplace=True,drop=True)
            kpiData_df=pd.concat([kpiData_df,data_df])
        # kpiData_df['totalTA']=kpiData_df.groupby('CellName')['value'].transform('sum')
        # kpiData_df['TAPersentage']=100*kpiData_df['value']/kpiData_df['totalTA']
        aras_df=arasDbRead()
        kpiData_df=pd.merge(kpiData_df,aras_df,how='inner',on='SectorName')
        for i in range(0,9,1):kpiData_df.loc[kpiData_df['kpiName']=='L_RA_TA_UE_Index{}(Hu_Cell)'.format(i),['polygonSizeMin','polygonSizeMax','indexID','color']]=[polygonSize[i][0],polygonSize[i][1],i,colorList[i]]
        kpiData_df['LayerName']=kpiData_df['CellName'].str[2:4]+kpiData_df['CellName'].str[-1]
        kpiData_df['LayerNO']=kpiData_df.groupby('SectorName')['LayerName'].transform('nunique')
        kpiData_df['startAllAngel']=(kpiData_df['AZIMUTH']-5*kpiData_df['LayerNO'])
        kpiData_df['endAllAngel']=(kpiData_df['AZIMUTH']+5*kpiData_df['LayerNO'])
        for item in list(dict.fromkeys(kpiData_df['SectorName'].values.tolist())):
            Azimuth=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'AZIMUTH'].values.tolist()))[0]
            LayerNO=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerNO'].values.tolist()))[0]
            LayerList=list(dict.fromkeys(kpiData_df.loc[kpiData_df['SectorName']==str(item),'LayerName'].values.tolist()))
            startAllAngel=Azimuth-5*LayerNO
            if '1L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '1L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='1L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '2L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '2L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='2L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '3L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='3L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='3L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '5L1' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L1'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '5L2' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L2'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '5L3' in LayerList:kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L3'),'startAngel'],kpiData_df.loc[(kpiData_df['SectorName']==str(item))&(kpiData_df['LayerName']=='5L3'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
        mainDict={}
        kpiData_df.reset_index(inplace=True,drop=True)
        # print(kpiData_df)
        for item in list(dict.fromkeys(kpiData_df['SectorName'].values.tolist())):
            sectorTemp_df:pd.DataFrame=kpiData_df[kpiData_df['SectorName']==str(item)].copy()
            print(kpiData_df[kpiData_df['CellName']=='TH5L0147C3'])
            sectorTemp_df.reset_index(inplace=True,drop=True)
            featuerList=[]
            for subItem in list(dict.fromkeys(sectorTemp_df['CellName'].values.tolist())):
                temp_df=sectorTemp_df[sectorTemp_df['CellName']==str(subItem)].copy()
                temp_df=temp_df.sort_values('indexID')
                temp_df=temp_df.drop_duplicates()
                temp_df.reset_index(inplace=True,drop=True)
                if temp_df['value'].sum()==0:break
                temp_df['CumulativeTA']=temp_df['value'].cumsum()
                temp_df['TAPersentage']=100*temp_df['value']/temp_df['CumulativeTA'].max()
                temp_df['TAPersentage']=temp_df['TAPersentage'].round(2)
                blockValue=0
                x=0
                for element in temp_df.to_dict(orient='records'):
                    if blockValue>99:
                        # print(temp_df.head(7))
                        # print(element['CellName'])
                        # print(x)
                        break
                    if element['TAPersentage']<1:
                        opacityvalue=0.01
                        colorCode='#ffffff'
                    else:
                        opacityvalue=0.01*element['TAPersentage']
                        colorCode=element['color']
                    featuerList.append(
                        {
                        "type": "Feature",
                        'properties':{
                            'KPI_Date':element['DateKey'],
                            'CellName':element['CellName'],
                            'TA-Value':element['value'],
                            'CumulativeTA':element['CumulativeTA'],
                            'TAPersentage':element['TAPersentage'],
                            'fill':colorCode,
                            'fill-opacity':opacityvalue
                            },
                        "geometry":{
                            "type": "Polygon",
                            'coordinates':polygonGeneretor(element['LATITUDE'],element['LONGITUDE'],element['polygonSizeMin'],element['polygonSizeMax'],element['startAngel'],element['endAngel'])
                            }
                        }
                    )
                    x+=1
                    blockValue+=element['TAPersentage']
            mainDict[item]={'type':'FeatureCollection','fileName':siteName,'requestID':requestID,'features':featuerList}
        with open('{}/TA.json'.format(folderPath),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')
# for i in range(0,9,1):data_df.loc[data_df['KPI_NAME']=='L_RA_TA_UE_Index{}(Hu_Cell)'.format(i),['polygonSizeMin','polygonSizeMax','indexID','color']]=[polygonSize[i][0],polygonSize[i][1],i,colorList[i]]
# print(huaweiTAJsonData('Export',))



# def taDateListExort(dataDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/',requestID:str='requestID'):
def taDateListExort(mongoDbDataBaseUrl:str='mongodb://localhost:27017/',requestID:str='requestID'):
    try:
        endDate=datetime.now().date()
        currentDate=datetime.strptime('20260501','%Y%m%d').date()
        taDataList=[]
        while currentDate<endDate:
            taDataList.append(datetime.strftime(currentDate,'%Y%m%d'))
            currentDate+=timedelta(days=1)
        return('ResponceOK',{'taDate':taDataList})
    except:return('ValueError','OperationError')
# print(huaweiTAJsonData('Export','mongodb://localhost:27017/',{'vendorName':'Huawei','date':'20260717','provinceName':'TEHRAN','siteName':'th0147'},'zxsdfgsxdf'))
# taDateListExort()
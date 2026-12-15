import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
import pandas as pd
import numpy as np
from shapely.geometry import Polygon
import geopandas as gpd
from pyproj import Geod
geod=Geod(ellps='WGS84')
from decimal import Decimal

earthRadius=6371000
polygonStep=2.5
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

def taDateListExort(mongoDbDataBaseUrl:str,dataDict:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey=provinceKeyExport(str(dataDict['provinceName']).lower())
        vendorName=str(dataDict['vendorName'])
        taDataList=[]
        for element in myclient['KPIData'].list_collection_names():
            if element.startswith('{}_TA_'.format(vendorName)):taDataList.append(element.replace('{}_TA_'.format(vendorName),''))
        taDataList.sort()
        return('ResponceOK',{'taDate':taDataList})
    except:return('ValueError','OperationError')

# print(taDateListExort('mongodb://localhost:27017/',{'provinceName':'TEHRAN','vendorName':'Huawei'},'zxsdfgsxdf'))
def huaweiTAJsonData(folderPath:str,mongoDbDataBaseUrl:str,dataDict:dict,requestID:str):
    # try:
        sectorSizeInitOffset=50
        polygonSize=[[0,156],[156,312],[312,624],[624,1092],[1092,2000],[2000,3500],[3500,6700],[6700,14500],[14500,30000]]
        colorList=['#00ff00','#1fdf00','#3fc000','#5f9f00','#7f7f00','#9f5f00','#c03f00','#df1f00','#ff0000']
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provincekey,vendorName,kpiDate,siteName=provinceKeyExport(str(dataDict['provinceName']).lower()),dataDict['vendorName'],dataDict['date'],str(dataDict['siteName']).upper()
        planningDB='{}_Planning'.format(provincekey)
        kpiDataList=list(myclient['KPIData']['{}_TA_{}'.format(vendorName,kpiDate)].find({'$and':[{'Site':siteName},{'DATE_KEY':kpiDate}]},{'_id':False}))
        if len(kpiDataList)==0:return('NoData')
        kpiData_df=pd.DataFrame(kpiDataList)
        kpiData_df=kpiData_df[(kpiData_df['VALUE']!='')&(kpiData_df['KPI_NAME'].isin(['L_RA_TA_UE_Index0(Hu_Cell)','L_RA_TA_UE_Index1(Hu_Cell)','L_RA_TA_UE_Index2(Hu_Cell)','L_RA_TA_UE_Index3(Hu_Cell)','L_RA_TA_UE_Index4(Hu_Cell)','L_RA_TA_UE_Index5(Hu_Cell)','L_RA_TA_UE_Index6(Hu_Cell)','L_RA_TA_UE_Index7(Hu_Cell)','L_RA_TA_UE_Index8(Hu_Cell)']))].copy()
        if kpiData_df.empty:return('NoData')
        kpiData_df.reset_index(inplace=True,drop=True)
        lteData=pd.DataFrame(list(myclient[planningDB]['Lte'].find({'lteSiteName':siteName},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        data_df=lteData.merge(kpiData_df,how='inner',left_on='CellName',right_on='NE_NAME')
        if data_df.empty:return('NoData')
        data_df['Longitude']=data_df['Longitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['Latitude']=data_df['Latitude'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['Azimuth']=data_df['Azimuth'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df['VALUE']=data_df['VALUE'].apply(lambda x:to_float(x) if isDecimal(x) else '')
        data_df=data_df[(data_df['Longitude']!='')&(data_df['Latitude']!='')&(data_df['Azimuth']!='')&(data_df['VALUE']!='')].copy()
        data_df.reset_index(inplace=True,drop=True)
        if data_df.empty:return('NoData')
        # data_df.loc[data_df['KPI_NAME']=='L_RA_TA_UE_Index0(Hu_Cell)',['polygonSizeMin','polygonSizeMax','indexID']]=[0,sectorSizeInitOffset,0]
        # for i in range(1,12,1):data_df.loc[data_df['KPI_NAME']=='L_RA_TA_UE_Index{}(Hu_Cell)'.format(i),['polygonSizeMin','polygonSizeMax','indexID']]=[sectorSizeInitOffset+25*(i-1),sectorSizeInitOffset+25*i,i]
        for i in range(0,9,1):data_df.loc[data_df['KPI_NAME']=='L_RA_TA_UE_Index{}(Hu_Cell)'.format(i),['polygonSizeMin','polygonSizeMax','indexID','color']]=[polygonSize[i][0],polygonSize[i][1],i,colorList[i]]
        data_df['SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:9]
        data_df['LayerName']=data_df['CellName'].str[2:4]+data_df['CellName'].str[-1]
        data_df['LayerNO']=data_df.groupby('SectorName')['LayerName'].transform('nunique')
        data_df['startAllAngel']=(data_df['Azimuth']-5*data_df['LayerNO'])
        data_df['endAllAngel']=(data_df['Azimuth']+5*data_df['LayerNO'])
        for item in list(dict.fromkeys(data_df['SectorName'].values.tolist())):
            Azimuth=list(dict.fromkeys(data_df.loc[data_df['SectorName']==str(item),'Azimuth'].values.tolist()))[0]
            LayerNO=list(dict.fromkeys(data_df.loc[data_df['SectorName']==str(item),'LayerNO'].values.tolist()))[0]
            LayerList=list(dict.fromkeys(data_df.loc[data_df['SectorName']==str(item),'LayerName'].values.tolist()))
            startAllAngel=Azimuth-5*LayerNO
            if '1L1' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='1L1'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='1L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '1L2' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='1L2'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='1L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '2L1' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='2L1'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='2L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '2L2' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='2L2'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='2L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '3L1' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='3L1'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='3L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '5L1' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='5L1'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='5L1'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
            if '5L2' in LayerList:data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='5L2'),'startAngel'],data_df.loc[(data_df['SectorName']==str(item))&(data_df['LayerName']=='5L2'),'endAngel'],startAllAngel=startAllAngel,startAllAngel+10,startAllAngel+10
        mainDict={}
        # data_df=data_df[data_df['SectorName']=='TH0290A'].copy()
        data_df.reset_index(inplace=True,drop=True)
        for item in list(dict.fromkeys(data_df['SectorName'].values.tolist())):
            sectorTemp_df=data_df[data_df['SectorName']==str(item)].copy()
            sectorTemp_df.reset_index(inplace=True,drop=True)
            featuerList=[]
            for subItem in list(dict.fromkeys(sectorTemp_df['CellName'].values.tolist())):
                # print(subItem)
                temp_df=sectorTemp_df[sectorTemp_df['CellName']==str(subItem)].copy()
                temp_df=temp_df.sort_values('indexID')
                temp_df=temp_df.drop_duplicates()
                temp_df.reset_index(inplace=True,drop=True)
                temp_df['CumulativeTA']=temp_df['VALUE'].cumsum()
                temp_df['TAPersentage']=100*temp_df['VALUE']/temp_df['CumulativeTA'].max()
                temp_df['TAPersentage']=temp_df['TAPersentage'].round(2)
                for element in temp_df.to_dict(orient='records'):
                    featuerList.append({"type": "Feature",'properties':{'KPI_Date':element['DATE_KEY'],'CellName':element['CellName'],'TA-Value':element['VALUE'],'CumulativeTA':element['CumulativeTA'],'TAPersentage':element['TAPersentage'],'fill':element['color'],'fill-opacity':0.01*element['TAPersentage']},"geometry": {"type": "Polygon",'coordinates':polygonGeneretor(element['Latitude'],element['Longitude'],element['polygonSizeMin'],element['polygonSizeMax'],element['startAngel'],element['endAngel'])}})
            mainDict[item]={'type':'FeatureCollection','fileName':siteName,'requestID':requestID,'features':featuerList}
            # print(item)
        with open('{}/TA.json'.format(folderPath),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')

# taJsonData('cccccc.json','mongodb://localhost:27017/',{'vendorName':'Huawei','date':'20251015','provinceName':'TEHRAN','siteName':'th0290'},'zxsdfgsxdf')
# print(taJsonData('cccccc.json','mongodb://localhost:27017/',{'vendor':'Huawei','date':'20251015','provinceName':'TEHRAN','siteName':'th1497'},'zxsdfgsxdf')) 
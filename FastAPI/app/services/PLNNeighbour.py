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

@offload
def planinngNeigbourJsonExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        siteName=str(reqBody['SiteName']).upper()
        neighbourData_df=pd.DataFrame(list(myclient[dbName]['Neighbour'].find({'$or':[{'SourceSite':siteName},{'DestinationSite':siteName}]},{'_id':False,'SourceCellName':True,'DestinationCellName':True,'SourceSite':True,'DestinationSite':True})))
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        cellData_df=pd.DataFrame()
        # neighbourData_df=pd.DataFrame()
        if not neighbourData_df.empty:
            SourceCellNameList=list(dict.fromkeys(neighbourData_df['SourceSite'].values.tolist()+neighbourData_df['DestinationSite'].values.tolist()))
            gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if not gsmData_df.empty:
                gsmData_df['SectorName']=gsmData_df['CellName']
                gsmData_df=gsmData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
            else:gsmData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
            umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if not umtsData_df.empty:
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]
                umtsData_df=umtsData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
            else:umtsData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
            lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if not lteData_df.empty:
                lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]
                lteData_df=lteData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
            else:lteData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
            cellData_df=pd.concat([gsmData_df,umtsData_df,lteData_df],axis=0)
            cellData_df=cellData_df.drop_duplicates(subset=['SectorName'],keep='first')
            cellData_df.reset_index(inplace=True,drop=True)
        else:
            neighbourData_df=pd.DataFrame(columns=['SourceCellName','DestinationCellName','SourceSite','DestinationSite'])
            gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if not gsmData_df.empty:
                gsmData_df['SectorName']=gsmData_df['CellName']
                gsmData_df=gsmData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
            else:gsmData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
            umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if not umtsData_df.empty:
                umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]
                umtsData_df=umtsData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
            else:umtsData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
            lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
            if not lteData_df.empty:
                lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]
                lteData_df=lteData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
            else:lteData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
            cellData_df=pd.concat([gsmData_df,umtsData_df,lteData_df],axis=0)
            cellData_df=cellData_df.drop_duplicates(subset=['SectorName'],keep='first')
            cellData_df.reset_index(inplace=True,drop=True)
        geoJson={}
        if not cellData_df.empty:
            cellData_df['Longitude']=cellData_df['Longitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
            cellData_df['Latitude']=cellData_df['Latitude'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
            cellData_df['Azimuth']=cellData_df['Azimuth'].apply(lambda x:str(float(x)) if isDecimal(x) else '')
            cellData_df=cellData_df[(cellData_df['Longitude']!='')&(cellData_df['Latitude']!='')&(cellData_df['Azimuth']!='')].copy()
            cellData_df=cellData_df.drop_duplicates()
            cellData_df.reset_index(inplace=True,drop=True)
        if not cellData_df.empty:
            cellData_df['SiteName']=cellData_df['SectorName'].str[:-1]
            cellData_df['color']='#00ffff'
            cellData_df.loc[cellData_df['SiteName']==siteName,'color']='#ff6600'
            cellData_df['SectorSize']=3
            cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='A'),'SectorSize']=1
            cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='B'),'SectorSize']=3
            cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='C'),'SectorSize']=5
            cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='D'),'SectorSize']=7
            featuresDictList=[]
            for item in cellData_df.to_dict(orient='records'):
                if ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='A'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=70)
                elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='B'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
                elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='C'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=30)
                elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='D'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=10)
                else:endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
                featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]],'targetLteSectorNameList':list(dict.fromkeys(list(neighbourData_df.loc[neighbourData_df['SourceCellName']==item['SectorName'],'DestinationCellName'])))},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['SectorSize'],item['Latitude'],item['Longitude'],item['Azimuth'])}})
            geoJson={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Neighbour','requestID':requestID,'features':featuresDictList}
        else:print('return not found data')
        finalJsonDataDict={'Neighbour':geoJson}
        with open('{}/Export.json'.format(folderAddress),'w',encoding='utf-8') as outfile:json.dump(finalJsonDataDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')
  
# planinngNeigbourJsonExport('Export','mongodb://localhost:27017/','Tehran',{'SiteName':'th1053','provinceName':'Tehran'},'xdfgxdsf')

@offload
def planinngNeigbourJsonEdit(mongoDbDataBaseUrl:str,reqBody:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(str(reqBody['provinceName']).upper())
        insertedNeighbourDataDfLen=0
        dataDict=reqBody['data']
        rows=[(k,v) for d in dataDict for k,v in d.items()]
        firstData_df=pd.DataFrame(rows,columns=['SourceCellName','DestinationCellName'])
        firstData_df=firstData_df.explode('DestinationCellName').reset_index(drop=True)
        firstData_df['SourceSite']=firstData_df['SourceCellName'].str[:-1]
        firstData_df['DestinationSite']=firstData_df['DestinationCellName'].str[:-1]
        secondData_df=firstData_df.copy()
        secondData_df.rename(columns={'SourceCellName':'DestinationCellName','DestinationCellName':'SourceCellName','SourceSite':'DestinationSite','DestinationSite':'SourceSite'},inplace=True)
        neighbourData_df=pd.concat([firstData_df,secondData_df],axis=0)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True) 
        sourceCellNameList=list(dict.fromkeys(firstData_df['SourceCellName'].values.tolist()))
        if not neighbourData_df.empty:
            myclient[dbName]['Neighbour'].delete_many({'SourceSite':{'$in':sourceCellNameList}})
            myclient[dbName]['Neighbour'].delete_many({'DestinationSite':{'$in':sourceCellNameList}})
            insertedNeighbourDataDfLenInfo=myclient[dbName]['Neighbour'].insert_many(neighbourData_df.to_dict(orient='records'))
            insertedNeighbourDataDfLen=len(list(insertedNeighbourDataDfLenInfo.inserted_ids))
            return('ResponceOK','{} Neighbour is import successfully.'.format(insertedNeighbourDataDfLen))
        else:return('ResponceOK','{} Neighbour is import successfully.'.format(insertedNeighbourDataDfLen))
    except:return('ValueError','OperationError')

# reqDict={"provinceName":"tehran","data":[{"TH1053A":["TH0740C","TH0740B","TH2128A","TH2899A","TH2872C","TH2872A","TH2761C","TH1053D","TH2123A","TH0235C","TH2899B","TH2134B","TH2128C","TH2128B","TH0742C","TH0742A","TH0507C","TH0507B","TH0507A","TH1053C","TH1053B"]},{"TH1053B":["TH1903A","TH0740B","TH0507C","TH2123B","TH2872C","TH2872B","TH2872A","TH2761C","TH2761B","TH1053D","TH2123A","TH0235C","TH0235B","TH0235A","TH2128C","TH2128B","TH2128A","TH0742C","TH0742B","TH1899C","TH1899B","TH0146D","TH0146C","TH0146B","TH1053C","TH1899A","TH1053A"]}]}
# print(planinngNeigbourJsonEdit('mongodb://localhost:27017/',reqDict,'requestID'))
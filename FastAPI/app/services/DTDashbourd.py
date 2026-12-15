from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
from datetime import datetime,timedelta
import os,pymongo,math,json,zipfile,shutil,random
from scipy.stats import gaussian_kde
from sklearn.cluster import DBSCAN
from geopy.distance import geodesic
from pyproj import Geod
geod=Geod(ellps='WGS84')
import pandas as pd
import numpy as np
from decimal import Decimal
serverErrorMsg='Server Error:An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir,09907616282) for support.'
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
def sectorPolygonGenerator(SiteName:str,Lat:float,Long:float,Azimuth:float):
    earthRadius=6371000
    if ((SiteName[2]=='0')|(SiteName[2]=='1')|(SiteName[2]=='2')|(SiteName[2]=='3')|(SiteName[2]=='8')|(SiteName[2]=='9')):ringRadius=50
    elif (SiteName[2]=='4')|(SiteName[2]=='7'):ringRadius=40                   
    elif (str(SiteName)[2]=='5'):ringRadius=30
    elif (str(SiteName)[2]=='6'):ringRadius=30
    else:ringRadius=50
    coordinateList=[]
    coordinateList.append([float(Long),float(Lat)])
    az=float(Azimuth)+20
    for q in range(1,6,1):coordinateList.append([(Long+(180*ringRadius/(math.pi*earthRadius*math.cos(coordinateList[q-1][1]*math.pi/180)))*math.sin(math.pi*(az-(10*(q-1)))/180)),(Lat+(180*ringRadius/(math.pi*earthRadius))*math.cos(math.pi*(az-(10*(q-1)))/180))])
    coordinateList.append([float(Long),float(Lat)])
    return([coordinateList])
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
def masterData(tec:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        master_df=pd.DataFrame(columns=['SectorName'])
        if tec=='5G':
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
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SectorName':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['SectorName'])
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
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SectorName':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['SectorName'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            master_df.reset_index(inplace=True,drop=True)
        elif tec=='4G':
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
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SectorName':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['SectorName'])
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
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'SectorName':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['SectorName'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            master_df.reset_index(inplace=True,drop=True)
        elif tec=='3G':
            masterDate,masterCollectionName='',''
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('HuaweiUmtsMasterDB'):
                    if masterDate=='':
                        try:masterDate=int(str(item)[-8:])
                        except:continue
                    else:
                        try:
                            if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                        except:continue
            masterCollectionName='HuaweiUmtsMasterDB-{}'.format(masterDate)
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CELL':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CELL'])
            masterDate,masterCollectionName='',''
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('EricssonUmtsMasterDB'):
                    if masterDate=='':
                        try:masterDate=int(str(item)[-8:])
                        except:continue
                    else:
                        try:
                            if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                        except:continue
            masterCollectionName='EricssonUmtsMasterDB-{}'.format(masterDate)
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CELL':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CELL'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            master_df.reset_index(inplace=True,drop=True)
        elif tec=='2G':
            masterDate,masterCollectionName='',''
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('HuaweiGsmMasterDB'):
                    if masterDate=='':
                        try:masterDate=int(str(item)[-8:])
                        except:continue
                    else:
                        try:
                            if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                        except:continue
            masterCollectionName='HuaweiGsmMasterDB-{}'.format(masterDate)
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CELL':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CELL'])
            masterDate,masterCollectionName='',''
            for item in myclient['TH_MasterDB'].list_collection_names():
                if item.startswith('EricssonGsmMasterDB'):
                    if masterDate=='':
                        try:masterDate=int(str(item)[-8:])
                        except:continue
                    else:
                        try:
                            if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                        except:continue
            masterCollectionName='EricssonGsmMasterDB-{}'.format(masterDate)
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CELL':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CELL'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            master_df.reset_index(inplace=True,drop=True)
        if 'CELL' in master_df.columns.tolist():master_df.rename(columns={'CELL':'SectorName'},inplace=True)
        master_df=master_df.drop_duplicates(subset='SectorName',keep='first')
        master_df.reset_index(inplace=True,drop=True)
        return master_df
    except:return(pd.DataFrame(columns=['SectorName']))
# print(masterData('4'))
@offload
def dtSectorDataToJsonLayer(folderPath:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        folderPath=f'{folderPath}/{requestID}'
        os.makedirs(folderPath,exist_ok=True)
        provinceName:str=reqBody.get('provinceName','Tehran')
        tec:str=reqBody.get('tec','')
        masterData_df=masterData(tec)
        aras_df:pd.DataFrame=arasDbRead()[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']]
        aras_df.rename(columns={'LONGITUDE':'cell_long','LATITUDE':'cell_lat','AZIMUTH':'cell_az'},inplace=True)
        aras_df:pd.DataFrame=aras_df[['SectorName','cell_long','cell_lat','cell_az']].copy()
        aras_df.drop_duplicates(inplace=True)
        aras_df.reset_index(inplace=True,drop=True)
        data_df=pd.merge(masterData_df,aras_df,how='inner',on='SectorName')
        mainList=[]
        featuresDictList=[]
        for element in data_df.to_dict(orient='records'):
            featuresDictList.append({
                'type':'Feature',
                'properties':{
                    'sector_name':element['SectorName'],
                    'fill':'#ff00ff',
                },
                'geometry':{
                    'type':'Polygon',
                    'coordinates':sectorPolygonGenerator(element['SectorName'],element['cell_lat'],element['cell_long'],element['cell_az'])
                }
            })
        mainList.append({'type':'FeatureCollection','layer_name':'sectorLayer','features':featuresDictList})
        with open(f'{folderPath}/sectorLayer.json','w') as outfile:json.dump({'dataList':mainList},outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderPath)
        return(200,f'{requestID}.zip')
    except:return(500,serverErrorMsg)
# dtSectorDataToJsonLayer('D:/Backend/Backend_V1.1/Export/Dashboard/DT/aaaaa',{'provinceName':'tehran','tec':'4G'},'')
@offload
def dtRawDataToJsonLayer(folderPath:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        folderPath=f'{folderPath}/{requestID}'
        os.makedirs(folderPath,exist_ok=True)
        provinceName:str=reqBody.get('provinceName','Tehran')
        dt_id:str=reqBody.get('id','')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        layer:list[str]=reqBody.get('layer',[])
        def strToFloat(s):
            try:return(float(s))
            except:return(np.inf)
        rsrpThreshholdList:list=reqBody.get('RSRP',['',''])
        rsrpThreshholdList[0]=strToFloat(rsrpThreshholdList[0])
        rsrpThreshholdList[1]=strToFloat(rsrpThreshholdList[1])
        if rsrpThreshholdList[0]==np.inf:rsrpThreshholdList[0]=-np.inf
        rsrqThreshholdList:list=reqBody.get('RSRQ',['',''])
        rsrqThreshholdList[0]=strToFloat(rsrqThreshholdList[0])
        rsrqThreshholdList[1]=strToFloat(rsrqThreshholdList[1])
        if rsrqThreshholdList[0]==np.inf:rsrqThreshholdList[0]=-np.inf
        sinrThreshholdList:list=reqBody.get('SINR',['',''])
        sinrThreshholdList[0]=strToFloat(sinrThreshholdList[0])
        sinrThreshholdList[1]=strToFloat(sinrThreshholdList[1])
        if sinrThreshholdList[0]==np.inf:sinrThreshholdList[0]=-np.inf
        provinceKey=provinceKeyExport(provinceName.lower())
        colorList=['#0000ff','#0080ff','#00ffff','#00ff00','#80ff00','#ffff00','#ffc000','#ff8000','#ff4000','#ff0000','#800000','#000000']
        if kpi=='UE_RSRP':thresholdList=[[np.inf,-82.92],[-82.92,-85.83],[-85.83,-88.75],[-88.75,-91.67],[-91.67,-94.58],[-94.58,-97.5],[-97.5,-100.42],[-100.42,-103.33],[-103.33,-106.25],[-106.25,-109.17],[-109.17,-112.08],[-112.08,-np.inf]]
        elif kpi=='UE_RSRQ':thresholdList=[[np.inf,-9],[-9,-10],[-10,-11],[-11,-12],[-12,-13],[-13,-14],[-14,-15],[-15,-16],[-16,-17],[-17,-18],[-18,-19],[-19,-np.inf]]
        elif kpi=='UE_SINR':thresholdList=[[np.inf,20.00],[20.00,15.00],[15.00,10.00],[10.00,6.00],[6.00,3.00],[3.00,0.00],[0.00,-3.00],[-3.00,-7.00],[-7.00,-10.00],[-10.00,-12.00],[-12.00,-15.00],[-15.00,-np.inf]]
        pipeline=[
            {
                '$match':{
                    'Layer':{
                        '$in':layer
                        },
                    'LTE_UE_RSRP':{
                        '$gte':rsrpThreshholdList[0],
                        '$lte':rsrpThreshholdList[1]
                        },
                    'LTE_UE_RSRQ':{
                        '$gte':rsrqThreshholdList[0],
                        '$lte':rsrqThreshholdList[1]
                        },
                    'LTE_UE_SINR':{
                        '$gte':sinrThreshholdList[0],
                        '$lte':sinrThreshholdList[1]
                        },
                    }
                },{
                    '$group':{
                        '_id':'$Layer',
                        'data':{
                            '$push':{
                                'ts':'$Time',
                                'cell':'$SectorName',
                                'sample_long':'$Longitude',
                                'sample_lat':'$Latitude',
                                'UE_RSRP':'$LTE_UE_RSRP',
                                'UE_RSRQ':'$LTE_UE_RSRQ',
                                'UE_SINR':'$LTE_UE_SINR',
                                'cell_long':'$cell_long',
                                'cell_lat':'$cell_lat',
                                'cell_az':'$cell_az',
                                'distance':'$Distance',
                                }
                            }
                        }
                    }
                ]
        docs=myclient[f'{provinceKey}_DT'][dt_id].aggregate(pipeline,allowDiskUse=True)
        data_df=pd.json_normalize(docs,record_path='data',meta=['_id'])
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(404,'Not found data.')
        data_df['lteCellName']=data_df['cell'].str[0:2]+data_df['_id'].str[0:2]+data_df['cell'].str[2:]+data_df['_id'].str[-1]
        sample_count=len(data_df['cell'])
        cell_count=len(data_df['lteCellName'].unique().tolist())
        sector_count=len(data_df['cell'].unique().tolist())
        site_count=len(data_df['cell'].str[:-1].unique().tolist())
        rsrp_average=round(data_df['UE_RSRP'].mean(),2)
        rsrq_average=round(data_df['UE_RSRQ'].mean(),2)
        sinr_average=round(data_df['UE_SINR'].mean(),2)
        start_dateTime:datetime=data_df['ts'].min()
        start_dateTime=start_dateTime.strftime('%Y%m%d_%H:%M')
        end_dateTime:datetime=data_df['ts'].max()
        end_dateTime=end_dateTime.strftime('%Y%m%d_%H:%M')
        for i in range(0,len(colorList),1):data_df.loc[((data_df[kpi]<=thresholdList[i][0])&(data_df[kpi]>thresholdList[i][1])),'fill']=colorList[i]
        data_df.sort_values('ts')
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        mainList=[]
        for layer_name in layer:
            temp_df=data_df[data_df['_id']==layer_name].copy()
            temp_df.drop_duplicates(inplace=True)
            temp_df.reset_index(drop=True,inplace=True)
            featuresDictList=[]
            for element in temp_df.to_dict(orient='records'):
                featuresDictList.append({
                    'type':'Feature',
                    'properties':{
                        'ts':element['ts'].strftime('%Y-%m-%d_%H:%M:%S'),
                        'serving_cell':element['cell'],
                        kpi:element[kpi],
                        'distance':element['distance'],
                        'center_point':geod.fwd(lats=element['cell_lat'],lons=element['cell_long'],az=math.floor(element['cell_az']),dist=25)[:-1],
                        'fill':element['fill'],
                        # 'marker-color':element['fill'],
                    },
                    'geometry':{
                        'type':'Point',
                        'coordinates':[
                            element['sample_long'],
                            element['sample_lat']
                        ]
                    }
                })
            mainList.append({'type':'FeatureCollection','layer_name':f'{layer_name}','features':featuresDictList})
        # with open('testFolder/dataLayer.json','w') as outfile:json.dump({'dataList':mainList},outfile,indent=4)
        with open(f'{folderPath}/dataLayer.json','w') as outfile:json.dump({'Samples':sample_count,'Serving Cells':cell_count,'Serving Sectors':sector_count,'Serving Sites':site_count,'Avg. RSRP':rsrp_average,'Avg. RSRQ':rsrq_average,'Avg. SINR':sinr_average,'Test Times':f'{start_dateTime} {end_dateTime}','dataList':mainList},outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderPath)
        return(200,f'{requestID}.zip')
    except:return(500,serverErrorMsg)
# print(dtRawDataToJsonLayer('D:/Backend/Backend_V1.1/Export/Dashboard/DT/aaaaa',{'provinceName':'tehran','id':'DT_ID','layer':['1L1','1L2','3L1','2L1','2L2'],'RSRP':['',''],'RSRQ':['',''],'SINR':['',''],'kpi':'SINR'},'requestID'))
@offload
def dtRawDataLegend(reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName:str=reqBody.get('provinceName','Tehran')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        provinceKey=provinceKeyExport(provinceName.lower())
        colorList=['#0000ff','#0080ff','#00ffff','#00ff00','#80ff00','#ffff00','#ffc000','#ff8000','#ff4000','#ff0000','#800000','#000000']
        if kpi=='UE_RSRP':thresholdList=[[np.inf,-82.92],[-82.92,-85.83],[-85.83,-88.75],[-88.75,-91.67],[-91.67,-94.58],[-94.58,-97.5],[-97.5,-100.42],[-100.42,-103.33],[-103.33,-106.25],[-106.25,-109.17],[-109.17,-112.08],[-112.08,-np.inf]]
        elif kpi=='UE_RSRQ':thresholdList=[[np.inf,-9],[-9,-10],[-10,-11],[-11,-12],[-12,-13],[-13,-14],[-14,-15],[-15,-16],[-16,-17],[-17,-18],[-18,-19],[-19,-np.inf]]
        elif kpi=='UE_SINR':thresholdList=[[np.inf,20.00],[20.00,15.00],[15.00,10.00],[10.00,6.00],[6.00,3.00],[3.00,0.00],[0.00,-3.00],[-3.00,-7.00],[-7.00,-10.00],[-10.00,-12.00],[-12.00,-15.00],[-15.00,-np.inf]]
        thresholdList=[[None if np.isinf(x) else x for x in row] for row in thresholdList]
        mainReturnList=[]
        for i in range(0,len(colorList),1):mainReturnList.append({'colorCode':colorList[i],'thrRange':thresholdList[i]})
        return(200,mainReturnList)
    except:return(500,serverErrorMsg)
@offload
def dtCarrierRawDataToJson(folderPath:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        folderPath=f'{folderPath}/{requestID}'
        os.makedirs(folderPath,exist_ok=True)
        provinceName:str=reqBody.get('provinceName','Tehran')
        dt_id:str=reqBody.get('id','')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        layer:list[str]=reqBody.get('layer',[])
        def strToFloat(s):
            try:return(float(s))
            except:return(np.inf)
        rsrpThreshholdList:list=reqBody.get('RSRP',['',''])
        rsrpThreshholdList[0]=strToFloat(rsrpThreshholdList[0])
        rsrpThreshholdList[1]=strToFloat(rsrpThreshholdList[1])
        if rsrpThreshholdList[0]==np.inf:rsrpThreshholdList[0]=-np.inf
        rsrqThreshholdList:list=reqBody.get('RSRQ',['',''])
        rsrqThreshholdList[0]=strToFloat(rsrqThreshholdList[0])
        rsrqThreshholdList[1]=strToFloat(rsrqThreshholdList[1])
        if rsrqThreshholdList[0]==np.inf:rsrqThreshholdList[0]=-np.inf
        sinrThreshholdList:list=reqBody.get('SINR',['',''])
        sinrThreshholdList[0]=strToFloat(sinrThreshholdList[0])
        sinrThreshholdList[1]=strToFloat(sinrThreshholdList[1])
        if sinrThreshholdList[0]==np.inf:sinrThreshholdList[0]=-np.inf
        provinceKey=provinceKeyExport(provinceName.lower())
        pipeline=[
            {
                '$match':{
                    'Layer':{
                        '$in':layer
                        },
                    'LTE_UE_RSRP':{
                        '$gte':rsrpThreshholdList[0],
                        '$lte':rsrpThreshholdList[1]
                        },
                    'LTE_UE_RSRQ':{
                        '$gte':rsrqThreshholdList[0],
                        '$lte':rsrqThreshholdList[1]
                        },
                    'LTE_UE_SINR':{
                        '$gte':sinrThreshholdList[0],
                        '$lte':sinrThreshholdList[1]
                        },
                    }
                },{
                    '$group':{
                        '_id':'$Layer',
                        'data':{
                            '$push':{
                                'ts':'$Time',
                                'cell':'$SectorName',
                                'sample_long':'$Longitude',
                                'sample_lat':'$Latitude',
                                'UE_RSRP':'$LTE_UE_RSRP',
                                'UE_RSRQ':'$LTE_UE_RSRQ',
                                'UE_SINR':'$LTE_UE_SINR',
                                'cell_long':'$cell_long',
                                'cell_lat':'$cell_lat',
                                'cell_az':'$cell_az',
                                'distance':'$Distance',
                                }
                            }
                        }
                    }
                ]
        docs=myclient[f'{provinceKey}_DT'][dt_id].aggregate(pipeline,allowDiskUse=True)
        data_df=pd.json_normalize(docs,record_path='data',meta=['_id'])
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(404,'Not found data.')
        colorDict={'1L1':'#0000ff','1L2':'#00ffff','2L1':'#00ff00','2L2':'#80ff00','3L1':'#ff00ff','5L1':'#ff8000','5L2':'#ff0000','5L3':'#800000'}
        # data_df['fill']='#ffffff'
        for item in colorDict.keys():data_df.loc[data_df['_id']==item,'fill']=colorDict.get(item,'#ffffff')
        mainList=[]
        featuresDictList=[]
        for element in data_df.to_dict(orient='records'):
            featuresDictList.append({
                'type':'Feature',
                'properties':{
                    'layer_name':element['_id'],
                    'fill':element['fill']
                },
                'geometry':{
                    'type':'Point',
                    'coordinates':[
                            element['sample_long'],
                            element['sample_lat']
                        ]
                }
            })
        mainList.append({'type':'FeatureCollection','layer_name':'CarrierLayer','features':featuresDictList})
        with open(f'{folderPath}/CarrierLayer.json','w') as outfile:json.dump({'dataList':mainList},outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderPath)
        return(200,f'{requestID}.zip')
    except:return(500,serverErrorMsg)
# print(dtCarrierRawDataToJson('D:/Backend/Backend_V1.1/Export/Dashboard/DT/aaaaa',{'provinceName':'tehran','id':'DT_ID','layer':['1L1','1L2','3L1','2L1','2L2'],'RSRP':['',''],'RSRQ':['',''],'SINR':['',''],'kpi':'SINR'},'requestID'))
@offload
def dtPCIRawDataToJson(folderPath:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        folderPath=f'{folderPath}/{requestID}'
        os.makedirs(folderPath,exist_ok=True)
        provinceName:str=reqBody.get('provinceName','Tehran')
        dt_id:str=reqBody.get('id','')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        layer:list[str]=reqBody.get('layer',[])
        def strToFloat(s):
            try:return(float(s))
            except:return(np.inf)
        rsrpThreshholdList:list=reqBody.get('RSRP',['',''])
        rsrpThreshholdList[0]=strToFloat(rsrpThreshholdList[0])
        rsrpThreshholdList[1]=strToFloat(rsrpThreshholdList[1])
        if rsrpThreshholdList[0]==np.inf:rsrpThreshholdList[0]=-np.inf
        rsrqThreshholdList:list=reqBody.get('RSRQ',['',''])
        rsrqThreshholdList[0]=strToFloat(rsrqThreshholdList[0])
        rsrqThreshholdList[1]=strToFloat(rsrqThreshholdList[1])
        if rsrqThreshholdList[0]==np.inf:rsrqThreshholdList[0]=-np.inf
        sinrThreshholdList:list=reqBody.get('SINR',['',''])
        sinrThreshholdList[0]=strToFloat(sinrThreshholdList[0])
        sinrThreshholdList[1]=strToFloat(sinrThreshholdList[1])
        if sinrThreshholdList[0]==np.inf:sinrThreshholdList[0]=-np.inf
        provinceKey=provinceKeyExport(provinceName.lower())
        pipeline=[
            {
                '$match':{
                    'Layer':{
                        '$in':layer
                        },
                    'LTE_UE_RSRP':{
                        '$gte':rsrpThreshholdList[0],
                        '$lte':rsrpThreshholdList[1]
                        },
                    'LTE_UE_RSRQ':{
                        '$gte':rsrqThreshholdList[0],
                        '$lte':rsrqThreshholdList[1]
                        },
                    'LTE_UE_SINR':{
                        '$gte':sinrThreshholdList[0],
                        '$lte':sinrThreshholdList[1]
                        },
                    }
                },{
                    '$group':{
                        '_id':'$Layer',
                        'data':{
                            '$push':{
                                'sample_long':'$Longitude',
                                'sample_lat':'$Latitude',
                                'UE_PCI':'$LTE_UE_PCI',
                                'cell_long':'$cell_long',
                                'cell_lat':'$cell_lat',
                                'cell_az':'$cell_az',
                                'distance':'$Distance',
                                }
                            }
                        }
                    }
                ]
        docs=myclient[f'{provinceKey}_DT'][dt_id].aggregate(pipeline,allowDiskUse=True)
        data_df=pd.json_normalize(docs,record_path='data',meta=['_id'])
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(404,'Not found data.')
        pciList=data_df['UE_PCI'].unique().tolist()
        colorList=['#%06X' % random.randint(0,0xFFFFFF) for _ in range(len(pciList))]
        for i in range(0,len(pciList),1):data_df.loc[data_df['UE_PCI']==pciList[i],'fill']=colorList[i]
        mainList=[]
        featuresDictList=[]
        for element in data_df.to_dict(orient='records'):
            featuresDictList.append({
                'type':'Feature',
                'properties':{
                    'PCI':element['UE_PCI'],
                    'distance':element['distance'],
                    'center_point':geod.fwd(lats=element['cell_lat'],lons=element['cell_long'],az=math.floor(element['cell_az']),dist=25)[:-1],
                    'fill':element['fill']
                },
                'geometry':{
                    'type':'Point',
                    'coordinates':[
                            element['sample_long'],
                            element['sample_lat']
                        ]
                }
            })
        mainList.append({'type':'FeatureCollection','layer_name':'PCILayer','features':featuresDictList})
        with open(f'{folderPath}/PCILayer.json','w') as outfile:json.dump({'dataList':mainList},outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderPath)
        return(200,f'{requestID}.zip')
    except:return(500,serverErrorMsg)
# print(dtPCIRawDataToJson('D:/Backend/Backend_V1.1/Export/Dashboard/DT/aaaaa',{'provinceName':'tehran','id':'DT_ID','layer':['1L1','1L2','3L1','2L1','2L2'],'RSRP':['',''],'RSRQ':['',''],'SINR':['',''],'kpi':'SINR'},'requestID'))
@offload
def dtKpiPerDistanceGraph(reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        threshold_percent=0.01
        provinceName:str=reqBody.get('provinceName','Tehran')
        dt_id:str=reqBody.get('id','')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        layer:list[str]=reqBody.get('layer',[])
        def strToFloat(s):
            try:return(float(s))
            except:return(np.inf)
        rsrpThreshholdList:list=reqBody.get('RSRP',['',''])
        rsrpThreshholdList[0]=strToFloat(rsrpThreshholdList[0])
        rsrpThreshholdList[1]=strToFloat(rsrpThreshholdList[1])
        if rsrpThreshholdList[0]==np.inf:rsrpThreshholdList[0]=-np.inf
        rsrqThreshholdList:list=reqBody.get('RSRQ',['',''])
        rsrqThreshholdList[0]=strToFloat(rsrqThreshholdList[0])
        rsrqThreshholdList[1]=strToFloat(rsrqThreshholdList[1])
        if rsrqThreshholdList[0]==np.inf:rsrqThreshholdList[0]=-np.inf
        sinrThreshholdList:list=reqBody.get('SINR',['',''])
        sinrThreshholdList[0]=strToFloat(sinrThreshholdList[0])
        sinrThreshholdList[1]=strToFloat(sinrThreshholdList[1])
        if sinrThreshholdList[0]==np.inf:sinrThreshholdList[0]=-np.inf
        provinceKey=provinceKeyExport(provinceName.lower())
        pipeline=[
            {
                '$match':{
                    'Layer':{
                        '$in':layer
                        },
                    'LTE_UE_RSRP':{
                        '$gte':rsrpThreshholdList[0],
                        '$lte':rsrpThreshholdList[1]
                        },
                    'LTE_UE_RSRQ':{
                        '$gte':rsrqThreshholdList[0],
                        '$lte':rsrqThreshholdList[1]
                        },
                    'LTE_UE_SINR':{
                        '$gte':sinrThreshholdList[0],
                        '$lte':sinrThreshholdList[1]
                        },
                    }
                },{
                    '$group':{
                        '_id':'$Layer',
                        'data':{
                            '$push':{
                                'kpi':f'$LTE_{kpi}',
                                'distance':'$Distance',
                                }
                            }
                        }
                    }
                ]
        docs=myclient[f'{provinceKey}_DT'][dt_id].aggregate(pipeline,allowDiskUse=True)
        data_df=pd.json_normalize(docs,record_path='data',meta=['_id'])
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(404,'Not found data.')
        data_df.rename(columns={'_id':'layer'},inplace=True)
        data_df['kpi']=data_df.groupby(['layer','distance'])['kpi'].transform('mean').round(3)
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        data_df.sort_values(['layer','distance'],inplace=True)
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        # def filter_tail_group(group,th=0.03):
        #     data=group['distance'].dropna().values
        #     if len(data)>5:
        #         kde=gaussian_kde(data)
        #         x=np.linspace(data.min(),data.max(),1000)
        #         d=kde(x)
        #         cut=x[np.where(d>=d.max()*th)[0][-1]]
        #         return group[group['distance']<=cut]
        #     return group
        # data_df=data_df.groupby('layer',group_keys=False).apply(filter_tail_group,th=0.02)
        # data_df.drop_duplicates(inplace=True)
        # data_df.reset_index(drop=True,inplace=True)
        
        # data_df=data_df.groupby('layer',group_keys=False).apply(lambda g:g[g['distance']<=g['distance'][DBSCAN(eps=0.99,min_samples=5).fit(g['distance'].values.reshape(-1,1)).labels_!=-1].max()] if len(g)>10 else g)
        # data_df.drop_duplicates(inplace=True)
        # data_df.reset_index(drop=True,inplace=True)
        data_df=data_df.groupby('layer',group_keys=False).apply(lambda g:g[g['distance']<=np.percentile(g['distance'],75)+3.5*(np.percentile(g['distance'],75)-np.percentile(g['distance'],25))] if len(g)>5 else g)
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True, inplace=True)
        result=[{'name':layer,'data':[{'x':row['distance'],'y':row['kpi']} for _,row in group.iterrows()]} for layer,group in data_df.groupby('layer')]
        return(200,result)
    except:return(500,serverErrorMsg)
# (dtKpiPerDistanceGraph({'provinceName':'tehran','id':'DT_ID','layer':['1L1',''],'RSRP':['',''],'RSRQ':['',''],'SINR':['',''],'kpi':'RSRP'},'requestID'))
# (dtKpiPerDistanceGraph({'provinceName':'tehran','id':'DT_ID','layer':['1L1','1L2','3L1','2L1','2L2'],'RS/RP':['',''],'RSRQ':['',''],'SINR':['',''],'kpi':'RSRP'},'requestID'))
@offload
def dtCountOfEachKpiValueGraph(reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName:str=reqBody.get('provinceName','Tehran')
        dt_id:str=reqBody.get('id','')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        layer:list[str]=reqBody.get('layer',[])
        def strToFloat(s):
            try:return(float(s))
            except:return(np.inf)
        rsrpThreshholdList:list=reqBody.get('RSRP',['',''])
        rsrpThreshholdList[0]=strToFloat(rsrpThreshholdList[0])
        rsrpThreshholdList[1]=strToFloat(rsrpThreshholdList[1])
        if rsrpThreshholdList[0]==np.inf:rsrpThreshholdList[0]=-np.inf
        rsrqThreshholdList:list=reqBody.get('RSRQ',['',''])
        rsrqThreshholdList[0]=strToFloat(rsrqThreshholdList[0])
        rsrqThreshholdList[1]=strToFloat(rsrqThreshholdList[1])
        if rsrqThreshholdList[0]==np.inf:rsrqThreshholdList[0]=-np.inf
        sinrThreshholdList:list=reqBody.get('SINR',['',''])
        sinrThreshholdList[0]=strToFloat(sinrThreshholdList[0])
        sinrThreshholdList[1]=strToFloat(sinrThreshholdList[1])
        if sinrThreshholdList[0]==np.inf:sinrThreshholdList[0]=-np.inf
        provinceKey=provinceKeyExport(provinceName.lower())
        pipeline=[
            {
                '$match':{
                    'Layer':{
                        '$in':layer
                        },
                    'LTE_UE_RSRP':{
                        '$gte':rsrpThreshholdList[0],
                        '$lte':rsrpThreshholdList[1]
                        },
                    'LTE_UE_RSRQ':{
                        '$gte':rsrqThreshholdList[0],
                        '$lte':rsrqThreshholdList[1]
                        },
                    'LTE_UE_SINR':{
                        '$gte':sinrThreshholdList[0],
                        '$lte':sinrThreshholdList[1]
                        },
                    }
                },{
                    '$group':{
                        '_id':'$Layer',
                        'data':{
                            '$push':{
                                'kpi':f'$LTE_{kpi}'
                                }
                            }
                        }
                    }
                ]
        docs=myclient[f'{provinceKey}_DT'][dt_id].aggregate(pipeline,allowDiskUse=True)
        data_df=pd.json_normalize(docs,record_path='data',meta=['_id'])
        # data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(404,'Not found data.')
        data_df.rename(columns={'_id':'layer'},inplace=True)
        data_df['kpi_count']=data_df.groupby(['layer','kpi'])['kpi'].transform('size')
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        data_df.sort_values(['layer','kpi'],inplace=True,ascending=[True,False])
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        result=[{'name':layer,'data':[{'x':row['kpi'],'y':row['kpi_count']} for _,row in group.iterrows()]} for layer,group in data_df.groupby('layer')]
        return(200,result)
    except:return(500,serverErrorMsg)
# print(dtCountOfEachKpiValueGraph({'provinceName':'tehran','id':'DT_ID','layer':['1L1','1L2','3L1','2L1','2L2'],'RS/RP':['',''],'RSRQ':['',''],'SINR':['',''],'kpi':'RSRP'},'requestID'))
@offload
def dtRawDataToCsvExport(folderPath:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        folderPath=f'{folderPath}/{requestID}'
        os.makedirs(folderPath,exist_ok=True)
        provinceName:str=reqBody.get('provinceName','Tehran')
        dt_id:str=reqBody.get('id','')
        tec:str=reqBody.get('tec','')
        kpi:str=reqBody.get('kpi','RSRP')
        kpi='UE_'+kpi
        layer:list[str]=reqBody.get('layer',[])
        def strToFloat(s):
            try:return(float(s))
            except:return(np.inf)
        rsrpThreshholdList:list=reqBody.get('RSRP',['',''])
        rsrpThreshholdList[0]=strToFloat(rsrpThreshholdList[0])
        rsrpThreshholdList[1]=strToFloat(rsrpThreshholdList[1])
        if rsrpThreshholdList[0]==np.inf:rsrpThreshholdList[0]=-np.inf
        rsrqThreshholdList:list=reqBody.get('RSRQ',['',''])
        rsrqThreshholdList[0]=strToFloat(rsrqThreshholdList[0])
        rsrqThreshholdList[1]=strToFloat(rsrqThreshholdList[1])
        if rsrqThreshholdList[0]==np.inf:rsrqThreshholdList[0]=-np.inf
        sinrThreshholdList:list=reqBody.get('SINR',['',''])
        sinrThreshholdList[0]=strToFloat(sinrThreshholdList[0])
        sinrThreshholdList[1]=strToFloat(sinrThreshholdList[1])
        if sinrThreshholdList[0]==np.inf:sinrThreshholdList[0]=-np.inf
        provinceKey=provinceKeyExport(provinceName.lower())
        pipeline=[
            {
                '$match':{
                    'Layer':{
                        '$in':layer
                        },
                    'LTE_UE_RSRP':{
                        '$gte':rsrpThreshholdList[0],
                        '$lte':rsrpThreshholdList[1]
                        },
                    'LTE_UE_RSRQ':{
                        '$gte':rsrqThreshholdList[0],
                        '$lte':rsrqThreshholdList[1]
                        },
                    'LTE_UE_SINR':{
                        '$gte':sinrThreshholdList[0],
                        '$lte':sinrThreshholdList[1]
                        },
                    }
                },{
                    '$group':{
                        '_id':'$Layer',
                        'data':{
                            '$push':{
                                'ts':'$Time',
                                'serving_site':'$siteName',
                                'serving_sector':'$SectorName',
                                'serving_cell':'$CellName',
                                'layer':'$Layer',
                                'serving_eNodeB_Id':'$LTE_Uu_RRC_eNodeB_Id',
                                'serving_cell_Id':'$LTE_Uu_RRC_Cell_Id',
                                'serving_cell_PCI':'$LTE_UE_PCI',
                                'layer':'$Layer',
                                'sample_long':'$Longitude',
                                'sample_lat':'$Latitude',
                                'UE_RSRP':'$LTE_UE_RSRP',
                                'UE_RSRQ':'$LTE_UE_RSRQ',
                                'UE_SINR':'$LTE_UE_SINR',
                                'cell_long':'$cell_long',
                                'cell_lat':'$cell_lat',
                                'cell_az':'$cell_az',
                                'distance':'$Distance',
                                }
                            }
                        }
                    }
                ]
        docs=myclient[f'{provinceKey}_DT'][dt_id].aggregate(pipeline,allowDiskUse=True)
        data_df=pd.json_normalize(docs,record_path='data',meta=['_id'])
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(404,'Not found data.')
        data_df:pd.DataFrame=data_df[['ts','serving_site','serving_sector','serving_cell','layer','serving_eNodeB_Id','serving_cell_Id','serving_cell_PCI','sample_long','sample_lat','UE_RSRP','UE_RSRQ','UE_SINR','cell_long','cell_lat','cell_az','distance']].copy()
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        data_df.to_csv(f'{folderPath}/{dt_id}.csv',index=False,encoding='utf-8-sig')
        with zipfile.ZipFile('{}.zip'.format(folderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderPath):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderPath)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderPath)
        return(200,f'{requestID}.zip')
    except:return(500,serverErrorMsg)

@offload
def dtRawDataImport(filePath:str,reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dt_description=reqBody.get('description','')
        dt_id=reqBody.get('DT_ID','')
        dt_type=reqBody.get('DT_type','')
        tec_map_keys=np.array([1,2,3,4,5,6,7,8,9,11,12,13,14,15,16,17,18,19,21,22,23,24,25,26,27,28,29,31,32,33,34,35,36,37,38,39,41,42,43,44,45,46,47,48,49,51,52,53,54,55,56,57,58,59,61,62,63,64,65,66,67,68,69,71,72,73,74,75,76,77,78,79,81,82,83,84,85,86,87,88,89,91,92,93,94,95,96,97,98,99,101,102,103,104,105,106,107,108,109,111,112,113,114,115,116,117,118,119,121,122,123,124,125,126,127,128,129,131,132,133,134,135,136,137,138,139,141,142,143,144,145,146,147,148,149,151,152,153,154,155,156,157,158,159,161,162,163,164,165,166,167,168,169,171,172,173,174,175,176,177,178,179,181,182,183,184,185,186,187,188,189,191,192,193,194,195,196,197,198,199,201,202,203,204,205,206,207,208,209,211,212,213,214,215,216,217,218,219,221,222,223,224,225,226,227,228,229,231,232,233,234,235,236,237,238,239,241,242,243,244,245,246,247,248,249])
        tec_map_values=np.array(['1L','1L','1L','1L','1L','1L','1L','1L','1L','2L','2L','2L','2L','2L','2L','2L','2L','2L','3L','3L','3L','3L','3L','3L','3L','3L','3L','4L','4L','4L','4L','4L','4L','4L','4L','4L','5L','5L','5L','5L','5L','5L','5L','5L','5L','1L','1L','1L','1L','1L','1L','1L','1L','1L','2L','2L','2L','2L','2L','2L','2L','2L','2L','3L','3L','3L','3L','3L','3L','3L','3L','3L','4L','4L','4L','4L','4L','4L','4L','4L','4L','5L','5L','5L','5L','5L','5L','5L','5L','5L','1L','1L','1L','1L','1L','1L','1L','1L','1L','2L','2L','2L','2L','2L','2L','2L','2L','2L','3L','3L','3L','3L','3L','3L','3L','3L','3L','4L','4L','4L','4L','4L','4L','4L','4L','4L','5L','5L','5L','5L','5L','5L','5L','5L','5L','1L','1L','1L','1L','1L','1L','1L','1L','1L','2L','2L','2L','2L','2L','2L','2L','2L','2L','3L','3L','3L','3L','3L','3L','3L','3L','3L','4L','4L','4L','4L','4L','4L','4L','4L','4L','5L','5L','5L','5L','5L','5L','5L','5L','5L','1L','1L','1L','1L','1L','1L','1L','1L','1L','2L','2L','2L','2L','2L','2L','2L','2L','2L','3L','3L','3L','3L','3L','3L','3L','3L','3L','4L','4L','4L','4L','4L','4L','4L','4L','4L','5L','5L','5L','5L','5L','5L','5L','5L','5L'])
        cell_id_map_keys=np.array([1,2,3,4,5,6,7,8,9,11,12,13,14,15,16,17,18,19,21,22,23,24,25,26,27,28,29,31,32,33,34,35,36,37,38,39,41,42,43,44,45,46,47,48,49,51,52,53,54,55,56,57,58,59,61,62,63,64,65,66,67,68,69,71,72,73,74,75,76,77,78,79,81,82,83,84,85,86,87,88,89,91,92,93,94,95,96,97,98,99,101,102,103,104,105,106,107,108,109,111,112,113,114,115,116,117,118,119,121,122,123,124,125,126,127,128,129,131,132,133,134,135,136,137,138,139,141,142,143,144,145,146,147,148,149,151,152,153,154,155,156,157,158,159,161,162,163,164,165,166,167,168,169,171,172,173,174,175,176,177,178,179,181,182,183,184,185,186,187,188,189,191,192,193,194,195,196,197,198,199,201,202,203,204,205,206,207,208,209,211,212,213,214,215,216,217,218,219,221,222,223,224,225,226,227,228,229,231,232,233,234,235,236,237,238,239,241,242,243,244,245,246,247,248,249])
        cell_id_map_values=np.array(['A1','B1','C1','D1','E1','F1','G1','H1','I1','A1','B1','C1','D1','E1','F1','G1','H1','I1','A1','B1','C1','D1','E1','F1','G1','H1','I1','A1','B1','C1','D1','E1','F1','G1','H1','I1','A1','B1','C1','D1','E1','F1','G1','H1','I1','A2','B2','C2','D2','E2','F2','G2','H2','I2','A2','B2','C2','D2','E2','F2','G2','H2','I2','A2','B2','C2','D2','E2','F2','G2','H2','I2','A2','B2','C2','D2','E2','F2','G2','H2','I2','A2','B2','C2','D2','E2','F2','G2','H2','I2','A3','B3','C3','D3','E3','F3','G3','H3','I3','A3','B3','C3','D3','E3','F3','G3','H3','I3','A3','B3','C3','D3','E3','F3','G3','H3','I3','A3','B3','C3','D3','E3','F3','G3','H3','I3','A3','B3','C3','D3','E3','F3','G3','H3','I3','A4','B4','C4','D4','E4','F4','G4','H4','I4','A4','B4','C4','D4','E4','F4','G4','H4','I4','A4','B4','C4','D4','E4','F4','G4','H4','I4','A4','B4','C4','D4','E4','F4','G4','H4','I4','A4','B4','C4','D4','E4','F4','G4','H4','I4','A5','B5','C5','D5','E5','F5','G5','H5','I5','A5','B5','C5','D5','E5','F5','G5','H5','I5','A5','B5','C5','D5','E5','F5','G5','H5','I5','A5','B5','C5','D5','E5','F5','G5','H5','I5','A5','B5','C5','D5','E5','F5','G5','H5','I5'])
        tecMap=dict(zip(tec_map_keys,tec_map_values))
        cellIdMap=dict(zip(cell_id_map_keys,cell_id_map_values))
        def assign_layers(cell_ids):
            layers=np.full(len(cell_ids),'',dtype=object)
            cond1=(cell_ids>0)&(cell_ids<10)
            cond2=(cell_ids>10)&(cell_ids<20)
            cond3=(cell_ids>20)&(cell_ids<30)
            cond4=(cell_ids>30)&(cell_ids<40)
            cond5=(cell_ids>40)&(cell_ids<50)
            cond6=(cell_ids>50)&(cell_ids<60)
            cond7=(cell_ids>60)&(cell_ids<70)
            cond8=(cell_ids>70)&(cell_ids<80)
            cond9=(cell_ids>90)&(cell_ids<100)
            cond10=(cell_ids>140)&(cell_ids<150)
            layers[cond1]='1L1'
            layers[cond2]='2L1'
            layers[cond3]='3L1'
            layers[cond4]='4L1'
            layers[cond5]='5L1'
            layers[cond6]='1L2'
            layers[cond7]='2L2'
            layers[cond8]='3L1'
            layers[cond9]='5L2'
            layers[cond10]='5L3'
            return layers
        data_df=pd.read_csv(filePath,low_memory=False)
        if data_df.empty:return(404,'Warning:Not found data. Please check the input file for completeness.')
        missing_columns=[col for col in ['Time','Longitude','Latitude','LTE_UE_PCI','LTE_UE_RSRP','LTE_UE_RSRQ','LTE_UE_SINR','LTE_UE_EARFCN_DL','LTE_Uu_RRC_eNodeB_Id','LTE_Uu_RRC_Cell_Id'] if col not in data_df.columns]
        if len(missing_columns):return(400,'Error:Data is invalid. Column names do not match the expected format.')
        initLen=len(data_df['Time'])
        data_df['Time']=data_df['Time'].fillna('')
        data_df=data_df[data_df['Time']!=''].copy()
        data_df.drop_duplicates(inplace=True)
        data_df['Time']=pd.to_datetime(data_df['Time'],format='%b/%d/%y %H:%M:%S',errors='coerce')
        data_df=data_df.dropna(subset=['Time'])
        data_df.sort_values('Time',ascending=True,inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        data_df[['LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']]=data_df[['LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']].replace('',np.nan)
        data_df[['LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']]=data_df[['LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']].fillna(method='ffill')
        data_df[['LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']]=data_df[['LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']].fillna('')
        data_df['LTE_Uu_RRC_eNodeB_Id']=data_df['LTE_Uu_RRC_eNodeB_Id'].astype(str)
        data_df['siteName']='TH'+data_df['LTE_Uu_RRC_eNodeB_Id'].str[1:5]
        numeric_cols=['Longitude','Latitude','LTE_UE_RSRP','LTE_UE_RSRQ','LTE_UE_SINR','LTE_UE_PCI','LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id']
        for col in numeric_cols:data_df[col]=pd.to_numeric(data_df[col],errors='coerce')
        data_df=data_df.dropna(subset=numeric_cols)
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        data_df['LTE_Uu_RRC_Cell_Id_int']=data_df['LTE_Uu_RRC_Cell_Id'].astype(int)
        data_df['tec_part']=data_df['LTE_Uu_RRC_Cell_Id_int'].map(tecMap)
        data_df['cell_part']=data_df['LTE_Uu_RRC_Cell_Id_int'].map(cellIdMap)
        data_df['eNodeB_part']=data_df['LTE_Uu_RRC_eNodeB_Id'].astype(str).str[1:5]
        data_df['CellName']='TH'+data_df['tec_part']+data_df['eNodeB_part']+data_df['cell_part']
        data_df['SectorName']=data_df['CellName'].str[0:2]+data_df['CellName'].str[4:9]
        data_df['Layer']=assign_layers(data_df['LTE_Uu_RRC_Cell_Id_int'].values)
        aras_df=arasDbRead()[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']]
        aras_df.rename(columns={'LONGITUDE':'cell_long','LATITUDE':'cell_lat','AZIMUTH':'cell_az'},inplace=True)
        aras_df.drop_duplicates(inplace=True)
        aras_df.reset_index(drop=True,inplace=True)
        data_df=pd.merge(data_df,aras_df,how='inner',on='SectorName')
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        def calc_distance(row):return geodesic((row['Latitude'],row['Longitude']),(row['cell_lat'],row['cell_long'])).m
        data_df['Distance']=data_df.apply(calc_distance,axis=1).round(1)
        data_df.drop(['tec_part','cell_part','eNodeB_part','LTE_Uu_RRC_Cell_Id_int'],axis=1,inplace=True,errors='ignore')
        data_df=data_df[['Message','Time','Longitude','Latitude','LTE_UE_RSRP','LTE_UE_RSRQ','LTE_UE_SINR','LTE_UE_PCI','LTE_Uu_RRC_Cell_Id','LTE_Uu_RRC_eNodeB_Id','siteName','CellName','SectorName','Layer','cell_long','cell_lat','cell_az','Distance']].copy()
        data_df.drop_duplicates(inplace=True)
        data_df.reset_index(drop=True,inplace=True)
        if data_df.empty:return(400,'Error:Data is invalid.')
        myclient['TH_DT'][dt_id].drop()
        myclient['TH_DT'][dt_id].insert_many(data_df.to_dict(orient='records'))
        dtSenarioDict={'id':dt_id,'type':dt_type,'description':dt_description}
        # with open('DependencyFiles/drive_test_description.json','r',encoding='utf-8') as outfile:DTDict=json.load(outfile)
        # DTDict[dt_id]=description
        # with open('DependencyFiles/drive_test_description.json','w',encoding='utf-8') as outfile: json.dump(DTDict,outfile,indent=4)
        return(200,'Info:{}/{} items were imported successfully.'.format(len(data_df['Time']),initLen))
    except:return(500,serverErrorMsg)
# dtRawDataImport('MUN_21.csv',{})



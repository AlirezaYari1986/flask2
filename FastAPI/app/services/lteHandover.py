from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import math,os,time,pymongo,zipfile,json,io,shutil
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
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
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
    macroSectorSize=[150,110,100,90,80,70,60,50]#GSM/U900/L1800
    microSectorSize=[100,70,60,50,40,30,20,10]#GSM/U900/L1800
    ibsSectorSize=[100,70,60,50,40,30,20,10]#GSM/U900/L1800
    subwaySectorSize=[100,70,60,50,40,30,20,10]#GSM/U900/L1800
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

def huaweiHOSetDataBase(sourcePath:str,mongoDbDataBaseUrl:str,hoDate:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        tecMap={'1':'1L','2':'1L','3':'1L','4':'1L','5':'1L','6':'1L','7':'1L','8':'1L','9':'1L','11':'2L','12':'2L','13':'2L','14':'2L','15':'2L','16':'2L','17':'2L','18':'2L','19':'2L','21':'3L','22':'3L','23':'3L','24':'3L','25':'3L','26':'3L','27':'3L','28':'3L','29':'3L','31':'4L','32':'4L','33':'4L','34':'4L','35':'4L','36':'4L','37':'4L','38':'4L','39':'4L','41':'5L','42':'5L','43':'5L','44':'5L','45':'5L','46':'5L','47':'5L','48':'5L','49':'5L','51':'1L','52':'1L','53':'1L','54':'1L','55':'1L','56':'1L','57':'1L','58':'1L','59':'1L','61':'2L','62':'2L','63':'2L','64':'2L','65':'2L','66':'2L','67':'2L','68':'2L','69':'2L','71':'3L','72':'3L','73':'3L','74':'3L','75':'3L','76':'3L','77':'3L','78':'3L','79':'3L','81':'4L','82':'4L','83':'4L','84':'4L','85':'4L','86':'4L','87':'4L','88':'4L','89':'4L','91':'5L','92':'5L','93':'5L','94':'5L','95':'5L','96':'5L','97':'5L','98':'5L','99':'5L','101':'1L','102':'1L','103':'1L','104':'1L','105':'1L','106':'1L','107':'1L','108':'1L','109':'1L','111':'2L','112':'2L','113':'2L','114':'2L','115':'2L','116':'2L','117':'2L','118':'2L','119':'2L','121':'3L','122':'3L','123':'3L','124':'3L','125':'3L','126':'3L','127':'3L','128':'3L','129':'3L','131':'4L','132':'4L','133':'4L','134':'4L','135':'4L','136':'4L','137':'4L','138':'4L','139':'4L','141':'5L','142':'5L','143':'5L','144':'5L','145':'5L','146':'5L','147':'5L','148':'5L','149':'5L','151':'1L','152':'1L','153':'1L','154':'1L','155':'1L','156':'1L','157':'1L','158':'1L','159':'1L','161':'2L','162':'2L','163':'2L','164':'2L','165':'2L','166':'2L','167':'2L','168':'2L','169':'2L','171':'3L','172':'3L','173':'3L','174':'3L','175':'3L','176':'3L','177':'3L','178':'3L','179':'3L','181':'4L','182':'4L','183':'4L','184':'4L','185':'4L','186':'4L','187':'4L','188':'4L','189':'4L','191':'5L','192':'5L','193':'5L','194':'5L','195':'5L','196':'5L','197':'5L','198':'5L','199':'5L','201':'1L','202':'1L','203':'1L','204':'1L','205':'1L','206':'1L','207':'1L','208':'1L','209':'1L','211':'2L','212':'2L','213':'2L','214':'2L','215':'2L','216':'2L','217':'2L','218':'2L','219':'2L','221':'3L','222':'3L','223':'3L','224':'3L','225':'3L','226':'3L','227':'3L','228':'3L','229':'3L','231':'4L','232':'4L','233':'4L','234':'4L','235':'4L','236':'4L','237':'4L','238':'4L','239':'4L','241':'5L','242':'5L','243':'5L','244':'5L','245':'5L','246':'5L','247':'5L','248':'5L','249':'5L'}
        cellIdMap={'1':'A1','2':'B1','3':'C1','4':'D1','5':'E1','6':'F1','7':'G1','8':'H1','9':'I1','11':'A1','12':'B1','13':'C1','14':'D1','15':'E1','16':'F1','17':'G1','18':'H1','19':'I1','21':'A1','22':'B1','23':'C1','24':'D1','25':'E1','26':'F1','27':'G1','28':'H1','29':'I1','31':'A1','32':'B1','33':'C1','34':'D1','35':'E1','36':'F1','37':'G1','38':'H1','39':'I1','41':'A1','42':'B1','43':'C1','44':'D1','45':'E1','46':'F1','47':'G1','48':'H1','49':'I1','51':'A2','52':'B2','53':'C2','54':'D2','55':'E2','56':'F2','57':'G2','58':'H2','59':'I2','61':'A2','62':'B2','63':'C2','64':'D2','65':'E2','66':'F2','67':'G2','68':'H2','69':'I2','71':'A2','72':'B2','73':'C2','74':'D2','75':'E2','76':'F2','77':'G2','78':'H2','79':'I2','81':'A2','82':'B2','83':'C2','84':'D2','85':'E2','86':'F2','87':'G2','88':'H2','89':'I2','91':'A2','92':'B2','93':'C2','94':'D2','95':'E2','96':'F2','97':'G2','98':'H2','99':'I2','101':'A3','102':'B3','103':'C3','104':'D3','105':'E3','106':'F3','107':'G3','108':'H3','109':'I3','111':'A3','112':'B3','113':'C3','114':'D3','115':'E3','116':'F3','117':'G3','118':'H3','119':'I3','121':'A3','122':'B3','123':'C3','124':'D3','125':'E3','126':'F3','127':'G3','128':'H3','129':'I3','131':'A3','132':'B3','133':'C3','134':'D3','135':'E3','136':'F3','137':'G3','138':'H3','139':'I3','141':'A3','142':'B3','143':'C3','144':'D3','145':'E3','146':'F3','147':'G3','148':'H3','149':'I3','151':'A4','152':'B4','153':'C4','154':'D4','155':'E4','156':'F4','157':'G4','158':'H4','159':'I4','161':'A4','162':'B4','163':'C4','164':'D4','165':'E4','166':'F4','167':'G4','168':'H4','169':'I4','171':'A4','172':'B4','173':'C4','174':'D4','175':'E4','176':'F4','177':'G4','178':'H4','179':'I4','181':'A4','182':'B4','183':'C4','184':'D4','185':'E4','186':'F4','187':'G4','188':'H4','189':'I4','191':'A4','192':'B4','193':'C4','194':'D4','195':'E4','196':'F4','197':'G4','198':'H4','199':'I4','201':'A5','202':'B5','203':'C5','204':'D5','205':'E5','206':'F5','207':'G5','208':'H5','209':'I5','211':'A5','212':'B5','213':'C5','214':'D5','215':'E5','216':'F5','217':'G5','218':'H5','219':'I5','221':'A5','222':'B5','223':'C5','224':'D5','225':'E5','226':'F5','227':'G5','228':'H5','229':'I5','231':'A5','232':'B5','233':'C5','234':'D5','235':'E5','236':'F5','237':'G5','238':'H5','239':'I5','241':'A5','242':'B5','243':'C5','244':'D5','245':'E5','246':'F5','247':'G5','248':'H5','249':'I5'}
        filesList=os.listdir(sourcePath)
        data_df=pd.DataFrame()
        for item in filesList:
            temp_df=pd.read_csv('{}/{}'.format(sourcePath,item),skiprows=7)
            print(item)
            data_df=pd.concat([data_df,temp_df],axis=0)
        data_df.fillna('',inplace=True)
        data_df=data_df[(data_df['Start Time']!='')&(data_df['NCell']!='')&(data_df['L.HHO.NCell.PrepAttOut (None)']!='')].copy()
        data_df.reset_index(inplace=True,drop=True)
        data_df['DateKey']=data_df['Start Time'].str[0:10]
        data_df['DateKey']=data_df['DateKey'].str[-4:]+data_df['DateKey'].str[0:2]+data_df['DateKey'].str[3:5]
        data_df=data_df[['DateKey','NCell','L.HHO.NCell.PrepAttOut (None)']].copy()
        print(1)
        data_df['SourceCellName']=data_df['NCell'].str.split(', ').str[-1].str.split('=').str[-1]
        print(2)
        data_df['DestinationENode']=data_df['NCell'].str.split(', ').str[-3].str.split('=').str[-1]
        print(3)
        data_df['DestinationCellID']=data_df['NCell'].str.split(', ').str[1].str.split('=').str[-1]
        print(4)
        data_df['DestinationCellName']=data_df['SourceCellName'].str[0:2]+data_df['DestinationCellID'].map(tecMap)+data_df['DestinationENode'].str[-4:]+data_df['DestinationCellID'].map(cellIdMap)
        data_df['DestinationSectorName']=data_df['DestinationCellName'].str[0:2]+data_df['DestinationCellName'].str[4:9]
        data_df['SourceSiteName']=data_df['SourceCellName'].str[0:2]+data_df['SourceCellName'].str[4:8]
        data_df['DestinationSiteName']=data_df['DestinationCellName'].str[0:2]+data_df['DestinationCellName'].str[4:8]
        data_df=data_df[data_df['SourceSiteName']!=data_df['DestinationSiteName']].copy()
        data_df.reset_index(inplace=True,drop=True)
        print(data_df)
        data_df['HOAttempValue']=data_df.groupby(['SourceCellName','DestinationSectorName'])['L.HHO.NCell.PrepAttOut (None)'].transform('sum')
        # data_df=data_df[['DateKey','SourceCellName','DestinationCellName','DestinationSectorName','L.HHO.NCell.PrepAttOut (None)','HOAttempValue']].copy()
        data_df=data_df[['DateKey','SourceCellName','DestinationSectorName','HOAttempValue']].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        print(data_df)
        data_df=data_df.groupby('SourceCellName',group_keys=False).apply(lambda x: x.nlargest(20,'HOAttempValue'))
        data_df['HOAttempValue']=data_df['HOAttempValue'].apply(lambda x:str(int(x)) if isDecimal(x) else '')
        # data_df['L.HHO.NCell.PrepAttOut (None)']=data_df['L.HHO.NCell.PrepAttOut (None)'].apply(lambda x:str(int(x)) if isDecimal(x) else '')
        data_df=data_df[data_df['HOAttempValue']!=''].copy()
        data_df.reset_index(inplace=True,drop=True)
        data_df['DateKey']=hoDate
        data=data_df.to_dict(orient='records')
        if isinstance(data,list):myclient['TH_HOAttempData']['interSite_{}'.format(hoDate)].insert_many(data)
        else:myclient['TH_HOAttempData']['interSite_{}'.format(hoDate)].insert_one(data)
        data_df.to_csv('HuaweiHOData.csv',index=False)
    # except:pass
# huaweiHOSetDataBase('Huawei/','mongodb://localhost:27017/','20251015')

def ericssonHOSetDataBase(sourcePath:str,mongoDbDataBaseUrl:str,hoDate:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        tecMap={'1':'1L','2':'1L','3':'1L','4':'1L','5':'1L','6':'1L','7':'1L','8':'1L','9':'1L','11':'2L','12':'2L','13':'2L','14':'2L','15':'2L','16':'2L','17':'2L','18':'2L','19':'2L','21':'3L','22':'3L','23':'3L','24':'3L','25':'3L','26':'3L','27':'3L','28':'3L','29':'3L','31':'4L','32':'4L','33':'4L','34':'4L','35':'4L','36':'4L','37':'4L','38':'4L','39':'4L','41':'5L','42':'5L','43':'5L','44':'5L','45':'5L','46':'5L','47':'5L','48':'5L','49':'5L','51':'1L','52':'1L','53':'1L','54':'1L','55':'1L','56':'1L','57':'1L','58':'1L','59':'1L','61':'2L','62':'2L','63':'2L','64':'2L','65':'2L','66':'2L','67':'2L','68':'2L','69':'2L','71':'3L','72':'3L','73':'3L','74':'3L','75':'3L','76':'3L','77':'3L','78':'3L','79':'3L','81':'4L','82':'4L','83':'4L','84':'4L','85':'4L','86':'4L','87':'4L','88':'4L','89':'4L','91':'5L','92':'5L','93':'5L','94':'5L','95':'5L','96':'5L','97':'5L','98':'5L','99':'5L','101':'1L','102':'1L','103':'1L','104':'1L','105':'1L','106':'1L','107':'1L','108':'1L','109':'1L','111':'2L','112':'2L','113':'2L','114':'2L','115':'2L','116':'2L','117':'2L','118':'2L','119':'2L','121':'3L','122':'3L','123':'3L','124':'3L','125':'3L','126':'3L','127':'3L','128':'3L','129':'3L','131':'4L','132':'4L','133':'4L','134':'4L','135':'4L','136':'4L','137':'4L','138':'4L','139':'4L','141':'5L','142':'5L','143':'5L','144':'5L','145':'5L','146':'5L','147':'5L','148':'5L','149':'5L','151':'1L','152':'1L','153':'1L','154':'1L','155':'1L','156':'1L','157':'1L','158':'1L','159':'1L','161':'2L','162':'2L','163':'2L','164':'2L','165':'2L','166':'2L','167':'2L','168':'2L','169':'2L','171':'3L','172':'3L','173':'3L','174':'3L','175':'3L','176':'3L','177':'3L','178':'3L','179':'3L','181':'4L','182':'4L','183':'4L','184':'4L','185':'4L','186':'4L','187':'4L','188':'4L','189':'4L','191':'5L','192':'5L','193':'5L','194':'5L','195':'5L','196':'5L','197':'5L','198':'5L','199':'5L','201':'1L','202':'1L','203':'1L','204':'1L','205':'1L','206':'1L','207':'1L','208':'1L','209':'1L','211':'2L','212':'2L','213':'2L','214':'2L','215':'2L','216':'2L','217':'2L','218':'2L','219':'2L','221':'3L','222':'3L','223':'3L','224':'3L','225':'3L','226':'3L','227':'3L','228':'3L','229':'3L','231':'4L','232':'4L','233':'4L','234':'4L','235':'4L','236':'4L','237':'4L','238':'4L','239':'4L','241':'5L','242':'5L','243':'5L','244':'5L','245':'5L','246':'5L','247':'5L','248':'5L','249':'5L'}
        cellIdMap={'1':'A1','2':'B1','3':'C1','4':'D1','5':'E1','6':'F1','7':'G1','8':'H1','9':'I1','11':'A1','12':'B1','13':'C1','14':'D1','15':'E1','16':'F1','17':'G1','18':'H1','19':'I1','21':'A1','22':'B1','23':'C1','24':'D1','25':'E1','26':'F1','27':'G1','28':'H1','29':'I1','31':'A1','32':'B1','33':'C1','34':'D1','35':'E1','36':'F1','37':'G1','38':'H1','39':'I1','41':'A1','42':'B1','43':'C1','44':'D1','45':'E1','46':'F1','47':'G1','48':'H1','49':'I1','51':'A2','52':'B2','53':'C2','54':'D2','55':'E2','56':'F2','57':'G2','58':'H2','59':'I2','61':'A2','62':'B2','63':'C2','64':'D2','65':'E2','66':'F2','67':'G2','68':'H2','69':'I2','71':'A2','72':'B2','73':'C2','74':'D2','75':'E2','76':'F2','77':'G2','78':'H2','79':'I2','81':'A2','82':'B2','83':'C2','84':'D2','85':'E2','86':'F2','87':'G2','88':'H2','89':'I2','91':'A2','92':'B2','93':'C2','94':'D2','95':'E2','96':'F2','97':'G2','98':'H2','99':'I2','101':'A3','102':'B3','103':'C3','104':'D3','105':'E3','106':'F3','107':'G3','108':'H3','109':'I3','111':'A3','112':'B3','113':'C3','114':'D3','115':'E3','116':'F3','117':'G3','118':'H3','119':'I3','121':'A3','122':'B3','123':'C3','124':'D3','125':'E3','126':'F3','127':'G3','128':'H3','129':'I3','131':'A3','132':'B3','133':'C3','134':'D3','135':'E3','136':'F3','137':'G3','138':'H3','139':'I3','141':'A3','142':'B3','143':'C3','144':'D3','145':'E3','146':'F3','147':'G3','148':'H3','149':'I3','151':'A4','152':'B4','153':'C4','154':'D4','155':'E4','156':'F4','157':'G4','158':'H4','159':'I4','161':'A4','162':'B4','163':'C4','164':'D4','165':'E4','166':'F4','167':'G4','168':'H4','169':'I4','171':'A4','172':'B4','173':'C4','174':'D4','175':'E4','176':'F4','177':'G4','178':'H4','179':'I4','181':'A4','182':'B4','183':'C4','184':'D4','185':'E4','186':'F4','187':'G4','188':'H4','189':'I4','191':'A4','192':'B4','193':'C4','194':'D4','195':'E4','196':'F4','197':'G4','198':'H4','199':'I4','201':'A5','202':'B5','203':'C5','204':'D5','205':'E5','206':'F5','207':'G5','208':'H5','209':'I5','211':'A5','212':'B5','213':'C5','214':'D5','215':'E5','216':'F5','217':'G5','218':'H5','219':'I5','221':'A5','222':'B5','223':'C5','224':'D5','225':'E5','226':'F5','227':'G5','228':'H5','229':'I5','231':'A5','232':'B5','233':'C5','234':'D5','235':'E5','236':'F5','237':'G5','238':'H5','239':'I5','241':'A5','242':'B5','243':'C5','244':'D5','245':'E5','246':'F5','247':'G5','248':'H5','249':'I5'}
        filesList=os.listdir(sourcePath)
        filesList=filesList[0]
        intraFreq_df=pd.read_excel('{}/{}'.format(sourcePath,filesList),sheet_name='Intra-Success',header=1)
        intraFreq_df=intraFreq_df.iloc[:,1:].copy()
        intraFreq_df['SourceCellName']=intraFreq_df['EUtranCell Id']
        intraFreq_df['DestinationCellInfo']=intraFreq_df['EUtranCellRelation']
        intraFreq_df['HOAttempValue']=intraFreq_df['pmHoPrepAttLteIntraF']
        intraFreq_df=intraFreq_df[['SourceCellName','DestinationCellInfo','HOAttempValue']].copy()
        interFreq_df=pd.read_excel('{}/{}'.format(sourcePath,filesList),sheet_name='Inter_Success',header=1)
        interFreq_df=interFreq_df.iloc[:,1:].copy()
        interFreq_df['SourceCellName']=interFreq_df['EUtranCell Id']
        interFreq_df['DestinationCellInfo']=interFreq_df['EUtranCellRelation']
        interFreq_df['HOAttempValue']=interFreq_df['InterF_Failure_Count']
        interFreq_df=interFreq_df[['SourceCellName','DestinationCellInfo','HOAttempValue']].copy()
        data_df=pd.concat([intraFreq_df,interFreq_df],axis=0)
        data_df['DateKey']=hoDate
        data_df.reset_index(inplace=True,drop=True)
        data_df.loc[data_df['DestinationCellInfo'].str[:6]=='43211-','DestinationEnodebID']=data_df['DestinationCellInfo'].str.split('-').str[1]
        data_df.loc[data_df['DestinationCellInfo'].str[:6]=='43211-','DestinationLocalCellID']=data_df['DestinationCellInfo'].str.split('-').str[-1]
        data_df.fillna('',inplace=True)
        data_df['DestinationCellName']=data_df['SourceCellName'].str[0:2]+data_df['DestinationLocalCellID'].map(tecMap)+data_df['DestinationEnodebID'].str[-4:]+data_df['DestinationLocalCellID'].map(cellIdMap)
        data_df.fillna('',inplace=True)
        data_df.loc[data_df['DestinationCellInfo'].str[:2]=='TH','DestinationCellName']=data_df['DestinationCellInfo']
        data_df=data_df[['DateKey','SourceCellName','DestinationCellName','HOAttempValue']].copy()
        data_df['DestinationSectorName']=data_df['DestinationCellName'].str[0:2]+data_df['DestinationCellName'].str[4:9]
        data_df['SourceSiteName']=data_df['SourceCellName'].str[0:2]+data_df['SourceCellName'].str[4:8]
        data_df['DestinationSiteName']=data_df['DestinationCellName'].str[0:2]+data_df['DestinationCellName'].str[4:8]
        data_df=data_df[data_df['SourceSiteName']!=data_df['DestinationSiteName']].copy()
        data_df.reset_index(inplace=True,drop=True)
        data_df['HOAttempValue']=data_df.groupby(['SourceCellName','DestinationSectorName'])['HOAttempValue'].transform('sum')
        data_df=data_df[data_df['DestinationCellName']!=''].copy()
        data_df=data_df[['DateKey','SourceCellName','DestinationSectorName','HOAttempValue']].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(inplace=True,drop=True)
        data_df=data_df.groupby('SourceCellName',group_keys=False).apply(lambda x: x.nlargest(20,'HOAttempValue'))
        data_df['HOAttempValue']=data_df['HOAttempValue'].apply(lambda x:str(int(x)) if isDecimal(x) else '')
        data_df=data_df[data_df['HOAttempValue']!=''].copy()
        data_df.reset_index(inplace=True,drop=True)
        data=data_df.to_dict(orient='records')
        if isinstance(data,list):myclient['TH_HOAttempData']['interSite_{}'.format(hoDate)].insert_many(data)
        else:myclient['TH_HOAttempData']['interSite_{}'.format(hoDate)].insert_one(data)
        data_df.to_csv('EricssonHOData.csv',index=False)
    # except:pass
# ericssonHOSetDataBase('Ericsson/','mongodb://localhost:27017/','20251015')
'''
def lteHandovercellToSectorJson(folderAddress:str,mongoDbDataBaseUrl:str,reqBody:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(reqBody['provinceName'])
        planningDbName='{}_Planning'.format(provinceKey)
        siteName,dataDate=str(reqBody['SiteName']).upper(),reqBody['date']
        hoData_df=pd.DataFrame(list(myclient['{}_HOAttempData'.format(provinceKey)]['interSite_{}'.format(dataDate)].find({'SourceSiteName':siteName},{'_id':False})))
        if hoData_df.empty:return('NoData')
        # print(hoData_df)
        hoData_df=hoData_df.drop_duplicates()
        hoData_df.reset_index(inplace=True,drop=True)
        hoData_df=pd.DataFrame()
        # gsmData_df=pd.DataFrame(list(myclient[planningDbName]['Gsm'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        # if not gsmData_df.empty:
        #     gsmData_df['SectorName']=gsmData_df['CellName']
        #     gsmData_df=gsmData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
        # else:gsmData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
        # umtsData_df=pd.DataFrame(list(myclient[planningDbName]['Umts'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        # if not umtsData_df.empty:
        #     umtsData_df['SectorName']=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:-1]
        #     umtsData_df=umtsData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
        # else:umtsData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
        lteData_df=pd.DataFrame(list(myclient[planningDbName]['Lte'].find({'CellStatus':True},{'_id':False,'CellName':True,'Longitude':True,'Latitude':True,'Azimuth':True})))
        if not lteData_df.empty:
            lteData_df['SectorName']=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:-1]
            lteData_df=lteData_df[['SectorName','Longitude','Latitude','Azimuth']].copy()
        else:lteData_df=pd.DataFrame(columns=['SectorName','Longitude','Latitude','Azimuth'])
        # hoData_df=pd.concat([gsmData_df,umtsData_df,lteData_df],axis=0)
        hoData_df=pd.concat([lteData_df],axis=0)
        if lteData_df.empty:return('NoData')
        hoData_df['SectorName']=hoData_df['SourceCellName'].str[0:2]+hoData_df['SourceCellName'].str[4:9]
        hoData_df=hoData_df.merge(hoData_df,how='inner',on='SectorName')
        hoData_df=hoData_df.drop_duplicates()
        hoData_df.reset_index(inplace=True,drop=True)
        hoData_df=hoData_df[hoData_df['SectorName'].str[:-1]!=siteName].copy()
        hoData_df=hoData_df.drop_duplicates(subset=['SectorName'],keep='first')
        hoData_df.reset_index(inplace=True,drop=True)
        hoData_df['SiteName']=hoData_df['SectorName'].str[:-1]
        hoData_df['color']='#00ffff'
        hoData_df['SectorSize']=4
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='A'),'SectorSize']=1
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='B'),'SectorSize']=3
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='C'),'SectorSize']=5
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='D'),'SectorSize']=7
        if not hoData_df.empty:
            hoData_df['Longitude']=hoData_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else '')
            hoData_df['Latitude']=hoData_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else '')
            hoData_df['Azimuth']=hoData_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else '')
            hoData_df=hoData_df[(hoData_df['Latitude']!='')&(hoData_df['Longitude']!='')&(hoData_df['Azimuth']!='')].copy()
            hoData_df=hoData_df.drop_duplicates()
            hoData_df.reset_index(inplace=True,drop=True)
            
        mainJson,featuresDictList={},[]
        for item in hoData_df.to_dict(orient='records'):
            if ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='A'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=70)
            elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='B'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
            elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='C'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=30)
            elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='D'):endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=10)
            else:endPoinTuple=geod.fwd(lats=float(item['Latitude']),lons=float(item['Longitude']),az=math.floor(float(item['Azimuth'])),dist=50)
            featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]]},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['SectorSize'],item['Latitude'],item['Longitude'],item['Azimuth'])}})
        mainJson['Lte']={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Lte','requestID':requestID,'features':featuresDictList}
        hoData_df['SectorSize']=4
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='A'),'SectorSize']=1
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='B'),'SectorSize']=3
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='C'),'SectorSize']=5
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='D'),'SectorSize']=7
        # print(hoData_df)
        for item in list(dict.fromkeys(hoData_df['SourceCellName'].values.tolist())):
            item=str(item)
            featuresDictList=[]
            neighbourList=list(dict.fromkeys(hoData_df.loc[hoData_df['SourceCellName']==str(item),'DestinationSectorName'].values.tolist()))
            temp_df=hoData_df[hoData_df['SourceCellName']==item].copy()
            temp_df.reset_index(inplace=True,drop=True)
            dataList=list(temp_df[['DestinationSectorName','HOAttempValue']].values.tolist())
            tempDict=temp_df.to_dict(orient='records')
            cellLat,cellLong,cellAzimuth,SectorSize=tempDict[0]['Latitude'],tempDict[0]['Longitude'],tempDict[0]['Azimuth'],tempDict[0]['SectorSize']
            if ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='A'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=70)
            elif ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='B'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=50)
            elif ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='C'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=30)
            elif ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='D'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=10)
            else:endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=50)
            featuresDictList.append({'type':'Feature','properties':{'CellName':item,'color':'#ff6600','PolygonCenter':[endPoinTuple[0],endPoinTuple[1]],'targetLteSectorNameList':neighbourList,'HO_AttempInfo':dataList},'geometry':{'type':'Polygon','coordinates':polygonPoint(item[0:2]+item[4:9],SectorSize,cellLat,cellLong,cellAzimuth)}})
            mainJson[item]={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':item,'requestID':requestID,'features':featuresDictList}
        with open('{}/Export.json'.format(folderAddress),'w',encoding='utf-8') as outfile:json.dump(mainJson,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')
# print(lteHandovercellToSectorJson('Export/Handover/Alireza','mongodb://localhost:27017/',{'provinceName':'tehran','SiteName':'th0016','date':'20251015'},'requestID'))
'''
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
        arasSectorData_df=arasSectorData_df[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        arasSectorData_df.fillna('',inplace=True)
        arasSectorData_df=arasSectorData_df[(arasSectorData_df['LONGITUDE']!='')&(arasSectorData_df['LATITUDE']!='')&(arasSectorData_df['AZIMUTH']!='')].copy()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        # arasSectorData_df.to_csv('aras.csv',index=False,encoding='utf-8-sig')
        return(arasSectorData_df)
    except:return(pd.DataFrame(columns=['SectorName','LONGITUDE','LATITUDE','AZIMUTH']))
def ericssonMasterDBDataExport(mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbNameList=myclient['TH_MasterDB'].list_collection_names()
        ericssonMasterDbDate,ericssonMasterDbName='',''
        for item in dbNameList:
            if item.startswith('EricssonLteMasterDB-'):
                if ericssonMasterDbDate=='':
                    try:ericssonMasterDbDate=int(item[-8:])
                    except:continue
                else:
                    try:
                        if int(item[-8:])>ericssonMasterDbDate:ericssonMasterDbDate=int(item[-8:])
                    except:continue
        ericssonMasterDbName='EricssonLteMasterDB-{}'.format(ericssonMasterDbDate)
        ericssonMasterDB_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonMasterDbName].find({},{'_id':False,'SectorName':True})))
        dbNameList=myclient['TH_MasterDB'].list_collection_names()
        huaweiMasterDbDate,huaweiMasterDbName='',''
        for item in dbNameList:
            if item.startswith('HuaweiLteMasterDB-'):
                if huaweiMasterDbDate=='':
                    try:huaweiMasterDbDate=int(item[-8:])
                    except:continue
                else:
                    try:
                        if int(item[-8:])>huaweiMasterDbDate:huaweiMasterDbDate=int(item[-8:])
                    except:continue
        huaweiMasterDbName='HuaweiLteMasterDB-{}'.format(huaweiMasterDbDate)
        huaweiMasterDB_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiMasterDbName].find({},{'_id':False,'SectorName':True})))
        masterDB_df=pd.concat([ericssonMasterDB_df,huaweiMasterDB_df])
        masterDB_df=masterDB_df.drop_duplicates()
        masterDB_df.reset_index(inplace=True,drop=True)
        return(masterDB_df)
    except:return(pd.DataFrame(columns=['SectorName']))
@offload
def lteHandovercellToSectorJson(folderAddress:str,reqBody:dict,requestID:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendor=reqBody['vendor']
        date_key=reqBody['date']
        siteName=reqBody['siteName'].upper()
        provinceName=reqBody['provinceName']
        hoData_df=pd.DataFrame(list(myclient['TH_OPT']['{}4GHoSuccessAttemp'.format(vendor)].find({'DateKey':date_key,'SourceSiteName':siteName},{'_id':False})))
        # hoData_df=pd.DataFrame(list(myclient['TH_OPT']['{}4GHoSuccessAttemp'.format(vendor)].find({'$and':[{'DateKey':date_key},{'SourceSiteName':siteName}]},{'_id':False})))
        if hoData_df.empty:return(404,'Not found data.')
        hoData_df['totalValue']=hoData_df.groupby('SourceCellName')['HOAttempValue'].transform('sum')
        hoData_df['percentage']=100*(pd.to_numeric(hoData_df['HOAttempValue'],errors='coerce').div(pd.to_numeric(hoData_df['totalValue'],errors='coerce')).replace([np.inf,-np.inf],np.nan)).round(5)
        hoData_df=hoData_df[hoData_df['percentage']>1].copy()
        hoData_df=hoData_df.drop_duplicates()
        hoData_df.reset_index(inplace=True,drop=True)
        hoData_df['SectorName']=hoData_df['SourceCellName'].str[0:2]+hoData_df['SourceCellName'].str[4:9]
        arasData_df=arasDbRead()
        hoData_df=pd.merge(hoData_df,arasData_df,how='inner',on='SectorName')
        if hoData_df.empty:return(404,'Not found data.')
        mainJson,featuresDictList={},[]
        masterDB_df=ericssonMasterDBDataExport()
        cellData_df=pd.merge(masterDB_df,arasData_df,how='inner',on='SectorName')
        # print(cellData_df)
        if cellData_df.empty:return(404,'Not found data.')
        cellData_df['color']='#00ffff'
        cellData_df['SectorSize']=4
        cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='A'),'SectorSize']=1
        cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='B'),'SectorSize']=3
        cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='C'),'SectorSize']=5
        cellData_df.loc[((cellData_df['SectorName'].str[2]=='5')|(cellData_df['SectorName'].str[2]=='6'))&(cellData_df['SectorName'].str[-1]=='D'),'SectorSize']=7
        cellData_df=cellData_df.drop_duplicates()
        cellData_df.reset_index(inplace=True,drop=True)
        for item in cellData_df.to_dict(orient='records'):
            if ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='A'):endPoinTuple=geod.fwd(lats=float(item['LATITUDE']),lons=float(item['LONGITUDE']),az=math.floor(float(item['AZIMUTH'])),dist=70)
            elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='B'):endPoinTuple=geod.fwd(lats=float(item['LATITUDE']),lons=float(item['LONGITUDE']),az=math.floor(float(item['AZIMUTH'])),dist=50)
            elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='C'):endPoinTuple=geod.fwd(lats=float(item['LATITUDE']),lons=float(item['LONGITUDE']),az=math.floor(float(item['AZIMUTH'])),dist=30)
            elif ((item['SectorName'][2]=='5')|(item['SectorName'][2]=='6'))&(item['SectorName'][-1]=='D'):endPoinTuple=geod.fwd(lats=float(item['LATITUDE']),lons=float(item['LONGITUDE']),az=math.floor(float(item['AZIMUTH'])),dist=10)
            else:endPoinTuple=geod.fwd(lats=float(item['LATITUDE']),lons=float(item['LONGITUDE']),az=math.floor(float(item['AZIMUTH'])),dist=50)
            featuresDictList.append({'type':'Feature','properties':{'SectorName':item['SectorName'],'color':item['color'],'PolygonCenter':[endPoinTuple[0],endPoinTuple[1]]},'geometry':{'type':'Polygon','coordinates':polygonPoint(item['SectorName'],item['SectorSize'],item['LATITUDE'],item['LONGITUDE'],item['AZIMUTH'])}})
        mainJson['Lte']={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':'Lte','requestID':requestID,'features':featuresDictList}
        hoData_df['color']='#00ffff'
        hoData_df['SectorSize']=4
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='A'),'SectorSize']=1
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='B'),'SectorSize']=3
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='C'),'SectorSize']=5
        hoData_df.loc[((hoData_df['SectorName'].str[2]=='5')|(hoData_df['SectorName'].str[2]=='6'))&(hoData_df['SectorName'].str[-1]=='D'),'SectorSize']=7
        # hoData_df['HOAttempValue']=hoData_df['HOAttempValue'].apply(str)
        for item in list(dict.fromkeys(hoData_df['SourceCellName'].values.tolist())):
            item=str(item)
            featuresDictList=[]
            neighbourList=list(dict.fromkeys(hoData_df.loc[hoData_df['SourceCellName']==str(item),'DestinationSectorName'].values.tolist()))
            temp_df=hoData_df[hoData_df['SourceCellName']==item].copy()
            temp_df.reset_index(inplace=True,drop=True)
            dataList=list(temp_df[['DestinationSectorName','HOAttempValue']].values.tolist())
            tempDict=temp_df.to_dict(orient='records')
            cellLat,cellLong,cellAzimuth,SectorSize=tempDict[0]['LATITUDE'],tempDict[0]['LONGITUDE'],tempDict[0]['AZIMUTH'],tempDict[0]['SectorSize']
            if ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='A'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=70)
            elif ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='B'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=50)
            elif ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='C'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=30)
            elif ((item[4]=='5')|(item[4]=='6'))&(item[-2]=='D'):endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=10)
            else:endPoinTuple=geod.fwd(lats=float(cellLat),lons=float(cellLong),az=math.floor(float(cellAzimuth)),dist=50)
            featuresDictList.append({'type':'Feature','properties':{'CellName':item,'color':'#ff6600','PolygonCenter':[endPoinTuple[0],endPoinTuple[1]],'targetLteSectorNameList':neighbourList,'HO_AttempInfo':dataList},'geometry':{'type':'Polygon','coordinates':polygonPoint(item[0:2]+item[4:9],SectorSize,cellLat,cellLong,cellAzimuth)}})
            mainJson[item]={'type':'FeatureCollection','provinceName':str(reqBody['provinceName']).lower(),'layerType':item,'requestID':requestID,'features':featuresDictList}
        with open('{}/Export.json'.format(folderAddress),'w',encoding='utf-8') as outfile:json.dump(mainJson,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return(200,'{}.zip'.format(requestID))
    except:return(500,serverErrorMsg)
# lteHandovercellToSectorJson({'vendor':'Ericsson','date':'20260615','siteName':'TH0001','provinceName':'Tehran'})
# # lteHandovercellToSectorJson({'vendor':'Ericsson','date':'20260615','siteName':'TH5171'})

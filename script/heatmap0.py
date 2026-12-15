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

def kpiProcess(folderPath:str,mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        return('NoData')
    # except:return('ValueError')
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
def heatmapKpiList(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        
        bandName=dataFilter.get('band','')
        bandKey=''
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
        legendsList=list(myclient['KPILegends']['Heatmap6'].find({'bandKey':bandKey},{'_id':False,'kpiName':True}))
        if len(legendsList)>0:
            kpiName_df=pd.DataFrame(legendsList)
            kpiNameList=list(dict.fromkeys(kpiName_df['kpiName'].values.tolist()))
        else:kpiNameList=[]
        return('ResponceOK',{'KPIName':kpiNameList})
    except:return('ValueError','ValueError')
# heatmapKpiList('mongodb://localhost:27017/','requestID')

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


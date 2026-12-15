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

def heatmapKpiNameListExport(reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiLevel=reqBody('kpiLevel','')
        vendor=reqBody('vendor','')
        tec=reqBody('tec','')
        kpiList=[]
        if (tec=='4G')&(vendor=='Huawei'):
            kpiList=[
                'DL_Traffic(GB)(HUAWEI_CELL_4G)',
                'UL_Traffic(GB)(HUAWEI_CELL_4G)',
                'Total_Traffic(GB)(Hu_Cell)',
                'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)',
                'Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)',
            ]
        elif (tec=='4G')&(vendor=='Ericsson'):
            kpiList=[
                'DL_Traffic(GB)(EUCell_Eric)',
                'UL_Traffic(GB)(EUCell_Eric)',
                'Total_Traffic(UL+DL)(GB)(EUCell_Eric)',
                'Average_UE_DL_Throughput(Mbps)(EUCell_Eric)',
                'Average_RRC_Connected_Users(EUCell_Eric)',
            ]
        elif (tec=='5G')&(vendor=='Huawei'):
            kpiList=[
                'Downlink_Traffic_GB_RLC_Layer(HU_5G_CELL)',
                'Uplink_Traffic_GB_RLC_Layer(HU_5G_CELL)',
                'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)',
                'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
                'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_',
                'N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)',
                'N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)',
                'N_NsaDc_SgNB_Add_Fail_Radio_License',
            ]
        return(kpiList)
    # except:return(500,serverErrorMsg)

def legendFind(reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=reqBody['kpiName']
        kpiLevel=reqBody['kpiLevel']
        direction=reqBody['direction']
        agg=reqBody['agg']
        if kpiLevel=='sectorLevel':filerDict={'kpiName':kpiName,'kpiLevel':kpiLevel,'direction':direction,'agg':agg,'legendType':'heatmap'}
        elif kpiLevel=='cellLevel':filerDict={'kpiName':kpiName,'kpiLevel':kpiLevel,'direction':direction,'agg':agg,'legendType':'heatmap'}
        else:filerDict={}
        dataList=list(myclient['TH_OPT']['Heatmap_legend'].find(filerDict,{'_id':False}))
        if len(dataList):dataList=dataList[:1]
        return(dataList)
    # except:return(500,serverErrorMsg)
# print(legendFind({'kpiName':'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','direction':'N','kpiLevel':'sectorLevel','agg':'DAILY'}))
# print(legendFind({'kpiName':'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','direction':'N','kpiLevel':'cellLevel','agg':'DAILY'}))

def legendInsert(reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        kpiName=reqBody['kpiName']
        kpiLevel=reqBody['kpiLevel']
        direction=reqBody['direction']
        agg=reqBody['agg']
        thresholdList=reqBody['thresholdList']
        myclient['TH_OPT']['Heatmap_legend'].update_one(
            {'kpiName':kpiName,'kpiLevel':kpiLevel,'direction':direction,'agg':agg,'legendType':'heatmap'},
            {'$set':
                {
                    'kpiName': kpiName,
                    'kpiLevel': kpiLevel,
                    'direction': direction,
                    'agg': agg,
                    'thresholdList':thresholdList,
                    'colorList':["#000000","#ff0000","#ffc000","#ffff00","#00ff00","#00b0ff"]
                }
             },
            upsert=True
            )
        myclient['TH_OPT']['Heatmap_legend'].update_one(
            {'kpiName':kpiName,'kpiLevel':kpiLevel,'direction':direction,'agg':agg,'legendType':'kml'},
            {'$set':
                {
                    'kpiName': kpiName,
                    'kpiLevel': kpiLevel,
                    'direction': direction,
                    'agg': agg,
                    'thresholdList':thresholdList,
                    'colorList':["#000000","#ff0000","#ffc000","#ffff00","#00ff00","#00b0ff"]
                }
             },
            upsert=True
            )
    # except:return(500,serverErrorMsg)
# legendInsert({'kpiName':'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','direction':'N','kpiLevel':'sectorLevel','agg':'DAILY','thresholdList':[[np.inf,678],[678,571],[571,531],[531,493],[493,345],[345,-np.inf]]})

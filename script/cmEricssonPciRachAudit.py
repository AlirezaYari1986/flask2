import math,os,time,pymongo,zipfile
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
import numpy as np
import pandas as pd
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
    provinceName=provinceName.lower()
    provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
    provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
    province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
    provinceKey_df=province_df.loc[province_df['ProvinceName']==provinceName]
    if len(provinceKey_df)>0:
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        return(provinceKey)
    else:return('')

def cmEricssonPciRachParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        if len(siteNameList):
            while '' in siteNameList:
                if '' in siteNameList:siteNameList.remove('')
            while ' ' in siteNameList:
                if ' ' in siteNameList:siteNameList.remove(' ')
        eutranCellCsvFileAddress='{}/PCIAndPRACHDiscrepancy.csv'.format(folderAddress)
        dbNameList=myclient.list_database_names()
        cmDate,dumpDbName='',''
        for item in dbNameList:
            if (str(item)[0:11]=='Ericsson_20'):
                if cmDate=='':
                    try:cmDate=int(str(item)[9:])
                    except:continue
                else:
                    try:
                        if int(str(item)[9:])>cmDate:cmDate=int(str(item)[9:])
                    except:continue
        dumpDbName='Ericsson_{}'.format(cmDate)
        if dumpDbName!='':
            regexPattern=''
            if 'ALL' not in siteNameList:regexPattern='('+'|'.join(['{}'.format(element[-4:]) for element in siteNameList])+')$'
            if 'ALL' in siteNameList:ericssonEutranCellFddMODictList=list(myclient[dumpDbName]['EUTRANCELLFDD'].find({},{'_id':False,'MeContext':True,'ClassName':True,'MO':True,'physicalLayerCellId':True,'physicalLayerCellIdGroup':True,'physicalLayerSubCellId':True,'rachRootSequence':True}))
            else:ericssonEutranCellFddMODictList=list(myclient[dumpDbName]['EUTRANCELLFDD'].find({'MeContext':{'$regex':regexPattern}},{'_id':False,'MeContext':True,'ClassName':True,'MO':True,'physicalLayerCellId':True,'physicalLayerCellIdGroup':True,'physicalLayerSubCellId':True,'rachRootSequence':True}))
            if len(ericssonEutranCellFddMODictList):ericssonEutranCellFddMO_df=pd.DataFrame(ericssonEutranCellFddMODictList)
            else:ericssonEutranCellFddMO_df=pd.DataFrame(columns=['MeContext','ClassName','MO','physicalLayerCellId','physicalLayerCellIdGroup','physicalLayerSubCellId','rachRootSequence'])
            if 'ALL' in siteNameList:ericssonEutranCellTddMODictList=list(myclient[dumpDbName]['EUTRANCELLTDD'].find({},{'_id':False,'MeContext':True,'ClassName':True,'MO':True,'physicalLayerCellId':True,'physicalLayerCellIdGroup':True,'physicalLayerSubCellId':True,'rachRootSequence':True}))
            else:ericssonEutranCellTddMODictList=list(myclient[dumpDbName]['EUTRANCELLTDD'].find({'MeContext':{'$regex':regexPattern}},{'_id':False,'MeContext':True,'ClassName':True,'MO':True,'physicalLayerCellId':True,'physicalLayerCellIdGroup':True,'physicalLayerSubCellId':True,'rachRootSequence':True}))
            if len(ericssonEutranCellTddMODictList):ericssonEutranCellTddMO_df=pd.DataFrame(ericssonEutranCellTddMODictList)
            else:ericssonEutranCellTddMO_df=pd.DataFrame(columns=['MeContext','ClassName','MO','physicalLayerCellId','physicalLayerCellIdGroup','physicalLayerSubCellId','rachRootSequence'])
            ericssonEutranCellMO_df=pd.concat([ericssonEutranCellFddMO_df,ericssonEutranCellTddMO_df],axis=0)
            ericssonEutranCellMO_df.reset_index(inplace=True,drop=True)
            if len(ericssonEutranCellMO_df)>0:
                ericssonEutranCellMO_df.fillna('',inplace=True)
                ericssonEutranCellMO_df['CellName']=ericssonEutranCellMO_df['MO'].str.split(',').str[5].str.split('=').str[1]
                ericssonEutranCellMO_df['SectorName']=ericssonEutranCellMO_df['CellName'].str[0:2]+ericssonEutranCellMO_df['CellName'].str[4:9]
                ericssonEutranCellMO_df=ericssonEutranCellMO_df[['ClassName','SectorName','physicalLayerCellId','physicalLayerCellIdGroup','physicalLayerSubCellId','rachRootSequence']].copy()
                ericssonEutranCellMO_df=ericssonEutranCellMO_df.drop_duplicates()
                ericssonEutranCellMO_df.reset_index(inplace=True,drop=True)
                ericssonEutranCellMO_df['physicalLayerCellId']=ericssonEutranCellMO_df['physicalLayerCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                ericssonEutranCellMO_df['physicalLayerCellIdGroup']=ericssonEutranCellMO_df['physicalLayerCellIdGroup'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                ericssonEutranCellMO_df['physicalLayerSubCellId']=ericssonEutranCellMO_df['physicalLayerSubCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                ericssonEutranCellMOPciTemp_df=ericssonEutranCellMO_df[['SectorName','physicalLayerCellId']].copy()
                ericssonEutranCellMOPciTemp_df=ericssonEutranCellMOPciTemp_df.drop_duplicates()
                ericssonEutranCellMOPciTemp_df.reset_index(inplace=True,drop=True)
                ericssonEutranCellMOPciTemp_df['count']=ericssonEutranCellMOPciTemp_df.groupby('SectorName')['physicalLayerCellId'].transform('size')
                ericssonEutranCellMO_df['physicalLayerCellIdCheck']=False
                ericssonEutranCellMO_df.loc[((ericssonEutranCellMO_df['physicalLayerCellId']!='')&(ericssonEutranCellMO_df['physicalLayerCellIdGroup']!='')&(ericssonEutranCellMO_df['physicalLayerSubCellId']!=''))&(ericssonEutranCellMO_df['physicalLayerCellId']==(3*ericssonEutranCellMO_df['physicalLayerCellIdGroup']+ericssonEutranCellMO_df['physicalLayerSubCellId'])),'physicalLayerCellIdCheck']=True
                ericssonEutranCellMO_df.loc[ericssonEutranCellMO_df['SectorName'].isin(list(ericssonEutranCellMOPciTemp_df.loc[ericssonEutranCellMOPciTemp_df['count']!=1,'SectorName'])),'physicalLayerCellIdCheck']=False
                ericssonEutranCellMORachTemp_df=ericssonEutranCellMO_df[['SectorName','rachRootSequence']].copy()
                ericssonEutranCellMORachTemp_df=ericssonEutranCellMORachTemp_df.drop_duplicates()
                ericssonEutranCellMORachTemp_df.reset_index(inplace=True,drop=True)
                ericssonEutranCellMORachTemp_df['count']=ericssonEutranCellMORachTemp_df.groupby('SectorName')['rachRootSequence'].transform('size')
                ericssonEutranCellMO_df['rachRootSequenceCheck']=False
                ericssonEutranCellMO_df.loc[~ericssonEutranCellMO_df['SectorName'].isin(list(ericssonEutranCellMORachTemp_df.loc[ericssonEutranCellMORachTemp_df['count']!=1,'SectorName'])),'rachRootSequenceCheck']=True
                finalEutranCellDiscrepancy_df=ericssonEutranCellMO_df[(ericssonEutranCellMO_df['SectorName'].str[0:2]==provinceKey)&((ericssonEutranCellMO_df['physicalLayerCellIdCheck']!=True)|(ericssonEutranCellMO_df['rachRootSequenceCheck']!=True))].copy()
                finalEutranCellDiscrepancy_df.reset_index(inplace=True,drop=True)
                if len(finalEutranCellDiscrepancy_df)>0:
                    finalEutranCellDiscrepancy_df=finalEutranCellDiscrepancy_df[['ClassName','SectorName','physicalLayerCellId','physicalLayerCellIdGroup','physicalLayerSubCellId','physicalLayerCellIdCheck','rachRootSequence','rachRootSequenceCheck']].copy()
                    finalEutranCellDiscrepancy_df.to_csv(eutranCellCsvFileAddress,index=False)
                    with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                        for root,dirs,files in os.walk(folderAddress):
                            for file in files:
                                fullPath=os.path.join(root,file)
                                relativePath=os.path.relpath(fullPath,folderAddress)
                                zipf.write(fullPath,relativePath)
                    return('ResponceOK','ResponceOK')
                else:return('ResponceOK','notFoundDiscrepancy')
            else:return('NoData','MO data is not exist')
        else:return('NoData','Ericsson dump is not exist')
    # except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','all']}
# print(cmEricssonPciRachParameter('Export','mongodb://172.27.114.59:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)


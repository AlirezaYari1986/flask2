import sys,os,pymongo,zipfile,time,pathlib,shutil
import pandas as pd
import numpy as np
from csv import QUOTE_NONE
from datetime import datetime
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
    except:return(s)
def to_float(s):
    try:return(float(s))
    except:return(s)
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
'''
def cmHuaweiIdleMobilityParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        cellSelCsvFileAddress,cellReselCsvFileAddress='{}/CellSelDiscrepancy.csv'.format(folderAddress),'{}/CellReselDiscrepancy.csv'.format(folderAddress)
        dbNameList=myclient.list_database_names()
        cmDate,dumpDbName='',''
        for item in dbNameList:
            if (str(item)[0:9]=='Huawei_20'):
                if cmDate=='':
                    try:cmDate=int(str(item)[7:])
                    except:continue
                else:
                    try:
                        if int(str(item)[7:])>cmDate:cmDate=int(str(item)[7:])
                    except:continue
        dumpDbName='Huawei_{}'.format(cmDate)
        huaweiLteCellSelMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCellSelMODictList=list(myclient[dumpDbName]['LTE_CELLSEL'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'QRxLevMin':True,'QQualMin':True}))
        else:huaweiLteCellSelMODictList=list(myclient[dumpDbName]['LTE_CELLSEL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'QRxLevMin':True,'QQualMin':True}))
        if len(huaweiLteCellSelMODictList):huaweiLteCellSelMO_df=pd.DataFrame(huaweiLteCellSelMODictList)
        else:huaweiLteCellSelMO_df=pd.DataFrame(columns=['siteName','LocalCellId','QRxLevMin','QQualMin'])
        finalCellSelDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCellSelMO_df)>0:
            huaweiLteCellSelMO_df.fillna('',inplace=True)
            huaweiLteCellSelMO_df['QRxLevMinCheck']=huaweiLteCellSelMO_df['QRxLevMin'].apply(lambda x:(True if ((to_float(x)<=-60)&(-64<=to_float(x))) else x) if isDecimal(x) else x)
            huaweiLteCellSelMO_df['QQualMinCheck']=huaweiLteCellSelMO_df['QQualMin'].apply(lambda x:(True if ((to_float(x)<=-18)|(to_float(x)==0)) else x) if isDecimal(x) else x)
            finalCellSelDiscrepancy_df=huaweiLteCellSelMO_df[(huaweiLteCellSelMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteCellSelMO_df['QRxLevMinCheck']!=True)|(huaweiLteCellSelMO_df['QQualMinCheck']!=True))].copy()
            finalCellSelDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCellSelDiscrepancy_df)>0:
                finalCellSelDiscrepancy_df=finalCellSelDiscrepancy_df[['siteName','LocalCellId','QRxLevMin','QRxLevMinCheck','QQualMin','QQualMinCheck']].copy()
                finalCellSelDiscrepancy_df.to_csv(cellSelCsvFileAddress,index=False)
        huaweiLteCellReselMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCellReselMODictList=list(myclient[dumpDbName]['LTE_CELLRESEL'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'Qhyst':True,'SNonIntraSearch':True,'ThrshServLow':True,'CellReselPriority':True,'QRxLevMin':True,'PMax':True,'SIntraSearch':True,'TReselEutran':True,'SIntraSearchQ':True,'SNonIntraSearchQ':True}))
        else:huaweiLteCellReselMODictList=list(myclient[dumpDbName]['LTE_CELLRESEL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'Qhyst':True,'SNonIntraSearch':True,'ThrshServLow':True,'CellReselPriority':True,'QRxLevMin':True,'PMax':True,'SIntraSearch':True,'TReselEutran':True,'SIntraSearchQ':True,'SNonIntraSearchQ':True}))
        if len(huaweiLteCellReselMODictList):huaweiLteCellReselMO_df=pd.DataFrame(huaweiLteCellReselMODictList)
        else:huaweiLteCellReselMO_df=pd.DataFrame(columns=['siteName','LocalCellId','Qhyst','SNonIntraSearch','ThrshServLow','CellReselPriority','QRxLevMin','PMax','SIntraSearch','TReselEutran','SIntraSearchQ','SNonIntraSearchQ'])
        finalCellReselDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCellReselMO_df)>0:
            huaweiLteCellReselMO_df.fillna('',inplace=True)
            huaweiLteCellReselMO_df['QhystCheck']=huaweiLteCellReselMO_df['Qhyst'].apply(lambda x:(True if (to_float(x[:-2])<=10) else x) if isDecimal(x[:-2]) else x)
            huaweiLteCellReselMO_df['SNonIntraSearchCheck']=huaweiLteCellReselMO_df['SNonIntraSearch'].apply(lambda x:(True if (to_float(x)==23) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['ThrshServLowCheck']=huaweiLteCellReselMO_df['ThrshServLow'].apply(lambda x:(True if (to_float(x)<=3) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['CellReselPriorityCheck']=huaweiLteCellReselMO_df['CellReselPriority'].apply(lambda x:(True if (to_float(x)==6) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['QRxLevMinCheck']=huaweiLteCellReselMO_df['QRxLevMin'].apply(lambda x:(True if ((to_float(x)<=-60)&(-64<=to_float(x))) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['PMaxCheck']=huaweiLteCellReselMO_df['PMax'].apply(lambda x:(True if (to_float(x)==23) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['SIntraSearchCheck']=huaweiLteCellReselMO_df['SIntraSearch'].apply(lambda x:(True if (to_float(x)==29) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['TReselEutranCheck']=huaweiLteCellReselMO_df['TReselEutran'].apply(lambda x:(True if (to_float(x)==1) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['SIntraSearchQCheck']=huaweiLteCellReselMO_df['SIntraSearchQ'].apply(lambda x:(True if (to_float(x)==5) else x) if isDecimal(x) else x)
            huaweiLteCellReselMO_df['SNonIntraSearchQCheck']=huaweiLteCellReselMO_df['SNonIntraSearchQ'].apply(lambda x:(True if (to_float(x)==4) else x) if isDecimal(x) else x)
            finalCellReselDiscrepancy_df=huaweiLteCellReselMO_df[(huaweiLteCellReselMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteCellReselMO_df['QhystCheck']!=True)|(huaweiLteCellReselMO_df['SNonIntraSearchCheck']!=True)|(huaweiLteCellReselMO_df['ThrshServLowCheck']!=True)|(huaweiLteCellReselMO_df['CellReselPriorityCheck']!=True)|(huaweiLteCellReselMO_df['QRxLevMinCheck']!=True)|(huaweiLteCellReselMO_df['PMaxCheck']!=True)|(huaweiLteCellReselMO_df['SIntraSearchCheck']!=True)|(huaweiLteCellReselMO_df['TReselEutranCheck']!=True)|(huaweiLteCellReselMO_df['SIntraSearchQCheck']!=True)|(huaweiLteCellReselMO_df['SNonIntraSearchQCheck']!=True))].copy()
            finalCellReselDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCellReselDiscrepancy_df)>0:
                finalCellReselDiscrepancy_df=finalCellReselDiscrepancy_df[['siteName','LocalCellId','Qhyst','QhystCheck','SNonIntraSearch','SNonIntraSearchCheck','ThrshServLow','ThrshServLowCheck','CellReselPriority','CellReselPriorityCheck','QRxLevMin','QRxLevMinCheck','PMax','PMaxCheck','SIntraSearch','SIntraSearchCheck','TReselEutran','TReselEutranCheck','SIntraSearchQ','SIntraSearchQCheck','SNonIntraSearchQ','SNonIntraSearchQCheck']].copy()
                finalCellReselDiscrepancy_df.to_csv(cellReselCsvFileAddress,index=False)
            if (len(finalCellSelDiscrepancy_df)>0)|(len(finalCellReselDiscrepancy_df)>0):
                with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                    for root,dirs,files in os.walk(folderAddress):
                        for file in files:
                            fullPath=os.path.join(root,file)
                            relativePath=os.path.relpath(fullPath,folderAddress)
                            zipf.write(fullPath,relativePath)
                return('ResponceOK','ResponceOK')
            else:return('ResponceOK','notFoundDiscrepancy')
        else:return('NoData','NoData')
    # # except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# print(cmHuaweiIdleMobilityParameter('Export/CM/Huawei/IdleMobilityParameter','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
'''
def cmHuaweiIdleMobilityParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/IdelMode'
        if not os.path.exists(sourceFolderAddress):return('NoData','Huawei dump is not exist')
        if len(os.listdir(sourceFolderAddress))<1:return('NoData','Huawei dump is not exist')
        if not os.path.exists('{}/{}'.format(folderAddress,requestID)):os.makedirs('{}/{}'.format(folderAddress,requestID))
        folderAddress='{}/{}'.format(folderAddress,requestID)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        if len(siteNameList):
            while '' in siteNameList:
                if '' in siteNameList:siteNameList.remove('')
            while ' ' in siteNameList:
                if ' ' in siteNameList:siteNameList.remove(' ')
        sourceFileList=os.listdir(sourceFolderAddress)
        for item in sourceFileList:
            if pathlib.Path(item).suffix=='.csv':
                source_df=pd.read_csv('{}/{}'.format(sourceFolderAddress,item))
                if ('siteName' in list(source_df.columns)):
                    if ('ALL' in siteNameList):
                        outputCsvFile=source_df.copy()
                        if (len(list(dict.fromkeys(outputCsvFile['siteName'].values.tolist())))>1)&('command' in list(source_df.columns)):outputCsvFile['command']=outputCsvFile['command']+'{'+outputCsvFile['siteName']+'}'
                    else:
                        outputCsvFile=source_df[(source_df['siteName']).isin(siteNameList)].copy()
                        outputCsvFile.reset_index(inplace=True,drop=True)
                        if (len(list(dict.fromkeys(outputCsvFile['siteName'].values.tolist())))>1)&('command' in list(source_df.columns)):outputCsvFile['command']=outputCsvFile['command']+'{'+outputCsvFile['siteName']+'}'
                else:outputCsvFile=source_df.copy()
                if len(outputCsvFile)>0:outputCsvFile.to_csv('{}/{}'.format(folderAddress,item),index=False)
        if len(os.listdir(folderAddress))>0:
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        if os.path.exists('{}.zip'.format(folderAddress)):return('ResponceOK','ResponceOK')
        else:return('ResponceOK','notFoundDiscrepancy')
    # except:return('ValueError','OperationError')
# reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','all']}
# # reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','th0221']}
# OutputFolderAddress='Export/CM/Huawei/Temp'
# print(cmHuaweiIdleMobilityParameter(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

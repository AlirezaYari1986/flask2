import warnings
warnings.filterwarnings('ignore')
import math,os,pathlib,pymongo,zipfile,shutil
from csv import QUOTE_NONE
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

def cmEricssonGsmCellStatus(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CMServiceRipo/GsmCellStatus'
        if os.path.exists(sourceFolderAddress):
            if len(os.listdir(sourceFolderAddress))>0:
                if not os.path.exists('{}/{}'.format(folderAddress,requestID)):os.makedirs('{}/{}'.format(folderAddress,requestID))
                folderAddress='{}/{}'.format(folderAddress,requestID)
                provinceKey=provinceKeyExport(provinceName.lower())
                siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
                if len(siteNameList):
                    while '' in siteNameList:
                        if '' in siteNameList:siteNameList.remove('')
                    while ' ' in siteNameList:
                        if ' ' in siteNameList:siteNameList.remove(' ')
                if 'ALL' in siteNameList:
                    if os.path.exists(folderAddress):shutil.rmtree(folderAddress)
                    shutil.copytree(sourceFolderAddress,folderAddress)
                    if len(os.listdir(folderAddress))>0:
                        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        shutil.rmtree(folderAddress)
                else:
                    siteCodeList=['{}'.format(element[-4:]) for element in siteNameList]
                    sourceFileList=os.listdir(sourceFolderAddress)
                    for item in sourceFileList:
                        if pathlib.Path(item).suffix=='.csv':
                            source_df=pd.read_csv('{}/{}'.format(sourceFolderAddress,item))
                            if 'MeContext' in list(source_df.columns):
                                temp_df=source_df[(source_df['MeContext'].str[-4:]).isin(siteCodeList)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df)>0:temp_df.to_csv('{}/{}'.format(folderAddress,item),index=False)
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
            else:return('NoData','Ericsson dump is not exist')
        else:return('NoData','Ericsson dump is not exist')
    except:return('ValueError','OperationError')
def cmEricssonGsmMasterDbExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CMServiceRipo/GsmMasterDB'
        if os.path.exists(sourceFolderAddress):
            if len(os.listdir(sourceFolderAddress))>0:
                if not os.path.exists('{}/{}'.format(folderAddress,requestID)):os.makedirs('{}/{}'.format(folderAddress,requestID))
                folderAddress='{}/{}'.format(folderAddress,requestID)
                provinceKey=provinceKeyExport(provinceName.lower())
                siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
                if len(siteNameList):
                    while '' in siteNameList:
                        if '' in siteNameList:siteNameList.remove('')
                    while ' ' in siteNameList:
                        if ' ' in siteNameList:siteNameList.remove(' ')
                if 'ALL' in siteNameList:
                    if os.path.exists(folderAddress):shutil.rmtree(folderAddress)
                    shutil.copytree(sourceFolderAddress,folderAddress)
                    if len(os.listdir(folderAddress))>0:
                        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        shutil.rmtree(folderAddress)
                else:
                    siteCodeList=['{}'.format(element[-4:]) for element in siteNameList]
                    sourceFileList=os.listdir(sourceFolderAddress)
                    for item in sourceFileList:
                        if pathlib.Path(item).suffix=='.csv':
                            source_df=pd.read_csv('{}/{}'.format(sourceFolderAddress,item))
                            if 'MeContext' in list(source_df.columns):
                                temp_df=source_df[(source_df['MeContext'].str[-4:]).isin(siteCodeList)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df)>0:temp_df.to_csv('{}/{}'.format(folderAddress,item),index=False)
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
            else:return('NoData','Ericsson dump is not exist')
        else:return('NoData','Ericsson dump is not exist')
    except:return('ValueError','OperationError')

# reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','all']}
# reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','th0221']}
# OutputFolderAddress='Export/CM/Ericsson/Temp'
# print(cmEricssonLteToGeranRelationAudit(OutputFolderAddress,'mongodb://172.27.114.59:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
def cmEricssonUmtsCellStatus(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CMServiceRipo/UmtsCellStatus'
        if os.path.exists(sourceFolderAddress):
            if len(os.listdir(sourceFolderAddress))>0:
                if not os.path.exists('{}/{}'.format(folderAddress,requestID)):os.makedirs('{}/{}'.format(folderAddress,requestID))
                folderAddress='{}/{}'.format(folderAddress,requestID)
                provinceKey=provinceKeyExport(provinceName.lower())
                siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
                if len(siteNameList):
                    while '' in siteNameList:
                        if '' in siteNameList:siteNameList.remove('')
                    while ' ' in siteNameList:
                        if ' ' in siteNameList:siteNameList.remove(' ')
                if 'ALL' in siteNameList:
                    if os.path.exists(folderAddress):shutil.rmtree(folderAddress)
                    shutil.copytree(sourceFolderAddress,folderAddress)
                    if len(os.listdir(folderAddress))>0:
                        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        shutil.rmtree(folderAddress)
                else:
                    siteCodeList=['{}'.format(element[-4:]) for element in siteNameList]
                    sourceFileList=os.listdir(sourceFolderAddress)
                    for item in sourceFileList:
                        if pathlib.Path(item).suffix=='.csv':
                            source_df=pd.read_csv('{}/{}'.format(sourceFolderAddress,item))
                            if 'MeContext' in list(source_df.columns):
                                temp_df=source_df[(source_df['MeContext'].str[-4:]).isin(siteCodeList)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df)>0:temp_df.to_csv('{}/{}'.format(folderAddress,item),index=False)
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
            else:return('NoData','Ericsson dump is not exist')
        else:return('NoData','Ericsson dump is not exist')
    except:return('ValueError','OperationError')

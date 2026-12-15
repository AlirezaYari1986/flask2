import math,os,time,pymongo,zipfile,pathlib,shutil
import pandas as pd
import numpy as np
from geopy.distance import geodesic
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

def cmEricssonMissingAnchorCommand(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Ericsson/MissingAnchor'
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
                            elif 'SourceMeContext' in list(source_df.columns):
                                temp_df=source_df[(source_df['SourceMeContext'].str[-4:]).isin(siteCodeList)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df)>0:temp_df.to_csv('{}/{}'.format(folderAddress,item),index=False)
                        elif item=='EricssonAdditionCommandFiles':
                            if not os.path.exists('{}/EricssonAdditionCommandFiles'.format(folderAddress)):os.makedirs('{}/EricssonAdditionCommandFiles'.format(folderAddress))
                            commandFileList=os.listdir('{}/EricssonAdditionCommandFiles'.format(sourceFolderAddress))
                            for item in commandFileList:
                                if str(item)[-8:-4] in siteCodeList:shutil.copy2('{}/EricssonAdditionCommandFiles/{}'.format(sourceFolderAddress,item),'{}/EricssonAdditionCommandFiles/{}'.format(folderAddress,item))
                        elif item=='EricssonDeletionCommandFiles':
                            if not os.path.exists('{}/EricssonDeletionCommandFiles'.format(folderAddress)):os.makedirs('{}/EricssonDeletionCommandFiles'.format(folderAddress))
                            commandFileList=os.listdir('{}/EricssonDeletionCommandFiles'.format(sourceFolderAddress))
                            for item in commandFileList:
                                if str(item)[-8:-4] in siteCodeList:shutil.copy2('{}/EricssonDeletionCommandFiles/{}'.format(sourceFolderAddress,item),'{}/EricssonDeletionCommandFiles/{}'.format(folderAddress,item))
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
    # except:return('ValueError','OperationError')

import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,random,math,zipfile,pathlib,shutil
import pandas as pd
import numpy as np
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
'''
def cmHuaweiMmeIPAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        mmeIpList=['10.134.18.35','10.10.181.161','10.10.11.161','10.10.132.161','10.134.18.45']
        print('s')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        mmeCsvFileAddress='{}/MMEDiscrepancy.csv'.format(folderAddress)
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
        huaweiLteCellMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({},{'_id':False,'siteName':True,'CellActiveState':True}))
        else:huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'CellActiveState':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','CellActiveState'])
        huaweiLteSctppeerMODictList=[]
        if 'ALL' in siteNameList:huaweiLteSctppeerMODictList=list(myclient[dumpDbName]['LTE_SCTPPEER'].find({},{'_id':False,'siteName':True,'SIGIP2V4':True}))
        else:huaweiLteSctppeerMODictList=list(myclient[dumpDbName]['LTE_SCTPPEER'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'SIGIP2V4':True}))
        if len(huaweiLteSctppeerMODictList):huaweiLteSctppeerMO_df=pd.DataFrame(huaweiLteSctppeerMODictList)
        else:huaweiLteSctppeerMO_df=pd.DataFrame(columns=['siteName','LocalCellId','CellActiveState'])
        print(huaweiLteCellMO_df)
        print(huaweiLteSctppeerMO_df)
        if (len(huaweiLteCellMO_df)>0):
            huaweiLteCellMO_df=huaweiLteCellMO_df[huaweiLteCellMO_df['CellActiveState']=='Active'].copy()
            huaweiLteCellMO_df=huaweiLteCellMO_df.drop_duplicates()
            huaweiLteCellMO_df.reset_index(inplace=True,drop=True)
        if ((len(huaweiLteCellMO_df)>0)&(len(huaweiLteSctppeerMO_df)>0)):
            huaweiLteSctppeerMO_df=huaweiLteSctppeerMO_df.drop_duplicates()
            huaweiLteSctppeerMO_df.reset_index(inplace=True,drop=True)
            theorySiteIP_df=pd.DataFrame()
            for item in mmeIpList:
                temp_df=huaweiLteCellMO_df[['siteName']].copy()
                temp_df['SIGIP2V4']=item
                theorySiteIP_df=pd.concat([theorySiteIP_df,temp_df],axis=0)
            theorySiteIP_df=theorySiteIP_df.drop_duplicates()
            theorySiteIP_df.reset_index(inplace=True,drop=True)
            theorySiteIP_df['mergeKey']=theorySiteIP_df['siteName']+'_'+theorySiteIP_df['SIGIP2V4']
            huaweiLteSctppeerMO_df['mergeKey']=huaweiLteSctppeerMO_df['siteName']+'_'+huaweiLteSctppeerMO_df['SIGIP2V4']
            theorySiteIP_df['SIGIP2V4Check']=False
            theorySiteIP_df.loc[theorySiteIP_df['mergeKey'].isin(huaweiLteSctppeerMO_df['mergeKey']),'SIGIP2V4Check']=True
            finalSctppeerMODiscrepancy_df=pd.DataFrame()
            finalSctppeerMODiscrepancy_df=theorySiteIP_df[(theorySiteIP_df['siteName'].str[0:2]==provinceKey)&(theorySiteIP_df['siteName'].isin(siteNameList))&(theorySiteIP_df['SIGIP2V4Check']!=True)].copy()
            finalSctppeerMODiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalSctppeerMODiscrepancy_df)>0:
                finalSctppeerMODiscrepancy_df=finalSctppeerMODiscrepancy_df[['siteName','SIGIP2V4','SIGIP2V4Check']].copy()
                finalSctppeerMODiscrepancy_df.to_csv(mmeCsvFileAddress,index=False)
                with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                    for root,dirs,files in os.walk(folderAddress):
                        for file in files:
                            fullPath=os.path.join(root,file)
                            relativePath=os.path.relpath(fullPath,folderAddress)
                            zipf.write(fullPath,relativePath)
                return('ResponceOK','ResponceOK')
            else:return('ResponceOK','notFoundDiscrepancy')
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th2634','all']}
# print(cmHuaweiMmeIPAudit('Export/CM/Huawei/CsfbParameter','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
'''
def cmHuaweiMmeIPAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/MME'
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
# print(cmHuaweiMmeIPAudit(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
import sys,os,pymongo,json,time,zipfile,pathlib,shutil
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
def cmHuaweiTacLacMappingAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        csvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/tacLacMappingDiscrepancy.csv'.format(folderAddress),'{}/tacLacMappingDiscrepancyCommand.txt'.format(folderAddress),'{}/tacLacMappingDiscrepancyCommand.txt'.format(folderAddress)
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
        huaweiUmtsUCellSetupMODictList=list(myclient[dumpDbName]['UMTS_UCELLSETUP'].find({},{'_id':False,'CELLNAME':True,'LAC':True}))
        if len(huaweiUmtsUCellSetupMODictList):huaweiUmtsUCellSetupMO_df=pd.DataFrame(huaweiUmtsUCellSetupMODictList)
        else:huaweiUmtsUCellSetupMO_df=pd.DataFrame(columns=['CELLNAME','LAC'])
        if len(huaweiUmtsUCellSetupMO_df)>0:
            huaweiUmtsUCellSetupMO_df['umtsSiteName']=huaweiUmtsUCellSetupMO_df['CELLNAME'].str[0:2]+huaweiUmtsUCellSetupMO_df['CELLNAME'].str[4:8]
            huaweiUmtsUCellSetupMO_df['LAC']=huaweiUmtsUCellSetupMO_df['LAC'].str[2:]
            huaweiUmtsUCellSetupMO_df['LAC']=huaweiUmtsUCellSetupMO_df['LAC'].apply(lambda x:int(x,16))
            huaweiUmtsUCellSetupMO_df['LAC']=huaweiUmtsUCellSetupMO_df['LAC'].apply(lambda x:str(int(float(x)))  if isDecimal(x) else '')
            huaweiUmtsUCellSetupMO_df=huaweiUmtsUCellSetupMO_df[['umtsSiteName','LAC']].copy()
            huaweiUmtsUCellSetupMO_df=huaweiUmtsUCellSetupMO_df.drop_duplicates()
            huaweiUmtsUCellSetupMO_df.reset_index(inplace=True,drop=True)
        huaweiLteCnOperatorTaMODictList=list(myclient[dumpDbName]['LTE_CNOPERATORTA'].find({},{'_id':False,'siteName':True,'Tac':True}))
        if len(huaweiLteCnOperatorTaMODictList):huaweiLteCnOperatorTaMO_df=pd.DataFrame(huaweiLteCnOperatorTaMODictList)
        else:huaweiLteCnOperatorTaMO_df=pd.DataFrame(columns=['siteName','Tac'])
        if len(huaweiLteCnOperatorTaMO_df)>0:
            huaweiLteCnOperatorTaMO_df['lteSiteName']=huaweiLteCnOperatorTaMO_df['siteName']
            huaweiLteCnOperatorTaMO_df['lteTAC']=huaweiLteCnOperatorTaMO_df['Tac']
            huaweiLteCnOperatorTaMO_df=huaweiLteCnOperatorTaMO_df[['lteSiteName','lteTAC']].copy()
            huaweiLteCnOperatorTaMO_df=huaweiLteCnOperatorTaMO_df.drop_duplicates()
            huaweiLteCnOperatorTaMO_df.reset_index(inplace=True,drop=True)
        huaweiNrGnbTrackingAreaMODictList=list(myclient[dumpDbName]['LTE_GNBTRACKINGAREA'].find({},{'_id':False,'siteName':True,'Tac':True}))
        if len(huaweiNrGnbTrackingAreaMODictList):huaweiNrGnbTrackingAreaMO_df=pd.DataFrame(huaweiNrGnbTrackingAreaMODictList)
        else:huaweiNrGnbTrackingAreaMO_df=pd.DataFrame(columns=['siteName','Tac'])
        if len(huaweiNrGnbTrackingAreaMO_df)>0:
            huaweiNrGnbTrackingAreaMO_df['nrSiteName']=huaweiNrGnbTrackingAreaMO_df['siteName']
            huaweiNrGnbTrackingAreaMO_df['nrTAC']=huaweiNrGnbTrackingAreaMO_df['Tac']
            huaweiNrGnbTrackingAreaMO_df=huaweiNrGnbTrackingAreaMO_df[['nrSiteName','nrTAC']].copy()
            huaweiNrGnbTrackingAreaMO_df=huaweiNrGnbTrackingAreaMO_df.drop_duplicates()
            huaweiNrGnbTrackingAreaMO_df.reset_index(inplace=True,drop=True)
        # allSite_df=pd.DataFrame({'SiteName':list(dict.fromkeys(list(huaweiUmtsUCellSetupMO_df['umtsSiteName'])+list(huaweiLteCnOperatorTaMO_df['lteSiteName'])+list(huaweiNrGnbTrackingAreaMO_df['nrSiteName'])))})
        if (len(huaweiUmtsUCellSetupMO_df)>0)&(len(huaweiLteCnOperatorTaMO_df)>0)&(len(huaweiNrGnbTrackingAreaMO_df)>0):
            allSite_df=pd.DataFrame({'SiteName':list(dict.fromkeys(list(huaweiUmtsUCellSetupMO_df['umtsSiteName'])+list(huaweiLteCnOperatorTaMO_df['lteSiteName'])))})
            finalData_df=allSite_df.merge(huaweiUmtsUCellSetupMO_df,how='left',left_on='SiteName',right_on='umtsSiteName')
            finalData_df=finalData_df.merge(huaweiLteCnOperatorTaMO_df,how='left',left_on='SiteName',right_on='lteSiteName')
            finalData_df=finalData_df.merge(huaweiNrGnbTrackingAreaMO_df,how='left',left_on='SiteName',right_on='nrSiteName')
            finalData_df.fillna('',inplace=True)
            finalData_df=finalData_df[(finalData_df['SiteName'].isin(siteNameList))&(finalData_df['SiteName'].str[0:2]==provinceKey)&(((finalData_df['LAC']!='')&(finalData_df['LAC'].str[0]!='3'))|((finalData_df['lteTAC']!='')&(finalData_df['lteTAC'].str[0]!='4'))|((finalData_df['nrTAC']!='')&(finalData_df['nrTAC'].str[0]!='5'))|((finalData_df['LAC']!='')&(finalData_df['lteTAC']!='')&(finalData_df['nrTAC']!='')&((finalData_df['LAC'].str[1:]!=finalData_df['lteTAC'].str[1:])|(finalData_df['lteTAC'].str[1:]!=finalData_df['nrTAC'].str[1:]))))].copy()
            finalData_df.reset_index(inplace=True,drop=True)
            if len(finalData_df)>0:
                finalData_df=finalData_df.drop_duplicates()
                finalData_df.reset_index(inplace=True,drop=True)
                finalData_df=finalData_df[['SiteName','LAC','lteTAC','nrTAC']].copy()
                finalData_df.to_csv(csvFileAddress,index=False)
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
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# print(cmHuaweiTacLacMappingAudit('Export/CM/Huawei/TacLacMapping','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
'''
def cmHuaweiTacLacMappingAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/TacLacMapping'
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
# print(cmHuaweiTacLacMappingAudit(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

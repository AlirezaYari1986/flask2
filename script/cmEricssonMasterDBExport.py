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

def cmEricssonMasterDBExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        tecType=dataFilter['tec']
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        if len(siteNameList):
            while '' in siteNameList:
                if '' in siteNameList:siteNameList.remove('')
            while ' ' in siteNameList:
                if ' ' in siteNameList:siteNameList.remove(' ')
        if tecType=='GSM':
            sourceFileAddress='Export/CM/Ericsson/MasterData/ExtractTehranGsmMasterDB.csv'
            if os.path.isfile(sourceFileAddress):
                folderAddress='{}/{}'.format(folderAddress,requestID)
                if os.path.exists(folderAddress):shutil.rmtree(folderAddress)
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                if 'ALL' in siteNameList:
                    shutil.copyfile(sourceFileAddress,'{}/ExtractTehranGsmMasterDB.csv'.format(folderAddress))
                    if len(os.listdir(folderAddress))>0:
                        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        shutil.rmtree(folderAddress)
                else:
                    temp_df=pd.read_csv(sourceFileAddress)
                    temp_df=temp_df[temp_df['SITE'].isin(siteNameList)].copy()
                    temp_df.reset_index(inplace=True,drop=True)
                    if len(temp_df)>0:
                        temp_df=temp_df[['OSS','BSC','SITE','Sector','BAND','RRU','serialNumber','KRC','Count_Of_RRU_2G','MAX_Of_RRU_ONSITE_2G','CHGR','BCCHNO','BSPWRB','MSTXPWR','NUMREQBPC_PERCHGR','NUMREQBPC','TRX_COUNT','BSPWRT(dBm)','POWER(mW)','Trxs','RfBranch_Counts','RfBranchs','POWER(mW)_Total(2G)']].copy()
                        temp_df.to_csv('{}/ExtractTehranGsmMasterDB.csv'.format(folderAddress),index=False)
                    else:
                        temp_df=pd.DataFrame(columns=['OSS','BSC','SITE','Sector','BAND','RRU','serialNumber','KRC','Count_Of_RRU_2G','MAX_Of_RRU_ONSITE_2G','CHGR','BCCHNO','BSPWRB','MSTXPWR','NUMREQBPC_PERCHGR','NUMREQBPC','TRX_COUNT','BSPWRT(dBm)','POWER(mW)','Trxs','RfBranch_Counts','RfBranchs','POWER(mW)_Total(2G)'])
                        temp_df.to_csv('{}/ExtractTehranGsmMasterDB.csv'.format(folderAddress),index=False)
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
        elif tecType=='UMTS':
            sourceFileAddress='Export/CM/Ericsson/MasterData/ExtractTehranUmtsMasterDB.csv'
            if os.path.isfile(sourceFileAddress):
                folderAddress='{}/{}'.format(folderAddress,requestID)
                if os.path.exists(folderAddress):shutil.rmtree(folderAddress)
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                if 'ALL' in siteNameList:
                    shutil.copyfile(sourceFileAddress,'{}/ExtractTehranUmtsMasterDB.csv'.format(folderAddress))
                    if len(os.listdir(folderAddress))>0:
                        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        shutil.rmtree(folderAddress)
                else:
                    temp_df=pd.read_csv(sourceFileAddress)
                    temp_df=temp_df[temp_df['SITE'].isin(siteNameList)].copy()
                    temp_df.reset_index(inplace=True,drop=True)
                    # print(list(temp_df.columns))
                    if len(temp_df)>0:
                        temp_df=temp_df[['NodeId','SITE','Sector','NodeBCell','BAND','RRU','KRC','serialNumber','NodeBLocalCellId','maximumTransmissionPower(dBm)','maxDlPowerCapability(dBm)','maxDlPowerCapability(mW)_Total','FieldReplaceableUnitId','AntennaUnitGroupId','SectorEquipmentFunctionId','RfBranch','Count_Of_RRU_3G','COUNTCARR','MAX_Of_RRU_ONSITE_3G']].copy()
                        temp_df.to_csv('{}/ExtractTehranUmtsMasterDB.csv'.format(folderAddress),index=False)
                    else:
                        temp_df=pd.DataFrame(columns=['NodeId','SITE','Sector','NodeBCell','BAND','RRU','KRC','serialNumber','NodeBLocalCellId','maximumTransmissionPower(dBm)','maxDlPowerCapability(dBm)','maxDlPowerCapability(mW)_Total','FieldReplaceableUnitId','AntennaUnitGroupId','SectorEquipmentFunctionId','RfBranch','Count_Of_RRU_3G','COUNTCARR','MAX_Of_RRU_ONSITE_3G'])
                        temp_df.to_csv('{}/ExtractTehranUmtsMasterDB.csv'.format(folderAddress),index=False)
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
        elif tecType=='LTE':
            sourceFileAddress='Export/CM/Ericsson/MasterData/ExtractTehranLteMasterDB.csv'
            if os.path.isfile(sourceFileAddress):
                folderAddress='{}/{}'.format(folderAddress,requestID)
                if os.path.exists(folderAddress):shutil.rmtree(folderAddress)
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                if 'ALL' in siteNameList:
                    shutil.copyfile(sourceFileAddress,'{}/ExtractTehranLteMasterDB.csv'.format(folderAddress))
                    if len(os.listdir(folderAddress))>0:
                        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                            for root,dirs,files in os.walk(folderAddress):
                                for file in files:
                                    fullPath=os.path.join(root,file)
                                    relativePath=os.path.relpath(fullPath,folderAddress)
                                    zipf.write(fullPath,relativePath)
                        shutil.rmtree(folderAddress)
                else:
                    temp_df=pd.read_csv(sourceFileAddress)
                    temp_df=temp_df[temp_df['Site name'].isin(siteNameList)].copy()
                    temp_df.reset_index(inplace=True,drop=True)
                    if len(temp_df)>0:
                        temp_df=temp_df[['Site name','Sector','EUtranCellFDDId','dlChannelBandwidth','noOfTxAntennas','RRU','serialNumber','KRC','BAND','COUNTCARR','Count_Of_RRU_4G','EUtranCell','configuredMaxTxPower','configuredMaxTxPower_total','MAX_Of_RRU_ONSITE_4G']].copy()
                        temp_df.to_csv('{}/ExtractTehranExtractTehranLteMasterDBmtsMasterDB.csv'.format(folderAddress),index=False)
                    else:
                        temp_df=pd.DataFrame(columns=['Site name','Sector','EUtranCellFDDId','dlChannelBandwidth','noOfTxAntennas','RRU','serialNumber','KRC','BAND','COUNTCARR','Count_Of_RRU_4G','EUtranCell','configuredMaxTxPower','configuredMaxTxPower_total','MAX_Of_RRU_ONSITE_4G'])
                        temp_df.to_csv('{}/ExtractTehranLteMasterDB.csv'.format(folderAddress),index=False)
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
    except:return('ValueError','OperationError')
# reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004',''],'tec':'LTE'}
# OutputFolderAddress='Export/CM/Ericsson/Temp'
# print(cmricssonMasterDBExport(OutputFolderAddress,'mongodb://172.27.114.59:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))


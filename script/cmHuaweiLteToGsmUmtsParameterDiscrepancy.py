import sys,os,pymongo,json,time,zipfile,shutil,pathlib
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
def cmHuaweiLteToGsmUmtsParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        lteInterRatHoCommCsvFileAddress,lteInterRatHoCommGroupCsvFileAddress,lteInterRatHoGeranGroupCsvFileAddress,lteInterRatHoUtranGroupCsvFileAddress,cellHoParaCFGCsvFileAddress='{}/LteInterRatHoCommParameterDiscrepancy.csv'.format(folderAddress),'{}/LteInterRatHoCommGroupParameterDiscrepancy.csv'.format(folderAddress),'{}/LteInterRatHoGeranGroupParameterDiscrepancy.csv'.format(folderAddress),'{}/LteInterRatHoUtranGroupParameterDiscrepancy.csv'.format(folderAddress),'{}/CellHoParaCFGParameterDiscrepancy.csv'.format(folderAddress)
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
        if 'ALL' in siteNameList:huaweiLteInterRatHoCommMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOCOMM'].find({},{'_id':False,'siteName':True,'InterRatHoGeranRprtInterval':True,'InterRatHoUtranB1MeasQuan':True,'InterRatHoUtranRprtInterval':True,'InterRatCdmaHrpdRprtInterval':True,'InterRatHoA1A2TrigQuan':True,'InterRatHoEventType':True}))
        else:huaweiLteInterRatHoCommMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOCOMM'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'InterRatHoGeranRprtInterval':True,'InterRatHoUtranB1MeasQuan':True,'InterRatHoUtranRprtInterval':True,'InterRatCdmaHrpdRprtInterval':True,'InterRatHoA1A2TrigQuan':True,'InterRatHoEventType':True}))
        if len(huaweiLteInterRatHoCommMODictList):huaweiLteInterRatHoCommMO_df=pd.DataFrame(huaweiLteInterRatHoCommMODictList)
        else:huaweiLteInterRatHoCommMO_df=pd.DataFrame(columns=['siteName','InterRatHoGeranRprtInterval','InterRatHoUtranB1MeasQuan','InterRatHoUtranRprtInterval','InterRatCdmaHrpdRprtInterval','InterRatHoA1A2TrigQuan','InterRatHoEventType'])
        if len(huaweiLteInterRatHoCommMO_df)>0:
            huaweiLteInterRatHoCommMO_df.fillna('',inplace=True)
            huaweiLteInterRatHoCommMO_df['InterRatHoGeranRprtIntervalCheck']=huaweiLteInterRatHoCommMO_df['InterRatHoGeranRprtInterval'].apply(lambda x:True if x=='480ms' else False)
            huaweiLteInterRatHoCommMO_df['InterRatHoUtranB1MeasQuanCheck']=huaweiLteInterRatHoCommMO_df['InterRatHoUtranB1MeasQuan'].apply(lambda x:True if x=='BOTH' else False)
            huaweiLteInterRatHoCommMO_df['InterRatHoUtranRprtIntervalCheck']=huaweiLteInterRatHoCommMO_df['InterRatHoUtranRprtInterval'].apply(lambda x:True if x=='480ms' else False)
            huaweiLteInterRatHoCommMO_df['InterRatCdmaHrpdRprtIntervalCheck']=huaweiLteInterRatHoCommMO_df['InterRatCdmaHrpdRprtInterval'].apply(lambda x:True if x=='480ms' else False)
            huaweiLteInterRatHoCommMO_df['InterRatHoA1A2TrigQuanCheck']=huaweiLteInterRatHoCommMO_df['InterRatHoA1A2TrigQuan'].apply(lambda x:True if x=='RSRP' else False)
            huaweiLteInterRatHoCommMO_df['InterRatHoEventTypeCheck']=huaweiLteInterRatHoCommMO_df['InterRatHoEventType'].apply(lambda x:True if x=='EventB1' else False)
            finalLteInterRatHoCommDiscrepancy_df=huaweiLteInterRatHoCommMO_df[(huaweiLteInterRatHoCommMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteInterRatHoCommMO_df['InterRatHoGeranRprtIntervalCheck']!=True)|(huaweiLteInterRatHoCommMO_df['InterRatHoUtranB1MeasQuanCheck']!=True)|(huaweiLteInterRatHoCommMO_df['InterRatHoUtranRprtIntervalCheck']!=True)|(huaweiLteInterRatHoCommMO_df['InterRatCdmaHrpdRprtIntervalCheck']!=True)|(huaweiLteInterRatHoCommMO_df['InterRatHoA1A2TrigQuanCheck']!=True)|(huaweiLteInterRatHoCommMO_df['InterRatHoEventTypeCheck']!=True))].copy()
            finalLteInterRatHoCommDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalLteInterRatHoCommDiscrepancy_df)>0:
                finalLteInterRatHoCommDiscrepancy_df=finalLteInterRatHoCommDiscrepancy_df[['siteName','InterRatHoGeranRprtInterval','InterRatHoGeranRprtIntervalCheck','InterRatHoUtranB1MeasQuan','InterRatHoUtranB1MeasQuanCheck','InterRatHoUtranRprtInterval','InterRatHoUtranRprtIntervalCheck','InterRatCdmaHrpdRprtInterval','InterRatCdmaHrpdRprtIntervalCheck','InterRatHoA1A2TrigQuan','InterRatHoA1A2TrigQuanCheck','InterRatHoEventType','InterRatHoEventTypeCheck']].copy()
                finalLteInterRatHoCommDiscrepancy_df=finalLteInterRatHoCommDiscrepancy_df.drop_duplicates()
                finalLteInterRatHoCommDiscrepancy_df.reset_index(inplace=True,drop=True)
                finalLteInterRatHoCommDiscrepancy_df.to_csv(lteInterRatHoCommCsvFileAddress,index=False)
        # ****************************
        if 'ALL' in siteNameList:huaweiLteInterRatHoCommGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOCOMMGROUP'].find({'InterRatHoCommGroupId':'0'},{'_id':False,'siteName':True,'InterRatHoA1A2TimeToTrig':True,'InterRatHoA1ThdRsrp':True,'InterRatHoA1ThdRsrq':True,'InterRatHoA2ThdRsrp':True,'InterRatHoA2ThdRsrq':True}))
        else:huaweiLteInterRatHoCommGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOCOMMGROUP'].find({'$and':[{'InterRatHoCommGroupId':'0'},{'siteName':{'$in':siteNameList}}]},{'_id':False,'siteName':True,'InterRatHoA1A2TimeToTrig':True,'InterRatHoA1ThdRsrp':True,'InterRatHoA1ThdRsrq':True,'InterRatHoA2ThdRsrp':True,'InterRatHoA2ThdRsrq':True}))
        if len(huaweiLteInterRatHoCommGroupMODictList):huaweiLteInterRatHoCommGroupMO_df=pd.DataFrame(huaweiLteInterRatHoCommGroupMODictList)
        else:huaweiLteInterRatHoCommGroupMO_df=pd.DataFrame(columns=['siteName','InterRatHoA1A2TimeToTrig','InterRatHoA1ThdRsrp','InterRatHoA1ThdRsrq','InterRatHoA2ThdRsrp','InterRatHoA2ThdRsrq'])
        if len(huaweiLteInterRatHoCommGroupMO_df)>0:
            huaweiLteInterRatHoCommGroupMO_df.fillna('',inplace=True)
            huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1A2TimeToTrigCheck']=huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1A2TimeToTrig'].apply(lambda x:True if x=='640ms' else False)
            huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1ThdRsrpCheck']=huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1ThdRsrp'].apply(lambda x:True if x=='-124' else False)
            huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1ThdRsrqCheck']=huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1ThdRsrq'].apply(lambda x:True if x=='-20' else False)
            huaweiLteInterRatHoCommGroupMO_df['InterRatHoA2ThdRsrpCheck']=huaweiLteInterRatHoCommGroupMO_df['InterRatHoA2ThdRsrp'].apply(lambda x:True if x=='-124' else False)
            huaweiLteInterRatHoCommGroupMO_df['InterRatHoA2ThdRsrqCheck']=huaweiLteInterRatHoCommGroupMO_df['InterRatHoA2ThdRsrq'].apply(lambda x:True if x=='-24' else False)
            finalLteInterRatHoCommGroupDiscrepancy_df=huaweiLteInterRatHoCommGroupMO_df[(huaweiLteInterRatHoCommGroupMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1A2TimeToTrigCheck']!=True)|(huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1ThdRsrpCheck']!=True)|(huaweiLteInterRatHoCommGroupMO_df['InterRatHoA1ThdRsrqCheck']!=True)|(huaweiLteInterRatHoCommGroupMO_df['InterRatHoA2ThdRsrpCheck']!=True)|(huaweiLteInterRatHoCommGroupMO_df['InterRatHoA2ThdRsrqCheck']!=True))].copy()
            finalLteInterRatHoCommGroupDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalLteInterRatHoCommGroupDiscrepancy_df)>0:
                finalLteInterRatHoCommGroupDiscrepancy_df=finalLteInterRatHoCommGroupDiscrepancy_df[['siteName','InterRatHoA1A2TimeToTrig','InterRatHoA1A2TimeToTrigCheck','InterRatHoA1ThdRsrp','InterRatHoA1ThdRsrpCheck','InterRatHoA1ThdRsrq','InterRatHoA1ThdRsrqCheck','InterRatHoA2ThdRsrp','InterRatHoA2ThdRsrpCheck','InterRatHoA2ThdRsrq','InterRatHoA2ThdRsrqCheck']].copy()
                finalLteInterRatHoCommGroupDiscrepancy_df=finalLteInterRatHoCommGroupDiscrepancy_df.drop_duplicates()
                finalLteInterRatHoCommGroupDiscrepancy_df.reset_index(inplace=True,drop=True)
                finalLteInterRatHoCommGroupDiscrepancy_df.to_csv(lteInterRatHoCommGroupCsvFileAddress,index=False)
        # ****************************
        if 'ALL' in siteNameList:huaweiLteInterRatHoGeranGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOGERANGROUP'].find({'InterRatHoGeranGroupId':'0'},{'_id':False,'siteName':True,'InterRatHoGeranB1Hyst':True,'InterRatHoGeranB1Thd':True,'InterRatHoGeranB1TimeToTrig':True}))
        else:huaweiLteInterRatHoGeranGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOGERANGROUP'].find({'$and':[{'InterRatHoGeranGroupId':'0'},{'siteName':{'$in':siteNameList}}]},{'_id':False,'siteName':True,'InterRatHoGeranB1Hyst':True,'InterRatHoGeranB1Thd':True,'InterRatHoGeranB1TimeToTrig':True}))
        if len(huaweiLteInterRatHoGeranGroupMODictList):huaweiLteInterRatHoGeranGroupMO_df=pd.DataFrame(huaweiLteInterRatHoGeranGroupMODictList)
        else:huaweiLteInterRatHoGeranGroupMO_df=pd.DataFrame(columns=['siteName','InterRatHoGeranB1Hyst','InterRatHoGeranB1Thd','InterRatHoGeranB1TimeToTrig'])
        if len(huaweiLteInterRatHoGeranGroupMO_df)>0:
            huaweiLteInterRatHoGeranGroupMO_df.fillna('',inplace=True)
            huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1HystCheck']=huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1Hyst'].apply(lambda x:True if x=='2' else False)
            huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1ThdCheck']=huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1Thd'].apply(lambda x:True if x=='-100' else False)
            huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1TimeToTrigCheck']=huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1TimeToTrig'].apply(lambda x:True if x=='640ms' else False)
            finalLteInterRatHoGeranGroupDiscrepancy_df=huaweiLteInterRatHoGeranGroupMO_df[(huaweiLteInterRatHoGeranGroupMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1HystCheck']!=True)|(huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1ThdCheck']!=True)|(huaweiLteInterRatHoGeranGroupMO_df['InterRatHoGeranB1TimeToTrigCheck']!=True))].copy()
            finalLteInterRatHoGeranGroupDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalLteInterRatHoGeranGroupDiscrepancy_df)>0:
                finalLteInterRatHoGeranGroupDiscrepancy_df=finalLteInterRatHoGeranGroupDiscrepancy_df[['siteName','InterRatHoGeranB1Hyst','InterRatHoGeranB1HystCheck','InterRatHoGeranB1Thd','InterRatHoGeranB1ThdCheck','InterRatHoGeranB1TimeToTrig','InterRatHoGeranB1TimeToTrigCheck']].copy()
                finalLteInterRatHoGeranGroupDiscrepancy_df=finalLteInterRatHoGeranGroupDiscrepancy_df.drop_duplicates()
                finalLteInterRatHoGeranGroupDiscrepancy_df.reset_index(inplace=True,drop=True)
                finalLteInterRatHoGeranGroupDiscrepancy_df.to_csv(lteInterRatHoGeranGroupCsvFileAddress,index=False)
        # ****************************
        if 'ALL' in siteNameList:huaweiLteInterRatHoUtranGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOUTRANGROUP'].find({'InterRatHoUtranGroupId':'0'},{'_id':False,'siteName':True,'InterRatHoUtranB1ThdEcn0':True,'InterRatHoUtranB1ThdRscp':True,'InterRatHoUtranB1Hyst':True,'InterRatHoUtranB1TimeToTrig':True}))
        else:huaweiLteInterRatHoUtranGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATHOUTRANGROUP'].find({{'$and':[{'InterRatHoUtranGroupId':'0'},{'siteName':{'$in':siteNameList}}]}},{'_id':False,'siteName':True,'InterRatHoUtranB1ThdEcn0':True,'InterRatHoUtranB1ThdRscp':True,'InterRatHoUtranB1Hyst':True,'InterRatHoUtranB1TimeToTrig':True}))
        if len(huaweiLteInterRatHoUtranGroupMODictList):huaweiLteInterRatHoUtranGroupMO_df=pd.DataFrame(huaweiLteInterRatHoUtranGroupMODictList)
        else:huaweiLteInterRatHoUtranGroupMO_df=pd.DataFrame(columns=['siteName','InterRatHoUtranB1ThdEcn0','InterRatHoUtranB1ThdRscp','InterRatHoUtranB1Hyst','InterRatHoUtranB1TimeToTrig'])
        if len(huaweiLteInterRatHoUtranGroupMO_df)>0:
            huaweiLteInterRatHoUtranGroupMO_df.fillna('',inplace=True)
            huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1ThdEcn0Check']=huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1ThdEcn0'].apply(lambda x:True if x=='-34' else False)
            huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1ThdRscpCheck']=huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1ThdRscp'].apply(lambda x:True if x=='-115' else False)
            huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1HystCheck']=huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1Hyst'].apply(lambda x:True if x=='2' else False)
            huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1TimeToTrigCheck']=huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1TimeToTrig'].apply(lambda x:True if x=='640ms' else False)
            finalLteInterRatHoUtranGroupDiscrepancy_df=huaweiLteInterRatHoUtranGroupMO_df[(huaweiLteInterRatHoUtranGroupMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1ThdEcn0Check']!=True)|(huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1ThdRscpCheck']!=True)|(huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1HystCheck']!=True)|(huaweiLteInterRatHoUtranGroupMO_df['InterRatHoUtranB1TimeToTrigCheck']!=True))].copy()
            finalLteInterRatHoUtranGroupDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalLteInterRatHoUtranGroupDiscrepancy_df)>0:
                finalLteInterRatHoUtranGroupDiscrepancy_df=finalLteInterRatHoUtranGroupDiscrepancy_df[['siteName','InterRatHoUtranB1ThdEcn0','InterRatHoUtranB1ThdEcn0Check','InterRatHoUtranB1ThdRscp','InterRatHoUtranB1ThdRscpCheck','InterRatHoUtranB1Hyst','InterRatHoUtranB1HystCheck','InterRatHoUtranB1TimeToTrig','InterRatHoUtranB1TimeToTrigCheck']].copy()
                finalLteInterRatHoUtranGroupDiscrepancy_df=finalLteInterRatHoUtranGroupDiscrepancy_df.drop_duplicates()
                finalLteInterRatHoUtranGroupDiscrepancy_df.reset_index(inplace=True,drop=True)
                finalLteInterRatHoUtranGroupDiscrepancy_df.to_csv(lteInterRatHoUtranGroupCsvFileAddress,index=False)
        # ****************************
        if 'ALL' in siteNameList:huaweiCellHoParaCFGMODictList=list(myclient[dumpDbName]['LTE_CELLHOPARACFG'].find({},{'_id':False,'siteName':True,'BlindHoA1A2ThdRsrp':True,'BlindHoA1A2ThdRsrq':True}))
        else:huaweiCellHoParaCFGMODictList=list(myclient[dumpDbName]['LTE_CELLHOPARACFG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'BlindHoA1A2ThdRsrp':True,'BlindHoA1A2ThdRsrq':True}))
        if len(huaweiCellHoParaCFGMODictList):huaweiCellHoParaCFGMO_df=pd.DataFrame(huaweiCellHoParaCFGMODictList)
        else:huaweiCellHoParaCFGMO_df=pd.DataFrame(columns=['siteName','BlindHoA1A2ThdRsrp','BlindHoA1A2ThdRsrq'])
        if len(huaweiCellHoParaCFGMO_df)>0:
            huaweiCellHoParaCFGMO_df.fillna('',inplace=True)
            huaweiCellHoParaCFGMO_df['BlindHoA1A2ThdRsrpCheck']=huaweiCellHoParaCFGMO_df['BlindHoA1A2ThdRsrp'].apply(lambda x:(True if ((to_float(x)>=-126)&(to_float(x)<=-121)) else False ) if isDecimal(x) else False)
            huaweiCellHoParaCFGMO_df['BlindHoA1A2ThdRsrqCheck']=huaweiCellHoParaCFGMO_df['BlindHoA1A2ThdRsrq'].apply(lambda x:True if x=='-28' else False)
            finalCellHoParaCFGDiscrepancy_df=huaweiCellHoParaCFGMO_df[(huaweiCellHoParaCFGMO_df['siteName'].str[0:2]==provinceKey)&((huaweiCellHoParaCFGMO_df['BlindHoA1A2ThdRsrpCheck']!=True)|(huaweiCellHoParaCFGMO_df['BlindHoA1A2ThdRsrqCheck']!=True))].copy()
            finalCellHoParaCFGDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCellHoParaCFGDiscrepancy_df)>0:
                finalCellHoParaCFGDiscrepancy_df=finalCellHoParaCFGDiscrepancy_df[['siteName','BlindHoA1A2ThdRsrp','BlindHoA1A2ThdRsrpCheck','BlindHoA1A2ThdRsrq','BlindHoA1A2ThdRsrqCheck']].copy()
                finalCellHoParaCFGDiscrepancy_df=finalCellHoParaCFGDiscrepancy_df.drop_duplicates()
                finalCellHoParaCFGDiscrepancy_df.reset_index(inplace=True,drop=True)
                finalCellHoParaCFGDiscrepancy_df.to_csv(cellHoParaCFGCsvFileAddress,index=False)
        if ((len(finalLteInterRatHoCommDiscrepancy_df)>0)|(len(finalLteInterRatHoCommGroupDiscrepancy_df)>0)|(len(finalLteInterRatHoGeranGroupDiscrepancy_df)>0)|(len(finalLteInterRatHoUtranGroupDiscrepancy_df)>0)|(len(finalCellHoParaCFGDiscrepancy_df)>0)):
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('ResponceOK','notFoundDiscrepancy')
    # except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# print(cmHuaweiLteToGsmUmtsParameter('Export/CM/Huawei/LteToGsmUmtsParameter/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://172.27.114.59:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
'''
def cmHuaweiLteToGsmUmtsParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/LteToGsmUmtsParameter'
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
                        # if len(list(dict.fromkeys(outputCsvFile['siteName'].values.tolist())))>1:outputCsvFile['command']=outputCsvFile['command']+'{'+outputCsvFile['siteName']+'}'
                    else:
                        outputCsvFile=source_df[(source_df['siteName']).isin(siteNameList)].copy()
                        outputCsvFile.reset_index(inplace=True,drop=True)
                        # if len(list(dict.fromkeys(outputCsvFile['siteName'].values.tolist())))>1:outputCsvFile['command']=outputCsvFile['command']+'{'+outputCsvFile['siteName']+'}'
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
# print(cmHuaweiLteToGsmUmtsParameter(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

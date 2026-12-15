import os,sys,pymongo,time,shutil,zipfile,pathlib,shutil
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

'''
def cmHuaweiCsfbParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        umts900FreqList=['3021','3046']
        umts2100FreqList=['10762','10787','10838','10813','10812','10837','10737','10712','10700','10725']
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        cellAlgoSwitchCsvFileAddress,cellHoParaCFGCsvFileAddress,csFallBackBlindHoCFGDCsvFileAddress,csFallBackHoCsvFileAddress,csFallBackPolicyCFGCsvFileAddress,utranNFreqCsvFileAddress='{}/CellAlgoSwitchDiscrepancy.csv'.format(folderAddress),'{}/CellHoParaCFGDiscrepancy.csv'.format(folderAddress),'{}/CsFallBackBlindHoCFGDDiscrepancy.csv'.format(folderAddress),'{}/CsFallBackHoDiscrepancy.csv'.format(folderAddress),'{}/CsFallBackPolicyCFGDiscrepancy.csv'.format(folderAddress),'{}/UtranNFreqDiscrepancy.csv'.format(folderAddress)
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
        huaweiLteCellAlgoSwitchMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCellAlgoSwitchMODictList=list(myclient[dumpDbName]['LTE_CELLALGOSWITCH'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'HoAllowedSwitch_UtranCsfbSwitch':True,'HoAllowedSwitch_GeranCsfbSwitch':True,'HoAllowedSwitch_UtranFlashCsfbSwitch':True,'HoAllowedSwitch_GeranFlashCsfbSwitch':True,'HoAllowedSwitch_CsfbAdaptiveBlindHoSwitch':True,'HoAllowedSwitch_UtranCsfbSteeringSwitch':True,'HoAllowedSwitch_GeranCsfbSteeringSwitch':True,'HoAllowedSwitch_IdleCsfbRedirectOptSwitch':True}))
        else:huaweiLteCellAlgoSwitchMODictList=list(myclient[dumpDbName]['LTE_CELLALGOSWITCH'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'HoAllowedSwitch_UtranCsfbSwitch':True,'HoAllowedSwitch_GeranCsfbSwitch':True,'HoAllowedSwitch_UtranFlashCsfbSwitch':True,'HoAllowedSwitch_GeranFlashCsfbSwitch':True,'HoAllowedSwitch_CsfbAdaptiveBlindHoSwitch':True,'HoAllowedSwitch_UtranCsfbSteeringSwitch':True,'HoAllowedSwitch_GeranCsfbSteeringSwitch':True,'HoAllowedSwitch_IdleCsfbRedirectOptSwitch':True}))
        if len(huaweiLteCellAlgoSwitchMODictList):huaweiLteCellAlgoSwitchMO_df=pd.DataFrame(huaweiLteCellAlgoSwitchMODictList)
        else:huaweiLteCellAlgoSwitchMO_df=pd.DataFrame(columns=['siteName','LocalCellId','HoAllowedSwitch_UtranCsfbSwitch','HoAllowedSwitch_GeranCsfbSwitch','HoAllowedSwitch_UtranFlashCsfbSwitch','HoAllowedSwitch_GeranFlashCsfbSwitch','HoAllowedSwitch_CsfbAdaptiveBlindHoSwitch','HoAllowedSwitch_UtranCsfbSteeringSwitch','HoAllowedSwitch_GeranCsfbSteeringSwitch','HoAllowedSwitch_IdleCsfbRedirectOptSwitch'])
        finalCellAlgoSwitchSelDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCellAlgoSwitchMO_df)>0:
            huaweiLteCellAlgoSwitchMO_df.fillna('',inplace=True)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranCsfbSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranCsfbSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranCsfbSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranCsfbSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranFlashCsfbSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranFlashCsfbSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranFlashCsfbSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranFlashCsfbSwitch'].apply(lambda x:True if x=='Off' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_CsfbAdaptiveBlindHoSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_CsfbAdaptiveBlindHoSwitch'].apply(lambda x:True if x=='Off' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranCsfbSteeringSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranCsfbSteeringSwitch'].apply(lambda x:True if x=='Off' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranCsfbSteeringSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranCsfbSteeringSwitch'].apply(lambda x:True if x=='Off' else False)
            huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_IdleCsfbRedirectOptSwitchCheck']=huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_IdleCsfbRedirectOptSwitch'].apply(lambda x:True if x=='On' else False)
            finalCellAlgoSwitchSelDiscrepancy_df=huaweiLteCellAlgoSwitchMO_df[(huaweiLteCellAlgoSwitchMO_df['siteName'].str[0:2]==provinceKey)&(huaweiLteCellAlgoSwitchMO_df['LocalCellId']!='')&((huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranCsfbSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranCsfbSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranFlashCsfbSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranFlashCsfbSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_CsfbAdaptiveBlindHoSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_UtranCsfbSteeringSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_GeranCsfbSteeringSwitchCheck']!=True)|(huaweiLteCellAlgoSwitchMO_df['HoAllowedSwitch_IdleCsfbRedirectOptSwitchCheck']!=True))].copy()
            finalCellAlgoSwitchSelDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCellAlgoSwitchSelDiscrepancy_df)>0:
                finalCellAlgoSwitchSelDiscrepancy_df=finalCellAlgoSwitchSelDiscrepancy_df[['siteName','HoAllowedSwitch_UtranCsfbSwitch','HoAllowedSwitch_UtranCsfbSwitchCheck','HoAllowedSwitch_GeranCsfbSwitch','HoAllowedSwitch_GeranCsfbSwitchCheck','HoAllowedSwitch_UtranFlashCsfbSwitch','HoAllowedSwitch_UtranFlashCsfbSwitchCheck','HoAllowedSwitch_GeranFlashCsfbSwitch','HoAllowedSwitch_GeranFlashCsfbSwitchCheck','HoAllowedSwitch_CsfbAdaptiveBlindHoSwitch','HoAllowedSwitch_CsfbAdaptiveBlindHoSwitchCheck','HoAllowedSwitch_UtranCsfbSteeringSwitch','HoAllowedSwitch_UtranCsfbSteeringSwitchCheck','HoAllowedSwitch_GeranCsfbSteeringSwitch','HoAllowedSwitch_GeranCsfbSteeringSwitchCheck','HoAllowedSwitch_IdleCsfbRedirectOptSwitch','HoAllowedSwitch_IdleCsfbRedirectOptSwitchCheck']].copy()
                finalCellAlgoSwitchSelDiscrepancy_df.to_csv(cellAlgoSwitchCsvFileAddress,index=False)
        # ****************************
        huaweiLteCellHoParaCFGMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCellHoParaCFGMODictList=list(myclient[dumpDbName]['LTE_CELLHOPARACFG'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'HoModeSwitch_ BlindHoSwitch':True,'HoModeSwitch_UtranPsHoSwitch':True,'HoModeSwitch_UtranRedirectSwitch':True,'HoModeSwitch_GeranRedirectSwitch':True,'HoModeSwitch_UFCsfbBlindHoDisSwitch':True}))
        else:huaweiLteCellHoParaCFGMODictList=list(myclient[dumpDbName]['LTE_CELLHOPARACFG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'HoModeSwitch_ BlindHoSwitch':True,'HoModeSwitch_UtranPsHoSwitch':True,'HoModeSwitch_UtranRedirectSwitch':True,'HoModeSwitch_GeranRedirectSwitch':True,'HoModeSwitch_UFCsfbBlindHoDisSwitch':True}))
        if len(huaweiLteCellHoParaCFGMODictList):huaweiLteCellHoParaCFGMO_df=pd.DataFrame(huaweiLteCellHoParaCFGMODictList)
        else:huaweiLteCellHoParaCFGMO_df=pd.DataFrame(columns=['siteName','LocalCellId','HoModeSwitch_ BlindHoSwitch','HoModeSwitch_UtranPsHoSwitch','HoModeSwitch_UtranRedirectSwitch','HoModeSwitch_GeranRedirectSwitch','HoModeSwitch_UFCsfbBlindHoDisSwitch'])
        finalCellHoParaCFGDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCellHoParaCFGMO_df)>0:
            huaweiLteCellHoParaCFGMO_df.fillna('',inplace=True)
            huaweiLteCellHoParaCFGMO_df['HoModeSwitch_ BlindHoSwitchCheck']=huaweiLteCellHoParaCFGMO_df['HoModeSwitch_ BlindHoSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UtranPsHoSwitchCheck']=huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UtranPsHoSwitch'].apply(lambda x:True if x=='Off' else False)
            huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UtranRedirectSwitchCheck']=huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UtranRedirectSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiLteCellHoParaCFGMO_df['HoModeSwitch_GeranRedirectSwitchCheck']=huaweiLteCellHoParaCFGMO_df['HoModeSwitch_GeranRedirectSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UFCsfbBlindHoDisSwitchCheck']=huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UFCsfbBlindHoDisSwitch'].apply(lambda x:True if x=='Off' else False)
            finalCellHoParaCFGDiscrepancy_df=huaweiLteCellHoParaCFGMO_df[(huaweiLteCellHoParaCFGMO_df['siteName'].str[0:2]==provinceKey)&(huaweiLteCellHoParaCFGMO_df['LocalCellId']!='')&((huaweiLteCellHoParaCFGMO_df['HoModeSwitch_ BlindHoSwitchCheck']!=True)|(huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UtranPsHoSwitchCheck']!=True)|(huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UtranRedirectSwitchCheck']!=True)|(huaweiLteCellHoParaCFGMO_df['HoModeSwitch_GeranRedirectSwitchCheck']!=True)|(huaweiLteCellHoParaCFGMO_df['HoModeSwitch_UFCsfbBlindHoDisSwitchCheck']!=True))].copy()
            finalCellHoParaCFGDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCellHoParaCFGDiscrepancy_df)>0:
                finalCellHoParaCFGDiscrepancy_df=finalCellHoParaCFGDiscrepancy_df[['siteName','HoModeSwitch_ BlindHoSwitch','HoModeSwitch_ BlindHoSwitchCheck','HoModeSwitch_UtranPsHoSwitch','HoModeSwitch_UtranPsHoSwitchCheck','HoModeSwitch_UtranRedirectSwitch','HoModeSwitch_UtranRedirectSwitchCheck','HoModeSwitch_GeranRedirectSwitch','HoModeSwitch_GeranRedirectSwitchCheck','HoModeSwitch_UFCsfbBlindHoDisSwitch','HoModeSwitch_UFCsfbBlindHoDisSwitchCheck']].copy()
                finalCellHoParaCFGDiscrepancy_df.to_csv(cellHoParaCFGCsvFileAddress,index=False)
        # ****************************
        huaweiUmtsUCellSetupMODictList=[]
        huaweiUmtsUCellSetupMODictList=list(myclient[dumpDbName]['UMTS_UCELLSETUP'].find({},{'_id':False,'CELLNAME':True,'RNC_Name':True}))
        if len(huaweiUmtsUCellSetupMODictList):huaweiUmtsUCellSetupMO_df=pd.DataFrame(huaweiUmtsUCellSetupMODictList)
        else:huaweiUmtsUCellSetupMO_df=pd.DataFrame(columns=['CELLNAME','RNC_Name'])
        umtsSiteNameList=[]
        if len(huaweiUmtsUCellSetupMO_df)>0:
            huaweiUmtsUCellSetupMO_df['siteName']=huaweiUmtsUCellSetupMO_df['CELLNAME'].str[0:2]+huaweiUmtsUCellSetupMO_df['CELLNAME'].str[4:8]
            umtsSiteNameList=list(dict.fromkeys(list(huaweiUmtsUCellSetupMO_df['siteName'])))
            umtsSiteNameList_df=pd.DataFrame({'UmtsSiteName':umtsSiteNameList})
            umtsSiteNameList_df.to_csv('umtsSiteList.csv',index=False)
        huaweiGsmGCellMODictList=[]
        huaweiGsmGCellMODictList=list(myclient[dumpDbName]['GSM_GCELL'].find({},{'_id':False,'CELLNAME':True,'BSC_Name':True}))
        if len(huaweiGsmGCellMODictList):huaweiGsmGCellMO_df=pd.DataFrame(huaweiGsmGCellMODictList)
        else:huaweiGsmGCellMO_df=pd.DataFrame(columns=['CELLNAME','BSC_Name'])
        gsmSiteNameList=[]
        if len(huaweiGsmGCellMO_df)>0:
            huaweiGsmGCellMO_df['siteName']=huaweiGsmGCellMO_df['CELLNAME'].str[0:-1]
            gsmSiteNameList=list(dict.fromkeys(list(huaweiGsmGCellMO_df['siteName'])))
            gsmSiteNameList_df=pd.DataFrame({'GsmSiteName':gsmSiteNameList})
            gsmSiteNameList_df.to_csv('gsmSiteList.csv',index=False)
        huaweiLteCsFallBackBlindHoCFGMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCsFallBackBlindHoCFGMODictList=list(myclient[dumpDbName]['LTE_CSFALLBACKBLINDHOCFG'].find({},{'_id':False,'siteName':True,'InterRatHighestPri':True,'InterRatSecondPri':True,'IdleCsfbHighestPri':True,'IdleCsfbSecondPri':True}))
        else:huaweiLteCsFallBackBlindHoCFGMODictList=list(myclient[dumpDbName]['LTE_CSFALLBACKBLINDHOCFG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'InterRatHighestPri':True,'InterRatSecondPri':True,'IdleCsfbHighestPri':True,'IdleCsfbSecondPri':True}))
        if len(huaweiLteCsFallBackBlindHoCFGMODictList):huaweiLteCsFallBackBlindHoCFGMO_df=pd.DataFrame(huaweiLteCsFallBackBlindHoCFGMODictList)
        else:huaweiLteCsFallBackBlindHoCFGMO_df=pd.DataFrame(columns=['siteName','InterRatHighestPri','InterRatSecondPri','IdleCsfbHighestPri','IdleCsfbSecondPri'])
        finalCsFallBackBlindHoCFGDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCsFallBackBlindHoCFGMO_df)>0:
            huaweiLteCsFallBackBlindHoCFGMO_df.fillna('',inplace=True)
            huaweiLteCsFallBackBlindHoCFGMO_df['InterRatHighestPriCheck']=huaweiLteCsFallBackBlindHoCFGMO_df.apply(lambda row:(True if(row['siteName'] in umtsSiteNameList) else(False if(row['siteName'] in gsmSiteNameList) else True)) if(row['InterRatHighestPri']=='UTRAN') else(False if(row['siteName'] in umtsSiteNameList) else (True if(row['siteName'] in gsmSiteNameList) else False)),axis=1)
            huaweiLteCsFallBackBlindHoCFGMO_df['InterRatSecondPriCheck']=huaweiLteCsFallBackBlindHoCFGMO_df.apply(lambda row:(True if(row['InterRatHighestPri']!=row['InterRatSecondPri']) else False) if(((row['InterRatHighestPriCheck']==True)&((row['InterRatHighestPri']=='UTRAN')|(row['InterRatHighestPri']=='GERAN'))&((row['InterRatSecondPri']=='UTRAN')|(row['InterRatSecondPri']=='GERAN')))) else False,axis=1)
            huaweiLteCsFallBackBlindHoCFGMO_df['IdleCsfbHighestPriCheck']=huaweiLteCsFallBackBlindHoCFGMO_df.apply(lambda row:True if(row['InterRatHighestPri']==row['IdleCsfbHighestPri']) else False,axis=1)
            huaweiLteCsFallBackBlindHoCFGMO_df['IdleCsfbSecondPriCheck']=huaweiLteCsFallBackBlindHoCFGMO_df.apply(lambda row:True if(row['InterRatSecondPri']==row['IdleCsfbSecondPri']) else False,axis=1)
            finalCsFallBackBlindHoCFGDiscrepancy_df=huaweiLteCsFallBackBlindHoCFGMO_df[(huaweiLteCsFallBackBlindHoCFGMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteCsFallBackBlindHoCFGMO_df['InterRatHighestPriCheck']!=True)|(huaweiLteCsFallBackBlindHoCFGMO_df['InterRatSecondPriCheck']!=True)|(huaweiLteCsFallBackBlindHoCFGMO_df['IdleCsfbHighestPriCheck']!=True)|(huaweiLteCsFallBackBlindHoCFGMO_df['IdleCsfbSecondPriCheck']!=True))].copy()
            finalCsFallBackBlindHoCFGDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCsFallBackBlindHoCFGDiscrepancy_df)>0:
                finalCsFallBackBlindHoCFGDiscrepancy_df=finalCsFallBackBlindHoCFGDiscrepancy_df[['siteName','InterRatHighestPri','InterRatHighestPriCheck','InterRatSecondPri','InterRatSecondPriCheck','IdleCsfbHighestPri','IdleCsfbHighestPriCheck','IdleCsfbSecondPri','IdleCsfbSecondPriCheck']].copy()
                finalCsFallBackBlindHoCFGDiscrepancy_df.to_csv(csFallBackBlindHoCFGDCsvFileAddress,index=False)
        huaweiLteCsFallBackHoMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCsFallBackHoMODictList=list(myclient[dumpDbName]['LTE_CSFALLBACKHO'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'CsfbHoUtranB1ThdRscp':True,'CsfbHoUtranB1ThdEcn0':True,'CsfbHoGeranB1Thd':True,'CsfbHoCdmaB1ThdPs':True,'CsfbProtectTimer':True}))
        else:huaweiLteCsFallBackHoMODictList=list(myclient[dumpDbName]['LTE_CSFALLBACKHO'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'CsfbHoUtranB1ThdRscp':True,'CsfbHoUtranB1ThdEcn0':True,'CsfbHoGeranB1Thd':True,'CsfbHoCdmaB1ThdPs':True,'CsfbProtectTimer':True}))
        if len(huaweiLteCsFallBackHoMODictList):huaweiLteCsFallBackHoMO_df=pd.DataFrame(huaweiLteCsFallBackHoMODictList)
        else:huaweiLteCsFallBackHoMO_df=pd.DataFrame(columns=['siteName','LocalCellId','CsfbHoUtranB1ThdRscp','CsfbHoUtranB1ThdEcn0','CsfbHoGeranB1Thd','CsfbHoCdmaB1ThdPs','CsfbProtectTimer'])
        finalCsFallBackHoDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCsFallBackHoMO_df)>0:
            huaweiLteCsFallBackHoMO_df.fillna('',inplace=True)
            huaweiLteCsFallBackHoMO_df['CsfbHoUtranB1ThdRscpCheck']=huaweiLteCsFallBackHoMO_df['CsfbHoUtranB1ThdRscp'].apply(lambda x:(True if (to_float(x)==-106) else x) if isDecimal(x) else x)
            huaweiLteCsFallBackHoMO_df['CsfbHoUtranB1ThdEcn0Check']=huaweiLteCsFallBackHoMO_df['CsfbHoUtranB1ThdEcn0'].apply(lambda x:(True if (to_float(x)==-24) else x) if isDecimal(x) else x)
            huaweiLteCsFallBackHoMO_df['CsfbHoGeranB1ThdCheck']=huaweiLteCsFallBackHoMO_df['CsfbHoGeranB1Thd'].apply(lambda x:(True if (to_float(x)==-103) else x) if isDecimal(x) else x)
            huaweiLteCsFallBackHoMO_df['CsfbHoCdmaB1ThdPsCheck']=huaweiLteCsFallBackHoMO_df['CsfbHoCdmaB1ThdPs'].apply(lambda x:(True if (to_float(x)==-34) else x) if isDecimal(x) else x)
            huaweiLteCsFallBackHoMO_df['CsfbProtectTimerCheck']=huaweiLteCsFallBackHoMO_df['CsfbProtectTimer'].apply(lambda x:(True if (to_float(x)==40) else x) if isDecimal(x) else x)
            finalCsFallBackHoDiscrepancy_df=huaweiLteCsFallBackHoMO_df[(huaweiLteCsFallBackHoMO_df['siteName'].str[0:2]==provinceKey)&(huaweiLteCsFallBackHoMO_df['LocalCellId']!='')&((huaweiLteCsFallBackHoMO_df['CsfbHoUtranB1ThdRscpCheck']!=True)|(huaweiLteCsFallBackHoMO_df['CsfbHoUtranB1ThdEcn0Check']!=True)|(huaweiLteCsFallBackHoMO_df['CsfbHoGeranB1ThdCheck']!=True)|(huaweiLteCsFallBackHoMO_df['CsfbHoCdmaB1ThdPsCheck']!=True)|(huaweiLteCsFallBackHoMO_df['CsfbProtectTimerCheck']!=True))].copy()
            finalCsFallBackHoDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCsFallBackHoDiscrepancy_df)>0:
                finalCsFallBackHoDiscrepancy_df=finalCsFallBackHoDiscrepancy_df[['siteName','CsfbHoUtranB1ThdRscp','CsfbHoUtranB1ThdRscpCheck','CsfbHoUtranB1ThdEcn0','CsfbHoUtranB1ThdEcn0Check','CsfbHoGeranB1Thd','CsfbHoGeranB1ThdCheck','CsfbHoCdmaB1ThdPs','CsfbHoCdmaB1ThdPsCheck','CsfbProtectTimer','CsfbProtectTimerCheck']].copy()
                finalCsFallBackHoDiscrepancy_df.to_csv(csFallBackHoCsvFileAddress,index=False)
        huaweiLteCsFallBackPolicyCFGMODictList=[]
        if 'ALL' in siteNameList:huaweiLteCsFallBackPolicyCFGMODictList=list(myclient[dumpDbName]['LTE_CSFALLBACKPOLICYCFG'].find({},{'_id':False,'siteName':True,'CsfbHoPolicyCfg_ REDIRECTION':True,'CsfbHoPolicyCfg_CCO_HO':True,'CsfbHoPolicyCfg_PS_HO':True,'IdleModeCsfbHoPolicyCfg_ REDIRECTION':True,'IdleModeCsfbHoPolicyCfg_CCO_HO':True,'IdleModeCsfbHoPolicyCfg_PS_HO':True,'CsfbUserArpCfgSwitch':True,'NormalCsfbUserArp':True}))
        else:huaweiLteCsFallBackPolicyCFGMODictList=list(myclient[dumpDbName]['LTE_CSFALLBACKPOLICYCFG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'CsfbHoPolicyCfg_ REDIRECTION':True,'CsfbHoPolicyCfg_CCO_HO':True,'CsfbHoPolicyCfg_PS_HO':True,'IdleModeCsfbHoPolicyCfg_ REDIRECTION':True,'IdleModeCsfbHoPolicyCfg_CCO_HO':True,'IdleModeCsfbHoPolicyCfg_PS_HO':True,'CsfbUserArpCfgSwitch':True,'NormalCsfbUserArp':True}))
        if len(huaweiLteCsFallBackPolicyCFGMODictList):huaweiLteCsFallBackPolicyCFGMO_df=pd.DataFrame(huaweiLteCsFallBackPolicyCFGMODictList)
        else:huaweiLteCsFallBackPolicyCFGMO_df=pd.DataFrame(columns=['siteName','CsfbHoPolicyCfg_ REDIRECTION','CsfbHoPolicyCfg_CCO_HO','CsfbHoPolicyCfg_PS_HO','IdleModeCsfbHoPolicyCfg_ REDIRECTION','IdleModeCsfbHoPolicyCfg_CCO_HO','IdleModeCsfbHoPolicyCfg_PS_HO','CsfbUserArpCfgSwitch','NormalCsfbUserArp'])
        finalCsFallBackPolicyCFGDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteCsFallBackPolicyCFGMO_df)>0:
            huaweiLteCsFallBackPolicyCFGMO_df.fillna('',inplace=True)
            huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_ REDIRECTIONCheck']=huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_ REDIRECTION'].apply(lambda x:True if x=='On' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_CCO_HOCheck']=huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_CCO_HO'].apply(lambda x:True if x=='Off ' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_PS_HOCheck']=huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_PS_HO'].apply(lambda x:True if x=='Off ' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_ REDIRECTIONCheck']=huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_ REDIRECTION'].apply(lambda x:True if x=='On' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_CCO_HOCheck']=huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_CCO_HO'].apply(lambda x:True if x=='Off ' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_PS_HOCheck']=huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_PS_HO'].apply(lambda x:True if x=='Off ' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['CsfbUserArpCfgSwitchCheck']=huaweiLteCsFallBackPolicyCFGMO_df['CsfbUserArpCfgSwitch'].apply(lambda x:True if x=='Off ' else False)
            huaweiLteCsFallBackPolicyCFGMO_df['NormalCsfbUserArpCheck']=huaweiLteCsFallBackPolicyCFGMO_df['NormalCsfbUserArp'].apply(lambda x:(True if (to_float(x)==2) else x) if isDecimal(x) else x)
            finalCsFallBackPolicyCFGDiscrepancy_df=huaweiLteCsFallBackPolicyCFGMO_df[(huaweiLteCsFallBackPolicyCFGMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_ REDIRECTIONCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_CCO_HOCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['CsfbHoPolicyCfg_PS_HOCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_ REDIRECTIONCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_CCO_HOCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['IdleModeCsfbHoPolicyCfg_PS_HOCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['CsfbUserArpCfgSwitchCheck']!=True)|(huaweiLteCsFallBackPolicyCFGMO_df['NormalCsfbUserArpCheck']!=True))].copy()
            finalCsFallBackPolicyCFGDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalCsFallBackPolicyCFGDiscrepancy_df)>0:
                finalCsFallBackPolicyCFGDiscrepancy_df=finalCsFallBackPolicyCFGDiscrepancy_df[['siteName','CsfbHoPolicyCfg_ REDIRECTION','CsfbHoPolicyCfg_ REDIRECTIONCheck','CsfbHoPolicyCfg_CCO_HO','CsfbHoPolicyCfg_CCO_HOCheck','CsfbHoPolicyCfg_PS_HO','CsfbHoPolicyCfg_PS_HOCheck','IdleModeCsfbHoPolicyCfg_ REDIRECTION','IdleModeCsfbHoPolicyCfg_ REDIRECTIONCheck','IdleModeCsfbHoPolicyCfg_CCO_HO','IdleModeCsfbHoPolicyCfg_CCO_HOCheck','IdleModeCsfbHoPolicyCfg_PS_HO','IdleModeCsfbHoPolicyCfg_PS_HOCheck','CsfbUserArpCfgSwitch','CsfbUserArpCfgSwitchCheck','NormalCsfbUserArp','NormalCsfbUserArpCheck']].copy()
                finalCsFallBackPolicyCFGDiscrepancy_df.to_csv(csFallBackPolicyCFGCsvFileAddress,index=False)
        huaweiLteUtranNFreqMODictList=[]
        if 'ALL' in siteNameList:huaweiLteUtranNFreqMODictList=list(myclient[dumpDbName]['LTE_UTRANNFREQ'].find({},{'_id':False,'siteName':True,'UtranDlArfcn':True,'CsPriority':True}))
        else:huaweiLteUtranNFreqMODictList=list(myclient[dumpDbName]['LTE_UTRANNFREQ'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'UtranDlArfcn':True,'CsPriority':True}))
        if len(huaweiLteUtranNFreqMODictList):huaweiLteUtranNFreqMO_df=pd.DataFrame(huaweiLteUtranNFreqMODictList)
        else:huaweiLteUtranNFreqMO_df=pd.DataFrame(columns=['siteName','UtranDlArfcn','CsPriority'])
        finalUtranNFreqDiscrepancy_df=pd.DataFrame()
        if len(huaweiLteUtranNFreqMO_df)>0:
            huaweiLteUtranNFreqMO_df.fillna('',inplace=True)
            huaweiLteUtranNFreqMO_df['CsPriorityCheck']=huaweiLteUtranNFreqMO_df.apply(lambda row:(True if ((to_float(row['UtranDlArfcn'])<5000)&(row['CsPriority']=='Priority 3')) else True if ((to_float(row['UtranDlArfcn'])>5000)&(row['CsPriority']=='Priority 4')) else row['CsPriority']) if isDecimal(row['UtranDlArfcn']) else row['CsPriority'],axis=1)
            finalUtranNFreqDiscrepancy_df=huaweiLteUtranNFreqMO_df[(huaweiLteUtranNFreqMO_df['siteName'].str[0:2]==provinceKey)&(huaweiLteUtranNFreqMO_df['CsPriorityCheck']!=True)].copy()
            finalUtranNFreqDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalUtranNFreqDiscrepancy_df)>0:
                finalUtranNFreqDiscrepancy_df=finalUtranNFreqDiscrepancy_df[['siteName','UtranDlArfcn','CsPriority','CsPriorityCheck']].copy()
                finalUtranNFreqDiscrepancy_df.to_csv(utranNFreqCsvFileAddress,index=False)
        discrepancyFileList=os.listdir(folderAddress)
        if len(discrepancyFileList)>0:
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
# reqBody={'provinceName':'Tehran','SiteName':['th2634']}
# print(cmHuaweiCsfbParameter('Export/CM/Huawei/CsfbParameter','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
'''
def cmHuaweiCsfbParameter(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/CSFB'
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
# print(cmHuaweIbsAudit(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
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
def cmHuaweiNrAnchoringParameterAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        nrDuCellDiscrepancyCsvFileAddress,nsadcmtgConfigDiscrepancyCsvFileAddress,nrScgFreqConfigDiscrepancyCsvFileAddress,nrInterRatHoParamDiscrepancyCsvFileAddress,nrNsadcConfigDiscrepancyCsvFileAddress,nrCellEutranNFreqDiscrepancyCsvFileAddress,nrCellAlgoSweitchDiscrepancyCsvFileAddress,globalProcSweitchDiscrepancyCsvFileAddress='{}/NrDuCellDiscrepancy.csv'.format(folderAddress),'{}/NsadcmtgConfigDiscrepancy.csv'.format(folderAddress),'{}/NrScgFreqConfigDiscrepancy.csv'.format(folderAddress),'{}/NrInterRatHoParamDiscrepancy.csv'.format(folderAddress),'{}/NrNsadcConfigDiscrepancy.csv'.format(folderAddress),'{}/NrCellEutranNFreqDiscrepancy.csv'.format(folderAddress),'{}/NrCellAlgoSweitchDiscrepancy.csv'.format(folderAddress),'{}/GlobalProcSweitchDiscrepancy.csv'.format(folderAddress)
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
        huaweiNrDuCellMODictList=[]
        if 'ALL' in siteNameList:huaweiNrDuCellMODictList=list(myclient[dumpDbName]['LTE_NRDUCELL'].find({},{'_id':False,'siteName':True,'CellName':True,'FrequencyBand':True,'UlBandwidth':True,'DlBandwidth':True,'CellRadius':True,'SubcarrierSpacing':True,'CyclicPrefixLength':True,'DlNarfcn':True,'UlNarfcn':True,'SlotAssignment':True,'SlotAssignment_Dual-period 8':True,'SlotStructure':True,'SsbPeriod':True}))
        else:huaweiNrDuCellMODictList=list(myclient[dumpDbName]['LTE_NRDUCELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'CellName':True,'FrequencyBand':True,'UlBandwidth':True,'DlBandwidth':True,'CellRadius':True,'SubcarrierSpacing':True,'CyclicPrefixLength':True,'DlNarfcn':True,'UlNarfcn':True,'SlotAssignment':True,'SlotAssignment_Dual-period 8':True,'SlotStructure':True,'SsbPeriod':True}))
        if len(huaweiNrDuCellMODictList):huaweiNrDuCellMO_df=pd.DataFrame(huaweiNrDuCellMODictList)
        else:huaweiNrDuCellMO_df=pd.DataFrame(columns=['siteName','FrequencyBand','UlBandwidth','DlBandwidth','CellRadius','SubcarrierSpacing','CyclicPrefixLength','DlNarfcn','UlNarfcn','SlotAssignment','SlotAssignment_Dual-period 8','SlotStructure','SsbPeriod'])
        finalNrDuCellDiscrepancy_df=pd.DataFrame()
        if len(huaweiNrDuCellMO_df)>0:
            huaweiNrDuCellMO_df.fillna('',inplace=True)
            huaweiNrDuCellMO_df['FrequencyBandCheck']=huaweiNrDuCellMO_df['FrequencyBand'].apply(lambda x:True if x=='n78' else False)
            huaweiNrDuCellMO_df['UlBandwidthCheck']=huaweiNrDuCellMO_df['UlBandwidth'].apply(lambda x:True if x=='100 MHz' else False)
            huaweiNrDuCellMO_df['DlBandwidthCheck']=huaweiNrDuCellMO_df['DlBandwidth'].apply(lambda x:True if x=='100 MHz' else False)
            huaweiNrDuCellMO_df['CellRadiusCheck']=huaweiNrDuCellMO_df['CellRadius'].apply(lambda x:True if x=='5000' else False)
            huaweiNrDuCellMO_df['SubcarrierSpacingCheck']=huaweiNrDuCellMO_df['SubcarrierSpacing'].apply(lambda x:True if x=='30' else False)
            huaweiNrDuCellMO_df['CyclicPrefixLengthCheck']=huaweiNrDuCellMO_df['CyclicPrefixLength'].apply(lambda x:True if x=='Normal Cyclic Prefix' else False)
            huaweiNrDuCellMO_df['DlNarfcnCheck']=huaweiNrDuCellMO_df['DlNarfcn'].apply(lambda x:True if x=='643332' else False)
            huaweiNrDuCellMO_df['UlNarfcnCheck']=huaweiNrDuCellMO_df['UlNarfcn'].apply(lambda x:True if x=='643332' else False)
            huaweiNrDuCellMO_df['SlotAssignmentCheck']=huaweiNrDuCellMO_df['SlotAssignment'].apply(lambda x:True if x=='4' else False)
            huaweiNrDuCellMO_df['SlotAssignment_Dual-period 8Check']=huaweiNrDuCellMO_df['SlotAssignment_Dual-period 8'].apply(lambda x:True if x=='2 Slot Assignment' else False)
            huaweiNrDuCellMO_df['SlotStructureCheck']=huaweiNrDuCellMO_df['SlotStructure'].apply(lambda x:True if x=='SS84' else False)
            huaweiNrDuCellMO_df['SsbPeriodCheck']=huaweiNrDuCellMO_df['SsbPeriod'].apply(lambda x:True if x=='20' else False)
            finalNrDuCellDiscrepancy_df=huaweiNrDuCellMO_df[(huaweiNrDuCellMO_df['siteName'].str[0:2]==provinceKey)&((huaweiNrDuCellMO_df['FrequencyBandCheck']==False)|(huaweiNrDuCellMO_df['UlBandwidthCheck']==False)|(huaweiNrDuCellMO_df['DlBandwidthCheck']==False)|(huaweiNrDuCellMO_df['CellRadiusCheck']==False)|(huaweiNrDuCellMO_df['SubcarrierSpacingCheck']==False)|(huaweiNrDuCellMO_df['CyclicPrefixLengthCheck']==False)|(huaweiNrDuCellMO_df['DlNarfcnCheck']==False)|(huaweiNrDuCellMO_df['UlNarfcnCheck']==False)|(huaweiNrDuCellMO_df['SlotAssignmentCheck']==False)|(huaweiNrDuCellMO_df['SlotAssignment_Dual-period 8Check']==False)|(huaweiNrDuCellMO_df['SlotStructureCheck']==False)|(huaweiNrDuCellMO_df['SsbPeriodCheck']==False))].copy()
            finalNrDuCellDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNrDuCellDiscrepancy_df)>0:
                finalNrDuCellDiscrepancy_df=finalNrDuCellDiscrepancy_df[['siteName','FrequencyBand','FrequencyBandCheck','UlBandwidth','UlBandwidthCheck','DlBandwidth','DlBandwidthCheck','CellRadius','CellRadiusCheck','SubcarrierSpacing','SubcarrierSpacingCheck','CyclicPrefixLength','CyclicPrefixLengthCheck','DlNarfcn','DlNarfcnCheck','UlNarfcn','UlNarfcnCheck','SlotAssignment','SlotAssignmentCheck','SlotAssignment_Dual-period 8','SlotAssignment_Dual-period 8Check','SlotStructure','SlotStructureCheck','SsbPeriod','SsbPeriodCheck']].copy()
                finalNrDuCellDiscrepancy_df.to_csv(nrDuCellDiscrepancyCsvFileAddress,index=False)        
        huaweiNsadcmtgConfigMODictList=[]
        if 'ALL' in siteNameList:huaweiNsadcmtgConfigMODictList=list(myclient[dumpDbName]['LTE_NSADCMGMTCONFIG'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCH':True,'NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SW':True,'NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SW':True,'NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SW':True,'DlDataMcgSplitBearerMode':True,'UlDataSplitThreshold':True,'ScgAdditionInterval':True,'NrDataVolumeRptCfg':True,'UlQualityThldForScgRelease':True}))
        else:huaweiNsadcmtgConfigMODictList=list(myclient[dumpDbName]['LTE_NSADCMGMTCONFIG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCH':True,'NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SW':True,'NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SW':True,'NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SW':True,'DlDataMcgSplitBearerMode':True,'UlDataSplitThreshold':True,'ScgAdditionInterval':True,'NrDataVolumeRptCfg':True,'UlQualityThldForScgRelease':True}))
        if len(huaweiNsadcmtgConfigMODictList):huaweiNsadcmtgConfigMO_df=pd.DataFrame(huaweiNsadcmtgConfigMODictList)
        else:huaweiNsadcmtgConfigMO_df=pd.DataFrame(columns=['siteName','LocalCellId','NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCH','NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SW','NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SW','NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SW','DlDataMcgSplitBearerMode','UlDataSplitThreshold','ScgAdditionInterval','NrDataVolumeRptCfg','UlQualityThldForScgRelease'])
        finalNsadcmtgConfigDiscrepancy_df=pd.DataFrame()
        if len(huaweiNsadcmtgConfigMO_df)>0:
            huaweiNsadcmtgConfigMO_df.fillna('',inplace=True)
            huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCHCheck']=huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCH'].apply(lambda x:True if x=='On' else False)
            huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SWCheck']=huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SW'].apply(lambda x:True if x=='On' else False)
            huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SWCheck']=huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SW'].apply(lambda x:True if x=='On' else False)
            huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SWCheck']=huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SW'].apply(lambda x:True if x=='On' else False)
            huaweiNsadcmtgConfigMO_df['DlDataMcgSplitBearerModeCheck']=huaweiNsadcmtgConfigMO_df['DlDataMcgSplitBearerMode'].apply(lambda x:True if x=='SCG_ONLY' else False)
            huaweiNsadcmtgConfigMO_df['UlDataSplitThresholdCheck']=huaweiNsadcmtgConfigMO_df['UlDataSplitThreshold'].apply(lambda x:True if x=='INFINITY' else False)
            huaweiNsadcmtgConfigMO_df['ScgAdditionIntervalCheck']=huaweiNsadcmtgConfigMO_df['ScgAdditionInterval'].apply(lambda x:True if x=='30' else False)
            huaweiNsadcmtgConfigMO_df['NrDataVolumeRptCfgCheck']=huaweiNsadcmtgConfigMO_df['NrDataVolumeRptCfg'].apply(lambda x:True if x=='600' else False)
            huaweiNsadcmtgConfigMO_df['UlQualityThldForScgReleaseCheck']=huaweiNsadcmtgConfigMO_df['UlQualityThldForScgRelease'].apply(lambda x:True if x=='30' else False)
            finalNsadcmtgConfigDiscrepancy_df=huaweiNsadcmtgConfigMO_df[(huaweiNsadcmtgConfigMO_df['siteName'].str[0:2]==provinceKey)&((huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCHCheck']==False)|(huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SWCheck']==False)|(huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SWCheck']==False)|(huaweiNsadcmtgConfigMO_df['NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SWCheck']==False)|(huaweiNsadcmtgConfigMO_df['DlDataMcgSplitBearerModeCheck']==False)|(huaweiNsadcmtgConfigMO_df['UlDataSplitThresholdCheck']==False)|(huaweiNsadcmtgConfigMO_df['ScgAdditionIntervalCheck']==False)|(huaweiNsadcmtgConfigMO_df['NrDataVolumeRptCfgCheck']==False)|(huaweiNsadcmtgConfigMO_df['UlQualityThldForScgReleaseCheck']==False))].copy()
            finalNsadcmtgConfigDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNsadcmtgConfigDiscrepancy_df)>0:
                finalNsadcmtgConfigDiscrepancy_df=finalNsadcmtgConfigDiscrepancy_df[['siteName','LocalCellId','NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCH','NsaDcAlgoSwitch_ NSA_DC_CAPABILITY_SWITCHCheck','NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SW','NsaDcAlgoSwitch_NSA_DC_FLEXIBLE_PCC_ANCHOR_SWCheck','NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SW','NsaDcAlgoSwitch_NSA_DC_STATE_PCC_ANCHORING_SWCheck','NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SW','NsaDcAlgoSwitch_VOLUME_BASED_PERIODIC_TRIG_SWCheck','DlDataMcgSplitBearerMode','DlDataMcgSplitBearerModeCheck','UlDataSplitThreshold','UlDataSplitThresholdCheck','ScgAdditionInterval','ScgAdditionIntervalCheck','NrDataVolumeRptCfg','NrDataVolumeRptCfgCheck','UlQualityThldForScgRelease','UlQualityThldForScgReleaseCheck']].copy()
                finalNsadcmtgConfigDiscrepancy_df.to_csv(nsadcmtgConfigDiscrepancyCsvFileAddress,index=False)
        huaweiNrScgFreqConfigMODictList=[]
        if 'ALL' in siteNameList:huaweiNrScgFreqConfigMODictList=list(myclient[dumpDbName]['LTE_NRSCGFREQCONFIG'].find({},{'_id':False,'siteName':True,'NsaDcB1ThldRsrp':True}))
        else:huaweiNrScgFreqConfigMODictList=list(myclient[dumpDbName]['LTE_NRSCGFREQCONFIG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'NsaDcB1ThldRsrp':True}))
        if len(huaweiNrScgFreqConfigMODictList):huaweiNrScgFreqConfigMO_df=pd.DataFrame(huaweiNrScgFreqConfigMODictList)
        else:huaweiNrScgFreqConfigMO_df=pd.DataFrame(columns=['siteName','NsaDcB1ThldRsrp'])
        finalNrScgFreqConfigDiscrepancy_df=pd.DataFrame()
        if len(huaweiNrScgFreqConfigMO_df)>0:
            huaweiNrScgFreqConfigMO_df.fillna('',inplace=True)
            huaweiNrScgFreqConfigMO_df['NsaDcB1ThldRsrpCheck']=huaweiNrScgFreqConfigMO_df['NsaDcB1ThldRsrp'].apply(lambda x:True if x=='-120' else False)
            finalNrScgFreqConfigDiscrepancy_df=huaweiNrScgFreqConfigMO_df[(huaweiNrScgFreqConfigMO_df['siteName'].str[0:2]==provinceKey)&(huaweiNrScgFreqConfigMO_df['NsaDcB1ThldRsrpCheck']==False)].copy()
            finalNrScgFreqConfigDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNrScgFreqConfigDiscrepancy_df)>0:
                finalNrScgFreqConfigDiscrepancy_df=finalNrScgFreqConfigDiscrepancy_df[['siteName','NsaDcB1ThldRsrp','NsaDcB1ThldRsrpCheck']].copy()
                finalNrScgFreqConfigDiscrepancy_df.to_csv(nrScgFreqConfigDiscrepancyCsvFileAddress,index=False)
        huaweiNrInterRatHoParamMODictList=[]
        if 'ALL' in siteNameList:huaweiNrInterRatHoParamMODictList=list(myclient[dumpDbName]['LTE_NRINTERRATHOPARAM'].find({},{'_id':False,'siteName':True,'NrCellId':True,'HoModeSwitch_ E-UTRAN Handover Switch':True,'InterRatHoTriggerEventType':True}))
        else:huaweiNrInterRatHoParamMODictList=list(myclient[dumpDbName]['LTE_NRINTERRATHOPARAM'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'NrCellId':True,'HoModeSwitch_ E-UTRAN Handover Switch':True,'InterRatHoTriggerEventType':True}))
        if len(huaweiNrInterRatHoParamMODictList):huaweiNrInterRatHoParamMO_df=pd.DataFrame(huaweiNrInterRatHoParamMODictList)
        else:huaweiNrInterRatHoParamMO_df=pd.DataFrame(columns=['siteName','NrCellId','HoModeSwitch_ E-UTRAN Handover Switch','InterRatHoTriggerEventType'])
        finalNrInterRatHoParamDiscrepancy_df=pd.DataFrame()
        if len(huaweiNrInterRatHoParamMO_df)>0:
            huaweiNrInterRatHoParamMO_df.fillna('',inplace=True)
            huaweiNrInterRatHoParamMO_df['HoModeSwitch_ E-UTRAN Handover SwitchCheck']=huaweiNrInterRatHoParamMO_df['HoModeSwitch_ E-UTRAN Handover Switch'].apply(lambda x:True if x=='On' else False)
            huaweiNrInterRatHoParamMO_df['InterRatHoTriggerEventTypeCheck']=huaweiNrInterRatHoParamMO_df['InterRatHoTriggerEventType'].apply(lambda x:True if x=='Event B2' else False)
            finalNrInterRatHoParamDiscrepancy_df=huaweiNrInterRatHoParamMO_df[(huaweiNrInterRatHoParamMO_df['siteName'].str[0:2]==provinceKey)&((huaweiNrInterRatHoParamMO_df['HoModeSwitch_ E-UTRAN Handover SwitchCheck']==False)|(huaweiNrInterRatHoParamMO_df['InterRatHoTriggerEventTypeCheck']==False))].copy()
            finalNrInterRatHoParamDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNrInterRatHoParamDiscrepancy_df)>0:
                finalNrInterRatHoParamDiscrepancy_df=finalNrInterRatHoParamDiscrepancy_df[['siteName','HoModeSwitch_ E-UTRAN Handover Switch','HoModeSwitch_ E-UTRAN Handover SwitchCheck','InterRatHoTriggerEventType','InterRatHoTriggerEventTypeCheck']].copy()
                finalNrInterRatHoParamDiscrepancy_df.to_csv(nrInterRatHoParamDiscrepancyCsvFileAddress,index=False)
        huaweiNrNsadcConfigMODictList=[]
        if 'ALL' in siteNameList:huaweiNrNsadcConfigMODictList=list(myclient[dumpDbName]['LTE_NRCELLNSADCCONFIG'].find({},{'_id':False,'siteName':True,'NrCellId':True,'NrDataVolumeRptCfg':True,'PscellA2RsrpThld':True}))
        else:huaweiNrNsadcConfigMODictList=list(myclient[dumpDbName]['LTE_NRCELLNSADCCONFIG'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'NrCellId':True,'NrDataVolumeRptCfg':True,'PscellA2RsrpThld':True}))
        if len(huaweiNrNsadcConfigMODictList):huaweiNrNsadcConfigMO_df=pd.DataFrame(huaweiNrNsadcConfigMODictList)
        else:huaweiNrNsadcConfigMO_df=pd.DataFrame(columns=['siteName','NrCellId','NrDataVolumeRptCfg','PscellA2RsrpThld'])
        finalNrNsadcConfigDiscrepancy_df=pd.DataFrame()
        if len(huaweiNrNsadcConfigMO_df)>0:
            huaweiNrNsadcConfigMO_df.fillna('',inplace=True)
            huaweiNrNsadcConfigMO_df['NrDataVolumeRptCfgCheck']=huaweiNrNsadcConfigMO_df['NrDataVolumeRptCfg'].apply(lambda x:True if x=='600' else False)
            huaweiNrNsadcConfigMO_df['PscellA2RsrpThldCheck']=huaweiNrNsadcConfigMO_df['PscellA2RsrpThld'].apply(lambda x:True if x=='-128' else False)
            finalNrNsadcConfigDiscrepancy_df=huaweiNrNsadcConfigMO_df[(huaweiNrNsadcConfigMO_df['siteName'].str[0:2]==provinceKey)&((huaweiNrNsadcConfigMO_df['NrDataVolumeRptCfgCheck']==False)|(huaweiNrNsadcConfigMO_df['PscellA2RsrpThldCheck']==False))].copy()
            finalNrNsadcConfigDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNrNsadcConfigDiscrepancy_df)>0:
                finalNrNsadcConfigDiscrepancy_df=finalNrNsadcConfigDiscrepancy_df[['siteName','NrCellId','NrDataVolumeRptCfg','NrDataVolumeRptCfgCheck','PscellA2RsrpThld','PscellA2RsrpThldCheck']].copy()
                finalNrNsadcConfigDiscrepancy_df.to_csv(nrNsadcConfigDiscrepancyCsvFileAddress,index=False)
        huaweiNrCellEutranNFreqMODictList=[]
        if 'ALL' in siteNameList:huaweiNrCellEutranNFreqMODictList=list(myclient[dumpDbName]['LTE_NRCELLEUTRANNFREQ'].find({},{'_id':False,'siteName':True,'NrCellId':True,'MeasurementBandwidth':True,'EutranFreqHighPriReselThld':True,'EutranFreqLowPriReselThld':True}))
        else:huaweiNrCellEutranNFreqMODictList=list(myclient[dumpDbName]['LTE_NRCELLEUTRANNFREQ'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'NrCellId':True,'MeasurementBandwidth':True,'EutranFreqHighPriReselThld':True,'EutranFreqLowPriReselThld':True}))
        if len(huaweiNrCellEutranNFreqMODictList):huaweiNrCellEutranNFreqMO_df=pd.DataFrame(huaweiNrCellEutranNFreqMODictList)
        else:huaweiNrCellEutranNFreqMO_df=pd.DataFrame(columns=['siteName','NrCellId','EutranFreqHighPriReselThld','EutranFreqLowPriReselThld','MeasurementBandwidth'])
        finalNrCellEutranNFreqDiscrepancy_df=pd.DataFrame()
        if len(huaweiNrCellEutranNFreqMO_df)>0:
            huaweiNrCellEutranNFreqMO_df.fillna('',inplace=True)
            huaweiNrCellEutranNFreqMO_df['EutranFreqHighPriReselThldCheck']=huaweiNrCellEutranNFreqMO_df['EutranFreqHighPriReselThld'].apply(lambda x:True if x=='7' else False)
            huaweiNrCellEutranNFreqMO_df['EutranFreqLowPriReselThldCheck']=huaweiNrCellEutranNFreqMO_df['EutranFreqLowPriReselThld'].apply(lambda x:True if x=='6' else False)
            huaweiNrCellEutranNFreqMO_df['MeasurementBandwidthCheck']=huaweiNrCellEutranNFreqMO_df['MeasurementBandwidth'].apply(lambda x:True if x=='based on BW in lte cell' else False)
            finalNrCellEutranNFreqDiscrepancy_df=huaweiNrCellEutranNFreqMO_df[(huaweiNrCellEutranNFreqMO_df['siteName'].str[0:2]==provinceKey)&((huaweiNrCellEutranNFreqMO_df['EutranFreqHighPriReselThldCheck']==False)|(huaweiNrCellEutranNFreqMO_df['EutranFreqLowPriReselThldCheck']==False)|(huaweiNrCellEutranNFreqMO_df['MeasurementBandwidthCheck']==False))].copy()
            finalNrCellEutranNFreqDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNrCellEutranNFreqDiscrepancy_df)>0:
                finalNrCellEutranNFreqDiscrepancy_df=finalNrCellEutranNFreqDiscrepancy_df[['siteName','NrCellId','EutranFreqHighPriReselThld','EutranFreqHighPriReselThldCheck','EutranFreqLowPriReselThld','EutranFreqLowPriReselThldCheck','MeasurementBandwidth','MeasurementBandwidthCheck']].copy()
                finalNrCellEutranNFreqDiscrepancy_df.to_csv(nrCellEutranNFreqDiscrepancyCsvFileAddress,index=False)
        huaweiNrCellAlgoSweitchMODictList=[]
        if 'ALL' in siteNameList:huaweiNrCellAlgoSweitchMODictList=list(myclient[dumpDbName]['LTE_NRCELLALGOSWITCH'].find({},{'_id':False,'siteName':True,'NrCellId':True,'NsaDcSwitch':True,'AnrSwitch_ NR and NR ANR Switch':True,'InterFreqHoSwitch_ Coverage-based Inter-freq HO Switch':True}))
        else:huaweiNrCellAlgoSweitchMODictList=list(myclient[dumpDbName]['LTE_NRCELLALGOSWITCH'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'NrCellId':True,'NsaDcSwitch':True,'AnrSwitch_ NR and NR ANR Switch':True,'InterFreqHoSwitch_ Coverage-based Inter-freq HO Switch':True}))
        if len(huaweiNrCellAlgoSweitchMODictList):huaweiNrCellAlgoSweitchMO_df=pd.DataFrame(huaweiNrCellAlgoSweitchMODictList)
        else:huaweiNrCellAlgoSweitchMO_df=pd.DataFrame(columns=['siteName','NrCellId','NsaDcSwitch','AnrSwitch_ NR and NR ANR Switch','InterFreqHoSwitch_ Coverage-based Inter-freq HO Switch'])
        finalNrCellAlgoSweitchDiscrepancy_df=pd.DataFrame()
        if len(huaweiNrCellAlgoSweitchMO_df)>0:
            huaweiNrCellAlgoSweitchMO_df.fillna('',inplace=True)
            huaweiNrCellAlgoSweitchMO_df['NsaDcSwitchCheck']=huaweiNrCellAlgoSweitchMO_df['NsaDcSwitch'].apply(lambda x:True if x=='7' else False)
            huaweiNrCellAlgoSweitchMO_df['AnrSwitch_ NR and NR ANR SwitchCheck']=huaweiNrCellAlgoSweitchMO_df['AnrSwitch_ NR and NR ANR Switch'].apply(lambda x:True if x=='6' else False)
            huaweiNrCellAlgoSweitchMO_df['InterFreqHoSwitch_ Coverage-based Inter-freq HO SwitchCheck']=huaweiNrCellAlgoSweitchMO_df['InterFreqHoSwitch_ Coverage-based Inter-freq HO Switch'].apply(lambda x:True if x=='based on BW in lte cell' else False)
            finalNrCellAlgoSweitchDiscrepancy_df=huaweiNrCellAlgoSweitchMO_df[(huaweiNrCellAlgoSweitchMO_df['siteName'].str[0:2]==provinceKey)&((huaweiNrCellAlgoSweitchMO_df['NsaDcSwitchCheck']==False)|(huaweiNrCellAlgoSweitchMO_df['AnrSwitch_ NR and NR ANR SwitchCheck']==False)|(huaweiNrCellAlgoSweitchMO_df['InterFreqHoSwitch_ Coverage-based Inter-freq HO SwitchCheck']==False))].copy()
            finalNrCellAlgoSweitchDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalNrCellAlgoSweitchDiscrepancy_df)>0:
                finalNrCellAlgoSweitchDiscrepancy_df=finalNrCellAlgoSweitchDiscrepancy_df[['siteName','NrCellId','NsaDcSwitch','NsaDcSwitchCheck','AnrSwitch_ NR and NR ANR Switch','AnrSwitch_ NR and NR ANR SwitchCheck','InterFreqHoSwitch_ Coverage-based Inter-freq HO Switch','InterFreqHoSwitch_ Coverage-based Inter-freq HO SwitchCheck']].copy()
                finalNrCellAlgoSweitchDiscrepancy_df.to_csv(nrCellAlgoSweitchDiscrepancyCsvFileAddress,index=False)
        huaweiGlobalProcSweitchMODictList=[]
        if 'ALL' in siteNameList:huaweiGlobalProcSweitchMODictList=list(myclient[dumpDbName]['LTE_GLOBALPROCSWITCH'].find({},{'_id':False,'siteName':True,'X2SonSetupSwitch':True,'UuMsgSimulSendSwitch':True}))
        else:huaweiGlobalProcSweitchMODictList=list(myclient[dumpDbName]['LTE_GLOBALPROCSWITCH'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'NrCellId':True,'X2SonSetupSwitch':True,'UuMsgSimulSendSwitch':True}))
        if len(huaweiGlobalProcSweitchMODictList):huaweiGlobalProcSweitchMO_df=pd.DataFrame(huaweiGlobalProcSweitchMODictList)
        else:huaweiGlobalProcSweitchMO_df=pd.DataFrame(columns=['siteName','X2SonSetupSwitch','UuMsgSimulSendSwitch'])
        finalGlobalProcSweitchDiscrepancy_df=pd.DataFrame()
        if len(huaweiGlobalProcSweitchMO_df)>0:
            huaweiGlobalProcSweitchMO_df.fillna('',inplace=True)
            huaweiGlobalProcSweitchMO_df['X2SonSetupSwitchCheck']=huaweiGlobalProcSweitchMO_df['X2SonSetupSwitch'].apply(lambda x:True if x=='On' else False)
            huaweiGlobalProcSweitchMO_df['UuMsgSimulSendSwitchCheck']=huaweiGlobalProcSweitchMO_df['UuMsgSimulSendSwitch'].apply(lambda x:True if x=='On' else False)
            finalGlobalProcSweitchDiscrepancy_df=huaweiGlobalProcSweitchMO_df[(huaweiGlobalProcSweitchMO_df['siteName'].str[0:2]==provinceKey)&((huaweiGlobalProcSweitchMO_df['X2SonSetupSwitchCheck']==False)|(huaweiGlobalProcSweitchMO_df['UuMsgSimulSendSwitchCheck']==False))].copy()
            finalGlobalProcSweitchDiscrepancy_df.reset_index(inplace=True,drop=True)
            if len(finalGlobalProcSweitchDiscrepancy_df)>0:
                finalGlobalProcSweitchDiscrepancy_df=finalGlobalProcSweitchDiscrepancy_df[['siteName','X2SonSetupSwitch','X2SonSetupSwitchCheck','UuMsgSimulSendSwitch','UuMsgSimulSendSwitchCheck']].copy()
                finalGlobalProcSweitchDiscrepancy_df.to_csv(globalProcSweitchDiscrepancyCsvFileAddress,index=False)
        if ((len(finalNrDuCellDiscrepancy_df)>0)|(len(finalNsadcmtgConfigDiscrepancy_df)>0)|(len(finalNrScgFreqConfigDiscrepancy_df)>0)|(len(finalNrInterRatHoParamDiscrepancy_df)>0)|(len(finalNrNsadcConfigDiscrepancy_df)>0)|(len(finalNrCellEutranNFreqDiscrepancy_df)>0)|(len(finalNrCellAlgoSweitchDiscrepancy_df)>0)|(len(finalGlobalProcSweitchDiscrepancy_df)>0)):
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('ResponceOK','notFoundDiscrepancy')

# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230']}
# print(cmHuaweiNrAnchoringParameterAudit('Export/CM/Huawei/NrAnchoringParameterAudit','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
'''
def cmHuaweiNrAnchoringParameterAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/NrAnchoringParameterAudit'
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

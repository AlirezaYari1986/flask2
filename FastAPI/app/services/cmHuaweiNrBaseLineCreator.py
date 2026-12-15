from app.utils.workers import offload
import warnings,pymongo,os,time,re,json
warnings.filterwarnings('ignore')
import pandas as pd
import numpy as np
from datetime import datetime
from decimal import Decimal
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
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
def dumpDBNameExport(mongoDbDataBaseUrl:str):
    try:
        if os.path.exists('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json'):
            with open('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json','r',encoding='utf-8') as outfile:dumpDateKeyDict=json.load(outfile)
            huaweiCmDate=dumpDateKeyDict.get('HuaweiCfgmmlDump','')
            huaweiDumpDbName='Huawei_{}'.format(huaweiCmDate)
            ericssonCmDate=dumpDateKeyDict.get('EricssonENMDump','')
            ericssonDumpDbName='Ericsson_{}'.format(ericssonCmDate)
            nokiaCmDate=dumpDateKeyDict.get('NokiaXmlDump','')
            nokiaDumpDbName='Nokia_{}'.format(nokiaCmDate)
            ericssonGsmCmDate=dumpDateKeyDict.get('EricssonGsmDump','')
            ericssonGsmDumpDbName='EricssonGSM_{}'.format(ericssonGsmCmDate)
            return (huaweiDumpDbName,ericssonDumpDbName,nokiaDumpDbName,ericssonGsmDumpDbName)
        else:return ('Huawei_','Ericsson_','Nokia_','EricssonGSM_')
    except:return ('Huawei_','Ericsson_','Nokia_','EricssonGSM_')
mongoDbDataBaseUrl='mongodb://localhost:27017/'
nrFreq,lteFreqList,SsbFreqPos,FrequencyBand,tacID=None,None,None,None,None
@offload
def cmHuaweiNrBaseLinePCIData(bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteName=bodyDict.get('siteName','')
        sectorIDList:list=bodyDict.get('sectorID',['A','B','C','D'])
        sectorNameList=[(siteName+x).upper() for x in sectorIDList]
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        huaweiLteCellMODictList=list(myclient[huaweiDBName]['LTE_CELL'].find({},{'_id':False,'siteName':True,'CellName':True,'PhyCellId':True,'PhyCellId':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','CellName','PhyCellId'])
        ericssonEutranCellFddMODictList=list(myclient[ericssonDBName]['EUTRANCELLFDD'].find({},{'_id':False,'MeContext':True,'MO':True,'physicalLayerCellId':True}))
        if len(ericssonEutranCellFddMODictList):ericssonLteEutrancellFddMO_df=pd.DataFrame(ericssonEutranCellFddMODictList)
        else:ericssonLteEutrancellFddMO_df=pd.DataFrame(columns=['MeContext','MO','physicalLayerCellId'])
        ericssonEutranCellTddMODictList=list(myclient[ericssonDBName]['EUTRANCELLTDD'].find({},{'_id':False,'MeContext':True,'MO':True,'physicalLayerCellId':True}))
        if len(ericssonEutranCellTddMODictList):ericssonLteEutrancellTddMO_df=pd.DataFrame(ericssonEutranCellTddMODictList)
        else:ericssonLteEutrancellTddMO_df=pd.DataFrame(columns=['MeContext','MO','physicalLayerCellId'])
        ericssonEutrancellMO_df=pd.concat([ericssonLteEutrancellFddMO_df,ericssonLteEutrancellTddMO_df])
        ericssonEutrancellMO_df.reset_index(inplace=True,drop=True)
        if not ericssonLteEutrancellTddMO_df.empty:
            ericssonEutrancellMO_df['siteName']='TH'+ericssonEutrancellMO_df['MeContext'].str[-4:]
            ericssonEutrancellMO_df['PhyCellId']=ericssonEutrancellMO_df['physicalLayerCellId']
            ericssonEutrancellMO_df['CellName']=ericssonEutrancellMO_df['MO'].str.replace('EUtranCellTDD=','EUtranCellFDD=').str.extract(r'EUtranCellFDD=([^,]+)',expand=False).str.split('&').str[0]
            ericssonEutrancellMO_df=ericssonEutrancellMO_df[['siteName','CellName','PhyCellId']].copy()
            ericssonEutrancellMO_df=ericssonEutrancellMO_df.drop_duplicates(subset='CellName',keep='first')
            ericssonEutrancellMO_df.reset_index(inplace=True,drop=True)
        else:ericssonEutrancellMO_df=pd.DataFrame(columns=['siteName','CellName','PhyCellId'])
        lteTac_df=pd.concat([huaweiLteCellMO_df,ericssonEutrancellMO_df])
        lteTac_df.reset_index(inplace=True,drop=True)
        if lteTac_df.empty:return(404,{})
        lteTac_df.fillna('',inplace=True)
        lteTac_df=lteTac_df[(lteTac_df['siteName']!='')&(lteTac_df['siteName'].str.len()==6)&(lteTac_df['CellName']!='')&(lteTac_df['PhyCellId']!='')].copy()
        lteTac_df=lteTac_df.drop_duplicates()
        lteTac_df.reset_index(inplace=True,drop=True)
        lteTac_df['sectorName']=lteTac_df['CellName'].str[0:2]+lteTac_df['CellName'].str[4:9]
        lteTac_df['sectorID']=lteTac_df['sectorName'].str[-1]
        lteTac_df=lteTac_df.loc[lteTac_df['sectorName'].isin(sectorNameList),['sectorID','PhyCellId']].copy()
        lteTac_df=lteTac_df.drop_duplicates()
        lteTac_df.reset_index(inplace=True,drop=True)
        return(200,lteTac_df.to_dict('records'))
    except:return(500,serverErrorMsg)
# print(cmHuaweiNrBaseLinePCIData({'siteName':'th1285','sectorID':['A','B','C','D']}))
# print(cmHuaweiNrBaseLinePCIData({'siteName':'th1053','sectorID':['A','B','C','D']}))
@offload
def cmHuaweiNrBaseLineTacData(bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteName=bodyDict.get('siteName','').upper()
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        huaweiLteCnOperatorTaMODictList=list(myclient[huaweiDBName]['LTE_CNOPERATORTA'].find({},{'_id':False,'siteName':True,'Tac':True}))
        if len(huaweiLteCnOperatorTaMODictList):huaweiLteCnOperatorTaMO_df=pd.DataFrame(huaweiLteCnOperatorTaMODictList)
        else:huaweiLteCnOperatorTaMO_df=pd.DataFrame(columns=['siteName','Tac'])
        ericssonEutranCellFddMODictList=list(myclient[ericssonDBName]['EUTRANCELLFDD'].find({},{'_id':False,'MeContext':True,'tac':True}))
        if len(ericssonEutranCellFddMODictList):ericssonLteEutrancellFddMO_df=pd.DataFrame(ericssonEutranCellFddMODictList)
        else:ericssonLteEutrancellFddMO_df=pd.DataFrame(columns=['MeContext','tac'])
        ericssonEutranCellTddMODictList=list(myclient[ericssonDBName]['EUTRANCELLTDD'].find({},{'_id':False,'MeContext':True,'tac':True}))
        if len(ericssonEutranCellTddMODictList):ericssonLteEutrancellTddMO_df=pd.DataFrame(ericssonEutranCellTddMODictList)
        else:ericssonLteEutrancellTddMO_df=pd.DataFrame(columns=['MeContext','tac'])
        ericssonEutrancellMO_df=pd.concat([ericssonLteEutrancellFddMO_df,ericssonLteEutrancellTddMO_df])
        ericssonEutrancellMO_df.reset_index(inplace=True,drop=True)
        if not ericssonLteEutrancellTddMO_df.empty:
            ericssonEutrancellMO_df['siteName']='TH'+ericssonEutrancellMO_df['MeContext'].str[-4:]
            ericssonEutrancellMO_df['Tac']=ericssonEutrancellMO_df['tac']
            ericssonEutrancellMO_df=ericssonEutrancellMO_df[['siteName','Tac']].copy()
            ericssonEutrancellMO_df=ericssonEutrancellMO_df.drop_duplicates(subset='siteName',keep='first')
            ericssonEutrancellMO_df.reset_index(inplace=True,drop=True)
        else:ericssonEutrancellMO_df=pd.DataFrame(columns=['siteName','Tac'])
        lteTac_df=pd.concat([huaweiLteCnOperatorTaMO_df,ericssonEutrancellMO_df])
        lteTac_df.reset_index(inplace=True,drop=True)
        if lteTac_df.empty:return(404,{})
        lteTac_df.fillna('',inplace=True)
        lteTac_df=lteTac_df[(lteTac_df['siteName']!='')].copy()
        lteTac_df=lteTac_df.drop_duplicates()
        lteTac_df.reset_index(inplace=True,drop=True)
        lteTac_df=lteTac_df[lteTac_df['siteName']==siteName].copy()
        lteTac_df=lteTac_df.drop_duplicates()
        lteTac_df.reset_index(inplace=True,drop=True)
        return(200,lteTac_df.to_dict('records'))
    except:return(500,serverErrorMsg)
# print(cmHuaweiNrBaseLineTacData({'siteName':'th1285','sectorID':['A','B','C','D']}))
# print(cmHuaweiNrBaseLineTacData({'siteName':'th1053','sectorID':['A','B','C','D']}))
def cmHuawei64T64RNRDUCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        for item in baseData_df['NRDUCELLID'].unique().tolist():command+=f'MOD NRDUCELL:NRDUCELLID={item},DUPLEXMODE=CELL_TDD,FREQUENCYBAND={FrequencyBand},SLOTASSIGNMENT=8_2_DDDSUUDDDD,SLOTSTRUCTURE=SS86;\n'
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNSADCMGMTCONFIG(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNodeLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RCellLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['NRDUCELLID'].isin(baseData_df['NRDUCELLID'])]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNRNFREQ(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['SsbFreqPos']==SsbFreqPos]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNRSCGFREQCONFIG(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PCCDLEARFCN'].isin(lteFreqList))&(baseLineCommand_df['SsbFreqPos']==SsbFreqPos)]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNREXTERNALCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        baseLineCommand_df=baseData_df.copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df['Command']='ADD NREXTERNALCELL:MCC="432",MNC="11",GNODEBID=121'+baseLineCommand_df['siteName'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLID']+f',DLARFCN={SsbFreqPos},ULARFCNCONFIGIND=NOT_CFG,PHYCELLID='+baseLineCommand_df['PhyCellId']+f',TAC=5{tacID[1:]},FREQUENCYBAND={FrequencyBand};'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNRNRELATIONSHIP(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        baseData_df.reset_index(drop=True,inplace=True)
        baseData_df['gnbID']='121'+baseData_df['siteName'].str[2:]
        temp_df=pd.DataFrame({'LOCALCELLID':['1','2','3','4','11','12','13','14','21','22','23','24','51','52','53','54','61','62','63','64','41','42','43','44','91','92','93','94','141','142','143','144']})
        baseLineCommand_df=pd.DataFrame()
        for i in range(0,len(baseData_df),1):
            temp_df['NRDUCELLID']=baseData_df.loc[i,'NRDUCELLID']
            temp_df['gnbID']=baseData_df.loc[i,'gnbID']
            baseLineCommand_df=pd.concat([baseLineCommand_df,temp_df])
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommandAdd_df=baseLineCommand_df.copy()
        baseLineCommandAdd_df['Command']='ADD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandAdd_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandAdd_df['gnbID']+',CELLID='+baseLineCommandAdd_df['NRDUCELLID']+';'
        baseLineCommandAdd_df.loc[baseLineCommandAdd_df['LOCALCELLID'].str[-1]==baseLineCommandAdd_df['NRDUCELLID'].str[-1],'Command']='ADD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandAdd_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandAdd_df['gnbID']+',CELLID='+baseLineCommandAdd_df['NRDUCELLID']+',BlindConfigIndicator=TRUE;'
        baseLineCommandMod_df=baseLineCommand_df.copy()
        baseLineCommandMod_df['Command']='MOD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandMod_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandMod_df['gnbID']+',CELLID='+baseLineCommandMod_df['NRDUCELLID']+';'
        baseLineCommandMod_df.loc[baseLineCommandMod_df['LOCALCELLID'].str[-1]==baseLineCommandMod_df['NRDUCELLID'].str[-1],'Command']='MOD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandMod_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandMod_df['gnbID']+',CELLID='+baseLineCommandMod_df['NRDUCELLID']+',BlindConfigIndicator=TRUE;'
        baseLineCommand_df=pd.concat([baseLineCommandAdd_df,baseLineCommandMod_df])
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNRCELLRELATION(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=baseData_df[['NRDUCELLID','siteName']].copy()
        baseLineCommand_df=pd.merge(baseLineCommand_df,baseLineCommand_df,how='cross',suffixes=('Source', 'Target'))
        baseLineCommand_df=baseLineCommand_df[baseLineCommand_df['NRDUCELLIDSource']!=baseLineCommand_df['NRDUCELLIDTarget']].copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        baseLineCommand_df['Command']='ADD NRCELLRELATION:NRCELLID='+baseLineCommand_df['NRDUCELLIDSource']+',MCC="432",MNC="11",GNBID=121'+baseLineCommand_df['siteNameSource'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLIDTarget']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RNRDUCELLTRPBEAM(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df['NRDUCELLTRPBEAM']=baseLineCommand_df['NRDUCELLID']
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['NRDUCELLTRPBEAM'].isin(baseData_df['NRDUCELLID'])]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei64T64RBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'NRDUCELLID':['501','502','503','504','601','602','603','604','511','512','513','514','611','612','613','614'],
            'sectorID':['A','B','C','D','A','B','C','D','A','B','C','D','A','B','C','D'],
            'layerID':['1N_F1','1N_F1','1N_F1','1N_F1','1N_F2','1N_F2','1N_F2','1N_F2','2N_F1','2N_F1','2N_F1','2N_F1','2N_F2','2N_F2','2N_F2','2N_F2']
            })
        parameterValuePath='DependencyFiles/HuaweiBaseLineParameterValue/NR/Huawei64T64R/'
        global nrFreq
        global lteFreqList
        global SsbFreqPos
        global FrequencyBand
        global tacID
        siteName=bodyDict.get('siteName','')
        tacID=bodyDict.get('tac','')
        baseLineType=bodyDict.get('baseLineType','Huawei')
        eNodeBLevel=bodyDict.get('eNodeBLevel',True)
        cellLevel=bodyDict.get('cellLevel',True)
        mimoType=bodyDict.get('mimoType','8T8R')
        nrFreq=bodyDict.get('nrFreq','650000')
        SsbFreqPos=bodyDict.get('SsbFreqPos','650000')
        FrequencyBand=bodyDict.get('FrequencyBand','N78')
        sectorDataList:list=bodyDict.get('sectorData',[])
        sectorDataDictList=[]
        for item in sectorDataList:
            for element in item['layerID']:sectorDataDictList.append({'sectorID':item['sectorID'],'PhyCellId':item['PhyCellId'],'layerID':element})
        lteFreqList=bodyDict.get('lteFreqList',['3300','3102','1500','1329','425','38752','38950','39550'])
        if len(sectorDataDictList)==0:return(404,'Not found data.')
        sectorData_df=pd.DataFrame(sectorDataDictList)
        baseData_df=pd.merge(baseData_df,sectorData_df,how='inner',on=['sectorID','layerID'])
        baseData_df['siteName']=siteName
        if 'CoverageType' in list(bodyDict.keys()):CoverageType=bodyDict['CoverageType']
        else:CoverageType='City'
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        returnCommand=''
        if cellLevel:
            status,command=cmHuawei64T64RNRDUCELL(parameterValuePath,'NRDUCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'//\n'
            status,command=cmHuawei64T64RNSADCMGMTCONFIG(parameterValuePath,'NSADCMGMTCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GLOBALPROCSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'ENODEBALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'ENODEBALGOEXTSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNBX2SONCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNODEBPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'NSADCALGOPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNBMOBILITYCOMMPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLPDSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLULMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLDLMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLPDCCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLPUSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLULAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLULRANK',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLSRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNRNFREQ(parameterValuePath,'NRNFREQ',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNRSCGFREQCONFIG(parameterValuePath,'NRSCGFREQCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNREXTERNALCELL(parameterValuePath,'NREXTERNALCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNRNRELATIONSHIP(parameterValuePath,'NRNRELATIONSHIP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNRCELLRELATION(parameterValuePath,'NRCELLRELATION',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRCELLNSADCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLSRSMEAS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'RLCPDCPPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNBPDCPPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n' 
        if cellLevel:
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n' 
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLUEPWRSAVING',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNBDUDRXPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNBDRXPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RNodeLevel(parameterValuePath,'GNODEBALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuawei64T64RNRDUCELLTRPBEAM(parameterValuePath,'NRDUCELLTRPBEAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLFEATURESW',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLCSIRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLDLAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei64T64RCellLevel(parameterValuePath,'NRDUCELLTRP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return(200,'{}.txt'.format(siteName.upper()))
    except:return(500,serverErrorMsg)
'''
bodyDict={
    'siteName':'TH1285',
    'eNodeBLevel':True,
    'cellLevel':True,
    'FrequencyBand':'N78',
    'sectorData':[
        {
            'sectorID':'A',
            'layerID':['1N_F1'],
            'PhyCellId':'502'
        },{
            'sectorID':'B',
            'layerID':['1N_F1'],
            'PhyCellId':'498'
        },{
            'sectorID':'C',
            'layerID':['1N_F1'],
            'PhyCellId':'499'
        },{
            'sectorID':'D',
            'layerID':['1N_F1'],
            'PhyCellId':'500'
        }
        ]
    }
# (cmHuawei64T64RBaseLineCreate('Export',bodyDict,mongoDbDataBaseUrl))
'''
# ************************************************************************************************************************************
# ************************************************************************************************************************************
def cmHuawei8T8RNRDUCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        for item in baseData_df['NRDUCELLID'].unique().tolist():command+=f'MOD NRDUCELL:NRDUCELLID={item},DUPLEXMODE=CELL_TDD,FREQUENCYBAND={FrequencyBand},SLOTASSIGNMENT=8_2_DDDSUUDDDD,SLOTSTRUCTURE=SS86;\n'
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNSADCMGMTCONFIG(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNodeLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RCellLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['NRDUCELLID'].isin(baseData_df['NRDUCELLID'])]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNRNFREQ(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['SsbFreqPos']==SsbFreqPos]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNRSCGFREQCONFIG(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PCCDLEARFCN'].isin(lteFreqList))&(baseLineCommand_df['SsbFreqPos']==SsbFreqPos)]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNREXTERNALCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        baseLineCommand_df=baseData_df.copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df['Command']='ADD NREXTERNALCELL:MCC="432",MNC="11",GNODEBID=121'+baseLineCommand_df['siteName'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLID']+f',DLARFCN={SsbFreqPos},ULARFCNCONFIGIND=NOT_CFG,PHYCELLID='+baseLineCommand_df['PhyCellId']+f',TAC=5{tacID[1:]},FREQUENCYBAND={FrequencyBand};'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNRNRELATIONSHIP(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        baseData_df.reset_index(drop=True,inplace=True)
        baseData_df['gnbID']='121'+baseData_df['siteName'].str[2:]
        temp_df=pd.DataFrame({'LOCALCELLID':['1','2','3','4','11','12','13','14','21','22','23','24','51','52','53','54','61','62','63','64','41','42','43','44','91','92','93','94','141','142','143','144']})
        baseLineCommand_df=pd.DataFrame()
        for i in range(0,len(baseData_df),1):
            temp_df['NRDUCELLID']=baseData_df.loc[i,'NRDUCELLID']
            temp_df['gnbID']=baseData_df.loc[i,'gnbID']
            baseLineCommand_df=pd.concat([baseLineCommand_df,temp_df])
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommandAdd_df=baseLineCommand_df.copy()
        baseLineCommandAdd_df['Command']='ADD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandAdd_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandAdd_df['gnbID']+',CELLID='+baseLineCommandAdd_df['NRDUCELLID']+';'
        baseLineCommandAdd_df.loc[baseLineCommandAdd_df['LOCALCELLID'].str[-1]==baseLineCommandAdd_df['NRDUCELLID'].str[-1],'Command']='ADD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandAdd_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandAdd_df['gnbID']+',CELLID='+baseLineCommandAdd_df['NRDUCELLID']+',BlindConfigIndicator=TRUE;'
        baseLineCommandMod_df=baseLineCommand_df.copy()
        baseLineCommandMod_df['Command']='MOD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandMod_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandMod_df['gnbID']+',CELLID='+baseLineCommandMod_df['NRDUCELLID']+';'
        baseLineCommandMod_df.loc[baseLineCommandMod_df['LOCALCELLID'].str[-1]==baseLineCommandMod_df['NRDUCELLID'].str[-1],'Command']='MOD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommandMod_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommandMod_df['gnbID']+',CELLID='+baseLineCommandMod_df['NRDUCELLID']+',BlindConfigIndicator=TRUE;'
        baseLineCommand_df=pd.concat([baseLineCommandAdd_df,baseLineCommandMod_df])
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNRCELLRELATION(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=baseData_df[['NRDUCELLID','siteName']].copy()
        baseLineCommand_df=pd.merge(baseLineCommand_df,baseLineCommand_df,how='cross',suffixes=('Source', 'Target'))
        baseLineCommand_df=baseLineCommand_df[baseLineCommand_df['NRDUCELLIDSource']!=baseLineCommand_df['NRDUCELLIDTarget']].copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        baseLineCommand_df['Command']='ADD NRCELLRELATION:NRCELLID='+baseLineCommand_df['NRDUCELLIDSource']+',MCC="432",MNC="11",GNBID=121'+baseLineCommand_df['siteNameSource'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLIDTarget']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RNRDUCELLTRPBEAM(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df['NRDUCELLTRPBEAM']=baseLineCommand_df['NRDUCELLID']
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['NRDUCELLTRPBEAM'].isin(baseData_df['NRDUCELLID'])]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuawei8T8RBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'NRDUCELLID':['501','502','503','504','601','602','603','604','511','512','513','514','611','612','613','614'],
            'sectorID':['A','B','C','D','A','B','C','D','A','B','C','D','A','B','C','D'],
            'layerID':['1N_F1','1N_F1','1N_F1','1N_F1','1N_F2','1N_F2','1N_F2','1N_F2','2N_F1','2N_F1','2N_F1','2N_F1','2N_F2','2N_F2','2N_F2','2N_F2']
            })
        parameterValuePath='DependencyFiles/HuaweiBaseLineParameterValue/NR/Huawei8T8R/'
        global nrFreq
        global lteFreqList
        global SsbFreqPos
        global FrequencyBand
        global tacID
        siteName=bodyDict.get('siteName','')
        tacID=bodyDict.get('tac','')
        baseLineType=bodyDict.get('baseLineType','Huawei')
        eNodeBLevel=bodyDict.get('eNodeBLevel',True)
        cellLevel=bodyDict.get('cellLevel',True)
        mimoType=bodyDict.get('mimoType','8T8R')
        nrFreq=bodyDict.get('nrFreq','650000')
        SsbFreqPos=bodyDict.get('SsbFreqPos','650000')
        FrequencyBand=bodyDict.get('FrequencyBand','N78')
        sectorDataList:list=bodyDict.get('sectorData',[])
        sectorDataDictList=[]
        for item in sectorDataList:
            for element in item['layerID']:sectorDataDictList.append({'sectorID':item['sectorID'],'PhyCellId':item['PhyCellId'],'layerID':element})
        lteFreqList=bodyDict.get('lteFreqList',['3300','3102','1500','1329','425','38752','38950','39550'])
        if len(sectorDataDictList)==0:return(404,'Not found data.')
        sectorData_df=pd.DataFrame(sectorDataDictList)
        baseData_df=pd.merge(baseData_df,sectorData_df,how='inner',on=['sectorID','layerID'])
        baseData_df['siteName']=siteName
        if 'CoverageType' in list(bodyDict.keys()):CoverageType=bodyDict['CoverageType']
        else:CoverageType='City'
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        returnCommand=''
        if cellLevel:
            status,command=cmHuawei8T8RNRDUCELL(parameterValuePath,'NRDUCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'//\n'
            status,command=cmHuawei8T8RNSADCMGMTCONFIG(parameterValuePath,'NSADCMGMTCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GLOBALPROCSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'ENODEBALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'ENODEBALGOEXTSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNBX2SONCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNODEBPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'NSADCALGOPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNBMOBILITYCOMMPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLPDSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLULMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLDLMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLPDCCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLPUSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLULAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLULRANK',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLSRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNRNFREQ(parameterValuePath,'NRNFREQ',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNRSCGFREQCONFIG(parameterValuePath,'NRSCGFREQCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNREXTERNALCELL(parameterValuePath,'NREXTERNALCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNRNRELATIONSHIP(parameterValuePath,'NRNRELATIONSHIP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNRCELLRELATION(parameterValuePath,'NRCELLRELATION',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRCELLNSADCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLSRSMEAS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'RLCPDCPPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNBPDCPPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n' 
        if cellLevel:
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n' 
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLUEPWRSAVING',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNBDUDRXPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNBDRXPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RNodeLevel(parameterValuePath,'GNODEBALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        # if cellLevel:
        #     status,command=cmHuawei8T8RNRDUCELLTRPBEAM(parameterValuePath,'NRDUCELLTRPBEAM',baseData_df)
            # if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLTRP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuawei8T8RCellLevel(parameterValuePath,'NRDUCELLDLAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return(200,'{}.txt'.format(siteName.upper()))
    except:return(500,serverErrorMsg)
# bodyDict={'siteName':'TH0006','eNodeBLevel':True,'cellLevel':True,'FrequencyBand':'N40','sectorData':[{'sectorID':'A','layerID':['1N_F1','1N_F2'],'PhyCellId':'261'},{'sectorID':'B','layerID':['1N_F1','2N_F1'],'PhyCellId':'262'},{'sectorID':'C','layerID':['1N_F1'],'PhyCellId':'263'}]}
# bodyDict={'siteName':'TH0116','eNodeBLevel':True,'cellLevel':True,'sectorID':['A','B','C','D'],'layerID':['1L_F1','2L_F1']}
# bodyDict={'siteName':'TH0529','eNodeBLevel':True,'cellLevel':True,'baseLineType':'FDD','sectorID':['A','B','C'],'layerID':['1L_F1','1L_F2','2L_F1','2L_F2','3L_F1','5L_F1','5L_F2','5L_F3']}
# (cmHuawei8T8RBaseLineCreate('Export',bodyDict,mongoDbDataBaseUrl))
# ************************************************************************************************************************************
# ************************************************************************************************************************************
@offload
def cmHuaweiBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        mimoType=bodyDict.get('mimoType','')
        if mimoType=='8T8R':return(cmHuawei8T8RBaseLineCreate(folderAddress,bodyDict))
        elif mimoType=='64T64R':return(cmHuawei64T64RBaseLineCreate(folderAddress,bodyDict))
        return(200,'txt')
    except:return(500,serverErrorMsg)
# ************************************************************************************************************************************
# ************************************************************************************************************************************
def cmHuaweiOverLayer64T64RNRDUCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        for item in baseData_df['NRDUCELLID'].unique().tolist():command+=f'MOD NRDUCELL:NRDUCELLID={item},DUPLEXMODE=CELL_TDD,FREQUENCYBAND={FrequencyBand},SLOTASSIGNMENT=8_2_DDDSUUDDDD,SLOTSTRUCTURE=SS86;\n'
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer64T64RNodeLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer64T64RCellLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['NRDUCELLID'].isin(baseData_df['NRDUCELLID'])]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer64T64RNRCELLRELATION(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=baseData_df[['NRDUCELLID','siteName']].copy()
        baseLineCommand_df=pd.merge(baseLineCommand_df,baseLineCommand_df,how='cross',suffixes=('Source', 'Target'))
        baseLineCommand_df=baseLineCommand_df[baseLineCommand_df['NRDUCELLIDSource']!=baseLineCommand_df['NRDUCELLIDTarget']].copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        baseLineCommand_df['Command']='ADD NRCELLRELATION:NRCELLID='+baseLineCommand_df['NRDUCELLIDSource']+',MCC="432",MNC="11",GNBID=121'+baseLineCommand_df['siteNameSource'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLIDTarget']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer64T64RBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'NRDUCELLID':['501','502','503','504','601','602','603','604','511','512','513','514','611','612','613','614'],
            'sectorID':['A','B','C','D','A','B','C','D','A','B','C','D','A','B','C','D'],
            'layerID':['1N_F1','1N_F1','1N_F1','1N_F1','1N_F2','1N_F2','1N_F2','1N_F2','2N_F1','2N_F1','2N_F1','2N_F1','2N_F2','2N_F2','2N_F2','2N_F2']
            })
        parameterValuePath='D:/Backend/Backend_V1.1/DependencyFiles/HuaweiBaseLineParameterValue/NR/OverLayer64T64R/'
        global nrFreq
        global lteFreqList
        global SsbFreqPos
        global FrequencyBand
        global tacID
        siteName=bodyDict.get('siteName','')
        tacID=bodyDict.get('tac','')
        baseLineType=bodyDict.get('baseLineType','Huawei')
        eNodeBLevel=bodyDict.get('eNodeBLevel',True)
        cellLevel=bodyDict.get('cellLevel',True)
        mimoType=bodyDict.get('mimoType','64T64R')
        nrFreq=bodyDict.get('nrFreq','650000')
        SsbFreqPos=bodyDict.get('SsbFreqPos','650000')
        FrequencyBand=bodyDict.get('FrequencyBand','N78')
        sectorDataList:list=bodyDict.get('sectorData',[])
        sectorDataDictList=[]
        for item in sectorDataList:
            for element in item['layerID']:sectorDataDictList.append({'sectorID':item['sectorID'],'PhyCellId':item['PhyCellId'],'layerID':element})
        lteFreqList=bodyDict.get('lteFreqList',['3300','3102','1500','1329','425','38752','38950','39550'])
        if len(sectorDataDictList)==0:return(404,'Not found data.')
        sectorData_df=pd.DataFrame(sectorDataDictList)
        baseData_df=pd.merge(baseData_df,sectorData_df,how='inner',on=['sectorID','layerID'])
        baseData_df['siteName']=siteName
        if 'CoverageType' in list(bodyDict.keys()):CoverageType=bodyDict['CoverageType']
        else:CoverageType='City'
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        returnCommand=''
        if cellLevel:
            status,command=cmHuaweiOverLayer64T64RNRDUCELL(parameterValuePath,'NRDUCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'GLOBALPROCSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'ENODEBALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'GNBX2SONCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'GNODEBPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'GNBMOBILITYCOMMPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLPDSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLULMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLDLMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLPDCCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLPUSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLULAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLULRANK',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLSRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RNRCELLRELATION(parameterValuePath,'NRCELLRELATION',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRCELLNSADCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'RLCPDCPPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'GNBPDCPPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer64T64RNodeLevel(parameterValuePath,'GNODEBALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer64T64RCellLevel(parameterValuePath,'NRDUCELLDLAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return(200,'{}.txt'.format(siteName.upper()))
    except:return(500,serverErrorMsg)
# ************************************************************************************************************************************
# ************************************************************************************************************************************
def cmHuaweiOverLayer8T8RNRDUCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        for item in baseData_df['NRDUCELLID'].unique().tolist():command+=f'MOD NRDUCELL:NRDUCELLID={item},DUPLEXMODE=CELL_TDD,FREQUENCYBAND={FrequencyBand},SLOTASSIGNMENT=8_2_DDDSUUDDDD,SLOTSTRUCTURE=SS86;\n'
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer8T8RNodeLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer8T8RCellLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['NRDUCELLID'].isin(baseData_df['NRDUCELLID'])]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer8T8RNRCELLRELATION(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=baseData_df[['NRDUCELLID','siteName']].copy()
        baseLineCommand_df=pd.merge(baseLineCommand_df,baseLineCommand_df,how='cross',suffixes=('Source', 'Target'))
        baseLineCommand_df=baseLineCommand_df[baseLineCommand_df['NRDUCELLIDSource']!=baseLineCommand_df['NRDUCELLIDTarget']].copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        baseLineCommand_df['Command']='ADD NRCELLRELATION:NRCELLID='+baseLineCommand_df['NRDUCELLIDSource']+',MCC="432",MNC="11",GNBID=121'+baseLineCommand_df['siteNameSource'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLIDTarget']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayer8T8RBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'NRDUCELLID':['501','502','503','504','601','602','603','604','511','512','513','514','611','612','613','614'],
            'sectorID':['A','B','C','D','A','B','C','D','A','B','C','D','A','B','C','D'],
            'layerID':['1N_F1','1N_F1','1N_F1','1N_F1','1N_F2','1N_F2','1N_F2','1N_F2','2N_F1','2N_F1','2N_F1','2N_F1','2N_F2','2N_F2','2N_F2','2N_F2']
            })
        parameterValuePath='D:/Backend/Backend_V1.1/DependencyFiles/HuaweiBaseLineParameterValue/NR/OverLayer8T8R/'
        global nrFreq
        global lteFreqList
        global SsbFreqPos
        global FrequencyBand
        global tacID
        siteName=bodyDict.get('siteName','')
        tacID=bodyDict.get('tac','')
        baseLineType=bodyDict.get('baseLineType','Huawei')
        eNodeBLevel=bodyDict.get('eNodeBLevel',True)
        cellLevel=bodyDict.get('cellLevel',True)
        mimoType=bodyDict.get('mimoType','8T8R')
        nrFreq=bodyDict.get('nrFreq','650000')
        SsbFreqPos=bodyDict.get('SsbFreqPos','650000')
        FrequencyBand=bodyDict.get('FrequencyBand','N78')
        sectorDataList:list=bodyDict.get('sectorData',[])
        sectorDataDictList=[]
        for item in sectorDataList:
            for element in item['layerID']:sectorDataDictList.append({'sectorID':item['sectorID'],'PhyCellId':item['PhyCellId'],'layerID':element})
        lteFreqList=bodyDict.get('lteFreqList',['3300','3102','1500','1329','425','38752','38950','39550'])
        if len(sectorDataDictList)==0:return(404,'Not found data.')
        sectorData_df=pd.DataFrame(sectorDataDictList)
        baseData_df=pd.merge(baseData_df,sectorData_df,how='inner',on=['sectorID','layerID'])
        baseData_df['siteName']=siteName
        if 'CoverageType' in list(bodyDict.keys()):CoverageType=bodyDict['CoverageType']
        else:CoverageType='City'
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        returnCommand=''
        if cellLevel:
            status,command=cmHuaweiOverLayer8T8RNRDUCELL(parameterValuePath,'NRDUCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'GLOBALPROCSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'ENODEBALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'GNBX2SONCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'GNODEBPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'GNBMOBILITYCOMMPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLPDSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLULMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLDLMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLPDCCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLPUSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLULAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLULRANK',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLSRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNRCELLRELATION(parameterValuePath,'NRCELLRELATION',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRCELLNSADCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'NRDUCELLCOVERAGE',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLTRP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'NRDUCELLTRP2',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'NRDUCELLTRPBEAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'RLCPDCPPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'GNBPDCPPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayer8T8RNodeLevel(parameterValuePath,'GNODEBALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayer8T8RCellLevel(parameterValuePath,'NRDUCELLDLAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return(200,'{}.txt'.format(siteName.upper()))
    except:return(500,serverErrorMsg)
# ************************************************************************************************************************************
# ************************************************************************************************************************************
@offload
def cmHuaweiOverLayerBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        mimoType=bodyDict.get('mimoType','')
        if mimoType=='8T8R':return(cmHuaweiOverLayer8T8RBaseLineCreate(folderAddress,bodyDict))
        elif mimoType=='64T64R':return(cmHuaweiOverLayer64T64RBaseLineCreate(folderAddress,bodyDict))
        return(200,'txt')
    except:return(500,serverErrorMsg)
# bodyDict={'siteName':'TH0006','eNodeBLevel':True,'cellLevel':True,'mimoType':'8T8R','sectorData':[{'sectorID':'A','layerID':['1N_F1','1N_F2'],'PhyCellId':'261'},{'sectorID':'B','layerID':['1N_F1','2N_F1'],'PhyCellId':'262'},{'sectorID':'C','layerID':['1N_F1'],'PhyCellId':'263'}]}
# # bodyDict={'siteName':'TH0116','eNodeBLevel':True,'cellLevel':True,'sectorID':['A','B','C','D'],'layerID':['1L_F1','2L_F1']}
# # bodyDict={'siteName':'TH0529','eNodeBLevel':True,'cellLevel':True,'baseLineType':'FDD','sectorID':['A','B','C'],'layerID':['1L_F1','1L_F2','2L_F1','2L_F2','3L_F1','5L_F1','5L_F2','5L_F3']}
'''
bodyDict={
	"provinceName":"Tehran",
	"serviceName":"huaweiOverLayerNrBaseLineCreate",
	"siteName":"TH1053",
	"tac":"44220",
	"mimoType":"64T64R",
	"eNodeBLevel":True,
	"cellLevel":True,
	"FrequencyBand":"N78",
	"sectorData":[
		{
			"sectorID":"A",
			"layerID":["1NF1"],
			"PhyCellId":"257"
			},{
			"sectorID":"B",
			"layerID":["1NF1"],
			"PhyCellId":"253"
			},{
			"sectorID":"C",
			"layerID":["1NF1"],
			"PhyCellId":"254"
			},{
			"sectorID":"D",
			"layerID":["1NF1"],
			"PhyCellId":"252"
		}],
	"SsbFreqPos":"650000",
	"nrFreq":"650000"
}
# print(cmHuaweiOverLayerBaseLineCreate('',bodyDict,mongoDbDataBaseUrl))

'''
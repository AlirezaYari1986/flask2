from app.utils.workers import offload
import warnings,pymongo,os,time,re,json
warnings.filterwarnings('ignore')
import pandas as pd
import numpy as np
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
    except:return(str(s))
def to_float(s):
    try:return(float(s))
    except:return(str(s))
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')
def dumpDBNameExport(mongoDbDataBaseUrl:str):
    try:
        if os.path.exists('DependencyFiles/CMDateData.json'):
            with open('DependencyFiles/CMDateData.json','r',encoding='utf-8') as outfile:dumpDateKeyDict=json.load(outfile)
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
    # 
mongoDbDataBaseUrl='mongodb://localhost:27017/'
nrFreq,tddFreqList,fddFreqList=None,None,None
# ************************************************* TDD *************************************************#
# TDD eNodeBLevel
def tddNodeLevelMod(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
# cellLevel
def cmTddEUTRANINTERNFREQ(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,baseLineType:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList))&((baseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))|(baseLineCommand_df['DlEarfcn'].isin(baseData_df['DlEarfcn'])))]
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList))&(baseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('MOD '),'Command']=baseLineCommand_df['Command'].str.replace('MOD ','ADD ')
        commandlistAdd=list(baseLineCommand_df['Command'].unique())
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('ADD '),'Command']=baseLineCommand_df['Command'].str.replace('ADD ','MOD ')
        commandlistmod=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlistAdd)
        command+='\n'
        command+='\n'.join(commandlistmod)
        return('ResponceOK',command)
    except:return('ValueError','')
def tddCellLevelCommandAddMod(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('MOD '),'Command']=baseLineCommand_df['Command'].str.replace('MOD ','ADD ')
        commandlistAdd=list(baseLineCommand_df['Command'].unique())
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('ADD '),'Command']=baseLineCommand_df['Command'].str.replace('ADD ','MOD ')
        commandlistmod=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlistAdd)
        command+='\n'
        command+='\n'.join(commandlistmod)
        return('ResponceOK',command)
    except:return('ValueError','')
def tddCellLevelCommandMod(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('ADD '),'Command']=baseLineCommand_df['Command'].str.replace('ADD ','MOD ')
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddCELL(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,mimoType:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))&(fddBaseLineCommand_df['mimoType']==mimoType)]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('ADD '),'Command']=baseLineCommand_df['Command'].str.replace('ADD ','MOD ')
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddPCCFREQCFG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList)]
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList)&(baseLineCommand_df['DlEarfcn'].isin(baseData_df['DlEarfcn']))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddSCCFREQCFG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[((baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['PccDlEarfcn'].isin(fddFreqList+tddFreqList)))|((baseLineCommand_df['SccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['SccDlEarfcn'].isin(fddFreqList+tddFreqList)))]
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['SccDlEarfcn'].isin(fddFreqList+tddFreqList))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddCAGROUPSCELLCFG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,siteName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df['SCellENODEBID']=siteName[-4:]
        baseLineCommand_df['Command']='ADD CAGROUPSCELLCFG:LocalCellId='+baseLineCommand_df['LocalCellId']+',SCellENODEBID=9'+baseLineCommand_df['SCellENODEBID']+',SCellLocalCELLID='+baseLineCommand_df['SCellLocalCELLID']+',SCellBlindCfgFlag='+baseLineCommand_df['SCellBlindCfgFlag']+',SCellPriority='+baseLineCommand_df['SCellPriority']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddNRNFREQ(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df['Command']=baseLineCommand_df['Command'].str.replace('DLARFCN=650000','DLARFCN={}'.format(nrFreq))
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddNRSCGFREQCONFIG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['PccDlEarfcn'].isin(fddFreqList+tddFreqList))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            itemCommand=itemCommand.replace('SCGDLARFCN=650000','SCGDLARFCN={}'.format(nrFreq))
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddEUTRANINTERFREQNCELL(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,siteName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df['ENODEBID']=siteName[-4:]
        baseLineCommand_df['Command']='MOD EUTRANINTERFREQNCELL:LOCALCELLID='+baseLineCommand_df['LocalCellId']+',MCC="432",MNC="11",ENODEBID=9'+baseLineCommand_df['ENODEBID']+',CELLID='+baseLineCommand_df['CELLID']+',OVERLAPIND=YES;'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmTddGERANUTRAN(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,CoverageType:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}_{}.csv'.format(paraFilePath,moName,CoverageType),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')

@offload
def cmHuaweiTddBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'LocalCellId':['1','2','3','4','5','6','7','8','9','11','12','13','14','15','16','17','18','19','21','22','23','24','25','26','27','28','29','41','42','43','44','45','46','47','48','49','51','52','53','54','55','56','57','58','59','61','62','63','64','65','66','67','68','69','91','92','93','94','95','96','97','98','99','141','142','143','144','145','146','147','148','149'],
            'DlEarfcn':['3300','3300','3300','3300','3300','3300','3300','3300','3300','1500','1500','1500','1500','1500','1500','1500','1500','1500','425','425','425','425','425','425','425','425','425','38752','38752','38752','38752','38752','38752','38752','38752','38752','3102','3102','3102','3102','3102','3102','3102','3102','3102','1329','1329','1329','1329','1329','1329','1329','1329','1329','38950','38950','38950','38950','38950','38950','38950','38950','38950','39550','39550','39550','39550','39550','39550','39550','39550','39550'],
            'layer':['1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3'],
            'sector':['A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I'
            ]})
        parameterValuePath='parameterValue/'
        parameterValuePath='DependencyFiles/HuaweiBaseLineParameterValue/LTE/TDD/'
        global nrFreq
        global tddFreqList
        global fddFreqList
        siteName=bodyDict['siteName']
        baseLineType=bodyDict['baseLineType']
        eNodeBLevel=bodyDict['eNodeBLevel']
        cellLevel=bodyDict['cellLevel']
        mimoType=bodyDict['mimoType']
        sectorIDList:list=bodyDict['sectorID']
        layerIDList:list=bodyDict['layerID']
        nrFreq=bodyDict['nrFreq']
        tddFreqList=bodyDict['tddFreq']
        fddFreqList=bodyDict['fddFreq']
        if 'CoverageType' in list(bodyDict.keys()):CoverageType=bodyDict['CoverageType']
        else:CoverageType='City'
        baseData_df:pd.DataFrame=baseData_df[(baseData_df['sector'].isin(sectorIDList))&(baseData_df['layer'].isin(layerIDList))]
        baseData_df['siteName']=siteName
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        returnCommand=''
        if cellLevel:
            status,command=cmTddEUTRANINTERNFREQ(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'EUTRANINTERNFREQ',baseData_df,baseLineType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOCOMMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOUTRANGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOGERANGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTRAFREQHOGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERFREQHOGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMLB',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddCELL(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELL',baseData_df,mimoType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMIMOPARACFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOSWITCH2',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLCSIRSPARACFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLBF',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLBFMIMOPARACFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLDRXPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'DRXPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLQCIPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLSEL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLRESEL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLHOPARACFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLULSCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'PUCCHCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandAddMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLRESELGERAN',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLDLSCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOSWITCH3',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CAMGTCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPUCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'VOLTEALGOCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'TATIMER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPCALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMRO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLUCIONPUSCHPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GLOBALPROCSWITCH')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'ENODEBALGOSWITCH')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmTddPCCFREQCFG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'PCCFREQCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddSCCFREQCFG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'SCCFREQCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddCAGROUPSCELLCFG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CAGROUPSCELLCFG',baseData_df,siteName)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOSWITCH4',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'ENODEBALGOSWITCH1')
            print(command)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GLOBALPROCSWITCH1')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOSWITCH5',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMLBHO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'SERVICEIFHOCFGGROUP')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'SERVICEIFDLEARFCNGRP')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CNOPERATORQCIPARA')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'NSADCMGMTCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddNRNFREQ(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'NRNFREQ',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddNRSCGFREQCONFIG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'NRSCGFREQCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddEUTRANINTERFREQNCELL(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'EUTRANINTERFREQNCELL',baseData_df,siteName)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddGERANUTRAN(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GERANNFREQGROUP',baseData_df,CoverageType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddGERANUTRAN(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GERANNFREQGROUPARFCN',baseData_df,CoverageType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmTddGERANUTRAN(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'UTRANNFREQ',baseData_df,CoverageType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=tddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLRESELUTRAN',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return('ResponceOK','{}.txt'.format(siteName.upper()))
    except:return('ValueError','ValueError')
# bodyDict={'siteName':'TH0116','eNodeBLevel':False,'cellLevel':True,'baseLineType':'TDD','sectorID':['A','B','C'],'layerID':['5L_F1','5L_F2','5L_F3'],'nrFreq':'650000','fddFreq':['3300','3102','1500','1329','425'],'tddFreq':['38752','38950','39550'],'mimoType':'8T8R'}
# cmHuaweiTddBaseLineCreate('ExportBaseLine',bodyDict,mongoDbDataBaseUrl)
# ************************************************* FDD *************************************************#
# FDD eNodeBLevel
def fddNodeLevelMod(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmX2(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
# FDD cellLevel
def cmEUTRANINTERNFREQ(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,baseLineType:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList))&((baseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))|(baseLineCommand_df['DlEarfcn'].isin(baseData_df['DlEarfcn'])))]
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList))&(baseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('MOD '),'Command']=baseLineCommand_df['Command'].str.replace('MOD ','ADD ')
        commandlistAdd=list(baseLineCommand_df['Command'].unique())
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('ADD '),'Command']=baseLineCommand_df['Command'].str.replace('ADD ','MOD ')
        commandlistmod=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlistAdd)
        command+='\n'
        command+='\n'.join(commandlistmod)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddPCCFREQCFG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList)&(baseLineCommand_df['DlEarfcn'].isin(baseData_df['DlEarfcn']))]
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[baseLineCommand_df['DlEarfcn'].isin(fddFreqList+tddFreqList)]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddSCCFREQCFG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[((baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['PccDlEarfcn'].isin(fddFreqList+tddFreqList)))|((baseLineCommand_df['SccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['SccDlEarfcn'].isin(fddFreqList+tddFreqList)))]
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['SccDlEarfcn'].isin(fddFreqList+tddFreqList))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddCAGROUPSCELLCFG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,siteName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df['SCellENODEBID']=siteName[-4:]
        baseLineCommand_df['Command']='ADD CAGROUPSCELLCFG:LocalCellId='+baseLineCommand_df['LocalCellId']+',SCellENODEBID=9'+baseLineCommand_df['SCellENODEBID']+',SCellLocalCELLID='+baseLineCommand_df['SCellLocalCELLID']+',SCellBlindCfgFlag='+baseLineCommand_df['SCellBlindCfgFlag']+',SCellPriority='+baseLineCommand_df['SCellPriority']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def fddCellLevelCommandMod(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddNRNFREQ(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df['Command']=baseLineCommand_df['Command'].str.replace('DLARFCN=650000','DLARFCN={}'.format(nrFreq))
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddNRSCGFREQCONFIG(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        # baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))&(baseLineCommand_df['PccDlEarfcn'].isin(fddFreqList+tddFreqList))]
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[(baseLineCommand_df['PccDlEarfcn'].isin(baseData_df['DlEarfcn']))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        command=''
        for i in range(0,len(baseLineCommand_df['Command'])):
            itemCommand:str=baseLineCommand_df.loc[i,'Command']
            itemCommand=itemCommand.replace('SCGDLARFCN=650000','SCGDLARFCN={}'.format(nrFreq))
            if not itemCommand.endswith(';'):itemCommand+=';'
            if command!='':command+='\n'+itemCommand
            else:command=itemCommand
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddEUTRANINTERFREQNCELL(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,siteName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df['ENODEBID']=siteName[-4:]
        baseLineCommand_df['Command']='MOD EUTRANINTERFREQNCELL:LOCALCELLID='+baseLineCommand_df['LocalCellId']+',MCC="432",MNC="11",ENODEBID=9'+baseLineCommand_df['ENODEBID']+',CELLID='+baseLineCommand_df['CELLID']+',OVERLAPIND=YES;'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddCELL(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,mimoType:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))&(fddBaseLineCommand_df['mimoType']==mimoType)]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str.startswith('ADD '),'Command']=baseLineCommand_df['Command'].str.replace('ADD ','MOD ')
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')
def cmFddGERANUTRAN(paraFilePath:str,mongoDbDataBaseUrl:str,dbName:str,moName:str,baseData_df:pd.DataFrame,CoverageType:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        fddBaseLineCommand_df=pd.read_csv('{}/{}_{}.csv'.format(paraFilePath,moName,CoverageType),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=fddBaseLineCommand_df[(fddBaseLineCommand_df['LocalCellId'].isin(baseData_df['LocalCellId']))]
        baseLineCommand_df.reset_index(inplace=True,drop=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        commandlist=list(baseLineCommand_df['Command'].unique())
        command+='\n'.join(commandlist)
        return('ResponceOK',command)
    except:return('ValueError','')

@offload
def cmHuaweiFddBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'LocalCellId':['1','2','3','4','5','6','7','8','9','11','12','13','14','15','16','17','18','19','21','22','23','24','25','26','27','28','29','41','42','43','44','45','46','47','48','49','51','52','53','54','55','56','57','58','59','61','62','63','64','65','66','67','68','69','91','92','93','94','95','96','97','98','99','141','142','143','144','145','146','147','148','149'],
            'DlEarfcn':['3300','3300','3300','3300','3300','3300','3300','3300','3300','1500','1500','1500','1500','1500','1500','1500','1500','1500','425','425','425','425','425','425','425','425','425','38752','38752','38752','38752','38752','38752','38752','38752','38752','3102','3102','3102','3102','3102','3102','3102','3102','3102','1329','1329','1329','1329','1329','1329','1329','1329','1329','38950','38950','38950','38950','38950','38950','38950','38950','38950','39550','39550','39550','39550','39550','39550','39550','39550','39550'],
            'layer':['1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','1L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','2L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','3L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','5L_F1','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','1L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','2L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F2','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3','5L_F3'],
            'sector':['A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I','A','B','C','D','E','F','G','H','I'
            ]})
        parameterValuePath='DependencyFiles/HuaweiBaseLineParameterValue/LTE/FDD/'
        global nrFreq
        global tddFreqList
        global fddFreqList
        siteName=bodyDict['siteName']
        baseLineType=bodyDict['baseLineType']
        eNodeBLevel=bodyDict['eNodeBLevel']
        cellLevel=bodyDict['cellLevel']
        mimoType=bodyDict['mimoType']
        sectorIDList:list=bodyDict['sectorID']
        layerIDList:list=bodyDict['layerID']
        nrFreq=bodyDict['nrFreq']
        tddFreqList=bodyDict['tddFreq']
        fddFreqList=bodyDict['fddFreq']
        if 'CoverageType' in list(bodyDict.keys()):CoverageType=bodyDict['CoverageType']
        else:CoverageType='City'
        baseData_df:pd.DataFrame=baseData_df[(baseData_df['sector'].isin(sectorIDList))&(baseData_df['layer'].isin(layerIDList))]
        baseData_df['siteName']=siteName
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        returnCommand=''
        # huaweiCELLMODictList=list(myclient[huaweiDBName]['LTE_CELL'].find({'siteName':siteName},{'_id':False,'siteName':True,'LocalCellId':True,'DlEarfcn':True}))
        # huaweiCELLMO_df=pd.DataFrame(huaweiCELLMODictList)
        if cellLevel:
            status,command=cmEUTRANINTERNFREQ(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'EUTRANINTERNFREQ',baseData_df,baseLineType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GLOBALPROCSWITCH')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CSFALLBACKPOLICYCFG')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CSFALLBACKBLINDHOCFG')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'RRCCONNSTATETIMER')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'ANR')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'ENODEBALGOSWITCH')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'SRBRLCPDCPCFG')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'HOMEASCOMM')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmX2(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'X2')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLALGOEXTSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMLB',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMIMOPARACFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATPOLICYCFGGROUP')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'PDCPROHCPARA')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'RLCPDCPPARAGROUP')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'QCIPARA')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLSEL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLRESEL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddCELL(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELL',baseData_df,mimoType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOCOMM')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOCOMMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOUTRANGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERRATHOGERANGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=fddNodeLevelMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTRARATHOCOMM')
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTRAFREQHOGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'INTERFREQHOGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLDRXPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'DRXPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLQCIPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLHOPARACFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLULSCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'PUCCHCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLRESELGERAN',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLDLSCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CAMGTCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPUCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'VOLTEALGOCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'TATIMER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMIMOPARACFG1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPDCCHALGO1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLPCALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'PUSCHCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLTTIBUNDLINGALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLMRO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLUCIONPUSCHPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddPCCFREQCFG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'PCCFREQCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddSCCFREQCFG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'SCCFREQCFG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddCAGROUPSCELLCFG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CAGROUPSCELLCFG',baseData_df,siteName)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'NSADCMGMTCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddNRNFREQ(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'NRNFREQ',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddNRSCGFREQCONFIG(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'NRSCGFREQCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddEUTRANINTERFREQNCELL(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'EUTRANINTERFREQNCELL',baseData_df,siteName)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddGERANUTRAN(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GERANNFREQGROUP',baseData_df,CoverageType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddGERANUTRAN(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'GERANNFREQGROUPARFCN',baseData_df,CoverageType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmFddGERANUTRAN(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'UTRANNFREQ',baseData_df,CoverageType)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'UECOOPERATIONPARA',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=fddCellLevelCommandMod(parameterValuePath,mongoDbDataBaseUrl,huaweiDBName,'CELLRESELUTRAN',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return('ResponceOK','{}.txt'.format(siteName.upper()))
    except:return('ValueError','ValueError')
# bodyDict={'siteName':'TH0006','eNodeBLevel':True,'cellLevel':True,'sectorID':['A','B','C','D'],'layerID':['1L_F1','2L_F1']}
# bodyDict={'siteName':'TH0116','eNodeBLevel':True,'cellLevel':True,'sectorID':['A','B','C','D'],'layerID':['1L_F1','2L_F1']}
# bodyDict={'siteName':'TH0529','eNodeBLevel':True,'cellLevel':True,'baseLineType':'FDD','sectorID':['A','B','C'],'layerID':['1L_F1','1L_F2','2L_F1','2L_F2','3L_F1','5L_F1','5L_F2','5L_F3']}
# cmHuaweiFddBaseLineCreate('folderAddress',bodyDict,mongoDbDataBaseUrl)

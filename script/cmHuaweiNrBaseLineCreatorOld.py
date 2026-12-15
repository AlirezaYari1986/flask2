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
        if huaweiLteCellMO_df.empty:return(404,{})
        huaweiLteCellMO_df.fillna('',inplace=True)
        huaweiLteCellMO_df=huaweiLteCellMO_df[(huaweiLteCellMO_df['siteName']!='')&(huaweiLteCellMO_df['siteName'].str.len()==6)&(huaweiLteCellMO_df['CellName']!='')&(huaweiLteCellMO_df['PhyCellId']!='')].copy()
        huaweiLteCellMO_df=huaweiLteCellMO_df.drop_duplicates()
        huaweiLteCellMO_df.reset_index(inplace=True,drop=True)
        huaweiLteCellMO_df['sectorName']=huaweiLteCellMO_df['CellName'].str[0:2]+huaweiLteCellMO_df['CellName'].str[4:9]
        huaweiLteCellMO_df['sectorID']=huaweiLteCellMO_df['sectorName'].str[-1]
        huaweiLteCellMO_df=huaweiLteCellMO_df.loc[huaweiLteCellMO_df['sectorName'].isin(sectorNameList),['sectorID','PhyCellId']].copy()
        huaweiLteCellMO_df=huaweiLteCellMO_df.drop_duplicates()
        huaweiLteCellMO_df.reset_index(inplace=True,drop=True)
        return(200,huaweiLteCellMO_df.to_dict('records'))
    except:return(500,serverErrorMsg)
# print(cmHuaweiNrBaseLinePCIData({'siteName':'th0006','sectorID':['A','B','C','D']}))
def cmHuaweiNrBaseLineTacData(bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteName=bodyDict.get('siteName','').upper()
        huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport(mongoDbDataBaseUrl)
        huaweiLteCnOperatorTaMODictList=list(myclient[huaweiDBName]['LTE_CNOPERATORTA'].find({},{'_id':False,'siteName':True,'Tac':True}))
        if len(huaweiLteCnOperatorTaMODictList):huaweiLteCnOperatorTaMO_df=pd.DataFrame(huaweiLteCnOperatorTaMODictList)
        else:huaweiLteCnOperatorTaMO_df=pd.DataFrame(columns=['siteName','Tac'])
        if huaweiLteCnOperatorTaMO_df.empty:return(404,{})
        huaweiLteCnOperatorTaMO_df.fillna('',inplace=True)
        huaweiLteCnOperatorTaMO_df=huaweiLteCnOperatorTaMO_df[(huaweiLteCnOperatorTaMO_df['siteName']!='')].copy()
        huaweiLteCnOperatorTaMO_df=huaweiLteCnOperatorTaMO_df.drop_duplicates()
        huaweiLteCnOperatorTaMO_df.reset_index(inplace=True,drop=True)
        huaweiLteCnOperatorTaMO_df=huaweiLteCnOperatorTaMO_df[huaweiLteCnOperatorTaMO_df['siteName']==siteName].copy()
        huaweiLteCnOperatorTaMO_df=huaweiLteCnOperatorTaMO_df.drop_duplicates()
        huaweiLteCnOperatorTaMO_df.reset_index(inplace=True,drop=True)
        return(200,huaweiLteCnOperatorTaMO_df.to_dict('records'))
    except:return(500,serverErrorMsg)
# print(cmHuaweiNrBaseLineTacData({'siteName':'th0006','sectorID':['A','B','C','D']}))
def cmHuaweiNRDUCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[((baseLineCommand_df['NRDUCELLID'].isin(baseData_df['NRDUCELLID']))&(baseLineCommand_df['FrequencyBand']==FrequencyBand))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiNSADCMGMTCONFIG(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiNodeLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiCellLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def cmHuaweiNRNFREQ(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def cmHuaweiNRSCGFREQCONFIG(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def cmHuaweiNREXTERNALCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        command=''
        baseLineCommand_df=baseData_df.copy()
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df['Command']='ADD NREXTERNALCELL:MCC="432",MNC="11",GNODEBID=121'+baseLineCommand_df['siteName'].str[2:]+',CELLID='+baseLineCommand_df['NRDUCELLID']+f',DLARFCN={SsbFreqPos},ULARFCNCONFIGIND=NOT_CFG,PHYCELLID='+baseLineCommand_df['PhyCellId']+f',TAC={tacID},FREQUENCYBAND={FrequencyBand};'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiNRNRELATIONSHIP(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
        baseLineCommand_df['Command']='ADD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommand_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommand_df['gnbID']+',CELLID='+baseLineCommand_df['NRDUCELLID']+';'
        baseLineCommand_df.loc[baseLineCommand_df['LOCALCELLID'].str[-1]==baseLineCommand_df['NRDUCELLID'].str[-1],'Command']='ADD NRNRELATIONSHIP:LOCALCELLID='+baseLineCommand_df['LOCALCELLID']+',MCC="432",MNC="11",GNODEBID='+baseLineCommand_df['gnbID']+',CELLID='+baseLineCommand_df['NRDUCELLID']+',BlindConfigIndicator=TRUE;'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiNRCELLRELATION(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def cmHuaweiNRDUCELLTRPBEAM(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def cmHuaweiBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseData_df=pd.DataFrame({
            'NRDUCELLID':['501','502','503','504','601','602','603','604','511','512','513','514','611','612','613','614'],
            'sectorID':['A','B','C','D','A','B','C','D','A','B','C','D','A','B','C','D'],
            'layerID':['1N_F1','1N_F1','1N_F1','1N_F1','1N_F2','1N_F2','1N_F2','1N_F2','2N_F1','2N_F1','2N_F1','2N_F1','2N_F2','2N_F2','2N_F2','2N_F2']
            })
        parameterValuePath='DependencyFiles/HuaweiBaseLineParameterValue/NR/Huawei/'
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
            status,command=cmHuaweiNRDUCELL(parameterValuePath,'NRDUCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNSADCMGMTCONFIG(parameterValuePath,'NSADCMGMTCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GLOBALPROCSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'ENODEBALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'ENODEBALGOEXTSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GNBX2SONCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GNODEBPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'NSADCALGOPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GNBMOBILITYCOMMPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLPDSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLULMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLDLMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLPDCCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLPUSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLULAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLPUSCH1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLULRANK',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLSRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNRNFREQ(parameterValuePath,'NRNFREQ',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNRSCGFREQCONFIG(parameterValuePath,'NRSCGFREQCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNREXTERNALCELL(parameterValuePath,'NREXTERNALCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNRNRELATIONSHIP(parameterValuePath,'NRNRELATIONSHIP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNRCELLRELATION(parameterValuePath,'NRCELLRELATION',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRCELLNSADCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLSRSMEAS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH2',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiNodeLevel(parameterValuePath,'RLCPDCPPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GNBPDCPPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'  
        if cellLevel:
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiCellLevel(parameterValuePath,'NRDUCELLUEPWRSAVING',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GNBDUDRXPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiNodeLevel(parameterValuePath,'GNBDRXPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'  
        if cellLevel:
            status,command=cmHuaweiNRDUCELLTRPBEAM(parameterValuePath,'NRDUCELLTRPBEAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return(200,'{}.txt'.format(siteName.upper()))
    except:return(500,serverErrorMsg)
# bodyDict={'siteName':'TH0006','eNodeBLevel':True,'cellLevel':True,'sectorData':[{'sectorID':'A','layerID':['1N_F1','1N_F2'],'PhyCellId':'261'},{'sectorID':'B','layerID':['1N_F1','2N_F1'],'PhyCellId':'262'},{'sectorID':'C','layerID':['1N_F1'],'PhyCellId':'263'}]}
# bodyDict={'siteName':'TH0116','eNodeBLevel':True,'cellLevel':True,'sectorID':['A','B','C','D'],'layerID':['1L_F1','2L_F1']}
# bodyDict={'siteName':'TH0529','eNodeBLevel':True,'cellLevel':True,'baseLineType':'FDD','sectorID':['A','B','C'],'layerID':['1L_F1','1L_F2','2L_F1','2L_F2','3L_F1','5L_F1','5L_F2','5L_F3']}
# print(cmHuaweiBaseLineCreate('',bodyDict,mongoDbDataBaseUrl))
# ************************************************************************************************************************************
# ************************************************************************************************************************************
def cmHuaweiOverLayerNRDUCELL(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df:pd.DataFrame=baseLineCommand_df[((baseLineCommand_df['NRDUCELLID'].isin(baseData_df['NRDUCELLID']))&(baseLineCommand_df['FrequencyBand']==FrequencyBand))]
        baseLineCommand_df.reset_index(drop=True,inplace=True)
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayerNodeLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineCommand_df=pd.read_csv('{}/{}.csv'.format(paraFilePath,moName),dtype=str)
        command=''
        baseLineCommand_df.loc[baseLineCommand_df['Command'].str[-1]!=';','Command']=baseLineCommand_df['Command']+';'
        command+='\n'.join(baseLineCommand_df['Command'].unique().tolist())
        return('ResponceOK',command)
    except:return('ValueError','')
def cmHuaweiOverLayerCellLevel(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
def cmHuaweiOverLayerNRCELLRELATION(paraFilePath:str,moName:str,baseData_df:pd.DataFrame,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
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
        parameterValuePath='DependencyFiles/HuaweiBaseLineParameterValue/NR/OverLayer8T8R/'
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
            status,command=cmHuaweiOverLayerNRDUCELL(parameterValuePath,'NRDUCELL',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'GLOBALPROCSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'ENODEBALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'GNBX2SONCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'GNODEBPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'GNBMOBILITYCOMMPARAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPDSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLULMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLDLMIMO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPDCCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPUSCH',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLULAMC',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPUSCH1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLULRANK',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLSRS',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNRCELLRELATION(parameterValuePath,'NRCELLRELATION',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRCELLNSADCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'NRDUCELLCOVERAGE',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLTRP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH2',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPDSCH1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLDLMIMO1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPUSCH2',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'NRDUCELLTRP2',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'NRDUCELLTRPBEAM',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPDCCHALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPDCCH1',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLPUSCH3',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLALGOSWITCH4',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRDUCELLULPCCONFIG',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'RLCPDCPPARAGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'GNBPDCPPARAMGROUP',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if cellLevel:
            status,command=cmHuaweiOverLayerCellLevel(parameterValuePath,'NRCELLQCIBEARER',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        if eNodeBLevel:
            status,command=cmHuaweiOverLayerNodeLevel(parameterValuePath,'GNODEBALGO',baseData_df)
            if (status=='ResponceOK')&(command!=''):returnCommand+=command+'\n//\n'
        with open('{}/{}.txt'.format(folderAddress,siteName),'w',encoding='utf-8') as file:file.write(returnCommand)
        return(200,'{}.txt'.format(siteName.upper()))
    except:return(500,serverErrorMsg)

def cmHuaweiOverLayerBaseLineCreate(folderAddress:str,bodyDict:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        mimoType=bodyDict.get('mimoType','')
        if mimoType=='8T8R':return(cmHuaweiOverLayer8T8RBaseLineCreate(folderAddress,bodyDict))
        return(200,'txt')
    # except:return(500,serverErrorMsg)
bodyDict={'siteName':'TH0006','eNodeBLevel':True,'cellLevel':True,'mimoType':'8T8R','sectorData':[{'sectorID':'A','layerID':['1N_F1','1N_F2'],'PhyCellId':'261'},{'sectorID':'B','layerID':['1N_F1','2N_F1'],'PhyCellId':'262'},{'sectorID':'C','layerID':['1N_F1'],'PhyCellId':'263'}]}
# bodyDict={'siteName':'TH0116','eNodeBLevel':True,'cellLevel':True,'sectorID':['A','B','C','D'],'layerID':['1L_F1','2L_F1']}
# bodyDict={'siteName':'TH0529','eNodeBLevel':True,'cellLevel':True,'baseLineType':'FDD','sectorID':['A','B','C'],'layerID':['1L_F1','1L_F2','2L_F1','2L_F2','3L_F1','5L_F1','5L_F2','5L_F3']}
print(cmHuaweiOverLayerBaseLineCreate('',bodyDict,mongoDbDataBaseUrl))
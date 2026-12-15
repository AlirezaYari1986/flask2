from app.utils.workers import offload
import warnings,pymongo,os,time,zipfile,json,shutil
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
# print(dumpDBNameExport('mongodb://localhost:27017/'))
def arasDbRead(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        collectionNameList=myclient['ArasData'].list_collection_names()
        arasDate,arasCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('{}ArasData_20'.format(provinceName.title())):
                if arasDate=='':
                    try:arasDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>arasDate:arasDate=int(str(item)[-8:])
                    except:continue
        print('Aras Date(EricssonUmtsMasterDB) => ',arasDate)
        arasCollectionName='{}ArasData_{}'.format(provinceName.title(),arasDate)
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        arasSectorAData_df:pd.DataFrame=arasData_df[['node_code','latitude','longitude','county','gsm_cell_type','no_of_cella_antenna','cella_first_antenna_height','cella_first_antenna_azimuth','cella_first_mechanical_tilt']].copy()
        arasSectorAData_df['SectorName']=arasSectorAData_df['node_code']+'A'
        arasSectorAData_df['latitude']=arasSectorAData_df['latitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorAData_df['longitude']=arasSectorAData_df['longitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorAData_df['no_of_antenna']=arasSectorAData_df['no_of_cella_antenna'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorAData_df['first_antenna_height']=arasSectorAData_df['cella_first_antenna_height'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorAData_df['first_antenna_azimuth']=arasSectorAData_df['cella_first_antenna_azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorAData_df['first_mechanical_tilt']=arasSectorAData_df['cella_first_mechanical_tilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorAData_df=arasSectorAData_df[['SectorName','latitude','longitude','county','gsm_cell_type','no_of_antenna','first_antenna_height','first_antenna_azimuth','first_mechanical_tilt']].copy()
        arasSectorAData_df=arasSectorAData_df[(arasSectorAData_df['no_of_antenna']!='')|(arasSectorAData_df['first_antenna_height']!='')|(arasSectorAData_df['first_antenna_azimuth']!='')|(arasSectorAData_df['first_mechanical_tilt']!='')].copy()
        arasSectorAData_df=arasSectorAData_df.drop_duplicates()
        arasSectorAData_df.reset_index(inplace=True,drop=True)
        arasSectorBData_df:pd.DataFrame=arasData_df[['node_code','latitude','longitude','county','gsm_cell_type','no_of_cellb_antenna','cellb_first_antenna_height','cellb_first_antenna_azimuth','cellb_first_mechanical_tilt']].copy()
        arasSectorBData_df['SectorName']=arasSectorBData_df['node_code']+'B'
        arasSectorBData_df['latitude']=arasSectorBData_df['latitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorBData_df['longitude']=arasSectorBData_df['longitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorBData_df['no_of_antenna']=arasSectorBData_df['no_of_cellb_antenna'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorBData_df['first_antenna_height']=arasSectorBData_df['cellb_first_antenna_height'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorBData_df['first_antenna_azimuth']=arasSectorBData_df['cellb_first_antenna_azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorBData_df['first_mechanical_tilt']=arasSectorBData_df['cellb_first_mechanical_tilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorBData_df=arasSectorBData_df[['SectorName','latitude','longitude','county','gsm_cell_type','no_of_antenna','first_antenna_height','first_antenna_azimuth','first_mechanical_tilt']].copy()
        arasSectorBData_df=arasSectorBData_df[(arasSectorBData_df['no_of_antenna']!='')|(arasSectorBData_df['first_antenna_height']!='')|(arasSectorBData_df['first_antenna_azimuth']!='')|(arasSectorBData_df['first_mechanical_tilt']!='')].copy()
        arasSectorBData_df=arasSectorBData_df.drop_duplicates()
        arasSectorBData_df.reset_index(inplace=True,drop=True)
        arasSectorCData_df:pd.DataFrame=arasData_df[['node_code','latitude','longitude','county','gsm_cell_type','no_of_cellc_antenna','cellc_first_antenna_height','cellc_first_antenna_azimuth','cellc_first_mechanical_tilt']].copy()
        arasSectorCData_df['SectorName']=arasSectorCData_df['node_code']+'C'
        arasSectorCData_df['latitude']=arasSectorCData_df['latitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorCData_df['longitude']=arasSectorCData_df['longitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorCData_df['no_of_antenna']=arasSectorCData_df['no_of_cellc_antenna'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorCData_df['first_antenna_height']=arasSectorCData_df['cellc_first_antenna_height'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorCData_df['first_antenna_azimuth']=arasSectorCData_df['cellc_first_antenna_azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorCData_df['first_mechanical_tilt']=arasSectorCData_df['cellc_first_mechanical_tilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorCData_df=arasSectorCData_df[['SectorName','latitude','longitude','county','gsm_cell_type','no_of_antenna','first_antenna_height','first_antenna_azimuth','first_mechanical_tilt']].copy()
        arasSectorCData_df=arasSectorCData_df[(arasSectorCData_df['no_of_antenna']!='')|(arasSectorCData_df['first_antenna_height']!='')|(arasSectorCData_df['first_antenna_azimuth']!='')|(arasSectorCData_df['first_mechanical_tilt']!='')].copy()
        arasSectorCData_df=arasSectorCData_df.drop_duplicates()
        arasSectorCData_df.reset_index(inplace=True,drop=True)
        arasSectorDData_df:pd.DataFrame=arasData_df[['node_code','latitude','longitude','county','gsm_cell_type','no_of_celld_antenna','celld_first_antenna_height','celld_first_antenna_azimuth','celld_first_mechanical_tilt']].copy()
        arasSectorDData_df['SectorName']=arasSectorDData_df['node_code']+'D'
        arasSectorDData_df['latitude']=arasSectorDData_df['latitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorDData_df['longitude']=arasSectorDData_df['longitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorDData_df['no_of_antenna']=arasSectorDData_df['no_of_celld_antenna'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorDData_df['first_antenna_height']=arasSectorDData_df['celld_first_antenna_height'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorDData_df['first_antenna_azimuth']=arasSectorDData_df['celld_first_antenna_azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorDData_df['first_mechanical_tilt']=arasSectorDData_df['celld_first_mechanical_tilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorDData_df=arasSectorDData_df[['SectorName','latitude','longitude','county','gsm_cell_type','no_of_antenna','first_antenna_height','first_antenna_azimuth','first_mechanical_tilt']].copy()
        arasSectorDData_df=arasSectorDData_df[(arasSectorDData_df['no_of_antenna']!='')|(arasSectorDData_df['first_antenna_height']!='')|(arasSectorDData_df['first_antenna_azimuth']!='')|(arasSectorDData_df['first_mechanical_tilt']!='')].copy()
        arasSectorDData_df=arasSectorDData_df.drop_duplicates()
        arasSectorDData_df.reset_index(inplace=True,drop=True)
        arasSectorEData_df:pd.DataFrame=arasData_df[['node_code','latitude','longitude','county','gsm_cell_type','no_of_celle_antenna','celle_first_antenna_height','celle_first_antenna_azimuth','celle_first_mechanical_tilt']].copy()
        arasSectorEData_df['SectorName']=arasSectorEData_df['node_code']+'E'
        arasSectorEData_df['latitude']=arasSectorEData_df['latitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorEData_df['longitude']=arasSectorEData_df['longitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorEData_df['no_of_antenna']=arasSectorEData_df['no_of_celle_antenna'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorEData_df['first_antenna_height']=arasSectorEData_df['celle_first_antenna_height'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorEData_df['first_antenna_azimuth']=arasSectorEData_df['celle_first_antenna_azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorEData_df['first_mechanical_tilt']=arasSectorEData_df['celle_first_mechanical_tilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorEData_df=arasSectorEData_df[['SectorName','latitude','longitude','county','gsm_cell_type','no_of_antenna','first_antenna_height','first_antenna_azimuth','first_mechanical_tilt']].copy()
        arasSectorEData_df=arasSectorEData_df[(arasSectorEData_df['no_of_antenna']!='')|(arasSectorEData_df['first_antenna_height']!='')|(arasSectorEData_df['first_antenna_azimuth']!='')|(arasSectorEData_df['first_mechanical_tilt']!='')].copy()
        arasSectorEData_df=arasSectorEData_df.drop_duplicates()
        arasSectorEData_df.reset_index(inplace=True,drop=True)
        arasSectorFData_df:pd.DataFrame=arasData_df[['node_code','latitude','longitude','county','gsm_cell_type','no_of_cellf_antenna','cellf_first_antenna_height','cellf_first_antenna_azimuth','cellf_first_mechanical_tilt']].copy()
        arasSectorFData_df['SectorName']=arasSectorFData_df['node_code']+'F'
        arasSectorFData_df['latitude']=arasSectorFData_df['latitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorFData_df['longitude']=arasSectorFData_df['longitude'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorFData_df['no_of_antenna']=arasSectorFData_df['no_of_cellf_antenna'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorFData_df['first_antenna_height']=arasSectorFData_df['cellf_first_antenna_height'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorFData_df['first_antenna_azimuth']=arasSectorFData_df['cellf_first_antenna_azimuth'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorFData_df['first_mechanical_tilt']=arasSectorFData_df['cellf_first_mechanical_tilt'].apply(lambda x:(str(int(float(x))) if isInt(x) else str(float(x))) if isDecimal(x) else x)
        arasSectorFData_df=arasSectorFData_df[['SectorName','latitude','longitude','county','gsm_cell_type','no_of_antenna','first_antenna_height','first_antenna_azimuth','first_mechanical_tilt']].copy()
        arasSectorFData_df=arasSectorFData_df[(arasSectorFData_df['no_of_antenna']!='')|(arasSectorFData_df['first_antenna_height']!='')|(arasSectorFData_df['first_antenna_azimuth']!='')|(arasSectorFData_df['first_mechanical_tilt']!='')].copy()
        arasSectorFData_df=arasSectorFData_df.drop_duplicates()
        arasSectorFData_df.reset_index(inplace=True,drop=True)
        arasSectorData_df=pd.concat([arasSectorAData_df,arasSectorBData_df,arasSectorCData_df,arasSectorDData_df,arasSectorEData_df,arasSectorFData_df],axis=0)
        arasSectorData_df.sort_values('SectorName',inplace=True)
        arasSectorData_df=arasSectorData_df.drop_duplicates()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        return(arasSectorData_df,arasDate)
    except:return(pd.DataFrame(),'')
# arasReadRes=arasDbRead('Export','mongodb://localhost:27017/','tehran','requestID')
# print(arasReadRes)

@offload
def PlanningIBSDumpTemplatePrepareData(folderAddress:str,mongoDbDataBaseUrl:str,reqBody:dict,provinceName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteNameList=[str(item).upper() for item in reqBody['SiteName']]
        provinceKey=provinceKeyExport(reqBody['provinceName'])
        csvFileAddress='{}/Tehran_indoor_Report({}).csv'.format(folderAddress,datetime.now().strftime('%Y%m%d'))
        collectionNameList=myclient['ArasData'].list_collection_names()
        arasDate,arasCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('{}ArasData_20'.format(provinceName.title())):
                if arasDate=='':
                    try:arasDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>arasDate:arasDate=int(str(item)[-8:])
                    except:continue
        arasCollectionName='{}ArasData_{}'.format(provinceName.title(),arasDate)
        # arasCollectionName='TehranArasData_20251222'
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({'gsm_cell_type':'Pico'},{'_id':False,'node_code':True})))
        picoSiteList=list(arasData_df['node_code'].unique())
        collectionNameList=myclient['TH_MasterDB'].list_collection_names()
        # 5G Data
        ericssonNrDate,ericssonNrCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonNrMasterDB'):
                if ericssonNrDate=='':
                    try:ericssonNrDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonNrDate:ericssonNrDate=int(str(item)[-8:])
                    except:continue
        ericssonNrCollectionName='EricssonNrMasterDB-{}'.format(ericssonNrDate)
        ericssonNrMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonNrCollectionName].find({'SiteName':{"$in":picoSiteList}},{'_id':False,'DumpLastUpdate':True,'SiteName':True,'SectorName':True,'CellName':True,'cellLocalId':True,'RNC':True,'nRTAC':True,'nRPCI':True,'arfcnDL':True,'bSChannelBwDL':True,'rachRootSequence':True}))) 
        if not ericssonNrMasterData_df.empty:
            ericssonNrMasterData_df.fillna('',inplace=True)
            ericssonNrMasterData_df=ericssonNrMasterData_df[(ericssonNrMasterData_df['CellName'].str.startswith('TH'))&(ericssonNrMasterData_df['CellName'].str[4].isin(['5']))].copy()
            ericssonNrMasterData_df=ericssonNrMasterData_df.drop_duplicates()
            ericssonNrMasterData_df.reset_index(inplace=True,drop=True)
        if not ericssonNrMasterData_df.empty:
            ericssonNrMasterData_df['Tech']='5G_3500'
            ericssonNrMasterData_df['Vendor']='Ericsson'
            # ericssonNrMasterData_df.loc[ericssonNrMasterData_df['CellName'].str.endswith('2'),'Tech']='5G_3500-F2'
            ericssonNrMasterData_df['bSChannelBwDL']=ericssonNrMasterData_df['bSChannelBwDL']+' MHz'
            # ericssonNrMasterData_df.loc[ericssonNrMasterData_df['dlChannelBandwidth']=='5000','dlChannelBandwidth']='5 MHz'
            ericssonNrMasterData_df.rename(columns={'SiteName':'Site','SectorName':'Transmitter','CellName':'CELL','cellLocalId':'CI','nRTAC':'LAC','nRPCI':'PCI/SC/BCCH','arfcnDL':'Freq','bSChannelBwDL':'BW','rachRootSequence':'PRACH','RNC':'BSC/RNC'},inplace=True)
            ericssonNrMasterData_df=ericssonNrMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            ericssonNrMasterData_df=ericssonNrMasterData_df.drop_duplicates()
            ericssonNrMasterData_df.reset_index(inplace=True,drop=True)
        else:ericssonNrMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor'])
        huaweiNrDate,huaweiNrCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiNrMasterDB'):
                if huaweiNrDate=='':
                    try:huaweiNrDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiNrDate:huaweiNrDate=int(str(item)[-8:])
                    except:continue
        huaweiNrCollectionName='HuaweiNrMasterDB-{}'.format(huaweiNrDate)
        huaweiNrMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiNrCollectionName].find({'siteName':{"$in":picoSiteList}},{'_id':False,'DumpLastUpdate':True,'siteName':True,'SectorName':True,'CellName':True,'RNC':True,'Tac':True,'NrDuCellId':True,'PhysicalCellId':True,'DlNarfcn':True,'DlBandwidth':True,'LogicalRootSequenceIndex':True}))) 
        if not huaweiNrMasterData_df.empty:
            huaweiNrMasterData_df.fillna('',inplace=True)
            huaweiNrMasterData_df=huaweiNrMasterData_df[(huaweiNrMasterData_df['CellName'].str.startswith('TH'))&(huaweiNrMasterData_df['CellName'].str[4].isin(['5']))].copy()
            huaweiNrMasterData_df=huaweiNrMasterData_df.drop_duplicates()
            huaweiNrMasterData_df.reset_index(inplace=True,drop=True)
        if not huaweiNrMasterData_df.empty:
            huaweiNrMasterData_df['Tech']='5G_3500'
            huaweiNrMasterData_df['Vendor']='Huawei'
            huaweiNrMasterData_df.loc[huaweiNrMasterData_df['CellName'].str[2]=='2','Tech']='5G_N40'
            huaweiNrMasterData_df.rename(columns={'siteName':'Site','SectorName':'Transmitter','CellName':'CELL','NrDuCellId':'CI','Tac':'LAC','PhysicalCellId':'PCI/SC/BCCH','DlNarfcn':'Freq','DlBandwidth':'BW','LogicalRootSequenceIndex':'PRACH','RNC':'BSC/RNC'},inplace=True)
            huaweiNrMasterData_df=huaweiNrMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            huaweiNrMasterData_df=huaweiNrMasterData_df.drop_duplicates()
            huaweiNrMasterData_df.reset_index(inplace=True,drop=True)
        else:huaweiNrMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor'])
        # 4G Data
        ericssonLteDate,ericssonLteCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonLteMasterDB'):
                if ericssonLteDate=='':
                    try:ericssonLteDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonLteDate:ericssonLteDate=int(str(item)[-8:])
                    except:continue
        ericssonLteCollectionName='EricssonLteMasterDB-{}'.format(ericssonLteDate)
        ericssonLteMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonLteCollectionName].find({'SiteName':{"$in":picoSiteList}},{'_id':False,'DumpLastUpdate':True,'SiteName':True,'SectorName':True,'CellName':True,'cellId':True,'RNC':True,'tac':True,'PCI':True,'earfcndl':True,'Layer':True,'dlChannelBandwidth':True,'rachRootSequence':True}))) 
        if not ericssonLteMasterData_df.empty:
            ericssonLteMasterData_df.fillna('',inplace=True)
            ericssonLteMasterData_df=ericssonLteMasterData_df[(ericssonLteMasterData_df['CellName'].str.startswith('TH'))&(ericssonLteMasterData_df['CellName'].str[4].isin(['5']))].copy()
            ericssonLteMasterData_df=ericssonLteMasterData_df.drop_duplicates()
            ericssonLteMasterData_df.reset_index(inplace=True,drop=True)
        if not ericssonLteMasterData_df.empty:
            ericssonLteMasterData_df['Vendor']='Ericsson'
            ericssonLteMasterData_df['Tech']='4G_'+ericssonLteMasterData_df['Layer']
            ericssonLteMasterData_df.loc[ericssonLteMasterData_df['dlChannelBandwidth']=='5000','dlChannelBandwidth']='5 MHz'
            ericssonLteMasterData_df.loc[ericssonLteMasterData_df['dlChannelBandwidth']=='10000','dlChannelBandwidth']='10 MHz'
            ericssonLteMasterData_df.loc[ericssonLteMasterData_df['dlChannelBandwidth']=='15000','dlChannelBandwidth']='15 MHz'
            ericssonLteMasterData_df.loc[ericssonLteMasterData_df['dlChannelBandwidth']=='20000','dlChannelBandwidth']='20 MHz'
            ericssonLteMasterData_df.rename(columns={'SiteName':'Site','SectorName':'Transmitter','CellName':'CELL','cellId':'CI','tac':'LAC','PCI':'PCI/SC/BCCH','earfcndl':'Freq','dlChannelBandwidth':'BW','rachRootSequence':'PRACH','RNC':'BSC/RNC'},inplace=True)
            ericssonLteMasterData_df=ericssonLteMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            ericssonLteMasterData_df=ericssonLteMasterData_df.drop_duplicates()
            ericssonLteMasterData_df.reset_index(inplace=True,drop=True)
        else:ericssonLteMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor'])
        huaweiLteDate,huaweiLteCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiLteMasterDB'):
                if huaweiLteDate=='':
                    try:huaweiLteDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiLteDate:huaweiLteDate=int(str(item)[-8:])
                    except:continue
        huaweiLteCollectionName='HuaweiLteMasterDB-{}'.format(huaweiLteDate)
        huaweiLteMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiLteCollectionName].find({'siteName':{"$in":picoSiteList}},{'_id':False,'DumpLastUpdate':True,'siteName':True,'SectorName':True,'CellName':True,'RNC':True,'Tac':True,'LocalCellId':True,'PhyCellId':True,'DlEarfcn':True,'Layer':True,'DlBandWidth':True,'RootSequenceIdx':True}))) 
        if not huaweiLteMasterData_df.empty:
            huaweiLteMasterData_df.fillna('',inplace=True)
            huaweiLteMasterData_df=huaweiLteMasterData_df[(huaweiLteMasterData_df['CellName'].str.startswith('TH'))&(huaweiLteMasterData_df['CellName'].str[4].isin(['5']))].copy()
            huaweiLteMasterData_df=huaweiLteMasterData_df.drop_duplicates()
            huaweiLteMasterData_df.reset_index(inplace=True,drop=True)
        if not huaweiLteMasterData_df.empty:
            huaweiLteMasterData_df['Vendor']='Huawei'
            huaweiLteMasterData_df['Tech']='4G_'+huaweiLteMasterData_df['Layer']
            huaweiLteMasterData_df['DlBandWidth']=huaweiLteMasterData_df['DlBandWidth'].str.replace('M',' MHz')
            huaweiLteMasterData_df.rename(columns={'siteName':'Site','SectorName':'Transmitter','CellName':'CELL','LocalCellId':'CI','Tac':'LAC','PhyCellId':'PCI/SC/BCCH','DlEarfcn':'Freq','DlBandWidth':'BW','RootSequenceIdx':'PRACH','RNC':'BSC/RNC'},inplace=True)
            huaweiLteMasterData_df=huaweiLteMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            huaweiLteMasterData_df=huaweiLteMasterData_df.drop_duplicates()
            huaweiLteMasterData_df.reset_index(inplace=True,drop=True)
        else:huaweiLteMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor'])
        # 3G Data
        ericssonUmtsDate,ericssonUmtsCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonUmtsMasterDB'):
                if ericssonUmtsDate=='':
                    try:ericssonUmtsDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonUmtsDate:ericssonUmtsDate=int(str(item)[-8:])
                    except:continue
        ericssonUmtsCollectionName='EricssonUmtsMasterDB-{}'.format(ericssonUmtsDate)
        ericssonUmtsMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonUmtsCollectionName].find({},{'_id':False,'DumpLastUpdate':True,'SiteName':True,'CELL':True,'UTRANCELL':True,'CID':True,'RNC':True,'LAC':True,'PSC':True,'UARFCNDL':True,'BAND':True})))
        if not ericssonUmtsMasterData_df.empty:
            ericssonUmtsMasterData_df.fillna('',inplace=True)
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df[(ericssonUmtsMasterData_df['UTRANCELL'].str.startswith('TH'))&(ericssonUmtsMasterData_df['UTRANCELL'].str[4].isin(['5']))].copy()
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df.drop_duplicates()
            ericssonUmtsMasterData_df.reset_index(inplace=True,drop=True)
        if not ericssonUmtsMasterData_df.empty:
            ericssonUmtsMasterData_df['PRACH']=''
            ericssonUmtsMasterData_df['Vendor']='Ericsson'
            ericssonUmtsMasterData_df['Tech']='3G'
            ericssonUmtsMasterData_df.loc[ericssonUmtsMasterData_df['BAND']=='U900','Tech']='3G_900-F'+ericssonUmtsMasterData_df['UTRANCELL'].str[-1]
            ericssonUmtsMasterData_df.loc[ericssonUmtsMasterData_df['BAND']=='U2100','Tech']='3G_2100-F'+ericssonUmtsMasterData_df['UTRANCELL'].str[-1]
            ericssonUmtsMasterData_df['BW']='5 MHz'
        #     ericssonUmtsMasterData_df.loc[ericssonUmtsMasterData_df['dlChannelBandwidth']=='15000','dlChannelBandwidth']='15 MHz'
            ericssonUmtsMasterData_df.rename(columns={'SiteName':'Site','CELL':'Transmitter','UTRANCELL':'CELL','CID':'CI','PSC':'PCI/SC/BCCH','UARFCNDL':'Freq','RNC':'BSC/RNC'},inplace=True)
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            ericssonUmtsMasterData_df=ericssonUmtsMasterData_df.drop_duplicates()
            ericssonUmtsMasterData_df.reset_index(inplace=True,drop=True)
        else:ericssonUmtsMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor'])
        huaweiUmtsDate,huaweiUmtsCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiUmtsMasterDB'):
                if huaweiUmtsDate=='':
                    try:huaweiUmtsDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiUmtsDate:huaweiUmtsDate=int(str(item)[-8:])
                    except:continue
        huaweiUmtsCollectionName='HuaweiUmtsMasterDB-{}'.format(huaweiUmtsDate)
        huaweiUmtsMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiUmtsCollectionName].find({},{'_id':False,'DumpLastUpdate':True,'SiteName':True,'CELL':True,'UTRANCELL':True,'CID':True,'RNC':True,'LAC':True,'PSC':True,'UARFCNDL':True,'BAND':True})))
        if not huaweiUmtsMasterData_df.empty:
            huaweiUmtsMasterData_df.fillna('',inplace=True)
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df[(huaweiUmtsMasterData_df['UTRANCELL'].str.startswith('TH'))&(huaweiUmtsMasterData_df['UTRANCELL'].str[4].isin(['5']))].copy()
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df.drop_duplicates()
            huaweiUmtsMasterData_df.reset_index(inplace=True,drop=True)
        if not huaweiUmtsMasterData_df.empty:
            huaweiUmtsMasterData_df['PRACH']=''
            huaweiUmtsMasterData_df['Vendor']='Huawei'
            huaweiUmtsMasterData_df['Tech']='3G'
            huaweiUmtsMasterData_df.loc[huaweiUmtsMasterData_df['BAND']=='U900','Tech']='3G_900-F'+huaweiUmtsMasterData_df['UTRANCELL'].str[-1]
            huaweiUmtsMasterData_df.loc[huaweiUmtsMasterData_df['BAND']=='U2100','Tech']='3G_2100-F'+huaweiUmtsMasterData_df['UTRANCELL'].str[-1]
            huaweiUmtsMasterData_df['BW']='5 MHz'
        #     huaweiUmtsMasterData_df.loc[huaweiUmtsMasterData_df['dlChannelBandwidth']=='15000','dlChannelBandwidth']='15 MHz'
            huaweiUmtsMasterData_df.rename(columns={'SiteName':'Site','CELL':'Transmitter','UTRANCELL':'CELL','CID':'CI','PSC':'PCI/SC/BCCH','UARFCNDL':'Freq','RNC':'BSC/RNC'},inplace=True)
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            huaweiUmtsMasterData_df=huaweiUmtsMasterData_df.drop_duplicates()
            huaweiUmtsMasterData_df.reset_index(inplace=True,drop=True)
        else:huaweiUmtsMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC','Vendor'])
        huaweiUmtsMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','Tech','BW','PRACH','BSC/RNC'])
        # 2G Data
        ericssonGsmDate,ericssonGsmCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('EricssonGsmMasterDB'):
                if ericssonGsmDate=='':
                    try:ericssonGsmDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>ericssonGsmDate:ericssonGsmDate=int(str(item)[-8:])
                    except:continue
        ericssonGsmCollectionName='EricssonGsmMasterDB-{}'.format(ericssonGsmDate)
        ericssonGsmMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][ericssonGsmCollectionName].find({},{'_id':False,'WinfiolLastUpdate':True,'CELL':True,'CID':True,'BSC':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'FRQ900':True,'FRQ1800':True})))
        if not ericssonGsmMasterData_df.empty:
            ericssonGsmMasterData_df.fillna('',inplace=True)
            ericssonGsmMasterData_df=ericssonGsmMasterData_df[(ericssonGsmMasterData_df['CELL'].str.startswith('TH'))&(ericssonGsmMasterData_df['CELL'].str[2].isin(['5']))].copy()
            ericssonGsmMasterData_df=ericssonGsmMasterData_df.drop_duplicates()
            ericssonGsmMasterData_df.reset_index(inplace=True,drop=True)
        if not ericssonGsmMasterData_df.empty:
            ericssonGsmMasterData_df.fillna('',inplace=True)
            ericssonGsmMasterData_df['Vendor']='Ericsson'
            ericssonGsmMasterData_df['PRACH']=''
            ericssonGsmMasterData_df['Tech']='2G'
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['BCCH900']!='')&(ericssonGsmMasterData_df['BCCH1800']=='')),'Tech']='2G_900'
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['BCCH900']=='')&(ericssonGsmMasterData_df['BCCH1800']!='')),'Tech']='2G_1800'
            ericssonGsmMasterData_df['Freq']=''
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['BCCH900']!='')&(ericssonGsmMasterData_df['BCCH1800']=='')),'Freq']='900'
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['BCCH900']=='')&(ericssonGsmMasterData_df['BCCH1800']!='')),'Freq']='1800'
            ericssonGsmMasterData_df['PCI/SC/BCCH']=''
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['BCCH900']!='')&(ericssonGsmMasterData_df['BCCH1800']=='')),'PCI/SC/BCCH']=ericssonGsmMasterData_df['BCCH900']
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['BCCH900']=='')&(ericssonGsmMasterData_df['BCCH1800']!='')),'PCI/SC/BCCH']=ericssonGsmMasterData_df['BCCH1800']
            ericssonGsmMasterData_df['FRQ900']=ericssonGsmMasterData_df['FRQ900'].str.replace('nan','')
            ericssonGsmMasterData_df['FRQ1800']=ericssonGsmMasterData_df['FRQ1800'].str.replace('nan','')
            ericssonGsmMasterData_df['TCH']=ericssonGsmMasterData_df['FRQ900']
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['TCH']=='')&(ericssonGsmMasterData_df['FRQ1800']!='')),'TCH']=ericssonGsmMasterData_df['FRQ1800']
            ericssonGsmMasterData_df.loc[((ericssonGsmMasterData_df['TCH']!='')&(ericssonGsmMasterData_df['FRQ1800']!='')),'TCH']=ericssonGsmMasterData_df['TCH']+'-'+ericssonGsmMasterData_df['FRQ1800']
            ericssonGsmMasterData_df['TCH']=ericssonGsmMasterData_df['TCH'].str.replace('nan','')
            ericssonGsmMasterData_df['TCH']=ericssonGsmMasterData_df['TCH'].str.replace('nan-','')
            ericssonGsmMasterData_df['TCH']=ericssonGsmMasterData_df['TCH'].str.replace('-nan','')
            ericssonGsmMasterData_df['Site']=ericssonGsmMasterData_df['CELL'].str[:-1]
            ericssonGsmMasterData_df['Transmitter']=ericssonGsmMasterData_df['CELL']
            ericssonGsmMasterData_df['BW']='200 KHz'
            ericssonGsmMasterData_df.rename(columns={'SiteName':'Site','CID':'CI','BSC':'BSC/RNC','WinfiolLastUpdate':'DumpLastUpdate'},inplace=True)
            ericssonGsmMasterData_df=ericssonGsmMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','TCH','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            ericssonGsmMasterData_df=ericssonGsmMasterData_df.drop_duplicates()
            ericssonGsmMasterData_df.reset_index(inplace=True,drop=True)
        else:ericssonGsmMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','TCH','Tech','BW','PRACH','BSC/RNC','Vendor'])
        huaweiGsmDate,huaweiGsmCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('HuaweiGsmMasterDB'):
                if huaweiGsmDate=='':
                    try:huaweiGsmDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>huaweiGsmDate:huaweiGsmDate=int(str(item)[-8:])
                    except:continue
        huaweiGsmCollectionName='HuaweiGsmMasterDB-{}'.format(huaweiGsmDate)
        huaweiGsmMasterData_df=pd.DataFrame(list(myclient['TH_MasterDB'][huaweiGsmCollectionName].find({},{'_id':False,'DumpLastUpdate':True,'CELL':True,'CID':True,'BSC':True,'LAC':True,'BCCH900':True,'BCCH1800':True,'FRQ900':True,'FRQ1800':True})))
        if not huaweiGsmMasterData_df.empty:
            huaweiGsmMasterData_df.fillna('',inplace=True)
            huaweiGsmMasterData_df=huaweiGsmMasterData_df[(huaweiGsmMasterData_df['CELL'].str.startswith('TH'))&(huaweiGsmMasterData_df['CELL'].str[2].isin(['5']))].copy()
            huaweiGsmMasterData_df=huaweiGsmMasterData_df.drop_duplicates()
            huaweiGsmMasterData_df.reset_index(inplace=True,drop=True)
        if not huaweiGsmMasterData_df.empty:
            huaweiGsmMasterData_df['Vendor']='Huawei'
            huaweiGsmMasterData_df['PRACH']=''
            huaweiGsmMasterData_df['Tech']='2G'
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['BCCH900']!='')&(huaweiGsmMasterData_df['BCCH1800']=='')),'Tech']='2G_900'
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['BCCH900']=='')&(huaweiGsmMasterData_df['BCCH1800']!='')),'Tech']='2G_1800'
            huaweiGsmMasterData_df['Freq']=''
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['BCCH900']!='')&(huaweiGsmMasterData_df['BCCH1800']=='')),'Freq']='900'
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['BCCH900']=='')&(huaweiGsmMasterData_df['BCCH1800']!='')),'Freq']='1800'
            huaweiGsmMasterData_df['PCI/SC/BCCH']=''
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['BCCH900']!='')&(huaweiGsmMasterData_df['BCCH1800']=='')),'PCI/SC/BCCH']=huaweiGsmMasterData_df['BCCH900']
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['BCCH900']=='')&(huaweiGsmMasterData_df['BCCH1800']!='')),'PCI/SC/BCCH']=huaweiGsmMasterData_df['BCCH1800']
            huaweiGsmMasterData_df['FRQ900']=huaweiGsmMasterData_df['FRQ900'].str.replace('nan','')
            huaweiGsmMasterData_df['FRQ1800']=huaweiGsmMasterData_df['FRQ1800'].str.replace('nan','')
            huaweiGsmMasterData_df['TCH']=huaweiGsmMasterData_df['FRQ900']
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['TCH']=='')&(huaweiGsmMasterData_df['FRQ1800']!='')),'TCH']=huaweiGsmMasterData_df['FRQ1800']
            huaweiGsmMasterData_df.loc[((huaweiGsmMasterData_df['TCH']!='')&(huaweiGsmMasterData_df['FRQ1800']!='')),'TCH']=huaweiGsmMasterData_df['TCH']+'-'+huaweiGsmMasterData_df['FRQ1800']
            # huaweiGsmMasterData_df['TCH']=huaweiGsmMasterData_df['TCH'].str.replace('nan','')
            # huaweiGsmMasterData_df['TCH']=huaweiGsmMasterData_df['TCH'].str.replace('nan-','')
            # huaweiGsmMasterData_df['TCH']=huaweiGsmMasterData_df['TCH'].str.replace('-nan','')
            huaweiGsmMasterData_df['Site']=huaweiGsmMasterData_df['CELL'].str[:-1]
            huaweiGsmMasterData_df['Transmitter']=huaweiGsmMasterData_df['CELL']
            huaweiGsmMasterData_df['BW']='200 KHz'
            huaweiGsmMasterData_df.rename(columns={'SiteName':'Site','CID':'CI','BSC':'BSC/RNC','WinfiolLastUpdate':'DumpLastUpdate'},inplace=True)
            huaweiGsmMasterData_df=huaweiGsmMasterData_df[['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','TCH','Tech','BW','PRACH','BSC/RNC','Vendor']].copy()
            huaweiGsmMasterData_df=huaweiGsmMasterData_df.drop_duplicates()
            huaweiGsmMasterData_df.reset_index(inplace=True,drop=True)
        else:huaweiGsmMasterData_df=pd.DataFrame(columns=['DumpLastUpdate','Site','Transmitter','CELL','CI','LAC','PCI/SC/BCCH','Freq','TCH','Tech','BW','PRACH','BSC/RNC','Vendor'])
        planningIBSDumpTemplate_df:pd.DataFrame=pd.concat([ericssonGsmMasterData_df,huaweiGsmMasterData_df,ericssonUmtsMasterData_df,huaweiUmtsMasterData_df,ericssonLteMasterData_df,huaweiLteMasterData_df,ericssonNrMasterData_df,huaweiNrMasterData_df],axis=0)
        planningIBSDumpTemplate_df.rename(columns={'LAC':'LAC/TAC'},inplace=True)
        planningIBSDumpTemplate_df['Type']='Pico'
        collectionNameList=myclient['ArasData'].list_collection_names()
        arasDate,arasCollectionName='',''
        for item in collectionNameList:
            if str(item).startswith('{}ArasData_20'.format(provinceName.title())):
                if arasDate=='':
                    try:arasDate=int(str(item)[-8:])
                    except:continue
                else:
                    try:
                        if int(str(item)[-8:])>arasDate:arasDate=int(str(item)[-8:])
                    except:continue
        arasCollectionName='{}ArasData_{}'.format(provinceName.title(),arasDate)
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False,'node_code':True,'node_name':True})))
        planningIBSDumpTemplate_df=planningIBSDumpTemplate_df.merge(arasData_df,how='left',left_on='Site',right_on='node_code')
        planningIBSDumpTemplate_df['SiteName']=planningIBSDumpTemplate_df['node_name']
        planningIBSDumpTemplate_df=planningIBSDumpTemplate_df[['DumpLastUpdate','Vendor','Site','Transmitter','CELL','CI','LAC/TAC','PCI/SC/BCCH','Freq','TCH','Tech','BW','PRACH','BSC/RNC','Type','SiteName']].copy()
        planningIBSDumpTemplate_df.sort_values(['Transmitter','CELL'],inplace=True)
        if 'ALL' not in siteNameList:planningIBSDumpTemplate_df=planningIBSDumpTemplate_df[((planningIBSDumpTemplate_df['Site'].str[0:2]==provinceKey)&(planningIBSDumpTemplate_df['Site'].isin(siteNameList)))].copy()
        else:planningIBSDumpTemplate_df=planningIBSDumpTemplate_df[planningIBSDumpTemplate_df['Site'].str[0:2]==provinceKey].copy()
        planningIBSDumpTemplate_df=planningIBSDumpTemplate_df.drop_duplicates()
        planningIBSDumpTemplate_df.reset_index(inplace=True,drop=True)
        planningIBSDumpTemplate_df.to_csv(csvFileAddress,index=False,encoding='utf-8-sig')
        if len(os.listdir(folderAddress))>0:
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        if os.path.exists('{}.zip'.format(folderAddress)):return('ResponceOK','ResponceOK')
        else:return('ResponceOK','NoData')
    except:return('ValueError') 
# print(PlanningIBSDumpTemplatePrepareData('Export/PlanningIBSTracker','mongodb://localhost:27017/','Tehran','xdvc'))
# df=pd.read_json('Average_Downlink_User_Throughput.json')
# print(df)
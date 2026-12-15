import sys,os,pymongo,json,time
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

# print('LTE_CELLHOPARACFG'.upper())
def cmHuaweiVolteParameterAudit(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/tddFrameAuditCommand.csv'.format(folderAddress),'{}/tddFrameAuditCommand.txt'.format(folderAddress),'{}/temptddFrameAuditCommand.txt'.format(folderAddress)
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
        huaweiLteEnodebAlgoSwitchMODictList=list(myclient[dumpDbName]['LTE_ENODEBALGOSWITCH'].find({},{'_id':False,'siteName':True,'EutranVoipSupportSwitch':True}))
        if len(huaweiLteEnodebAlgoSwitchMODictList):huaweiLteEnodebAlgoSwitchMO_df=pd.DataFrame(huaweiLteEnodebAlgoSwitchMODictList)
        else:huaweiLteEnodebAlgoSwitchMO_df=pd.DataFrame(columns=['siteName','EutranVoipSupportSwitch'])
        huaweiLteCellHoParaCFGMODictList=list(myclient[dumpDbName]['LTE_CELLHOPARACFG'].find({},{'_id':False,'siteName':True,'HoModeSwitch_GeranSrvccSwitch':True,'HoModeSwitch_UtranSrvccSwitch':True}))
        if len(huaweiLteCellHoParaCFGMODictList):huaweiLteCellHoParaCFGMO_df=pd.DataFrame(huaweiLteCellHoParaCFGMODictList)
        else:huaweiLteCellHoParaCFGMO_df=pd.DataFrame(columns=['siteName','HoModeSwitch_GeranSrvccSwitch','HoModeSwitch_UtranSrvccSwitch'])
        huaweiLteInterRatPolicyCFGGroupMODictList=list(myclient[dumpDbName]['LTE_INTERRATPOLICYCFGGROUP'].find({},{'_id':False,'siteName':True,'InterRatPolicyCfgGroupId':True,'UtranHoCfg_SRVCC':True,'GeranGsmHoCfg_ SRVCC':True,'GeranGprsEdgeHoCfg_SRVCC':True}))
        if len(huaweiLteInterRatPolicyCFGGroupMODictList):huaweiLteInterRatPolicyCFGGroupMO_df=pd.DataFrame(huaweiLteInterRatPolicyCFGGroupMODictList)
        else:huaweiLteInterRatPolicyCFGGroupMO_df=pd.DataFrame(columns=['siteName','InterRatPolicyCfgGroupId','UtranHoCfg_SRVCC','GeranGsmHoCfg_ SRVCC','GeranGprsEdgeHoCfg_SRVCC'])
        huaweiLteQciParaMODictList=list(myclient[dumpDbName]['LTE_QCIPARA'].find({},{'_id':False,'siteName':True,'InterRatPolicyCfgGroupId':True,'Qci':True}))
        if len(huaweiLteQciParaMODictList):huaweiLteQciParaMO_df=pd.DataFrame(huaweiLteQciParaMODictList)
        else:huaweiLteQciParaMO_df=pd.DataFrame(columns=['siteName','InterRatPolicyCfgGroupId','Qci'])
        
        
        print(huaweiLteQciParaMO_df)
        
        
        
        
        
        # huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({'FddTddInd':'TDD'},{'_id':False,'siteName':True,'CellName':True,'LocalCellId':True,'SubframeAssignment':True,'SpecialSubframePatterns':True}))
        # if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        # else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','CellName','LocalCellId','SubframeAssignment','SpecialSubframePatterns'])
        # if len(huaweiLteCellMO_df)>0:
        #     huaweiLteCellMO_df.fillna('',inplace=True)
        #     if 'ALL' in siteNameList:tddFrameAuditDiscrepancy_df=huaweiLteCellMO_df[(huaweiLteCellMO_df['CellName'].str[2:4]=='5L')&((huaweiLteCellMO_df['SubframeAssignment']!='SA2')|(huaweiLteCellMO_df['SpecialSubframePatterns']!='SSP7'))].copy()
        #     else:tddFrameAuditDiscrepancy_df=huaweiLteCellMO_df[(huaweiLteCellMO_df['siteName'].isin(siteNameList))&(huaweiLteCellMO_df['CellName'].str[2:4]=='5L')&((huaweiLteCellMO_df['SubframeAssignment']!='SA2')|(huaweiLteCellMO_df['SpecialSubframePatterns']!='SSP7'))].copy()
        #     tddFrameAuditDiscrepancy_df.reset_index(inplace=True,drop=True)
        #     if len(tddFrameAuditDiscrepancy_df)>0:
        #         finalCommand_df=tddFrameAuditDiscrepancy_df.reindex(columns=['siteName','CellName','LocalCellId','SubframeAssignment','SpecialSubframePatterns'])
        #         finalCommand_df['command']='MOD CELL:LOCALCELLID='+finalCommand_df['LocalCellId']+',FDDTDDIND=CELL_TDD,SUBFRAMEASSIGNMENT=SA2,SPECIALSUBFRAMEPATTERNS=SSP7;'
        #         if len(list(dict.fromkeys(list(finalCommand_df['CellName']))))>1:finalCommand_df['command']=finalCommand_df['command']+'{'+finalCommand_df['siteName']+'}'
        #         finalCommandCsv_df=finalCommand_df.loc[finalCommand_df['command']!='',['siteName','CellName','LocalCellId','SubframeAssignment','SpecialSubframePatterns','command']].copy()
        #         finalCommandCsv_df.to_csv(allCommandCsvFileAddress,index=False)
        #         finalCommandTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['command']].copy()
        #         finalCommandTxt_df.to_csv(allCommandTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
        #         finalCommandTempTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['siteName','command']].copy()
        #         finalCommandTempTxt_df.to_csv(tempTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
        #         oldSiteName,tempFileData,fileData,maxFileSize,fileNo='','','',4*1024*1024,0
        #         time.sleep(1)
        #         if os.path.exists(allCommandTxtFileAddress):initFileSize=os.path.getsize(allCommandTxtFileAddress)
        #         if initFileSize>maxFileSize:
        #             with open(tempTxtFileAddress,'r',encoding='utf-8') as txtFile:
        #                 for line in txtFile:
        #                     dataInLineList=line.split('\t')
        #                     if len(dataInLineList)==2:
        #                         siteName=dataInLineList[0]
        #                         dataInLine=dataInLineList[1]
        #                         lineSize=len(dataInLine.encode('utf-8'))
        #                         if oldSiteName=='':tempFileData,oldSiteName=dataInLine,siteName
        #                         elif (oldSiteName==siteName):tempFileData+=dataInLine
        #                         elif (oldSiteName!=siteName):
        #                             oldSiteName=siteName
        #                             if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
        #                                 fileData+=tempFileData
        #                                 tempFileData=dataInLine
        #                             else:
        #                                 newfile=open('{}/tddFrameAuditCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
        #                                 newfile.write(fileData)
        #                                 newfile.close()
        #                                 fileData,fileNo='',fileNo+1
        #                                 fileData=tempFileData
        #                                 tempFileData=dataInLine
        #                 if len(fileData.encode('utf-8')):
        #                     if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
        #                         fileData+=tempFileData
        #                         newfile=open('{}/tddFrameAuditCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
        #                         newfile.write(fileData)
        #                         newfile.close()
        #                     else:
        #                         newfile=open('{}/tddFrameAuditCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
        #                         newfile.write(fileData)
        #                         newfile.close()
        #                         fileNo+=1
        #                         fileData=tempFileData
        #                         newfile=open('{}/tddFrameAuditCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
        #                         newfile.write(fileData)
        #                         newfile.close()
        #         if os.path.exists(tempTxtFileAddress):os.remove(tempTxtFileAddress)
        #         return('ResponceOK','ResponceOK')
        #     else:return('ResponceOK','notFoundDiscrepancy')
        # else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
startTime=time.time()
reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
print(cmHuaweiVolteParameterAudit('Export/CM/Huawei/TddFrameAudit','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
print(time.time()-startTime)
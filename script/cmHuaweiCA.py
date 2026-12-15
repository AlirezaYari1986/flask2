import sys,os,pymongo,zipfile,time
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

def cmHuaweiCaRelationCommand(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/lteCACommand.csv'.format(folderAddress),'{}/lteCACommand.txt'.format(folderAddress),'{}/templteCACommand.txt'.format(folderAddress)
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
        allCommand_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CA/CarrierAggCommand.csv'))
        finalCommand_df=pd.DataFrame()
        if 'ALL' in siteNameList:finalCommand_df=allCommand_df.copy()
        else:finalCommand_df=allCommand_df[allCommand_df['siteName'].isin(siteNameList)].copy()
        if len(finalCommand_df)>0:
            finalCommand_df['command'].fillna('',inplace=True)
            finalCommand_df.reset_index(inplace=True,drop=True)
            finalCommand_df=finalCommand_df[finalCommand_df['command']!=''].copy()
            finalCommand_df.reset_index(inplace=True,drop=True)
        if len(finalCommand_df)>0:
            if len(list(dict.fromkeys(list(finalCommand_df['siteName']))))>1:finalCommand_df['command']=finalCommand_df['command']+'{'+finalCommand_df['siteName']+'}'
            finalCommand_df.reset_index(inplace=True,drop=True)
            finalCommandCsv_df=finalCommand_df.loc[finalCommand_df['command']!='',['siteName','command']].copy()
            finalCommandCsv_df.reset_index(inplace=True,drop=True)
            finalCommandCsv_df.to_csv(allCommandCsvFileAddress,index=False)
            finalCommandTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['command']].copy()
            finalCommandTxt_df.reset_index(inplace=True,drop=True)
            finalCommandTxt_df.to_csv(allCommandTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
            finalCommandTempTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['siteName','command']].copy()
            finalCommandTempTxt_df.reset_index(inplace=True,drop=True)
            finalCommandTempTxt_df.to_csv(tempTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
            oldSiteName,tempFileData,fileData,maxFileSize,fileNo='','','',4*1024*1024,0
            time.sleep(1)
            if os.path.exists(allCommandTxtFileAddress):initFileSize=os.path.getsize(allCommandTxtFileAddress)
            if initFileSize>maxFileSize:
                with open(tempTxtFileAddress,'r',encoding='utf-8') as txtFile:
                    for line in txtFile:
                        dataInLineList=line.split('\t')
                        if len(dataInLineList)==2:
                            siteName=dataInLineList[0]
                            dataInLine=dataInLineList[1]
                            lineSize=len(dataInLine.encode('utf-8'))
                            if oldSiteName=='':tempFileData,oldSiteName=dataInLine,siteName
                            elif (oldSiteName==siteName):tempFileData+=dataInLine
                            elif (oldSiteName!=siteName):
                                oldSiteName=siteName
                                if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
                                    fileData+=tempFileData
                                    tempFileData=dataInLine
                                else:
                                    newfile=open('{}/lteCACommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                    newfile.write(fileData)
                                    newfile.close()
                                    fileData,fileNo='',fileNo+1
                                    fileData=tempFileData
                                    tempFileData=dataInLine
                    if len(fileData.encode('utf-8')):
                        if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
                            fileData+=tempFileData
                            newfile=open('{}/lteCACommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
                        else:
                            newfile=open('{}/lteCACommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
                            fileNo+=1
                            fileData=tempFileData
                            newfile=open('{}/lteCACommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
            if os.path.exists(tempTxtFileAddress):os.remove(tempTxtFileAddress)
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')

# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230']}
# print(cmHuaweiCaRelationCommand('Export/CM/Huawei/CA/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)

def cmHuaweiNFreqRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        csvFileAddress='{}/NFreqRelation.csv'.format(folderAddress)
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
        df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/NFreqRelation/NFreqRelationDiscrepancy.csv'))
        if 'ALL' in siteNameList:temp_df=df.copy()
        else:temp_df=df[df['NE Name'].isin(siteNameList)].copy()
        if len(temp_df)>0:
            temp_df.reset_index(inplace=True,drop=True)
            temp_df.to_csv(csvFileAddress,index=False)
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('ResponceOK','notFoundDiscrepancy')
    # except:return('ValueError','OperationError')

def cmHuaweiCADiscrepancy(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        caGroupCsvFileAddress,caGroupExCsvFileAddress,pccExCsvFileAddress,pccPriorityCsvFileAddress,sccExCsvFileAddress,sccPriorityCsvFileAddress,switchCsvFileAddress='{}/CaGroup.csv'.format(folderAddress),'{}/CaGroupEx.csv'.format(folderAddress),'{}/PCCEX.csv'.format(folderAddress),'{}/PCCPriority.csv'.format(folderAddress),'{}/SCCEX.csv'.format(folderAddress),'{}/SCCPriority.csv'.format(folderAddress),'{}/Switch.csv'.format(folderAddress)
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
        cagroup_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/CAGROUPDisCrepancyCheck.csv'))
        cagroupEx_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/CAGROUPExistencetCheck.csv'))
        
        pccEx_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/PCCExistencCheck.csv'))
        pccPriority_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/PCCPriorityCheck.csv'))
        sccEx_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/SCCExistenceCheck.csv'))
        sccPriority_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/SCCPriorityCheck.csv'))
        switch_df=pd.DataFrame(pd.read_csv('Export/CM/Huawei/CAParameter/SwitchdbCheck.csv'))
        if 'ALL' in siteNameList:
            finalCagroup_df=cagroup_df.copy()
            finalCagroupEx_df=cagroupEx_df.copy()
            finalPccEx_df=pccEx_df.copy()
            finalPccPriority_df=pccPriority_df.copy()
            finalSccEx_df=sccEx_df.copy()
            finalSccPriority_df=sccPriority_df.copy()
            finalSwitch_df=switch_df.copy()            
        else:
            finalCagroup_df=cagroup_df[cagroup_df['siteName'].isin(siteNameList)].copy()
            finalCagroupEx_df=cagroupEx_df[cagroupEx_df['siteName'].isin(siteNameList)].copy()
            finalPccEx_df=pccEx_df[pccEx_df['siteName'].isin(siteNameList)].copy()
            finalPccPriority_df=pccPriority_df[pccPriority_df['siteName'].isin(siteNameList)].copy()
            finalSccEx_df=sccEx_df[sccEx_df['siteName'].isin(siteNameList)].copy()
            finalSccPriority_df=sccPriority_df[sccPriority_df['siteName'].isin(siteNameList)].copy()
            finalSwitch_df=switch_df[switch_df['siteName'].isin(siteNameList)].copy()
        if len(finalCagroup_df)>0:
            finalCagroup_df.reset_index(inplace=True,drop=True)
            finalCagroup_df.to_csv(caGroupCsvFileAddress,index=False)
        if len(finalCagroupEx_df)>0:
            finalCagroupEx_df.reset_index(inplace=True,drop=True)
            finalCagroupEx_df.to_csv(caGroupExCsvFileAddress,index=False)
        if len(finalPccEx_df)>0:
            finalPccEx_df.reset_index(inplace=True,drop=True)
            finalPccEx_df.to_csv(pccExCsvFileAddress,index=False)
        if len(finalPccPriority_df)>0:
            finalPccPriority_df.reset_index(inplace=True,drop=True)
            finalPccPriority_df.to_csv(pccPriorityCsvFileAddress,index=False)
        if len(finalSccEx_df)>0:
            finalSccEx_df.reset_index(inplace=True,drop=True)
            finalSccEx_df.to_csv(sccExCsvFileAddress,index=False)
        if len(finalSccPriority_df)>0:
            finalSccPriority_df.reset_index(inplace=True,drop=True)
            finalSccPriority_df.to_csv(sccPriorityCsvFileAddress,index=False)
        if len(finalSwitch_df)>0:
            finalSwitch_df.reset_index(inplace=True,drop=True)
            finalSwitch_df.to_csv(switchCsvFileAddress,index=False)
        if ((len(finalCagroup_df)>0)|(len(finalCagroupEx_df)>0)|(len(finalPccEx_df)>0)|(len(finalPccPriority_df)>0)|(len(finalSccEx_df)>0)|(len(finalSccPriority_df)>0)|(len(finalSwitch_df)>0)):
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('ResponceOK','notFoundDiscrepancy')
    except:return('ValueError','OperationError')

# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','all']}
# print(cmHuaweiCADiscrepancy('Export/CM/Huawei/CAParameter/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)

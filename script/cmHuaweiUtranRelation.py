import os,sys,pymongo,time,shutil,zipfile,pathlib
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
def cmHuaweiUtranRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/utranCommand.csv'.format(folderAddress),'{}/utranCommand.txt'.format(folderAddress),'{}/tempUtranCommand.txt'.format(folderAddress)
        # print(allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress)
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
        huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({},{'_id':False,'siteName':True,'CellName':True,'LocalCellId':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','CellName','LocalCellId'])  
        huaweiLteCellMO_df['SectorName']=huaweiLteCellMO_df['CellName'].str[:2]+huaweiLteCellMO_df['CellName'].str[4:-1]
        huaweiUmtsUCellSetupMODictList=list(myclient[dumpDbName]['UMTS_UCELLSETUP'].find({},{'_id':False,'RNC_Name':True,'RNC_ID':True,'CELLNAME':True,'CELLID':True,'RAC':True,'UARFCNUPLINK':True,'UARFCNDOWNLINK':True,'LAC':True,'PSCRAMBCODE':True}))
        if len(huaweiUmtsUCellSetupMODictList):huaweiUmtsUCellSetupMO_df=pd.DataFrame(huaweiUmtsUCellSetupMODictList)
        else:huaweiUmtsUCellSetupMO_df=pd.DataFrame(columns=['RNC_Name','RNC_ID','CELLNAME','CELLID','LAC','PSCRAMBCODE','RAC','UARFCNUPLINK','UARFCNDOWNLINK'])
        huaweiUmtsUCellSetupMO_df['SectorName']=huaweiUmtsUCellSetupMO_df['CELLNAME'].str[:2]+huaweiUmtsUCellSetupMO_df['CELLNAME'].str[4:-1]
        allData_df=huaweiLteCellMO_df.merge(huaweiUmtsUCellSetupMO_df,how='left',on='SectorName')
        if len(allData_df)>0:
            allData_df['lteSiteName']=allData_df['siteName'].str[0:6]
            allData_df=allData_df[allData_df['lteSiteName'].str[0:2]==provinceKey].copy()
            allData_df.reset_index(inplace=True,drop=True)
        finalData_df=pd.DataFrame()
        if len(allData_df)>0:
            if 'ALL' in  siteNameList:finalData_df=allData_df.copy()
            else:finalData_df=allData_df[allData_df['lteSiteName'].isin(siteNameList)].copy()
        if len(finalData_df)>0:
            finalData_df.fillna('',inplace=True)
            finalData_df=finalData_df[(finalData_df['lteSiteName']!='')&(finalData_df['SectorName']!='')&(finalData_df['CellName']!='')&(finalData_df['LocalCellId']!='')&(finalData_df['RNC_Name']!='')&(finalData_df['RNC_ID']!='')&(finalData_df['LAC']!='')&(finalData_df['CELLID']!='')&(finalData_df['UARFCNUPLINK']!='')&(finalData_df['UARFCNDOWNLINK']!='')&(finalData_df['RAC']!='')&(finalData_df['PSCRAMBCODE']!='')].copy()
        if len(finalData_df)>0:
            finalData_df['HoPriority']='32'
            finalData_df.loc[((finalData_df['CELLNAME'].str[2:4]=='2U')|(finalData_df['CELLNAME'].str[2:4]=='5U')|(finalData_df['CELLNAME'].str[2:4]=='8U')),'HoPriority']='30'
            finalData_df['LAC']=finalData_df['LAC'].str[2:]
            finalData_df['LAC']=finalData_df['LAC'].apply(lambda x:int(x,16))
            finalData_df['RAC']=finalData_df['RAC'].str[2:]
            finalData_df['RAC']=finalData_df['RAC'].apply(lambda x:int(x,16))
            finalData_df['LAC']=finalData_df['LAC'].apply(lambda x:str(int(float(x)))  if isDecimal(x) else '')
            finalData_df['RAC']=finalData_df['RAC'].apply(lambda x:str(int(float(x)))  if isDecimal(x) else '')
            finalData_df=finalData_df[(finalData_df['LAC']!='')&(finalData_df['RAC']!='')].copy()
            finalData_df=finalData_df.drop_duplicates()
            finalData_df.reset_index(inplace=True,drop=True)
        if len(finalData_df)>0:
            command1_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            command1_df=command1_df.drop_duplicates()
            command1_df.reset_index(inplace=True,drop=True)
            command1_df['LocalCellIdindex']=command1_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command1_df=command1_df.sort_values('LocalCellIdindex')
            command1_df.reset_index(inplace=True,drop=True)
            command1_df['command']='MOD CELLALGOSWITCH:LOCALCELLID='+command1_df['LocalCellId']+',ANRFUNCTIONSWITCH=INTER_RAT_ANR_SW-0;'
            command2_df=finalData_df[['lteSiteName']].copy()
            command2_df=command2_df.drop_duplicates()
            command2_df.reset_index(inplace=True,drop=True)
            command2_df['command']='MOD ENODEBALGOSWITCH:ANRSWITCH=UtranEventAnrSwitch-0;'
            command3_df=pd.DataFrame()
            tempCommand3_df=finalData_df[['lteSiteName']].copy()
            tempCommand3_df=tempCommand3_df.drop_duplicates()
            tempCommand3_df.reset_index(inplace=True,drop=True)
            tempCommand3_df['command']='RMV UTRANNCELL:;'
            command3_df=pd.concat([tempCommand3_df,tempCommand3_df,tempCommand3_df,tempCommand3_df,tempCommand3_df,tempCommand3_df,tempCommand3_df,tempCommand3_df,tempCommand3_df],axis=0)
            command3_df=command3_df.sort_values('lteSiteName')
            command3_df.reset_index(inplace=True,drop=True)
            command4_df=pd.DataFrame()
            tempCommand4_df=finalData_df[['lteSiteName']].copy()
            tempCommand4_df=tempCommand4_df.drop_duplicates()
            tempCommand4_df.reset_index(inplace=True,drop=True)
            tempCommand4_df['command']='RMV UTRANEXTERNALCELL:;'
            command4_df=pd.concat([tempCommand4_df,tempCommand4_df,tempCommand4_df,tempCommand4_df,tempCommand4_df,tempCommand4_df,tempCommand4_df,tempCommand4_df,tempCommand4_df],axis=0)
            command4_df=command4_df.sort_values('lteSiteName')
            command4_df.reset_index(inplace=True,drop=True)
            command5_df=finalData_df[['lteSiteName','CELLNAME','RNC_ID','CELLID','UARFCNDOWNLINK','UARFCNUPLINK','RAC','LAC','PSCRAMBCODE','HoPriority']].copy()
            command5_df=command5_df.drop_duplicates()
            command5_df.reset_index(inplace=True,drop=True)
            command5_df=command5_df.sort_values('CELLNAME')
            command5_df.reset_index(inplace=True,drop=True)            
            command5_df['command']='ADD UTRANEXTERNALCELL:MCC="432",MNC="11",RNCID='+command5_df['RNC_ID']+',CELLID='+command5_df['CELLID']+',UTRANDLARFCN='+command5_df['UARFCNDOWNLINK']+',UTRANULARFCNCFGIND=CFG,UTRANULARFCN='+command5_df['UARFCNUPLINK']+',UTRANFDDTDDTYPE=UTRAN_FDD,RACCFGIND=CFG,RAC='+command5_df['RAC']+',PSCRAMBCODE='+command5_df['PSCRAMBCODE']+',LAC='+command5_df['LAC']+',CELLNAME="'+command5_df['CELLNAME']+'",CSPSHOIND=BOOLEAN_TRUE;'
            command6_df=finalData_df[['lteSiteName','CellName','CELLNAME','RNC_ID','LocalCellId','CELLID','HoPriority']].copy()
            command6_df=command6_df.drop_duplicates()
            command6_df.reset_index(inplace=True,drop=True)
            command6_df=command6_df.sort_values('LocalCellId')
            command6_df.reset_index(inplace=True,drop=True)            
            command6_df['command']='ADD UTRANNCELL:LOCALCELLID='+command6_df['LocalCellId']+',MCC="432",MNC="11",RNCID='+command6_df['RNC_ID']+',CELLID='+command6_df['CELLID']+',NORMVFLAG=FORBID_RMV_ENUM,BLINDHOPRIORITY='+command6_df['HoPriority']+',OVERLAPIND=YES,LOCALCELLNAME="'+command6_df['CellName']+'",NEIGHBOURCELLNAME="'+command6_df['CELLNAME']+'";'
            command7_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            command7_df=command7_df.drop_duplicates()
            command7_df.reset_index(inplace=True,drop=True)
            command7_df['LocalCellIdindex']=command7_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command7_df=command7_df.sort_values('LocalCellIdindex')
            command7_df.reset_index(inplace=True,drop=True)
            command7_df['command']='MOD CELLALGOSWITCH:LOCALCELLID='+command7_df['LocalCellId']+',ANRFUNCTIONSWITCH=INTER_RAT_ANR_SW-1;'
            command8_df=finalData_df[['lteSiteName']].copy()
            command8_df=command8_df.drop_duplicates()
            command8_df.reset_index(inplace=True,drop=True)
            command8_df['command']='MOD ENODEBALGOSWITCH:ANRSWITCH=UtranEventAnrSwitch-1;'
            allSiteNameList=list(dict.fromkeys(list(finalData_df['lteSiteName'])))
            allSiteNameList.sort()
            finalCommand_df=pd.concat([command1_df,command2_df,command3_df,command4_df,command5_df,command6_df,command7_df,command8_df],axis=0)
            index_df=pd.DataFrame({'lteSiteName':allSiteNameList})
            finalCommand_df=finalCommand_df[['lteSiteName','command']].copy()
            finalCommand_df=index_df.merge(finalCommand_df,how='left',on='lteSiteName')
            if len(list(dict.fromkeys(list(finalCommand_df['lteSiteName']))))>1:finalCommand_df['command']=finalCommand_df['command']+'{'+finalCommand_df['lteSiteName']+'}'
            finalCommand_df['command'].fillna('',inplace=True)
            finalCommandCsv_df=finalCommand_df.loc[finalCommand_df['command']!='',['lteSiteName','command']].copy()
            finalCommandCsv_df.to_csv(allCommandCsvFileAddress,index=False)
            finalCommandTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['command']].copy()
            finalCommandTxt_df.to_csv(allCommandTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
            finalCommandTempTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['lteSiteName','command']].copy()
            finalCommandTempTxt_df.to_csv(tempTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
            oldSiteName,tempFileData,fileData,maxFileSize,fileNo='','','',4*1024*1024,0
            # time.sleep(1)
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
                                    newfile=open('{}/utranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                    newfile.write(fileData)
                                    newfile.close()
                                    fileData,fileNo='',fileNo+1
                                    fileData=tempFileData
                                    tempFileData=dataInLine
                    if len(fileData.encode('utf-8')):
                        if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
                            fileData+=tempFileData
                            newfile=open('{}/utranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
                        else:
                            newfile=open('{}/utranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
                            fileNo+=1
                            fileData=tempFileData
                            newfile=open('{}/utranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
            if os.path.exists(tempTxtFileAddress):os.remove(tempTxtFileAddress)
            with zipfile.ZipFile('Export/CM/Huawei/UtranRelation/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')

# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# cmHuaweiUtranRelation('Export/UtranRelation','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b')
# print(time.time()-startTime)
'''

def cmHuaweiUtranRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/LteToUtranRelationAudit'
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
# print(cmHuaweiUtranRelation(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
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
def cmHuaweiLteToLteRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/intrarELATIONCommand.csv'.format(folderAddress),'{}/intrarELATIONCommand.txt'.format(folderAddress),'{}/tempintrarELATIONCommand.txt'.format(folderAddress)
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
        if 'ALL' in siteNameList:huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({},{'_id':False,'siteName':True,'CellName':True,'LocalCellId':True}))
        else:huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'CellName':True,'LocalCellId':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','CellName','LocalCellId'])
        huaweiLteEnodebFunctionMODictList=list(myclient[dumpDbName]['LTE_ENODEBFUNCTION'].find({},{'_id':False,'siteName':True,'eNodeBId':True}))
        if len(huaweiLteEnodebFunctionMODictList):huaweiLteEnodebFunctionMO_df=pd.DataFrame(huaweiLteEnodebFunctionMODictList)
        else:huaweiLteEnodebFunctionMO_df=pd.DataFrame(columns=['siteName','eNodeBId'])
        if ((len(huaweiLteCellMO_df)>0)&(len(huaweiLteEnodebFunctionMO_df)>0)):
            theoryAllRelation_df=pd.DataFrame()
            for item in list(dict.fromkeys(list(huaweiLteCellMO_df['siteName']))):
                temp_df=pd.DataFrame()
                if item[0:2]==provinceKey:
                    temp_df=huaweiLteCellMO_df.loc[huaweiLteCellMO_df['siteName']==str(item),['CellName']].copy()
                    temp_df=temp_df.drop_duplicates()
                    temp_df.reset_index(inplace=True,drop=True)
                    tempCross_df=temp_df[['CellName']].merge(temp_df[['CellName']],how='cross',suffixes=('_left','_right'))
                    tempCross_df['siteName']=item
                    tempCross_df=tempCross_df.drop_duplicates()
                    tempCross_df.reset_index(inplace=True,drop=True)
                    theoryAllRelation_df=pd.concat([theoryAllRelation_df,tempCross_df],axis=0)
            theoryCowSectorRelation_df=pd.DataFrame()
            if len(theoryAllRelation_df)>0:
                theoryAllRelation_df.rename(columns={'CellName_left':'SourceCellName','CellName_right':'DestinationCellName'},inplace=True)
                theoryAllRelation_df=theoryAllRelation_df.merge(huaweiLteEnodebFunctionMO_df,how='inner',on='siteName')
                theoryAllRelation_df=theoryAllRelation_df.merge((huaweiLteCellMO_df[['CellName','LocalCellId']].copy()),how='inner',left_on='SourceCellName',right_on='CellName')
                theoryAllRelation_df.rename(columns={'LocalCellId':'SourceLocalCellId'},inplace=True)
                theoryAllRelation_df=theoryAllRelation_df.merge((huaweiLteCellMO_df[['CellName','LocalCellId']].copy()),how='inner',left_on='DestinationCellName',right_on='CellName')
                theoryAllRelation_df.rename(columns={'LocalCellId':'DestinationLocalCellId'},inplace=True)
                theoryCowSectorRelation_df=theoryAllRelation_df[(theoryAllRelation_df['SourceCellName']!=theoryAllRelation_df['DestinationCellName'])&(theoryAllRelation_df['SourceCellName'].str[-2]==theoryAllRelation_df['DestinationCellName'].str[-2])].copy()
                theoryCowSectorRelation_df.fillna('',inplace=True)
                theoryCowSectorRelation_df.reset_index(inplace=True,drop=True)
                theoryCowSectorRelation_df=theoryCowSectorRelation_df[(theoryCowSectorRelation_df['siteName']!='')&(theoryCowSectorRelation_df['SourceCellName']!='')&(theoryCowSectorRelation_df['DestinationCellName']!='')&(theoryCowSectorRelation_df['eNodeBId']!='')&(theoryCowSectorRelation_df['SourceLocalCellId']!='')&(theoryCowSectorRelation_df['DestinationLocalCellId']!='')].copy()
            if len(theoryCowSectorRelation_df)>0:
                theoryCowSectorRelation_df=theoryCowSectorRelation_df.drop_duplicates()
                theoryCowSectorRelation_df.reset_index(inplace=True,drop=True)
                theoryCowSectorRelation_df['LocalCellIdindex']=theoryCowSectorRelation_df['SourceLocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
                theoryCowSectorRelation_df=theoryCowSectorRelation_df.sort_values('LocalCellIdindex')
                theoryCowSectorRelation_df.reset_index(inplace=True,drop=True)
                theoryCowSectorRelation_df['command']='ADD EUTRANINTERFREQNCELL:LOCALCELLID='+theoryCowSectorRelation_df['SourceLocalCellId']+',MCC="432",MNC="11",ENODEBID='+theoryCowSectorRelation_df['eNodeBId']+',CELLID='+theoryCowSectorRelation_df['DestinationLocalCellId']+',NOHOFLAG=PERMIT_HO_ENUM,NORMVFLAG=FORBID_RMV_ENUM,LOCALCELLNAME="'+theoryCowSectorRelation_df['SourceCellName']+'",NEIGHBOURCELLNAME="'+theoryCowSectorRelation_df['DestinationCellName']+'",OVERLAPIND=YES;'
                finalCommand_df=theoryCowSectorRelation_df.copy()
                index_df=pd.DataFrame({'siteName':list(dict.fromkeys(list(theoryCowSectorRelation_df['siteName'])))})
                finalCommand_df=finalCommand_df[['siteName','command']].copy()
                finalCommand_df=index_df.merge(finalCommand_df,how='left',on='siteName')
                if len(list(dict.fromkeys(list(finalCommand_df['siteName']))))>1:finalCommand_df['command']=finalCommand_df['command']+'{'+finalCommand_df['siteName']+'}'
                finalCommand_df['command'].fillna('',inplace=True)
                finalCommandCsv_df=finalCommand_df.loc[finalCommand_df['command']!='',['siteName','command']].copy()
                finalCommandCsv_df.to_csv(allCommandCsvFileAddress,index=False)
                finalCommandTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['command']].copy()
                finalCommandTxt_df.to_csv(allCommandTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
                finalCommandTempTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['siteName','command']].copy()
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
                                        newfile=open('{}/intrarELATIONCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                        newfile.write(fileData)
                                        newfile.close()
                                        fileData,fileNo='',fileNo+1
                                        fileData=tempFileData
                                        tempFileData=dataInLine
                        if len(fileData.encode('utf-8')):
                            if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
                                fileData+=tempFileData
                                newfile=open('{}/intrarELATIONCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                newfile.write(fileData)
                                newfile.close()
                            else:
                                newfile=open('{}/intrarELATIONCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                newfile.write(fileData)
                                newfile.close()
                                fileNo+=1
                                fileData=tempFileData
                                newfile=open('{}/intrarELATIONCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                newfile.write(fileData)
                                newfile.close()
                if os.path.exists(tempTxtFileAddress):os.remove(tempTxtFileAddress)
                with zipfile.ZipFile('Export/CM/Huawei/LteToLteRelation/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
                    for root,dirs,files in os.walk(folderAddress):
                        for file in files:
                            fullPath=os.path.join(root,file)
                            relativePath=os.path.relpath(fullPath,folderAddress)
                            zipf.write(fullPath,relativePath)
                return('ResponceOK','ResponceOK')
            else:return('NoData','NoData')
        else:return('NoData','NoData')
    # # except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# # reqBody={'provinceName':'Tehran','SiteName':['th0230']}
# cmHuaweiLteToLteRelation('Export/CM/Huawei/LteToLteRelation/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b')
# print(time.time()-startTime)
'''
def cmHuaweiLteToLteRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/LteToLteRelationAudit'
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
# print(cmHuaweiLteToLteRelation(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

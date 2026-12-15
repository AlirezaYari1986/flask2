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
def cmHuaweiGeranRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        gsm900BcchFreqList=['87','88','89','90','91','92','93','94','95','96','97','98','99','100','101','102','103','104']
        gsm1800BcchFreqList=['674','675','676','677','678','679','680','681','682','683','684','685','686','687','688','689','690','691','692','693','694','695','696','697','698','699','700','701','702','703','704','705','706','707','708','709','710']
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/geranCommand.csv'.format(folderAddress),'{}/geranCommand.txt'.format(folderAddress),'{}/tempGeranCommand.txt'.format(folderAddress)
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
        huaweiGsmGCellMODictList=list(myclient[dumpDbName]['GSM_GCELL'].find({},{'_id':False,'BSC_Name':True,'CELLNAME':True,'MCC':True,'MNC':True,'LAC':True,'CI':True,'NCC':True,'BCC':True}))
        if len(huaweiGsmGCellMODictList):huaweiGsmGCellMO_df=pd.DataFrame(huaweiGsmGCellMODictList)
        else:huaweiGsmGCellMO_df=pd.DataFrame(columns=['BSC_Name','CELLNAME','MCC','MNC','LAC','CI','NCC','BCC'])                
        huaweiGsmGTrxMODictList=list(myclient[dumpDbName]['GSM_GTRX'].find({'ISMAINBCCH':'YES'},{'_id':False,'BSC_Name':True,'TRXNAME':True,'FREQ':True,'ISMAINBCCH':True}))
        if len(huaweiGsmGTrxMODictList):huaweiGsmGTrxMO_df=pd.DataFrame(huaweiGsmGTrxMODictList)
        else:huaweiGsmGTrxMO_df=pd.DataFrame(columns=['TRXNAME','FREQ','ISMAINBCCH'])
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('1G','')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XA','A')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XB','B')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XC','C')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XD','D')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XE','E')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XF','F')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XZ','Z')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XY','Y')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XX','X')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XW','W')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XV','V')
        huaweiGsmGTrxMO_df['TRXNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str.replace('XU','U')
        huaweiGsmGTrxMO_df['CELLNAME']=huaweiGsmGTrxMO_df['TRXNAME'].str[:7]
        gsmCellData_df=huaweiGsmGCellMO_df.merge(huaweiGsmGTrxMO_df[['CELLNAME','FREQ']].copy(),how='inner',on='CELLNAME')
        huaweiUmtsUCellSetupMODictList=list(myclient[dumpDbName]['UMTS_UCELLSETUP'].find({},{'_id':False,'CELLNAME':True}))
        if len(huaweiUmtsUCellSetupMODictList):huaweiUmtsUCellSetupMO_df=pd.DataFrame(huaweiUmtsUCellSetupMODictList)
        else:huaweiUmtsUCellSetupMO_df=pd.DataFrame(columns=['CELLNAME'])    
        huaweiUmtsUCellSetupMO_df['SECTORNAME']=huaweiUmtsUCellSetupMO_df['CELLNAME'].str[:2]+huaweiUmtsUCellSetupMO_df['CELLNAME'].str[4:-1]
        umtsSectorList=list(dict.fromkeys(list(huaweiUmtsUCellSetupMO_df['SECTORNAME'])))
        huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({},{'_id':False,'siteName':True,'CellName':True,'LocalCellId':True,'DlEarfcn':True}))
        if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
        else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','CellName','LocalCellId','DlEarfcn'])
        huaweiLteCellMO_df['SectorName']=huaweiLteCellMO_df['CellName'].str[:2]+huaweiLteCellMO_df['CellName'].str[4:-1]
        huaweiLteCellMO_df['HoPriority']='32'
        huaweiLteCellMO_df.loc[huaweiLteCellMO_df['SectorName'].isin(umtsSectorList),'HoPriority']='20'
        lteCellData_df=huaweiLteCellMO_df.copy()
        allData_df=lteCellData_df.merge(gsmCellData_df,how='left',left_on='SectorName',right_on='CELLNAME')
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
            finalData_df=finalData_df[(finalData_df['lteSiteName']!='')&(finalData_df['SectorName']!='')&(finalData_df['CellName']!='')&(finalData_df['LocalCellId']!='')&(finalData_df['DlEarfcn']!='')&(finalData_df['HoPriority']!='')&(finalData_df['LAC']!='')&(finalData_df['CI']!='')&(finalData_df['NCC']!='')&(finalData_df['BCC']!='')&(finalData_df['FREQ']!='')].copy()
        if len(finalData_df)>0:
            finalData_df=finalData_df.drop_duplicates()
            finalData_df.reset_index(inplace=True,drop=True)
            command1_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            command1_df=command1_df.drop_duplicates()
            command1_df.reset_index(inplace=True,drop=True)
            command1_df['LocalCellIdindex']=command1_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command1_df=command1_df.sort_values('LocalCellIdindex')
            command1_df.reset_index(inplace=True,drop=True)
            command1_df['command']='ADD GERANNFREQGROUP:LOCALCELLID='+command1_df['LocalCellId']+',BCCHGROUPID=0,GERANVERSION=EDGE,STARTINGARFCN=86,BANDINDICATOR=GSM_dcs1800,CELLRESELPRIORITYCFGIND=CFG,PMAXGERANCFGIND=NOT_CFG,QRXLEVMIN=6,THRESHXHIGH=6,THRESHXLOW=6;'
            command2_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            command2_df=command2_df.drop_duplicates()
            command2_df.reset_index(inplace=True,drop=True)
            command2_df['LocalCellIdindex']=command2_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command2_df=command2_df.sort_values('LocalCellIdindex')
            command2_df.reset_index(inplace=True,drop=True)
            command2_df['command']='ADD GERANNFREQGROUP:LOCALCELLID='+command2_df['LocalCellId']+',BCCHGROUPID=1,GERANVERSION=EDGE,STARTINGARFCN=673,BANDINDICATOR=GSM_dcs1800,CELLRESELPRIORITYCFGIND=CFG,PMAXGERANCFGIND=NOT_CFG,QRXLEVMIN=6,THRESHXHIGH=6,THRESHXLOW=6;'
            tempCommand3_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            tempCommand3_df=tempCommand3_df.drop_duplicates()
            tempCommand3_df.reset_index(inplace=True,drop=True)
            tempCommand3_df['LocalCellIdindex']=tempCommand3_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            tempCommand3_df=tempCommand3_df.sort_values('LocalCellIdindex')
            tempCommand3_df.reset_index(inplace=True,drop=True)
            gsm900BcchFreq_df=pd.DataFrame({'Freq':gsm900BcchFreqList})
            command3_df=tempCommand3_df.assign(key=1).merge(gsm900BcchFreq_df.assign(key=1),on='key').drop('key',axis=1)
            command3_df['command']='ADD GERANNFREQGROUPARFCN:LOCALCELLID='+command3_df['LocalCellId']+',BCCHGROUPID=0,GERANARFCN='+command3_df['Freq']+';'
            tempCommand4_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            tempCommand4_df=tempCommand4_df.drop_duplicates()
            tempCommand4_df.reset_index(inplace=True,drop=True)
            tempCommand4_df['LocalCellIdindex']=tempCommand4_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            tempCommand4_df=tempCommand4_df.sort_values('LocalCellIdindex')
            tempCommand4_df.reset_index(inplace=True,drop=True)
            gsm1800BcchFreq_df=pd.DataFrame({'Freq':gsm1800BcchFreqList})
            command4_df=tempCommand4_df.assign(key=1).merge(gsm1800BcchFreq_df.assign(key=1),on='key').drop('key',axis=1)
            command4_df['command']='ADD GERANNFREQGROUPARFCN:LOCALCELLID='+command4_df['LocalCellId']+',BCCHGROUPID=0,GERANARFCN='+command4_df['Freq']+';'
            command5_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            command5_df=command5_df.drop_duplicates()
            command5_df.reset_index(inplace=True,drop=True)
            command5_df['LocalCellIdindex']=command5_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command5_df=command5_df.sort_values('LocalCellIdindex')
            command5_df.reset_index(inplace=True,drop=True)
            command5_df['command']='MOD CELLALGOSWITCH:LOCALCELLID='+command5_df['LocalCellId']+',ANRFUNCTIONSWITCH=INTER_RAT_ANR_SW-0;'
            command6_df=finalData_df[['lteSiteName']].copy()
            command6_df=command6_df.drop_duplicates()
            command6_df.reset_index(inplace=True,drop=True)
            command6_df['command']='MOD ENODEBALGOSWITCH:ANRSWITCH=GERANEventAnrSwitch-0;'
            command7_df=pd.DataFrame()
            tempCommand7_df=finalData_df[['lteSiteName']].copy()
            tempCommand7_df=tempCommand7_df.drop_duplicates()
            tempCommand7_df.reset_index(inplace=True,drop=True)
            tempCommand7_df['command']='RMV GERANNCELL:;'
            command7_df=pd.concat([tempCommand7_df,tempCommand7_df,tempCommand7_df,tempCommand7_df,tempCommand7_df,tempCommand7_df,tempCommand7_df,tempCommand7_df,tempCommand7_df],axis=0)
            command7_df=command7_df.sort_values('lteSiteName')
            command7_df.reset_index(inplace=True,drop=True)
            command8_df=pd.DataFrame()
            tempCommand8_df=finalData_df[['lteSiteName']].copy()
            tempCommand8_df=tempCommand8_df.drop_duplicates()
            tempCommand8_df.reset_index(inplace=True,drop=True)
            tempCommand8_df['command']='RMV GERANEXTERNALCELL:;'
            command8_df=pd.concat([tempCommand8_df,tempCommand8_df,tempCommand8_df,tempCommand8_df,tempCommand8_df,tempCommand8_df,tempCommand8_df,tempCommand8_df,tempCommand8_df],axis=0)
            command8_df=command8_df.sort_values('lteSiteName')
            command8_df.reset_index(inplace=True,drop=True)
            command9_df=finalData_df[['lteSiteName','SectorName','CI','LAC','FREQ','NCC','BCC']].copy()
            command9_df=command9_df.drop_duplicates()
            command9_df.reset_index(inplace=True,drop=True)
            command9_df=command9_df.sort_values('SectorName')
            command9_df.reset_index(inplace=True,drop=True)
            command9_df['command']='ADD GERANEXTERNALCELL:MCC="432",MNC="11",GERANCELLID='+command9_df['CI']+',LAC='+command9_df['LAC']+',GERANARFCN='+command9_df['FREQ']+',NETWORKCOLOURCODE='+command9_df['NCC']+',BASESTATIONCOLOURCODE='+command9_df['BCC']+';'
            command10_df=finalData_df[['lteSiteName','CellName','SectorName','LocalCellId','LAC','CI','HoPriority']].copy()
            command10_df=command10_df.drop_duplicates()
            command10_df.reset_index(inplace=True,drop=True)
            command10_df['LocalCellIdindex']=command10_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command10_df=command10_df.sort_values('LocalCellIdindex')
            command10_df.reset_index(inplace=True,drop=True)
            command10_df['command']='ADD GERANNCELL:LOCALCELLID='+command10_df['LocalCellId']+',MCC="432",MNC="11",LAC='+command10_df['LAC']+',GERANCELLID='+command10_df['CI']+',NORMVFLAG=FORBID_RMV_ENUM,BLINDHOPRIORITY='+command10_df['HoPriority']+',LOCALCELLNAME="'+command10_df['CellName']+'",NEIGHBOURCELLNAME="'+command10_df['SectorName']+'",OVERLAPIND=YES;'
            command11_df=finalData_df[['lteSiteName','LocalCellId']].copy()
            command11_df=command11_df.drop_duplicates()
            command11_df.reset_index(inplace=True,drop=True)
            command11_df['LocalCellIdindex']=command11_df['LocalCellId'].apply(lambda x:(int(float(x)) if isInt(x) else float(x)) if isDecimal(x) else '')
            command11_df=command11_df.sort_values('LocalCellIdindex')
            command11_df.reset_index(inplace=True,drop=True)
            command11_df['command']='MOD CELLALGOSWITCH:LOCALCELLID='+command11_df['LocalCellId']+',ANRFUNCTIONSWITCH=INTER_RAT_ANR_SW-1;'
            command12_df=finalData_df[['lteSiteName']].copy()
            command12_df=command12_df.drop_duplicates()
            command12_df.reset_index(inplace=True,drop=True)
            command12_df['command']='MOD ENODEBALGOSWITCH:ANRSWITCH=GERANEventAnrSwitch-1;'
            allSiteNameList=list(dict.fromkeys(list(finalData_df['lteSiteName'])))
            allSiteNameList.sort()
            finalCommand_df=pd.concat([command1_df,command2_df,command3_df,command4_df,command5_df,command6_df,command7_df,command8_df,command9_df,command10_df,command11_df,command12_df],axis=0)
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
                                    newfile=open('{}/geranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                    newfile.write(fileData)
                                    newfile.close()
                                    fileData,fileNo='',fileNo+1
                                    fileData=tempFileData
                                    tempFileData=dataInLine
                    if len(fileData.encode('utf-8')):
                        if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
                            fileData+=tempFileData
                            newfile=open('{}/geranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
                        else:
                            newfile=open('{}/geranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
                            fileNo+=1
                            fileData=tempFileData
                            newfile=open('{}/geranCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                            newfile.write(fileData)
                            newfile.close()
            # if os.path.exists(tempTxtFileAddress):os.remove(tempTxtFileAddress)
            with zipfile.ZipFile('Export/CM/Huawei/GeranRelation/{}.zip'.format(requestID),'w',zipfile.ZIP_DEFLATED) as zipf:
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
# cmHuaweiGeranRelation('Export/GeranRelation','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b')
# print(time.time()-startTime)
'''
def cmHuaweiGeranRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/LteToGeranRelationAudit'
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
# print(cmHuaweiGeranRelation(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
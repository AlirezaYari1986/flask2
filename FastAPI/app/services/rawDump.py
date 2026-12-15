from app.utils.workers import offload
import sys,os,pymongo,zipfile,time,shutil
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

@offload
def cmDateExport(provinceName:str,vendorName:str,requestID:str):
    try:
        provinceKey=provinceKeyExport(provinceName.lower())
        cmDateList=[]
        folderList=os.listdir('Export/RawDump')
        for item in folderList:
            if (vendorName=='Huawei')&('Huawei_' in item):
                try:cmDateList.append(item.split('_')[1])
                except:continue
            elif (vendorName=='Ericsson')&('Ericsson_' in item):
                try:cmDateList.append(item.split('_')[1])
                except:continue
            elif (vendorName=='Nokia')&('Nokia_' in item):
                try:cmDateList.append(item.split('_')[1])
                except:continue
        cmDateList.sort(reverse=True)
        return('ResponceOK',{'cmDate':cmDateList})
    except:return('ValueError','OperationError')
# startTime=time.time()
# print(cmDateExport('Tehran','Huawei','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(cmDateExport('Tehran','Ericsson','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# # print(cmDateExport('Tehran','Huawei','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
@offload
def cmMoNameExport(provinceName:str,vendorName:str,cmDate:str,requestID:str):
    try:
        provinceKey=provinceKeyExport(provinceName.lower())
        filderAddress='Export/RawDump/{}_{}'.format(vendorName,cmDate)
        folderList=os.listdir(filderAddress)
        if len(folderList)>0:
            fileList_df=pd.DataFrame({'fileName':folderList})
            fileList_df['MOName']=fileList_df['fileName'].str.replace('.zip','')
            OutList=list(dict.fromkeys(list(fileList_df['MOName'])))
            OutList.sort()
            return('ResponceOK',{'moName':OutList})
            # if vendorName=='Ericsson':
            #     fileList_df=pd.DataFrame({'fileName':folderList})
            #     fileList_df['MOName']=fileList_df['fileName'].str.replace('.zip','')
            #     OutList=list(dict.fromkeys(list(fileList_df['MOName'])))
            #     OutList.sort()
            #     return('ResponceOK',{'moName':OutList})
            # elif vendorName=='Huawei':
            #     fileList_df=pd.DataFrame({'fileName':folderList})
            #     fileList_df['MOName']=fileList_df['fileName'].str.replace('({}).csv'.format(cmDate),'')
            #     fileList_df['MOName']=fileList_df['MOName'].str.replace('GSM_','')
            #     fileList_df['MOName']=fileList_df['MOName'].str.replace('UMTS_','')
            #     fileList_df['MOName']=fileList_df['MOName'].str.replace('LTE_','')
            #     OutList=list(dict.fromkeys(list(fileList_df['MOName'])))
            #     OutList.sort()
            #     return('ResponceOK',{'moName':OutList})
        else:return('notFoundData','notFoundData')
    except:return('ValueError','OperationError')
'''
def cmMoNameExport(provinceName:str,vendorName:str,cmDate:str,requestID:str):
    try:
        provinceKey=provinceKeyExport(provinceName.lower())
        filderAddress='Export/RawDump/{}_{}'.format(vendorName,cmDate)
        folderList=os.listdir(filderAddress)
        if len(folderList)>0:
            fileList_df=pd.DataFrame({'fileName':folderList})
            fileList_df['MOName']=fileList_df['fileName'].str.replace('({}).csv'.format(cmDate),'')
            fileList_df['MOName']=fileList_df['MOName'].str.replace('GSM_','')
            fileList_df['MOName']=fileList_df['MOName'].str.replace('UMTS_','')
            fileList_df['MOName']=fileList_df['MOName'].str.replace('LTE_','')
            OutList=list(dict.fromkeys(list(fileList_df['MOName'])))
            OutList.sort()
            return('ResponceOK',{'moName':OutList})
        else:return('notFoundData','notFoundData')
    except:return('ValueError','OperationError')
'''
# startTime=time.time()
# print(cmMoNameExport('Tehran','Huawei','20250302','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# # print(cmMoNameExport('Tehran','Ericsson','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# # print(cmDateExport('Tehran','Huawei','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)

def cmHuaweiRawDumpExport(folderAddress:str,provinceName:str,moName:str,cmDate:str,requestID:str):
    try:
        provinceKey=provinceKeyExport(provinceName.lower())
        folderName,sourceFileName='',''
        folderList=os.listdir('Export/RawDump')
        folderName='Huawei_{}'.format(cmDate)
        folderList=os.listdir('Export/RawDump/{}'.format(folderName))
        for item in folderList:
            if (item=='GSM_{}({}).csv'.format(moName,cmDate)):sourceFileName='GSM_{}({}).csv'.format(moName,cmDate)
            if (item=='UMTS_{}({}).csv'.format(moName,cmDate)):sourceFileName='UMTS_{}({}).csv'.format(moName,cmDate)
            if (item=='LTE_{}({}).csv'.format(moName,cmDate)):sourceFileName='LTE_{}({}).csv'.format(moName,cmDate)
        if sourceFileName!='':shutil.copyfile('Export/RawDump/{}/{}'.format(folderName,sourceFileName),'{}/{}'.format(folderAddress,sourceFileName))
        if (os.path.exists('{}/{}'.format(folderAddress,sourceFileName)))&(sourceFileName!=''):
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('ResponceOK','notFoundFile')
    except:return('ValueError','OperationError')
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230']}
# print(cmHuaweiRawDumpExport('Export/RawDump/ZipFileRepo/1a703a1d-932e-441b-9f9e-0ddafde0c38b','Tehran','EUTRANINTERFREQNCELL','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)

def cmHuaweiLteCellToCellCompare(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        csvFileAddress='{}/cellToCellComparison.csv'.format(folderAddress)
        referenceCellName,targetCellName,cmDate=str(dataFilter['referenceCellName']).upper(),str(dataFilter['targetCellName']).upper(),str(dataFilter['cmDate'])
        if referenceCellName==targetCellName:return('ResponceOK','Cannot compare two identical cells')
        referenceSiteName,targetSiteName,referenceCellKey,targetCellKey=referenceCellName[0:2]+referenceCellName[4:8],targetCellName[0:2]+targetCellName[4:8],referenceCellName[2:4]+referenceCellName[8:],targetCellName[2:4]+targetCellName[8:]
        keyList=['1LA1','1LB1','1LC1','1LD1','1LE1','1LF1','1LG1','1LH1','1LI1','2LA1','2LB1','2LC1','2LD1','2LE1','2LF1','2LG1','2LH1','2LI1','3LA1','3LB1','3LC1','3LD1','3LE1','3LF1','3LG1','3LH1','3LI1','4LA1','4LB1','4LC1','4LD1','4LE1','4LF1','4LG1','4LH1','4LI1','5LA1','5LB1','5LC1','5LD1','5LE1','5LF1','5LG1','5LH1','5LI1','1LA2','1LB2','1LC2','1LD2','1LE2','1LF2','1LG2','1LH2','1LI2','2LA2','2LB2','2LC2','2LD2','2LE2','2LF2','2LG2','2LH2','2LI2','3LA2','3LB2','3LC2','3LD2','3LE2','3LF2','3LG2','3LH2','3LI2','4LA2','4LB2','4LC2','4LD2','4LE2','4LF2','4LG2','4LH2','4LI2','5LA2','5LB2','5LC2','5LD2','5LE2','5LF2','5LG2','5LH2','5LI2','1LA3','1LB3','1LC3','1LD3','1LE3','1LF3','1LG3','1LH3','1LI3','2LA3','2LB3','2LC3','2LD3','2LE3','2LF3','2LG3','2LH3','2LI3','3LA3','3LB3','3LC3','3LD3','3LE3','3LF3','3LG3','3LH3','3LI3','4LA3','4LB3','4LC3','4LD3','4LE3','4LF3','4LG3','4LH3','4LI3','5LA3','5LB3','5LC3','5LD3','5LE3','5LF3','5LG3','5LH3','5LI3','1LA4','1LB4','1LC4','1LD4','1LE4','1LF4','1LG4','1LH4','1LI4','2LA4','2LB4','2LC4','2LD4','2LE4','2LF4','2LG4','2LH4','2LI4','3LA4','3LB4','3LC4','3LD4','3LE4','3LF4','3LG4','3LH4','3LI4','4LA4','4LB4','4LC4','4LD4','4LE4','4LF4','4LG4','4LH4','4LI4','5LA4','5LB4','5LC4','5LD4','5LE4','5LF4','5LG4','5LH4','5LI4','1LA5','1LB5','1LC5','1LD5','1LE5','1LF5','1LG5','1LH5','1LI5','2LA5','2LB5','2LC5','2LD5','2LE5','2LF5','2LG5','2LH5','2LI5','3LA5','3LB5','3LC5','3LD5','3LE5','3LF5','3LG5','3LH5','3LI5','4LA5','4LB5','4LC5','4LD5','4LE5','4LF5','4LG5','4LH5','4LI5','5LA5','5LB5','5LC5','5LD5','5LE5','5LF5','5LG5','5LH5','5LI5']
        cellIdList=['1','2','3','4','5','6','7','8','9','11','12','13','14','15','16','17','18','19','21','22','23','24','25','26','27','28','29','31','32','33','34','35','36','37','38','39','41','42','43','44','45','46','47','48','49','51','52','53','54','55','56','57','58','59','61','62','63','64','65','66','67','68','69','71','72','73','74','75','76','77','78','79','81','82','83','84','85','86','87','88','89','91','92','93','94','95','96','97','98','99','101','102','103','104','105','106','107','108','109','111','112','113','114','115','116','117','118','119','121','122','123','124','125','126','127','128','129','131','132','133','134','135','136','137','138','139','141','142','143','144','145','146','147','148','149','151','152','153','154','155','156','157','158','159','161','162','163','164','165','166','167','168','169','171','172','173','174','175','176','177','178','179','181','182','183','184','185','186','187','188','189','191','192','193','194','195','196','197','198','199','201','202','203','204','205','206','207','208','209','211','212','213','214','215','216','217','218','219','221','222','223','224','225','226','227','228','229','231','232','233','234','235','236','237','238','239','241','242','243','244','245','246','247','248','249']
        df=pd.DataFrame({'tecKey':keyList,'cellid':cellIdList})
        sourceCellDict=df[df['tecKey']==referenceCellKey].to_dict(orient='records')
        targetCellDict=df[df['tecKey']==targetCellKey].to_dict(orient='records')
        referenceCellId,targetCellId=str(sourceCellDict[0]['cellid']),str(targetCellDict[0]['cellid'])
        final_df=pd.DataFrame()
        collectionList=myclient['Huawei_{}'.format(cmDate)].list_collection_names()
        collectionList[:]=[item for item in collectionList if item.startswith('LTE_')]
        if len(collectionList)<1:return('ResponceOK','NoData')
        moDictList=list(myclient['Huawei_{}'.format(cmDate)]['LTE_CELL'].find({'$or':[{'$and':[{'siteName':referenceSiteName},{'LocalCellId':referenceCellId}]},{'$and':[{'siteName':targetSiteName},{'LocalCellId':targetCellId}]}]},{'_id':False,'siteName':True,'LocalCellId':True}))
        if len(moDictList)>0:
            testSiteNameList=list(pd.DataFrame(moDictList)['siteName'])
            if (referenceSiteName not in testSiteNameList):return('ResponceOK','Reference cell not in Dump')
            elif (targetSiteName not in testSiteNameList):return('ResponceOK','Target cell not in Dump')
        else:return('ResponceOK','NoData')
        for element in collectionList:
            if element in ['LTE_EUTRANINTERFREQNCELL','LTE_EUTRANEXTERNALCELL']:continue
            moDictList=list(myclient['Huawei_{}'.format(cmDate)][element].find({'$or':[{'$and':[{'siteName':referenceSiteName},{'LocalCellId':referenceCellId}]},{'$and':[{'siteName':targetSiteName},{'LocalCellId':targetCellId}]}]},{'_id':False,'cmDate':False}))
            if len(moDictList)<1:continue
            moData_df=pd.DataFrame(moDictList)
            moData_df.fillna('',inplace=True)
            moData_df=moData_df.drop_duplicates()
            moData_df.reset_index(inplace=True,drop=True)
            if (referenceSiteName not in list(moData_df['siteName'])) or (targetSiteName not in list(moData_df['siteName'])):continue
            if len(moData_df['MO'])==2:
                moData_df['indexColumn']=moData_df['siteName']+'_'+moData_df['LocalCellId']
                moData_df=moData_df.set_index('indexColumn')
                transposed_df=moData_df.transpose()
                transposed_df=transposed_df.reset_index()
                transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                transposed_df['moName']=element.split('LTE_')[1]
                transposed_df['targetObjectIdentity']='CellName={}'.format(targetCellName)
                transposed_df['referenceObjectIdentity']='CellName={}'.format(referenceCellName)
                transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                transposed_df.reset_index(inplace=True,drop=True)
                final_df=pd.concat([final_df,transposed_df],axis=0)
            else:
                if element in ['LTE_CELLCESCHCFG','LTE_CELLRACHCECFG','LTE_CEPUCCHCFG','LTE_CERACHCFG','LTE_EMTCCESCHCFG']:
                    coverageLevelList=list(dict.fromkeys(list(moData_df['CoverageLevel'])))
                    for item in coverageLevelList:
                        temp_df=moData_df[moData_df['CoverageLevel']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},CoverageLevel={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},CoverageLevel={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_CELLQCIPARA','LTE_CELLQCIPARAEXTENSION','LTE_ENBCELLQCIRSVDPARA']:
                    cqiList=list(dict.fromkeys(list(moData_df['Qci'])))
                    for item in cqiList:
                        temp_df=moData_df[moData_df['Qci']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},Qci={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},Qci={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_DRXPARAGROUP']:
                    drxParaGroupList=list(dict.fromkeys(list(moData_df['DrxParaGroupId'])))
                    for item in drxParaGroupList:
                        temp_df=moData_df[moData_df['DrxParaGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},DrxParaGroupId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},DrxParaGroupId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_UESPECDRXPARAGROUP']:
                    drxParaGroupList=list(dict.fromkeys(list(moData_df['DrxParaGroupIndex'])))
                    for item in drxParaGroupList:
                        temp_df=moData_df[moData_df['DrxParaGroupIndex']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},DrxParaGroupIndex={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},DrxParaGroupIndex={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_EMTCSIBCONFIG']:
                    emtcSibList=list(dict.fromkeys(list(moData_df['EmtcSibId'])))
                    for item in emtcSibList:
                        temp_df=moData_df[moData_df['EmtcSibId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},EmtcSibId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},EmtcSibId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_EUTRANINTERNFREQ']:
                    dlEarfcnList=list(dict.fromkeys(list(moData_df['DlEarfcn'])))
                    for item in dlEarfcnList:
                        temp_df=moData_df[moData_df['DlEarfcn']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},DlEarfcn={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},DlEarfcn={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_GERANNFREQGROUP']:
                    bcchGroupIdList=list(dict.fromkeys(list(moData_df['BcchGroupId'])))
                    for item in bcchGroupIdList:
                        temp_df=moData_df[moData_df['BcchGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},BcchGroupId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},BcchGroupId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERRATHOCOMMGROUP']:
                    interRatHoCommGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoCommGroupId'])))
                    for item in interRatHoCommGroupIdList:
                        temp_df=moData_df[moData_df['InterRatHoCommGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},InterRatHoCommGroupId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},InterRatHoCommGroupId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERRATHOGERANGROUP']:
                    interRatHoGeranGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoGeranGroupId'])))
                    for item in interRatHoGeranGroupIdList:
                        temp_df=moData_df[moData_df['InterRatHoGeranGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},InterRatHoGeranGroupId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},InterRatHoGeranGroupId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERRATHOUTRANGROUP']:
                    interRatHoUtranGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoUtranGroupId'])))
                    for item in interRatHoUtranGroupIdList:
                        temp_df=moData_df[moData_df['InterRatHoUtranGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},InterRatHoUtranGroupId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},InterRatHoUtranGroupId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_NCELLPARACFG']:
                    ratTypeList=list(dict.fromkeys(list(moData_df['RatType'])))
                    for item in ratTypeList:
                        temp_df=moData_df[moData_df['RatType']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},RatType={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},RatType={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_UTRANNFREQ']:
                    utranDlArfcnList=list(dict.fromkeys(list(moData_df['UtranDlArfcn'])))
                    for item in utranDlArfcnList:
                        temp_df=moData_df[moData_df['UtranDlArfcn']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},UtranDlArfcn={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},UtranDlArfcn={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERFREQHOGROUP']:
                    interFreqHoGroupIdList=list(dict.fromkeys(list(moData_df['InterFreqHoGroupId'])))
                    for item in interFreqHoGroupIdList:
                        temp_df=moData_df[moData_df['InterFreqHoGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={},InterFreqHoGroupId={}'.format(targetCellName,item)
                        transposed_df['referenceObjectIdentity']='CellName={},InterFreqHoGroupId={}'.format(referenceCellName,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
                        transposed_df=transposed_df[(transposed_df[referenceCellName]!=transposed_df[targetCellName])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
            final_df.reset_index(inplace=True,drop=True)
        if len(final_df)>0:
            final_df.to_csv(csvFileAddress,index=False)
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        return('ResponceOK','ResponceOK')
    except:return('ValueError','OperationError')
# if __name__=='__main__':
#     startTime=time.time()
#     reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l1857a1','cmDate':'20250729'}
#     # reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l1053a1','cmDate':'20250729'}
#     reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l0147a1','cmDate':'20250729'}
#     print(cmHuaweiLteCellToCellCompare('Export/RawDump/ZipFileRepo/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
#     print(time.time()-startTime)

def cmHuaweiLteCellIn2DateCompare(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        csvFileAddress='{}/OneCellIn2DateComparison.csv'.format(folderAddress)
        {'provinceName':'Tehran','cellName':'th1l0147a1','firstDate':'20250729','secondDate':'20250713'}
        cellName,firstDate,secondDate=str(dataFilter['cellName']).upper(),str(dataFilter['firstDate']),str(dataFilter['secondDate'])
        if firstDate==secondDate:return('ResponceOK','Cannot compare the same cell on the same date')
        siteName,cellKey=cellName[0:2]+cellName[4:8],cellName[2:4]+cellName[8:]
        keyList=['1LA1','1LB1','1LC1','1LD1','1LE1','1LF1','1LG1','1LH1','1LI1','2LA1','2LB1','2LC1','2LD1','2LE1','2LF1','2LG1','2LH1','2LI1','3LA1','3LB1','3LC1','3LD1','3LE1','3LF1','3LG1','3LH1','3LI1','4LA1','4LB1','4LC1','4LD1','4LE1','4LF1','4LG1','4LH1','4LI1','5LA1','5LB1','5LC1','5LD1','5LE1','5LF1','5LG1','5LH1','5LI1','1LA2','1LB2','1LC2','1LD2','1LE2','1LF2','1LG2','1LH2','1LI2','2LA2','2LB2','2LC2','2LD2','2LE2','2LF2','2LG2','2LH2','2LI2','3LA2','3LB2','3LC2','3LD2','3LE2','3LF2','3LG2','3LH2','3LI2','4LA2','4LB2','4LC2','4LD2','4LE2','4LF2','4LG2','4LH2','4LI2','5LA2','5LB2','5LC2','5LD2','5LE2','5LF2','5LG2','5LH2','5LI2','1LA3','1LB3','1LC3','1LD3','1LE3','1LF3','1LG3','1LH3','1LI3','2LA3','2LB3','2LC3','2LD3','2LE3','2LF3','2LG3','2LH3','2LI3','3LA3','3LB3','3LC3','3LD3','3LE3','3LF3','3LG3','3LH3','3LI3','4LA3','4LB3','4LC3','4LD3','4LE3','4LF3','4LG3','4LH3','4LI3','5LA3','5LB3','5LC3','5LD3','5LE3','5LF3','5LG3','5LH3','5LI3','1LA4','1LB4','1LC4','1LD4','1LE4','1LF4','1LG4','1LH4','1LI4','2LA4','2LB4','2LC4','2LD4','2LE4','2LF4','2LG4','2LH4','2LI4','3LA4','3LB4','3LC4','3LD4','3LE4','3LF4','3LG4','3LH4','3LI4','4LA4','4LB4','4LC4','4LD4','4LE4','4LF4','4LG4','4LH4','4LI4','5LA4','5LB4','5LC4','5LD4','5LE4','5LF4','5LG4','5LH4','5LI4','1LA5','1LB5','1LC5','1LD5','1LE5','1LF5','1LG5','1LH5','1LI5','2LA5','2LB5','2LC5','2LD5','2LE5','2LF5','2LG5','2LH5','2LI5','3LA5','3LB5','3LC5','3LD5','3LE5','3LF5','3LG5','3LH5','3LI5','4LA5','4LB5','4LC5','4LD5','4LE5','4LF5','4LG5','4LH5','4LI5','5LA5','5LB5','5LC5','5LD5','5LE5','5LF5','5LG5','5LH5','5LI5']
        cellIdList=['1','2','3','4','5','6','7','8','9','11','12','13','14','15','16','17','18','19','21','22','23','24','25','26','27','28','29','31','32','33','34','35','36','37','38','39','41','42','43','44','45','46','47','48','49','51','52','53','54','55','56','57','58','59','61','62','63','64','65','66','67','68','69','71','72','73','74','75','76','77','78','79','81','82','83','84','85','86','87','88','89','91','92','93','94','95','96','97','98','99','101','102','103','104','105','106','107','108','109','111','112','113','114','115','116','117','118','119','121','122','123','124','125','126','127','128','129','131','132','133','134','135','136','137','138','139','141','142','143','144','145','146','147','148','149','151','152','153','154','155','156','157','158','159','161','162','163','164','165','166','167','168','169','171','172','173','174','175','176','177','178','179','181','182','183','184','185','186','187','188','189','191','192','193','194','195','196','197','198','199','201','202','203','204','205','206','207','208','209','211','212','213','214','215','216','217','218','219','221','222','223','224','225','226','227','228','229','231','232','233','234','235','236','237','238','239','241','242','243','244','245','246','247','248','249']
        df=pd.DataFrame({'tecKey':keyList,'cellid':cellIdList})
        cellDict=df[df['tecKey']==cellKey].to_dict(orient='records')
        cellId=str(cellDict[0]['cellid'])
        final_df=pd.DataFrame()
        firstDateCollectionList=myclient['Huawei_{}'.format(firstDate)].list_collection_names()
        secondDateCollectionList=myclient['Huawei_{}'.format(secondDate)].list_collection_names()
        firstDateCollectionList[:]=[item for item in firstDateCollectionList if item.startswith('LTE_')]
        secondDateCollectionList[:]=[item for item in secondDateCollectionList if item.startswith('LTE_')]
        if len(firstDateCollectionList)<1:return('ResponceOK','NoData available for the cell on the first date.')
        if len(secondDateCollectionList)<1:return('ResponceOK','NoData available for the cell on the second date.')
        moDictList=list(myclient['Huawei_{}'.format(firstDate)]['LTE_CELL'].find({'$and':[{'siteName':siteName},{'LocalCellId':cellId}]},{'_id':False,'siteName':True,'LocalCellId':True}))
        if len(moDictList)>0:
            testSiteNameList=list(pd.DataFrame(moDictList)['siteName'])
            if (siteName not in testSiteNameList):return('ResponceOK','NoData available for the cell on the first date.')
        else:return('ResponceOK','NoData available for the cell on the first date.')
        moDictList=list(myclient['Huawei_{}'.format(secondDate)]['LTE_CELL'].find({'$and':[{'siteName':siteName},{'LocalCellId':cellId}]},{'_id':False,'siteName':True,'LocalCellId':True}))
        if len(moDictList)>0:
            testSiteNameList=list(pd.DataFrame(moDictList)['siteName'])
            if (siteName not in testSiteNameList):return('ResponceOK','NoData available for the cell on the second date.')
        else:return('ResponceOK','NoData available for the cell on the second date.')
        collectionList=list(set(firstDateCollectionList)&set(secondDateCollectionList))
        for element in collectionList:
            if element in ['LTE_EUTRANINTERFREQNCELL','LTE_EUTRANEXTERNALCELL']:continue
            moDictList=[]
            for item in [firstDate,secondDate]:
                moDictList+=list(myclient['Huawei_{}'.format(item)][element].find({'$and':[{'siteName':siteName},{'LocalCellId':cellId}]},{'_id':False}))
            if len(moDictList)<1:continue
            moData_df=pd.DataFrame(moDictList)
            moData_df.fillna('',inplace=True)
            moData_df=moData_df.drop_duplicates()
            moData_df.reset_index(inplace=True,drop=True)
            if (firstDate not in list(moData_df['CMDate'])) or (secondDate not in list(moData_df['CMDate'])):continue
            if len(moData_df['MO'])==2:
                moData_df['indexColumn']=moData_df['siteName']+'_'+moData_df['CMDate']
                moData_df=moData_df.set_index('indexColumn')
                transposed_df=moData_df.transpose()
                transposed_df=transposed_df.reset_index()
                transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                transposed_df['moName']=element.split('LTE_')[1]
                transposed_df['referenceDateIdentity']='Date={}'.format(firstDate)
                transposed_df['targetDateIdentity']='Date={}'.format(secondDate)
                transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                transposed_df.reset_index(inplace=True,drop=True)
                final_df=pd.concat([final_df,transposed_df],axis=0)
            else:
                if element in ['LTE_CELLCESCHCFG','LTE_CELLRACHCECFG','LTE_CEPUCCHCFG','LTE_CERACHCFG','LTE_EMTCCESCHCFG']:
                    coverageLevelList=list(dict.fromkeys(list(moData_df['CoverageLevel'])))
                    for item in coverageLevelList:
                        temp_df=moData_df[moData_df['CoverageLevel']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='Date={},CoverageLevel={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='Date={},CoverageLevel={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_CELLQCIPARA','LTE_CELLQCIPARAEXTENSION','LTE_ENBCELLQCIRSVDPARA']:
                    cqiList=list(dict.fromkeys(list(moData_df['Qci'])))
                    for item in cqiList:
                        temp_df=moData_df[moData_df['Qci']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},Qci={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},Qci={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_DRXPARAGROUP']:
                    drxParaGroupList=list(dict.fromkeys(list(moData_df['DrxParaGroupId'])))
                    for item in drxParaGroupList:
                        temp_df=moData_df[moData_df['DrxParaGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},DrxParaGroupId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},DrxParaGroupId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_UESPECDRXPARAGROUP']:
                    drxParaGroupList=list(dict.fromkeys(list(moData_df['DrxParaGroupIndex'])))
                    for item in drxParaGroupList:
                        temp_df=moData_df[moData_df['DrxParaGroupIndex']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},DrxParaGroupIndex={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},DrxParaGroupIndex={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_EMTCSIBCONFIG']:
                    emtcSibList=list(dict.fromkeys(list(moData_df['EmtcSibId'])))
                    for item in emtcSibList:
                        temp_df=moData_df[moData_df['EmtcSibId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},EmtcSibId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},EmtcSibId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_EUTRANINTERNFREQ']:
                    dlEarfcnList=list(dict.fromkeys(list(moData_df['DlEarfcn'])))
                    for item in dlEarfcnList:
                        temp_df=moData_df[moData_df['DlEarfcn']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},DlEarfcn={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},DlEarfcn={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_GERANNFREQGROUP']:
                    bcchGroupIdList=list(dict.fromkeys(list(moData_df['BcchGroupId'])))
                    for item in bcchGroupIdList:
                        temp_df=moData_df[moData_df['BcchGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},BcchGroupId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},BcchGroupId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERRATHOCOMMGROUP']:
                    interRatHoCommGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoCommGroupId'])))
                    for item in interRatHoCommGroupIdList:
                        temp_df=moData_df[moData_df['InterRatHoCommGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},InterRatHoCommGroupId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},InterRatHoCommGroupId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERRATHOGERANGROUP']:
                    interRatHoGeranGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoGeranGroupId'])))
                    for item in interRatHoGeranGroupIdList:
                        temp_df=moData_df[moData_df['InterRatHoGeranGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},InterRatHoGeranGroupId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},InterRatHoGeranGroupId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERRATHOUTRANGROUP']:
                    interRatHoUtranGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoUtranGroupId'])))
                    for item in interRatHoUtranGroupIdList:
                        temp_df=moData_df[moData_df['InterRatHoUtranGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},InterRatHoUtranGroupId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},InterRatHoUtranGroupId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_NCELLPARACFG']:
                    ratTypeList=list(dict.fromkeys(list(moData_df['RatType'])))
                    for item in ratTypeList:
                        temp_df=moData_df[moData_df['RatType']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},RatType={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},RatType={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_UTRANNFREQ']:
                    utranDlArfcnList=list(dict.fromkeys(list(moData_df['UtranDlArfcn'])))
                    for item in utranDlArfcnList:
                        temp_df=moData_df[moData_df['UtranDlArfcn']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},UtranDlArfcn={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},UtranDlArfcn={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                elif element in ['LTE_INTERFREQHOGROUP']:
                    interFreqHoGroupIdList=list(dict.fromkeys(list(moData_df['InterFreqHoGroupId'])))
                    for item in interFreqHoGroupIdList:
                        temp_df=moData_df[moData_df['InterFreqHoGroupId']==str(item)].copy()
                        temp_df.reset_index(inplace=True,drop=True)
                        if len(temp_df['MO'])!=2:continue
                        temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['CMDate']
                        temp_df=temp_df.set_index('indexColumn')
                        transposed_df=temp_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['referenceDateIdentity']='CellName={},InterFreqHoGroupId={}'.format(firstDate,item)
                        transposed_df['targetDateIdentity']='CellName={},InterFreqHoGroupId={}'.format(secondDate,item)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        transposed_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(siteName,firstDate):'referenceDate','{}_{}'.format(siteName,secondDate):'targetDate'},inplace=True)
                        transposed_df=transposed_df.reindex(columns=['referenceDateIdentity','moName','Parameter','referenceDate','targetDate','targetDateIdentity'])
                        transposed_df=transposed_df[(transposed_df['referenceDate']!=transposed_df['targetDate'])&(transposed_df['Parameter']!='LocalCellId')].copy()
                        transposed_df.reset_index(inplace=True,drop=True)
                        final_df=pd.concat([final_df,transposed_df],axis=0)
            final_df.reset_index(inplace=True,drop=True)
        if len(final_df)>0:
            final_df.to_csv(csvFileAddress,index=False)
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        return('ResponceOK','ResponceOK')
    except:return('ValueError','OperationError')
# if __name__=='__main__':
#     startTime=time.time()
#     reqBody={'provinceName':'Tehran','cellName':'th5l0719d1','firstDate':'20250729','secondDate':'20250713'}
#     # reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l1053a1','cmDate':'20250729'}
#     # reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l0147a1','cmDate':'20250729'}
#     print(cmHuaweiLteCellIn2DateCompare('Export/RawDump/ZipFileRepo/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
#     print(time.time()-startTime)

def cmHuaweiLteCellToCellCompareOld(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        csvFileAddress='{}/cellToCellComparison.csv'.format(folderAddress)
        referenceCellName,targetCellName,cmDate=str(dataFilter['referenceCellName']).upper(),str(dataFilter['targetCellName']).upper(),str(dataFilter['cmDate']).upper()
        referenceSiteName,targetSiteName,referenceCellKey,targetCellKey=referenceCellName[0:2]+referenceCellName[4:8],targetCellName[0:2]+targetCellName[4:8],referenceCellName[2:4]+referenceCellName[8:],targetCellName[2:4]+targetCellName[8:]
        keyList=['1LA1','1LB1','1LC1','1LD1','1LE1','1LF1','1LG1','1LH1','1LI1','2LA1','2LB1','2LC1','2LD1','2LE1','2LF1','2LG1','2LH1','2LI1','3LA1','3LB1','3LC1','3LD1','3LE1','3LF1','3LG1','3LH1','3LI1','4LA1','4LB1','4LC1','4LD1','4LE1','4LF1','4LG1','4LH1','4LI1','5LA1','5LB1','5LC1','5LD1','5LE1','5LF1','5LG1','5LH1','5LI1','1LA2','1LB2','1LC2','1LD2','1LE2','1LF2','1LG2','1LH2','1LI2','2LA2','2LB2','2LC2','2LD2','2LE2','2LF2','2LG2','2LH2','2LI2','3LA2','3LB2','3LC2','3LD2','3LE2','3LF2','3LG2','3LH2','3LI2','4LA2','4LB2','4LC2','4LD2','4LE2','4LF2','4LG2','4LH2','4LI2','5LA2','5LB2','5LC2','5LD2','5LE2','5LF2','5LG2','5LH2','5LI2','1LA3','1LB3','1LC3','1LD3','1LE3','1LF3','1LG3','1LH3','1LI3','2LA3','2LB3','2LC3','2LD3','2LE3','2LF3','2LG3','2LH3','2LI3','3LA3','3LB3','3LC3','3LD3','3LE3','3LF3','3LG3','3LH3','3LI3','4LA3','4LB3','4LC3','4LD3','4LE3','4LF3','4LG3','4LH3','4LI3','5LA3','5LB3','5LC3','5LD3','5LE3','5LF3','5LG3','5LH3','5LI3','1LA4','1LB4','1LC4','1LD4','1LE4','1LF4','1LG4','1LH4','1LI4','2LA4','2LB4','2LC4','2LD4','2LE4','2LF4','2LG4','2LH4','2LI4','3LA4','3LB4','3LC4','3LD4','3LE4','3LF4','3LG4','3LH4','3LI4','4LA4','4LB4','4LC4','4LD4','4LE4','4LF4','4LG4','4LH4','4LI4','5LA4','5LB4','5LC4','5LD4','5LE4','5LF4','5LG4','5LH4','5LI4','1LA5','1LB5','1LC5','1LD5','1LE5','1LF5','1LG5','1LH5','1LI5','2LA5','2LB5','2LC5','2LD5','2LE5','2LF5','2LG5','2LH5','2LI5','3LA5','3LB5','3LC5','3LD5','3LE5','3LF5','3LG5','3LH5','3LI5','4LA5','4LB5','4LC5','4LD5','4LE5','4LF5','4LG5','4LH5','4LI5','5LA5','5LB5','5LC5','5LD5','5LE5','5LF5','5LG5','5LH5','5LI5']
        cellIdList=['1','2','3','4','5','6','7','8','9','11','12','13','14','15','16','17','18','19','21','22','23','24','25','26','27','28','29','31','32','33','34','35','36','37','38','39','41','42','43','44','45','46','47','48','49','51','52','53','54','55','56','57','58','59','61','62','63','64','65','66','67','68','69','71','72','73','74','75','76','77','78','79','81','82','83','84','85','86','87','88','89','91','92','93','94','95','96','97','98','99','101','102','103','104','105','106','107','108','109','111','112','113','114','115','116','117','118','119','121','122','123','124','125','126','127','128','129','131','132','133','134','135','136','137','138','139','141','142','143','144','145','146','147','148','149','151','152','153','154','155','156','157','158','159','161','162','163','164','165','166','167','168','169','171','172','173','174','175','176','177','178','179','181','182','183','184','185','186','187','188','189','191','192','193','194','195','196','197','198','199','201','202','203','204','205','206','207','208','209','211','212','213','214','215','216','217','218','219','221','222','223','224','225','226','227','228','229','231','232','233','234','235','236','237','238','239','241','242','243','244','245','246','247','248','249']
        df=pd.DataFrame({'tecKey':keyList,'cellid':cellIdList})
        sourceCellDict=df[df['tecKey']==referenceCellKey].to_dict(orient='records')
        targetCellDict=df[df['tecKey']==targetCellKey].to_dict(orient='records')
        referenceCellId,targetCellId=str(sourceCellDict[0]['cellid']),str(targetCellDict[0]['cellid'])
        final_df=pd.DataFrame()
        collectionList=myclient['Huawei_{}'.format(cmDate)].list_collection_names()
        print(len(collectionList))
        for element in collectionList:
            if 'LTE_'==element[0:4]:
                moDictList=list(myclient['Huawei_{}'.format(cmDate)][element].find({'$or':[{'$and':[{'siteName':referenceSiteName},{'LocalCellId':referenceCellId}]},{'$and':[{'siteName':targetSiteName},{'LocalCellId':targetCellId}]}]},{'_id':False,'cmDate':False}))
                if len(moDictList)>0:
                    moData_df=pd.DataFrame(moDictList)
                    moData_df.fillna('',inplace=True)
                    moData_df=moData_df.drop_duplicates()
                    moData_df.reset_index(inplace=True,drop=True)
                    if len(moData_df['MO'])==2:
                        moData_df['indexColumn']=moData_df['siteName']+'_'+moData_df['LocalCellId']
                        moData_df=moData_df.set_index('indexColumn')
                        transposed_df=moData_df.transpose()
                        transposed_df=transposed_df.reset_index()
                        transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                        transposed_df['moName']=element.split('LTE_')[1]
                        transposed_df['targetObjectIdentity']='CellName={}'.format(targetCellName)
                        transposed_df['referenceObjectIdentity']='CellName={}'.format(referenceCellName)
                        transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                        final_df=pd.concat([final_df,transposed_df],axis=0)
                    else:
                        if ((element=='LTE_CELLCESCHCFG')|(element=='LTE_CELLRACHCECFG')|(element=='LTE_CEPUCCHCFG')|(element=='LTE_CERACHCFG')|(element=='LTE_EMTCCESCHCFG')):
                            coverageLevelList=list(dict.fromkeys(list(moData_df['CoverageLevel'])))
                            for item in coverageLevelList:
                                temp_df=moData_df[moData_df['CoverageLevel']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},CoverageLevel={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},CoverageLevel={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_CELLQCIPARA')|(element=='LTE_CELLQCIPARAEXTENSION')|(element=='LTE_ENBCELLQCIRSVDPARA')):
                            cqiList=list(dict.fromkeys(list(moData_df['Qci'])))
                            for item in cqiList:
                                temp_df=moData_df[moData_df['Qci']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},Qci={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},Qci={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_DRXPARAGROUP')):
                            drxParaGroupList=list(dict.fromkeys(list(moData_df['DrxParaGroupId'])))
                            for item in drxParaGroupList:
                                temp_df=moData_df[moData_df['DrxParaGroupId']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},DrxParaGroupId={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},DrxParaGroupId={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_UESPECDRXPARAGROUP')):
                            drxParaGroupList=list(dict.fromkeys(list(moData_df['DrxParaGroupIndex'])))
                            for item in drxParaGroupList:
                                temp_df=moData_df[moData_df['DrxParaGroupIndex']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},DrxParaGroupIndex={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},DrxParaGroupIndex={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_EMTCSIBCONFIG')):
                            emtcSibList=list(dict.fromkeys(list(moData_df['EmtcSibId'])))
                            for item in emtcSibList:
                                temp_df=moData_df[moData_df['EmtcSibId']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},EmtcSibId={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},EmtcSibId={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_EUTRANINTERNFREQ')):
                            dlEarfcnList=list(dict.fromkeys(list(moData_df['DlEarfcn'])))
                            for item in dlEarfcnList:
                                temp_df=moData_df[moData_df['DlEarfcn']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},DlEarfcn={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},DlEarfcn={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_GERANNFREQGROUP')):
                            bcchGroupIdList=list(dict.fromkeys(list(moData_df['BcchGroupId'])))
                            for item in bcchGroupIdList:
                                temp_df=moData_df[moData_df['BcchGroupId']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},BcchGroupId={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},BcchGroupId={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_INTERRATHOCOMMGROUP')):
                            interRatHoCommGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoCommGroupId'])))
                            for item in interRatHoCommGroupIdList:
                                temp_df=moData_df[moData_df['InterRatHoCommGroupId']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},InterRatHoCommGroupId={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},InterRatHoCommGroupId={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_INTERRATHOGERANGROUP')):
                            interRatHoGeranGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoGeranGroupId'])))
                            for item in interRatHoGeranGroupIdList:
                                temp_df=moData_df[moData_df['InterRatHoGeranGroupId']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},InterRatHoGeranGroupId={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},InterRatHoGeranGroupId={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_INTERRATHOUTRANGROUP')):
                            interRatHoUtranGroupIdList=list(dict.fromkeys(list(moData_df['InterRatHoUtranGroupId'])))
                            for item in interRatHoUtranGroupIdList:
                                temp_df=moData_df[moData_df['InterRatHoUtranGroupId']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},InterRatHoUtranGroupId={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},InterRatHoUtranGroupId={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_NCELLPARACFG')):
                            ratTypeList=list(dict.fromkeys(list(moData_df['RatType'])))
                            for item in ratTypeList:
                                temp_df=moData_df[moData_df['RatType']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},RatType={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},RatType={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
                        elif ((element=='LTE_UTRANNFREQ')):
                            utranDlArfcnList=list(dict.fromkeys(list(moData_df['UtranDlArfcn'])))
                            for item in utranDlArfcnList:
                                temp_df=moData_df[moData_df['UtranDlArfcn']==str(item)].copy()
                                temp_df.reset_index(inplace=True,drop=True)
                                if len(temp_df['MO'])==2:
                                    temp_df['indexColumn']=temp_df['siteName']+'_'+temp_df['LocalCellId']
                                    temp_df=temp_df.set_index('indexColumn')
                                    transposed_df=temp_df.transpose()
                                    transposed_df=transposed_df.reset_index()
                                    transposed_df.rename(columns={'index':'ParameterName'},inplace=True)
                                    transposed_df['moName']=element.split('LTE_')[1]
                                    transposed_df['targetObjectIdentity']='CellName={},UtranDlArfcn={}'.format(targetCellName,item)
                                    transposed_df['referenceObjectIdentity']='CellName={},UtranDlArfcn={}'.format(referenceCellName,item)
                                    transposed_df=transposed_df[(transposed_df['ParameterName']!='MO')&(transposed_df['ParameterName']!='siteName')&(transposed_df['ParameterName']!='CMDate')].copy()
                                    final_df=pd.concat([final_df,transposed_df],axis=0)
        if len(final_df)>0:
            final_df.rename(columns={'ParameterName':'Parameter','{}_{}'.format(referenceSiteName,referenceCellId):referenceCellName,'{}_{}'.format(targetSiteName,targetCellId):targetCellName},inplace=True)
            final_df=final_df[(final_df[referenceCellName]!=final_df[targetCellName])&(final_df['Parameter']!='LocalCellId')].copy()
            final_df.reset_index(inplace=True,drop=True)
            final_df=final_df.reindex(columns=['referenceObjectIdentity','moName','Parameter',referenceCellName,targetCellName,'targetObjectIdentity'])
            final_df.to_csv(csvFileAddress,index=False)
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
            return('ResponceOK','ResponceOK')
        else:return('ResponceOK','NoData')
    # except:return('ValueError','OperationError')
# if __name__=='__main__':
#     startTime=time.time()
#     reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l1400a1','cmDate':'20250729'}
#     reqBody={'provinceName':'Tehran','referenceCellName':'th1l0147a1','targetCellName':'th1l1053a1','cmDate':'20250729'}
#     print(cmHuaweiLteCellToCellCompareOld('Export/RawDump/ZipFileRepo/1a703a1d-932e-441b-9f9e-0ddafde0c38b','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
#     print(time.time()-startTime)

@offload
def cmMoExportTable(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        vendorName,MOName,cmDate=reqBody['vendorName'],str(reqBody['MOName']).upper(),reqBody['cmDate']
        siteNameList=[str(element).upper() for element in reqBody['SiteName']]
        dataDictList=[]
        if MOName=='':return('ResponceOK',dataDictList)
        if vendorName=='Ericsson':
            dumpDbName='Ericsson_{}'.format(cmDate)
            if 'ALL' in siteNameList:ericssonMODictList=list(myclient[dumpDbName][MOName].find({},{'_id':False}))
            else:ericssonMODictList=list(myclient[dumpDbName][MOName].find({'MeContext':{'$in':siteNameList}},{'_id':False}))
            if ericssonMODictList:dataDictList=ericssonMODictList
        elif vendorName=='Huawei':
            dumpDbName='Huawei_{}'.format(cmDate)
            collectionList=list(myclient[dumpDbName].list_collection_names())
            for item in collectionList:
                if item=='LTE_{}'.format(MOName):MOName='LTE_{}'.format(MOName)
                elif item=='UMTS_{}'.format(MOName):MOName='UMTS_{}'.format(MOName)
                elif item=='GSM_{}'.format(MOName):MOName='GSM_{}'.format(MOName)
            if 'ALL' in siteNameList:huaweiMODictList=list(myclient[dumpDbName][MOName].find({},{'_id':False}))
            else:huaweiMODictList=list(myclient[dumpDbName][MOName].find({'siteName':{'$in':siteNameList}},{'_id':False}))
            if huaweiMODictList:dataDictList=huaweiMODictList
        return('ResponceOK',dataDictList)
    # except:return('ValueError',[])
# startTime=time.time()
# cmDate='20250916'
# cmDate='20250817'
# # OutputFolderAddress=os.getcwd()+'/Export({})/CM/Ericsson/CA'.format(cmDate)
# # if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(cmMoExportTable('OutputFolderAddress','mongodb://localhost:27017/','Tehran',{'cmDate':cmDate,'vendorName':'Huawei','provinceName':'Tehran','MOName':'','SiteName':['th1857']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
# # {'Data':[]}
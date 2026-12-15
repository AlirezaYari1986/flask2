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
# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# print(cmHuaweiNFreqRelation('Export/CM/Huawei/NFreqRelation','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
# def cmHuaweiNFreqRelationEdith(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
#     # try:
#         tecMap={'1':'1L','2':'1L','3':'1L','4':'1L','5':'1L','6':'1L','7':'1L','8':'1L','9':'1L','11':'2L','12':'2L','13':'2L','14':'2L','15':'2L','16':'2L','17':'2L','18':'2L','19':'2L','21':'3L','22':'3L','23':'3L','24':'3L','25':'3L','26':'3L','27':'3L','28':'3L','29':'3L','31':'4L','32':'4L','33':'4L','34':'4L','35':'4L','36':'4L','37':'4L','38':'4L','39':'4L','41':'5L','42':'5L','43':'5L','44':'5L','45':'5L','46':'5L','47':'5L','48':'5L','49':'5L','51':'1L','52':'1L','53':'1L','54':'1L','55':'1L','56':'1L','57':'1L','58':'1L','59':'1L','61':'2L','62':'2L','63':'2L','64':'2L','65':'2L','66':'2L','67':'2L','68':'2L','69':'2L','71':'3L','72':'3L','73':'3L','74':'3L','75':'3L','76':'3L','77':'3L','78':'3L','79':'3L','81':'4L','82':'4L','83':'4L','84':'4L','85':'4L','86':'4L','87':'4L','88':'4L','89':'4L','91':'5L','92':'5L','93':'5L','94':'5L','95':'5L','96':'5L','97':'5L','98':'5L','99':'5L','101':'1L','102':'1L','103':'1L','104':'1L','105':'1L','106':'1L','107':'1L','108':'1L','109':'1L','111':'2L','112':'2L','113':'2L','114':'2L','115':'2L','116':'2L','117':'2L','118':'2L','119':'2L','121':'3L','122':'3L','123':'3L','124':'3L','125':'3L','126':'3L','127':'3L','128':'3L','129':'3L','131':'4L','132':'4L','133':'4L','134':'4L','135':'4L','136':'4L','137':'4L','138':'4L','139':'4L','141':'5L','142':'5L','143':'5L','144':'5L','145':'5L','146':'5L','147':'5L','148':'5L','149':'5L','151':'1L','152':'1L','153':'1L','154':'1L','155':'1L','156':'1L','157':'1L','158':'1L','159':'1L','161':'2L','162':'2L','163':'2L','164':'2L','165':'2L','166':'2L','167':'2L','168':'2L','169':'2L','171':'3L','172':'3L','173':'3L','174':'3L','175':'3L','176':'3L','177':'3L','178':'3L','179':'3L','181':'4L','182':'4L','183':'4L','184':'4L','185':'4L','186':'4L','187':'4L','188':'4L','189':'4L','191':'5L','192':'5L','193':'5L','194':'5L','195':'5L','196':'5L','197':'5L','198':'5L','199':'5L','201':'1L','202':'1L','203':'1L','204':'1L','205':'1L','206':'1L','207':'1L','208':'1L','209':'1L','211':'2L','212':'2L','213':'2L','214':'2L','215':'2L','216':'2L','217':'2L','218':'2L','219':'2L','221':'3L','222':'3L','223':'3L','224':'3L','225':'3L','226':'3L','227':'3L','228':'3L','229':'3L','231':'4L','232':'4L','233':'4L','234':'4L','235':'4L','236':'4L','237':'4L','238':'4L','239':'4L','241':'5L','242':'5L','243':'5L','244':'5L','245':'5L','246':'5L','247':'5L','248':'5L','249':'5L'}
#         cellIdMap={'1':'A1','2':'B1','3':'C1','4':'D1','5':'E1','6':'F1','7':'G1','8':'H1','9':'I1','11':'A1','12':'B1','13':'C1','14':'D1','15':'E1','16':'F1','17':'G1','18':'H1','19':'I1','21':'A1','22':'B1','23':'C1','24':'D1','25':'E1','26':'F1','27':'G1','28':'H1','29':'I1','31':'A1','32':'B1','33':'C1','34':'D1','35':'E1','36':'F1','37':'G1','38':'H1','39':'I1','41':'A1','42':'B1','43':'C1','44':'D1','45':'E1','46':'F1','47':'G1','48':'H1','49':'I1','51':'A2','52':'B2','53':'C2','54':'D2','55':'E2','56':'F2','57':'G2','58':'H2','59':'I2','61':'A2','62':'B2','63':'C2','64':'D2','65':'E2','66':'F2','67':'G2','68':'H2','69':'I2','71':'A2','72':'B2','73':'C2','74':'D2','75':'E2','76':'F2','77':'G2','78':'H2','79':'I2','81':'A2','82':'B2','83':'C2','84':'D2','85':'E2','86':'F2','87':'G2','88':'H2','89':'I2','91':'A2','92':'B2','93':'C2','94':'D2','95':'E2','96':'F2','97':'G2','98':'H2','99':'I2','101':'A3','102':'B3','103':'C3','104':'D3','105':'E3','106':'F3','107':'G3','108':'H3','109':'I3','111':'A3','112':'B3','113':'C3','114':'D3','115':'E3','116':'F3','117':'G3','118':'H3','119':'I3','121':'A3','122':'B3','123':'C3','124':'D3','125':'E3','126':'F3','127':'G3','128':'H3','129':'I3','131':'A3','132':'B3','133':'C3','134':'D3','135':'E3','136':'F3','137':'G3','138':'H3','139':'I3','141':'A3','142':'B3','143':'C3','144':'D3','145':'E3','146':'F3','147':'G3','148':'H3','149':'I3','151':'A4','152':'B4','153':'C4','154':'D4','155':'E4','156':'F4','157':'G4','158':'H4','159':'I4','161':'A4','162':'B4','163':'C4','164':'D4','165':'E4','166':'F4','167':'G4','168':'H4','169':'I4','171':'A4','172':'B4','173':'C4','174':'D4','175':'E4','176':'F4','177':'G4','178':'H4','179':'I4','181':'A4','182':'B4','183':'C4','184':'D4','185':'E4','186':'F4','187':'G4','188':'H4','189':'I4','191':'A4','192':'B4','193':'C4','194':'D4','195':'E4','196':'F4','197':'G4','198':'H4','199':'I4','201':'A5','202':'B5','203':'C5','204':'D5','205':'E5','206':'F5','207':'G5','208':'H5','209':'I5','211':'A5','212':'B5','213':'C5','214':'D5','215':'E5','216':'F5','217':'G5','218':'H5','219':'I5','221':'A5','222':'B5','223':'C5','224':'D5','225':'E5','226':'F5','227':'G5','228':'H5','229':'I5','231':'A5','232':'B5','233':'C5','234':'D5','235':'E5','236':'F5','237':'G5','238':'H5','239':'I5','241':'A5','242':'B5','243':'C5','244':'D5','245':'E5','246':'F5','247':'G5','248':'H5','249':'I5'}
#         myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
#         provinceKey=provinceKeyExport(provinceName.lower())
#         siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
#         cellSelCsvFileAddress,cellReselCsvFileAddress='{}/CellSelDiscrepancy.csv'.format(folderAddress),'{}/CellReselDiscrepancy.csv'.format(folderAddress)
#         dbNameList=myclient.list_database_names()
#         cmDate,dumpDbName='',''
#         for item in dbNameList:
#             if (str(item)[0:9]=='Huawei_20'):
#                 if cmDate=='':
#                     try:cmDate=int(str(item)[7:])
#                     except:continue
#                 else:
#                     try:
#                         if int(str(item)[7:])>cmDate:cmDate=int(str(item)[7:])
#                     except:continue
#         dumpDbName='Huawei_{}'.format(cmDate)
#         huaweiLteCellMODictList=[]
#         if 'ALL' in siteNameList:huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'DlEarfcn':True}))
#         else:huaweiLteCellMODictList=list(myclient[dumpDbName]['LTE_CELL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'DlEarfcn':True}))
#         if len(huaweiLteCellMODictList):huaweiLteCellMO_df=pd.DataFrame(huaweiLteCellMODictList)
#         else:huaweiLteCellMO_df=pd.DataFrame(columns=['siteName','LocalCellId','DlEarfcn'])
#         huaweiLteCellMO_df['CellName']=enodeBID_df['MeContext'].str[0:2]+enodeBID_df['DestinationLocalCellID'].map(tecMap)+enodeBID_df['DestinationEnodebID'].str[-4:]+enodeBID_df['DestinationLocalCellID'].map(cellIdMap)
        
        
#         print(huaweiLteCellMO_df)
#     #     finalCellSelDiscrepancy_df=pd.DataFrame()
#     #     if len(huaweiLteCellSelMO_df)>0:
#     #         huaweiLteCellSelMO_df.fillna('',inplace=True)
#     #         huaweiLteCellSelMO_df['QRxLevMinCheck']=huaweiLteCellSelMO_df['QRxLevMin'].apply(lambda x:(True if ((to_float(x)<=-60)&(-64<=to_float(x))) else x) if isDecimal(x) else x)
#     #         huaweiLteCellSelMO_df['QQualMinCheck']=huaweiLteCellSelMO_df['QQualMin'].apply(lambda x:(True if ((to_float(x)<=-18)|(to_float(x)==0)) else x) if isDecimal(x) else x)
#     #         finalCellSelDiscrepancy_df=huaweiLteCellSelMO_df[(huaweiLteCellSelMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteCellSelMO_df['QRxLevMinCheck']!=True)|(huaweiLteCellSelMO_df['QQualMinCheck']!=True))].copy()
#     #         finalCellSelDiscrepancy_df.reset_index(inplace=True,drop=True)
#     #         if len(finalCellSelDiscrepancy_df)>0:
#     #             finalCellSelDiscrepancy_df=finalCellSelDiscrepancy_df[['siteName','LocalCellId','QRxLevMin','QRxLevMinCheck','QQualMin','QQualMinCheck']].copy()
#     #             finalCellSelDiscrepancy_df.to_csv(cellSelCsvFileAddress,index=False)
#     #     huaweiLteCellReselMODictList=[]
#     #     if 'ALL' in siteNameList:huaweiLteCellReselMODictList=list(myclient[dumpDbName]['LTE_CELLRESEL'].find({},{'_id':False,'siteName':True,'LocalCellId':True,'Qhyst':True,'SNonIntraSearch':True,'ThrshServLow':True,'CellReselPriority':True,'QRxLevMin':True,'PMax':True,'SIntraSearch':True,'TReselEutran':True,'SIntraSearchQ':True,'SNonIntraSearchQ':True}))
#     #     else:huaweiLteCellReselMODictList=list(myclient[dumpDbName]['LTE_CELLRESEL'].find({'siteName':{'$in':siteNameList}},{'_id':False,'siteName':True,'LocalCellId':True,'Qhyst':True,'SNonIntraSearch':True,'ThrshServLow':True,'CellReselPriority':True,'QRxLevMin':True,'PMax':True,'SIntraSearch':True,'TReselEutran':True,'SIntraSearchQ':True,'SNonIntraSearchQ':True}))
#     #     if len(huaweiLteCellReselMODictList):huaweiLteCellReselMO_df=pd.DataFrame(huaweiLteCellReselMODictList)
#     #     else:huaweiLteCellReselMO_df=pd.DataFrame(columns=['siteName','LocalCellId','Qhyst','SNonIntraSearch','ThrshServLow','CellReselPriority','QRxLevMin','PMax','SIntraSearch','TReselEutran','SIntraSearchQ','SNonIntraSearchQ'])
#     #     finalCellReselDiscrepancy_df=pd.DataFrame()
#     #     if len(huaweiLteCellReselMO_df)>0:
#     #         huaweiLteCellReselMO_df.fillna('',inplace=True)
#     #         huaweiLteCellReselMO_df['QhystCheck']=huaweiLteCellReselMO_df['Qhyst'].apply(lambda x:(True if (to_float(x[:-2])<=10) else x) if isDecimal(x[:-2]) else x)
#     #         huaweiLteCellReselMO_df['SNonIntraSearchCheck']=huaweiLteCellReselMO_df['SNonIntraSearch'].apply(lambda x:(True if (to_float(x)==23) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['ThrshServLowCheck']=huaweiLteCellReselMO_df['ThrshServLow'].apply(lambda x:(True if (to_float(x)<=3) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['CellReselPriorityCheck']=huaweiLteCellReselMO_df['CellReselPriority'].apply(lambda x:(True if (to_float(x)==6) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['QRxLevMinCheck']=huaweiLteCellReselMO_df['QRxLevMin'].apply(lambda x:(True if ((to_float(x)<=-60)&(-64<=to_float(x))) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['PMaxCheck']=huaweiLteCellReselMO_df['PMax'].apply(lambda x:(True if (to_float(x)==23) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['SIntraSearchCheck']=huaweiLteCellReselMO_df['SIntraSearch'].apply(lambda x:(True if (to_float(x)==29) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['TReselEutranCheck']=huaweiLteCellReselMO_df['TReselEutran'].apply(lambda x:(True if (to_float(x)==1) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['SIntraSearchQCheck']=huaweiLteCellReselMO_df['SIntraSearchQ'].apply(lambda x:(True if (to_float(x)==5) else x) if isDecimal(x) else x)
#     #         huaweiLteCellReselMO_df['SNonIntraSearchQCheck']=huaweiLteCellReselMO_df['SNonIntraSearchQ'].apply(lambda x:(True if (to_float(x)==4) else x) if isDecimal(x) else x)
#     #         finalCellReselDiscrepancy_df=huaweiLteCellReselMO_df[(huaweiLteCellReselMO_df['siteName'].str[0:2]==provinceKey)&((huaweiLteCellReselMO_df['QhystCheck']!=True)|(huaweiLteCellReselMO_df['SNonIntraSearchCheck']!=True)|(huaweiLteCellReselMO_df['ThrshServLowCheck']!=True)|(huaweiLteCellReselMO_df['CellReselPriorityCheck']!=True)|(huaweiLteCellReselMO_df['QRxLevMinCheck']!=True)|(huaweiLteCellReselMO_df['PMaxCheck']!=True)|(huaweiLteCellReselMO_df['SIntraSearchCheck']!=True)|(huaweiLteCellReselMO_df['TReselEutranCheck']!=True)|(huaweiLteCellReselMO_df['SIntraSearchQCheck']!=True)|(huaweiLteCellReselMO_df['SNonIntraSearchQCheck']!=True))].copy()
#     #         finalCellReselDiscrepancy_df.reset_index(inplace=True,drop=True)
#     #         if len(finalCellReselDiscrepancy_df)>0:
#     #             finalCellReselDiscrepancy_df=finalCellReselDiscrepancy_df[['siteName','LocalCellId','Qhyst','QhystCheck','SNonIntraSearch','SNonIntraSearchCheck','ThrshServLow','ThrshServLowCheck','CellReselPriority','CellReselPriorityCheck','QRxLevMin','QRxLevMinCheck','PMax','PMaxCheck','SIntraSearch','SIntraSearchCheck','TReselEutran','TReselEutranCheck','SIntraSearchQ','SIntraSearchQCheck','SNonIntraSearchQ','SNonIntraSearchQCheck']].copy()
#     #             finalCellReselDiscrepancy_df.to_csv(cellReselCsvFileAddress,index=False)
#     #         if (len(finalCellSelDiscrepancy_df)>0)|(len(finalCellReselDiscrepancy_df)>0):
#     #             with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
#     #                 for root,dirs,files in os.walk(folderAddress):
#     #                     for file in files:
#     #                         fullPath=os.path.join(root,file)
#     #                         relativePath=os.path.relpath(fullPath,folderAddress)
#     #                         zipf.write(fullPath,relativePath)
#     #             return('ResponceOK','ResponceOK')
#     #         else:return('ResponceOK','notFoundDiscrepancy')
#     #     else:return('NoData','NoData')
#     # # # except:return('ValueError','OperationError')

# startTime=time.time()
# reqBody={'provinceName':'Tehran','SiteName':['th0230','th2634','all']}
# reqBody={'provinceName':'Tehran','SiteName':['th0230']}
# print(cmHuaweiNFreqRelationEdith('Export/CM/Huawei/NFreqRelation','mongodb://172.27.112.66:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)
from app.utils.workers import offload
import math,os,time,pymongo,pathlib,zipfile,shutil
import pandas as pd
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
def siteListExport(siteList:list):
    siteNameList=[str(element).upper() for element in siteList]
    if len(siteNameList):
        while '' in siteNameList:
            if '' in siteNameList:siteNameList.remove('')
        while ' ' in siteNameList:
            if ' ' in siteNameList:siteNameList.remove(' ')
    return siteNameList
def downloadResDefiner(serviceName:str,requestID:str):
    # try:
        if serviceName=='EndcParaDicrepancy':return '/download?fileType=ericssonEndcParaDicrepancyAudit&folderName={}'.format(requestID)
        if serviceName=='OverDistanceLteToLteRelation':return '/download?fileType=ericssonOverDistanceLteToLteRelation&folderName={}'.format(requestID)
        if serviceName=='AntennaStudy':return '/download?fileType=ericssonAntennaStudy&folderName={}'.format(requestID)
        if serviceName=='PZero':return '/download?fileType=ericssonPZero&folderName={}'.format(requestID)
        if serviceName=='TacLacMapping':return '/download?fileType=ericssonTacLacMapping&folderName={}'.format(requestID)
        if serviceName=='LteToUmtsPSCConflict':return '/download?fileType=ericssonLteToUmtsPSCConflict&folderName={}'.format(requestID)
        if serviceName=='TermPointToGNB':return '/download?fileType=ericssonTermPointToGNB&folderName={}'.format(requestID)
        if serviceName=='TddSync':return '/download?fileType=ericssonTddSync&folderName={}'.format(requestID)
        # if serviceName=='VolteFeature ':return '/download?fileType=huaweiPsVolteFeatureAudit&folderName={}'.format(requestID)
    # except:return('error')
@offload
def cmEricssonPsFunction(reqBody:dict,mongoDbDataBaseUrl:str,requestID:str):
    try:
        basePath=os.path.join(os.getcwd(),'Export','CM','Ericsson')
        OutputFolderPath=os.path.join(os.getcwd(),'Export/TempFolder',requestID)
        os.makedirs(OutputFolderPath,exist_ok=True)
        basePath=os.path.join(os.getcwd(),'Export','CM','Ericsson')
        OutputFolderPath=os.path.join(os.getcwd(),'Export/TempFolder',requestID)
        os.makedirs(OutputFolderPath,exist_ok=True)
        if reqBody['serviceName'] in ['EndcParaDicrepancy','OverDistanceLteToLteRelation','AntennaStudy','PZero','TacLacMapping','LteToUmtsPSCConflict','TermPointToGNB','TddSync']:
            sourceFolderPath=os.path.join(basePath,reqBody['serviceName'])
            # print(sourceFolderPath)
            if not os.path.exists(sourceFolderPath):return(404,'Not found data.')
            if len(os.listdir(sourceFolderPath))<1:return(404,'Not found data.')
            provinceKey=provinceKeyExport(reqBody['provinceName'].lower())
            siteNameList=siteListExport(reqBody['SiteName'])
            print(siteNameList)
            for item in os.listdir(sourceFolderPath):
                if pathlib.Path(item).suffix=='.csv':
                    data_df=pd.read_csv('{}/{}'.format(sourceFolderPath,item))
                    if 'MeContext' in data_df.columns.tolist():
                        if 'ALL' not in siteNameList:
                            data_df=data_df[data_df['MeContext'].isin(siteNameList)].copy()
                            data_df.reset_index(inplace=True,drop=True)
                    data_df.to_csv('{}/{}'.format(OutputFolderPath,item),index=False,encoding='utf-8-sig')
            if len(os.listdir(OutputFolderPath))>0:
                with zipfile.ZipFile('{}.zip'.format(OutputFolderPath),'w',zipfile.ZIP_DEFLATED) as zipf:
                    for root,dirs,files in os.walk(OutputFolderPath):
                        for file in files:
                            fullPath=os.path.join(root,file)
                            relativePath=os.path.relpath(fullPath,OutputFolderPath)
                            zipf.write(fullPath,relativePath)
            shutil.rmtree(OutputFolderPath)
            if os.path.exists('{}.zip'.format(OutputFolderPath)):return(200,downloadResDefiner(reqBody['serviceName'],requestID))
    except:return(500,serverErrorMsg)
# reqDict={'serviceName':'CrsPortMap','SiteName':['all'],'provinceName':'tehran'}
# print(cmEricssonPsFunction(reqDict,'mongodb://localhost:27017/','requestID'))

# functionResStatusCode in [200,404,500]
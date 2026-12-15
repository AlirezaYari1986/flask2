from app.utils.workers import offload
import warnings,pymongo,os,shutil,zipfile,json,re
warnings.filterwarnings('ignore')
import pandas as pd
from shapely.geometry import Point,shape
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

@offload
def imageCategoryExport(mongoDbDataBaseUrl:str,siteName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteName=siteName.upper()
        sourceImageFolderList=os.listdir('Export/Aras/SourceImageDocument')
        if siteName in sourceImageFolderList:
            sourceImageDocumentList=os.listdir('Export/Aras/SourceImageDocument/{}'.format(siteName))
            if '{}.csv'.format(siteName) in sourceImageDocumentList:
                df=pd.read_csv('Export/Aras/SourceImageDocument/{}/{}.csv'.format(siteName,siteName))
                return('ResponceOK',{'ImageCategory':list(dict.fromkeys(df['ImageCategory'].values.tolist()))})
            else:return('ResponceOK','notFoundData')
        else:return('ResponceOK','notFoundData')
    except:return('ValueError','OperationError')
# print(imageCategoryExport('mongodb://172.27.112.66:27017/','th1053','test'))

@offload
def imageExport(folderAddress:str,mongoDbDataBaseUrl:str,siteName:str,category:str,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteName=siteName.upper()
        sourceImageFolderList=os.listdir('Export/Aras/SourceImageDocument/{}'.format(siteName))
        df=pd.read_csv('Export/Aras/SourceImageDocument/{}/{}.csv'.format(siteName,siteName))
        df=df[df['ImageCategory']==category].copy()
        df.reset_index(inplace=True,drop=True)
        outList=[]
        for i in range(0,len(df),1):outList.append({str(df.loc[i,'ImageID']):df.loc[i,'ImageName']})
        with open('{}/info.json'.format(folderAddress),'w',encoding='utf-8-sig') as outfile:json.dump(outList,outfile,indent=4,ensure_ascii=False)
        imageNameList=df['ImageID'].apply(str).values.tolist()
        for item in sourceImageFolderList:
            if item.split('.')[0] in imageNameList:shutil.copyfile('Export/Aras/SourceImageDocument/{}/{}'.format(siteName,item),'{}/{}'.format(folderAddress,item))
        if len(os.listdir(folderAddress))>0:
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')
# print(imageExport('Export/temp/test','mongodb://172.27.112.66:27017/','th1053','پانورامیک','test'))
# shutil.copytree(sourceFolderAddress,folderAddress)

@offload
def arasImageExportFile(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        provinceName,SiteName='Tehran',dataFilter['siteName']
        # provinceName,SiteName=dataFilter['provinceName'],dataFilter['SiteName']
        imageList=[]
        if 'imageID' in list(dataFilter.keys()):
            imageID=dataFilter['imageID']
            sourceFolderPath='Export/Aras/SourceImageDocument/{}'.format(SiteName)
            destinationFolderPath=folderAddress+'/{}'.format(SiteName)
            os.makedirs(destinationFolderPath,exist_ok=True)
            imageIdList=os.listdir(sourceFolderPath)
            for item in imageIdList:
                if item.split('.')[0] in imageID:shutil.copyfile('{}/{}'.format(sourceFolderPath,item),'{}/{}'.format(destinationFolderPath,item))
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        else:
            sourceFolderPath='Export/Aras/SourceImageDocument/{}'.format(SiteName)
            destinationFolderPath=folderAddress+'/{}'.format(SiteName)
            shutil.copytree(sourceFolderPath,destinationFolderPath,dirs_exist_ok=True)
            with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                for root,dirs,files in os.walk(folderAddress):
                    for file in files:
                        fullPath=os.path.join(root,file)
                        relativePath=os.path.relpath(fullPath,folderAddress)
                        zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')

# print(arasImageExportFile('Export/Aras/Temp/test','mongodb://localhost:27017/','Tehran',{'SiteName':'TH0001','imageID':['10251533'],'provinceName':'Tehran'},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

@offload
def arasLocationExportFile(mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        fileList=os.listdir('Export/Aras/Location/')
        arasDate,arasFileName='',''
        for item in fileList:
            if item.endswith('.csv'):
                fileDate=re.findall(r'\(([^)]+)\)',item)
                if len(fileDate)==0:continue
                else:fileDate=fileDate[0]
                if arasDate=='':
                    try:arasDate=int(fileDate)
                    except:continue
                else:
                    try:
                        if int(fileDate)>arasDate:arasDate=int(fileDate)
                    except:continue
        if arasDate=='':return('ResponceOK','NoData')
        arasFileName='ArasLocationData({})'.format(arasDate)
        return('ResponceOK',arasFileName)
    # except:return('ValueError')
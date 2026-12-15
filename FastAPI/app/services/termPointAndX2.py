from app.utils.workers import offload
import math,os,time,pymongo,json,zipfile,shutil,pathlib
import pandas as pd
from geopy.distance import geodesic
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

@offload
def nrX2LayerExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        dbName='{}_Planning'.format(provinceKey)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        folderAddress='{}/{}'.format(folderAddress,requestID)
        if not os.path.exists(folderAddress):os.makedirs(folderAddress)
        deletionCSVFileAddress,jsonFileAddress='{}/Deletion.csv'.format(folderAddress),'{}/NRX2.json'.format(folderAddress)
        x2Data_df=pd.read_csv(os.getcwd()+'/Export/CM/Huawei/X2SourceFile/NRX2.csv')
        if 'ALL' in siteNameList:pass
        else:x2Data_df=x2Data_df[x2Data_df['Local NE Name'].isin(siteNameList)].copy()
        x2Data_df.reset_index(drop=True,inplace=True)
        if x2Data_df.empty:return('NoData') 
        x2Data_df.rename(columns={'Local NE Name':'SourceSite','Local Neighboring Base Station Name':'NeighborSite','Local X2 Interface Status':'LocalX2InterfaceStatus'},inplace=True)
        x2Data_df=x2Data_df[['SourceSite','NeighborSite','LocalX2InterfaceStatus','distance_m','abnormalPercentage']].copy()
        x2Data_df=x2Data_df.drop_duplicates()
        x2Data_df.reset_index(drop=True,inplace=True)
        mainDict={}
        allDataList=[]
        for item in x2Data_df['SourceSite'].unique():
            tempDict={}
            percentageValue=0
            temp_df=x2Data_df[x2Data_df['SourceSite']==str(item)].copy()
            temp_df.reset_index(drop=True,inplace=True)
            temp_df=temp_df.sort_values('distance_m',ascending=False)
            temp_df.reset_index(drop=True,inplace=True)
            tempDict['SourceSite']=item
            percentageList=temp_df['abnormalPercentage'].values.tolist()
            percentageValue=percentageList[0]
            if percentageValue<=0:tempDict['color']="#0000ff"
            elif percentageValue>0 and percentageValue<=5:tempDict['color']="#00ffff"
            elif percentageValue>5 and percentageValue<=10:tempDict['color']="#00ff00"
            elif percentageValue>10 and percentageValue<=15:tempDict['color']="#ffff00"
            elif percentageValue>15 and percentageValue<=25:tempDict['color']="#ffaa00"
            elif percentageValue>25:tempDict['color']="#ff0000"
            else:tempDict['color']="#000000"
            tempDict['NeighborSiteData']=temp_df.to_dict(orient='records')
            allDataList.append(tempDict)
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(x2Data_df['SourceSite'].values.tolist()+x2Data_df['NeighborSite'].values.tolist()))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
        if siteData_df.empty:return('NoData')
        siteDict={}
        siteDict['type']='FeatureCollection'
        featuresDictList=[]
        for item in siteData_df.to_dict(orient='records'):
            featuresDict={}
            featuresDict['type']='Feature'
            propertiesDict={}
            propertiesDict['Site']=item['Site']
            propertiesDict['Longitude']=item['Longitude']
            propertiesDict['Latitude']=item['Latitude']
            featuresDict['properties']=propertiesDict
            geometryDict={}
            geometryDict['type']='Point'
            geometryDict['coordinates']=[to_float(item['Longitude']),to_float(item['Latitude'])]
            featuresDict['geometry']=geometryDict
            featuresDictList.append(featuresDict)
        siteDict['features']=featuresDictList
        mainDict={'provinceName':provinceName,'SiteName':siteNameList,'Site':siteDict,'NR_X2':allDataList}
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return('ResponceOK') 
    except:return('ValueError')
# OutputFolderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
# if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(nrX2LayerExport(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':'TH0668'},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

@offload
def nrX2FileExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        folderAddress='{}/{}'.format(folderAddress,requestID)
        if not os.path.exists(folderAddress):os.makedirs(folderAddress)
        deletionCSVFileAddress,x2DataCSVFileAddress='{}/Deletion.csv'.format(folderAddress),'{}/NRX2.csv'.format(folderAddress)
        x2Data_df=pd.read_csv(os.getcwd()+'/Export/CM/Huawei/X2SourceFile/NRX2.csv')
        if x2Data_df.empty:
            x2Data_df=pd.DataFrame(columns=['Local NE Name','Local X2 Interface Status','Local Neighboring Base Station Name','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','distance_m','Local Base Station Connection Status','Local X2 Interface ID','Local Auto Create Switch','Normal Cell Exists at Local End','Normal S1 Interface Exists at Local End','Local SCTP Link No.','Local SCTP Link Status','Cause of Local X2 Interface Exception','Local Neighboring Base Station PLMN','Local Neighboring Base Station ID','Local IP Address of Local SCTP','Local Port of Local SCTP','Peer IP Address of Local SCTP','Peer Port of Local SCTP','Local SCTP Block Identity','Peer NE Name','Peer Base Station Connection Status','Peer X2 Interface ID','Peer X2 Interface Status','Peer Auto Create Switch','Normal Cell Exists at Peer End','Normal S1 Interface Exists at Peer End','Peer SCTP Link No.','Peer SCTP Link Status','Cause of Peer X2 Interface Exception','Peer Neighboring Base Station PLMN','Peer Neighboring Base Station ID','Local IP Address of Peer SCTP','Local Port of Peer SCTP','Peer IP Address of Peer SCTP','Peer Port of Peer SCTP','Peer SCTP Block Identity','abnormalCountPerSite','allCountPerSite','abnormalPercentage'])
            x2Data_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        if 'ALL' in siteNameList:pass
        else:x2Data_df=x2Data_df[x2Data_df['Local NE Name'].isin(siteNameList)].copy()
        x2Data_df.reset_index(drop=True,inplace=True)
        if not x2Data_df.empty:
            x2Data_df=x2Data_df[['Local NE Name','Local X2 Interface Status','Local Neighboring Base Station Name','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','distance_m','Local Base Station Connection Status','Local X2 Interface ID','Local Auto Create Switch','Normal Cell Exists at Local End','Normal S1 Interface Exists at Local End','Local SCTP Link No.','Local SCTP Link Status','Cause of Local X2 Interface Exception','Local Neighboring Base Station PLMN','Local Neighboring Base Station ID','Local IP Address of Local SCTP','Local Port of Local SCTP','Peer IP Address of Local SCTP','Peer Port of Local SCTP','Local SCTP Block Identity','Peer NE Name','Peer Base Station Connection Status','Peer X2 Interface ID','Peer X2 Interface Status','Peer Auto Create Switch','Normal Cell Exists at Peer End','Normal S1 Interface Exists at Peer End','Peer SCTP Link No.','Peer SCTP Link Status','Cause of Peer X2 Interface Exception','Peer Neighboring Base Station PLMN','Peer Neighboring Base Station ID','Local IP Address of Peer SCTP','Local Port of Peer SCTP','Peer IP Address of Peer SCTP','Peer Port of Peer SCTP','Peer SCTP Block Identity','abnormalCountPerSite','allCountPerSite','abnormalPercentage']].copy()
            x2Data_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        else:
            x2Data_df=pd.DataFrame(columns=['Local NE Name','Local X2 Interface Status','Local Neighboring Base Station Name','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','distance_m','Local Base Station Connection Status','Local X2 Interface ID','Local Auto Create Switch','Normal Cell Exists at Local End','Normal S1 Interface Exists at Local End','Local SCTP Link No.','Local SCTP Link Status','Cause of Local X2 Interface Exception','Local Neighboring Base Station PLMN','Local Neighboring Base Station ID','Local IP Address of Local SCTP','Local Port of Local SCTP','Peer IP Address of Local SCTP','Peer Port of Local SCTP','Local SCTP Block Identity','Peer NE Name','Peer Base Station Connection Status','Peer X2 Interface ID','Peer X2 Interface Status','Peer Auto Create Switch','Normal Cell Exists at Peer End','Normal S1 Interface Exists at Peer End','Peer SCTP Link No.','Peer SCTP Link Status','Cause of Peer X2 Interface Exception','Peer Neighboring Base Station PLMN','Peer Neighboring Base Station ID','Local IP Address of Peer SCTP','Local Port of Peer SCTP','Peer IP Address of Peer SCTP','Peer Port of Peer SCTP','Peer SCTP Block Identity','abnormalCountPerSite','allCountPerSite','abnormalPercentage'])
            x2Data_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        
        x2Deletion_df=pd.read_csv(os.getcwd()+'/Export/CM/Huawei/X2SourceFile/Deletion.csv')
        if 'ALL' in siteNameList:pass
        else:x2Deletion_df=x2Deletion_df[x2Deletion_df['Local NE Name'].isin(siteNameList)].copy()
        x2Deletion_df.reset_index(drop=True,inplace=True)
        if not x2Deletion_df.empty:
            x2Deletion_df=x2Deletion_df[['Local NE Name','Local Base Station Connection Status','Local X2 Interface ID','Local X2 Interface Status','Local Auto Create Switch','Normal Cell Exists at Local End','Normal S1 Interface Exists at Local End','Local SCTP Link No.','Local SCTP Link Status','Cause of Local X2 Interface Exception','Local Neighboring Base Station PLMN','Local Neighboring Base Station ID','Local IP Address of Local SCTP','Local Port of Local SCTP','Peer IP Address of Local SCTP','Peer Port of Local SCTP','Local SCTP Block Identity','Peer NE Name','Peer Base Station Connection Status','Peer X2 Interface ID','Peer X2 Interface Status','Peer Auto Create Switch','Normal Cell Exists at Peer End','Normal S1 Interface Exists at Peer End','Peer SCTP Link No.','Peer SCTP Link Status','Cause of Peer X2 Interface Exception','Peer Neighboring Base Station PLMN','Peer Neighboring Base Station ID','Local IP Address of Peer SCTP','Local Port of Peer SCTP','Peer IP Address of Peer SCTP','Peer Port of Peer SCTP','Peer SCTP Block Identity']].copy()
            x2Deletion_df.to_csv(deletionCSVFileAddress,index=False,encoding='utf-8-sig')
        else:
            x2Deletion_df=pd.DataFrame(columns=['Local NE Name','Local Base Station Connection Status','Local X2 Interface ID','Local X2 Interface Status','Local Auto Create Switch','Normal Cell Exists at Local End','Normal S1 Interface Exists at Local End','Local SCTP Link No.','Local SCTP Link Status','Cause of Local X2 Interface Exception','Local Neighboring Base Station PLMN','Local Neighboring Base Station ID','Local IP Address of Local SCTP','Local Port of Local SCTP','Peer IP Address of Local SCTP','Peer Port of Local SCTP','Local SCTP Block Identity','Peer NE Name','Peer Base Station Connection Status','Peer X2 Interface ID','Peer X2 Interface Status','Peer Auto Create Switch','Normal Cell Exists at Peer End','Normal S1 Interface Exists at Peer End','Peer SCTP Link No.','Peer SCTP Link Status','Cause of Peer X2 Interface Exception','Peer Neighboring Base Station PLMN','Peer Neighboring Base Station ID','Local IP Address of Peer SCTP','Local Port of Peer SCTP','Peer IP Address of Peer SCTP','Peer Port of Peer SCTP','Peer SCTP Block Identity'])
            x2Deletion_df.to_csv(deletionCSVFileAddress,index=False,encoding='utf-8-sig')
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return('ResponceOK') 
    except:return('ValueError')
# OutputFolderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
# if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(nrX2Export(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':['TH2400']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

@offload
def nrX2MissingAbnormalFileExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFolderAddress='Export/CM/Huawei/MissingAbnormalX2Link'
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
                if ('nrSiteName' in list(source_df.columns)):
                    if ('ALL' in siteNameList):outputCsvFile=source_df.copy()
                    else:
                        outputCsvFile=source_df[(source_df['nrSiteName']).isin(siteNameList)].copy()
                        outputCsvFile.reset_index(inplace=True,drop=True)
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
        if os.path.exists('{}.zip'.format(folderAddress)):return('ResponceOK') 
        else:return('ResponceOK') 
    except:return('ValueError')
# reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','all']}
# # reqBody={'provinceName':'Tehran','SiteName':['th1053','th0004','th0592','th0221']}
# OutputFolderAddress='Export/CM/Huawei/Temp'
# print(nrX2MissingAbnormalFileExport(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{"provinceName":"Tehran","SiteName":["TH1451"]},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

def lteTermpointENBLayerExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        dbName='{}_Planning'.format(provinceKey)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        folderAddress='{}/{}'.format(folderAddress,requestID)
        if not os.path.exists(folderAddress):os.makedirs(folderAddress)
        jsonFileAddress='{}/Lte_TermPointToENB.json'.format(folderAddress)
        if 'ALL' in siteNameList:ericssonTermpointToENBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToENBCheck'].find({},{'_id':False})))
        else:ericssonTermpointToENBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToENBCheck'].find({'SourceBasebandName':{'$in':siteNameList}},{'_id':False})))
        if ericssonTermpointToENBMO_df.empty:return('NoData')
        termpointToENBMO_df=ericssonTermpointToENBMO_df[['SourceBasebandName','DestinationSiteName','operationalState','administrativeState','disablePercentage','distance_m']].copy()
        mainDict={}
        allDataList=[]
        for item in termpointToENBMO_df['SourceBasebandName'].unique():
            tempDict={}
            temp_df=termpointToENBMO_df[termpointToENBMO_df['SourceBasebandName']==str(item)].copy()
            temp_df.reset_index(drop=True,inplace=True)
            temp_df=temp_df.sort_values('distance_m',ascending=False)
            temp_df.reset_index(drop=True,inplace=True)
            tempDict['SourceBasebandName']=item
            percentageList=temp_df['disablePercentage'].values.tolist()
            percentageValue=percentageList[0]
            if percentageValue<=0:tempDict['color']="#0000ff"
            elif percentageValue>0 and percentageValue<=5:tempDict['color']="#00ffff"
            elif percentageValue>5 and percentageValue<=10:tempDict['color']="#00ff00"
            elif percentageValue>10 and percentageValue<=15:tempDict['color']="#ffff00"
            elif percentageValue>15 and percentageValue<=25:tempDict['color']="#ffaa00"
            elif percentageValue>25:tempDict['color']="#ff0000"
            else:tempDict['color']="#000000"
            tempDict['NeighborSiteData']=temp_df.to_dict(orient='records')
            allDataList.append(tempDict)
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(ericssonTermpointToENBMO_df['SourceSiteName'].values.tolist()+ericssonTermpointToENBMO_df['DestinationSiteName'].values.tolist()))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
        if siteData_df.empty:return('NoData')
        siteDict={}
        siteDict['type']='FeatureCollection'
        featuresDictList=[]
        for item in siteData_df.to_dict(orient='records'):
            featuresDict={}
            featuresDict['type']='Feature'
            propertiesDict={}
            propertiesDict['Site']=item['Site']
            propertiesDict['Longitude']=item['Longitude']
            propertiesDict['Latitude']=item['Latitude']
            featuresDict['properties']=propertiesDict
            geometryDict={}
            geometryDict['type']='Point'
            geometryDict['coordinates']=[to_float(item['Longitude']),to_float(item['Latitude'])]
            featuresDict['geometry']=geometryDict
            featuresDictList.append(featuresDict)
        siteDict['features']=featuresDictList
        mainDict={'provinceName':provinceName,'SiteName':siteNameList,'Site':siteDict,'Lte_TermPointToENB':allDataList}
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return('ResponceOK') 
    except:return('ValueError')
# OutputFolderAddress=os.getcwd()+'/Export/CM/Ericsson/Temp'
# if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(lteTermpointENBLayerExport(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':['TH5l0067']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

def lteTermpointENBFileExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        dbName='{}_Planning'.format(provinceKey)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        folderAddress='{}/{}'.format(folderAddress,requestID)
        if not os.path.exists(folderAddress):os.makedirs(folderAddress)
        deletionCSVFileAddress,x2DataCSVFileAddress='{}/Deletion.csv'.format(folderAddress),'{}/TermpointToENB.csv'.format(folderAddress)
        if 'ALL' in siteNameList:ericssonTermpointToENBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToENBCheck'].find({},{'_id':False})))
        else:ericssonTermpointToENBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToENBCheck'].find({'SourceBasebandName':{'$in':siteNameList}},{'_id':False})))
        if ericssonTermpointToENBMO_df.empty:return('NoData')
        ericssonTermpointToENBMO_df=ericssonTermpointToENBMO_df[ericssonTermpointToENBMO_df['administrativeState']=='UNLOCKED'].copy()
        ericssonTermpointToENBMO_df.reset_index(drop=True,inplace=True)
        if ericssonTermpointToENBMO_df.empty:return('NoData')
        if not ericssonTermpointToENBMO_df.empty:
            ericssonTermpointToENBMO_df=ericssonTermpointToENBMO_df[['SourceSiteName','SourceBasebandName','DestinationSiteName','operationalState','administrativeState','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','disableCountPerBaseband','allCountPerPerBaseband','disablePercentage','distance_m']].copy()
            ericssonTermpointToENBMO_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        else:
            ericssonTermpointToENBMO_df=pd.DataFrame(columns=['SourceSiteName','SourceBasebandName','DestinationSiteName','operationalState','administrativeState','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','disableCountPerBaseband','allCountPerPerBaseband','disablePercentage','distance_m'])
            ericssonTermpointToENBMO_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return('ResponceOK') 
    except:return('ValueError')
# OutputFolderAddress=os.getcwd()+'/Export/CM/Ericsson/Temp'
# if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(lteTermpointENBFileExport(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':['TH5L0067']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

def lteTermpointGNBLayerExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        dbName='{}_Planning'.format(provinceKey)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        folderAddress='{}/{}'.format(folderAddress,requestID)
        if not os.path.exists(folderAddress):os.makedirs(folderAddress)
        jsonFileAddress='{}/Lte_TermPointToGNB.json'.format(folderAddress)
        if 'ALL' in siteNameList:ericssontermpointToGNBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToGNBCheck'].find({},{'_id':False})))
        else:ericssontermpointToGNBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToGNBCheck'].find({'SourceBasebandName':{'$in':siteNameList}},{'_id':False})))
        if ericssontermpointToGNBMO_df.empty:return('NoData')
        termpointToGNBMO_df=ericssontermpointToGNBMO_df[['SourceBasebandName','DestinationSiteName','operationalState','administrativeState','disablePercentage','distance_m']].copy()
        mainDict={}
        allDataList=[]
        for item in termpointToGNBMO_df['SourceBasebandName'].unique():
            tempDict={}
            temp_df=termpointToGNBMO_df[termpointToGNBMO_df['SourceBasebandName']==str(item)].copy()
            temp_df.reset_index(drop=True,inplace=True)
            temp_df=temp_df.sort_values('distance_m',ascending=False)
            temp_df.reset_index(drop=True,inplace=True)
            tempDict['SourceBasebandName']=item
            percentageList=temp_df['disablePercentage'].values.tolist()
            percentageValue=percentageList[0]
            if percentageValue<=0:tempDict['color']="#0000ff"
            elif percentageValue>0 and percentageValue<=5:tempDict['color']="#00ffff"
            elif percentageValue>5 and percentageValue<=10:tempDict['color']="#00ff00"
            elif percentageValue>10 and percentageValue<=15:tempDict['color']="#ffff00"
            elif percentageValue>15 and percentageValue<=25:tempDict['color']="#ffaa00"
            elif percentageValue>25:tempDict['color']="#ff0000"
            else:tempDict['color']="#000000"
            tempDict['NeighborSiteData']=temp_df.to_dict(orient='records')
            allDataList.append(tempDict)
        siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{'$in':list(dict.fromkeys(ericssontermpointToGNBMO_df['SourceSiteName'].values.tolist()+ericssontermpointToGNBMO_df['DestinationSiteName'].values.tolist()))}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))
        if siteData_df.empty:return('NoData')
        siteDict={}
        siteDict['type']='FeatureCollection'
        featuresDictList=[]
        for item in siteData_df.to_dict(orient='records'):
            featuresDict={}
            featuresDict['type']='Feature'
            propertiesDict={}
            propertiesDict['Site']=item['Site']
            propertiesDict['Longitude']=item['Longitude']
            propertiesDict['Latitude']=item['Latitude']
            featuresDict['properties']=propertiesDict
            geometryDict={}
            geometryDict['type']='Point'
            geometryDict['coordinates']=[to_float(item['Longitude']),to_float(item['Latitude'])]
            featuresDict['geometry']=geometryDict
            featuresDictList.append(featuresDict)
        siteDict['features']=featuresDictList
        mainDict={'provinceName':provinceName,'SiteName':siteNameList,'Site':siteDict,'Lte_TermPointToGNB':allDataList}
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return('ResponceOK') 
    except:return('ValueError')
# OutputFolderAddress=os.getcwd()+'/Export/CM/Ericsson/Temp'
# if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(lteTermpointGNBLayerExport(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':['TH5L0878']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

def lteTermpointGNBFileExport(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        dbName='{}_Planning'.format(provinceKey)
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        folderAddress='{}/{}'.format(folderAddress,requestID)
        if not os.path.exists(folderAddress):os.makedirs(folderAddress)
        deletionCSVFileAddress,x2DataCSVFileAddress='{}/Deletion.csv'.format(folderAddress),'{}/TermpointToGNB.csv'.format(folderAddress)
        if 'ALL' in siteNameList:ericssonTermpointToGNBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToGNBCheck'].find({},{'_id':False})))
        else:ericssonTermpointToGNBMO_df=pd.DataFrame(list(myclient[dbName]['EricssonLteTermPointToGNBCheck'].find({'SourceBasebandName':{'$in':siteNameList}},{'_id':False})))
        if ericssonTermpointToGNBMO_df.empty:return('NoData')
        ericssonTermpointToGNBMO_df=ericssonTermpointToGNBMO_df[ericssonTermpointToGNBMO_df['administrativeState']=='UNLOCKED'].copy()
        ericssonTermpointToGNBMO_df.reset_index(drop=True,inplace=True)
        if ericssonTermpointToGNBMO_df.empty:return('NoData')
        if not ericssonTermpointToGNBMO_df.empty:
            ericssonTermpointToGNBMO_df=ericssonTermpointToGNBMO_df[['SourceSiteName','SourceBasebandName','DestinationSiteName','operationalState','administrativeState','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','disableCountPerBaseband','allCountPerPerBaseband','disablePercentage','distance_m']].copy()
            ericssonTermpointToGNBMO_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        else:
            ericssonTermpointToGNBMO_df=pd.DataFrame(columns=['SourceSiteName','SourceBasebandName','DestinationSiteName','operationalState','administrativeState','LongitudeSourceSite','LatitudeSourceSite','LongitudeDestinationSite','LatitudeDestinationSite','disableCountPerBaseband','allCountPerPerBaseband','disablePercentage','distance_m'])
            ericssonTermpointToGNBMO_df.to_csv(x2DataCSVFileAddress,index=False,encoding='utf-8-sig')
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        shutil.rmtree(folderAddress)
        return('ResponceOK') 
    except:return('ValueError')
# OutputFolderAddress=os.getcwd()+'/Export/CM/Ericsson/Temp'
# if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# print(lteTermpointGNBFileExport(OutputFolderAddress,'mongodb://localhost:27017/','Tehran',{'provinceName':'Tehran','SiteName':['THDL0803']},'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

def arasDbRead(mongoDbDataBaseUrl:str,provinceName:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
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
        arasCollectionName='{}ArasData_{}'.format(provinceName.title(),arasDate)
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        arasSectorAData_df=arasData_df[['node_code','cella_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorAData_df['SectorName']=arasSectorAData_df['node_code']+'A'
        arasSectorAData_df['AZIMUTH']=arasSectorAData_df['cella_first_antenna_azimuth']
        arasSectorAData_df.loc[arasSectorAData_df['cella_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorAData_df['cella_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorAData_df['AZIMUTH']=arasSectorAData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorAData_df['LATITUDE']=arasSectorAData_df['latitude']
        arasSectorAData_df['LATITUDE']=arasSectorAData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorAData_df['LONGITUDE']=arasSectorAData_df['longitude']
        arasSectorAData_df['LONGITUDE']=arasSectorAData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorAData_df=arasSectorAData_df.drop_duplicates()
        arasSectorAData_df.reset_index(inplace=True,drop=True)
        arasSectorBData_df=arasData_df[['node_code','cellb_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorBData_df['SectorName']=arasSectorBData_df['node_code']+'B'
        arasSectorBData_df['AZIMUTH']=arasSectorBData_df['cellb_first_antenna_azimuth']
        arasSectorBData_df.loc[arasSectorBData_df['cellb_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorBData_df['cellb_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorBData_df['AZIMUTH']=arasSectorBData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorBData_df['LATITUDE']=arasSectorBData_df['latitude']
        arasSectorBData_df['LATITUDE']=arasSectorBData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorBData_df['LONGITUDE']=arasSectorBData_df['longitude']
        arasSectorBData_df['LONGITUDE']=arasSectorBData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorBData_df=arasSectorBData_df.drop_duplicates()
        arasSectorBData_df.reset_index(inplace=True,drop=True)
        arasSectorCData_df=arasData_df[['node_code','cellc_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorCData_df['SectorName']=arasSectorCData_df['node_code']+'C'
        arasSectorCData_df['AZIMUTH']=arasSectorCData_df['cellc_first_antenna_azimuth']
        arasSectorCData_df.loc[arasSectorCData_df['cellc_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorCData_df['cellc_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorCData_df['AZIMUTH']=arasSectorCData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorCData_df['LATITUDE']=arasSectorCData_df['latitude']
        arasSectorCData_df['LATITUDE']=arasSectorCData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorCData_df['LONGITUDE']=arasSectorCData_df['longitude']
        arasSectorCData_df['LONGITUDE']=arasSectorCData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorCData_df=arasSectorCData_df.drop_duplicates()
        arasSectorCData_df.reset_index(inplace=True,drop=True)
        arasSectorDData_df=arasData_df[['node_code','celld_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorDData_df['SectorName']=arasSectorDData_df['node_code']+'D'
        arasSectorDData_df['AZIMUTH']=arasSectorDData_df['celld_first_antenna_azimuth']
        arasSectorDData_df.loc[arasSectorDData_df['celld_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorDData_df['celld_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorDData_df['AZIMUTH']=arasSectorDData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorDData_df['LATITUDE']=arasSectorDData_df['latitude']
        arasSectorDData_df['LATITUDE']=arasSectorDData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorDData_df['LONGITUDE']=arasSectorDData_df['longitude']
        arasSectorDData_df['LONGITUDE']=arasSectorDData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorDData_df=arasSectorDData_df.drop_duplicates()
        arasSectorDData_df.reset_index(inplace=True,drop=True)
        arasSectorEData_df=arasData_df[['node_code','celle_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorEData_df['SectorName']=arasSectorEData_df['node_code']+'C'
        arasSectorEData_df['AZIMUTH']=arasSectorEData_df['celle_first_antenna_azimuth']
        arasSectorEData_df.loc[arasSectorEData_df['celle_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorEData_df['celle_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorEData_df['AZIMUTH']=arasSectorEData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorEData_df['LATITUDE']=arasSectorEData_df['latitude']
        arasSectorEData_df['LATITUDE']=arasSectorEData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorEData_df['LONGITUDE']=arasSectorEData_df['longitude']
        arasSectorEData_df['LONGITUDE']=arasSectorEData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorEData_df=arasSectorEData_df.drop_duplicates()
        arasSectorEData_df.reset_index(inplace=True,drop=True)
        arasSectorFData_df=arasData_df[['node_code','cellf_first_antenna_azimuth','latitude','longitude']].copy()
        arasSectorFData_df['SectorName']=arasSectorFData_df['node_code']+'C'
        arasSectorFData_df['AZIMUTH']=arasSectorFData_df['cellf_first_antenna_azimuth']
        arasSectorFData_df.loc[arasSectorFData_df['cellf_first_antenna_azimuth'].str.contains('/'),'AZIMUTH']=arasSectorFData_df['cellf_first_antenna_azimuth'].str.split('/').str[0]
        arasSectorFData_df['AZIMUTH']=arasSectorFData_df['AZIMUTH'].apply(lambda x:(float(x) if isDecimal(x) else ''))
        arasSectorFData_df['LATITUDE']=arasSectorFData_df['latitude']
        arasSectorFData_df['LATITUDE']=arasSectorFData_df['LATITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorFData_df['LONGITUDE']=arasSectorFData_df['longitude']
        arasSectorFData_df['LONGITUDE']=arasSectorFData_df['LONGITUDE'].apply(lambda x:float(x) if isDecimal(x) else '')
        arasSectorFData_df=arasSectorFData_df.drop_duplicates()
        arasSectorFData_df.reset_index(inplace=True,drop=True)
        arasSectorData_df=pd.concat([arasSectorAData_df,arasSectorBData_df,arasSectorCData_df,arasSectorDData_df,arasSectorEData_df,arasSectorFData_df],axis=0)
        arasSectorData_df=arasSectorData_df[['SectorName','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        arasSectorData_df.fillna('',inplace=True)
        arasSectorData_df=arasSectorData_df[(arasSectorData_df['LONGITUDE']!='')&(arasSectorData_df['LATITUDE']!='')&(arasSectorData_df['AZIMUTH']!='')].copy()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        # arasSectorData_df.to_csv('aras.csv',index=False,encoding='utf-8-sig')
        return(arasSectorData_df)
    except:return(pd.DataFrame())
# print(arasDbRead('mongodb://localhost:27017/','Tehran'))

@offload
def x2DataFileImport(fileAddress:str,mongoDbDataBaseUrl:str,provinceName:str,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName='{}_Planning'.format(provinceKeyExport(provinceName.lower()))
        x2DataCSVFileAddress1='Export/CM/Huawei/X2SourceFile/NRX2.csv'
        deletionCSVFileAddress1='Export/CM/Huawei/X2SourceFile/Deletion.csv'
        jsonFileAddress1='Export/CM/Huawei/X2SourceFile/NRX2.json'
        x2DataCSVFileAddress2='D:/Backend/ServerDependency/serverTask/DependencyFiles/NRX2.csv'
        sourceData_df=pd.read_csv(fileAddress)
        x2Deletion_df=sourceData_df[(sourceData_df['Local Neighboring Base Station ID']=='MACRO: NULL')|(sourceData_df['Local Neighboring Base Station ID'].isna())].copy()
        x2Deletion_df=x2Deletion_df.drop_duplicates()
        x2Deletion_df.reset_index(drop=True,inplace=True)
        x2Deletion_df.to_csv(deletionCSVFileAddress1,index=False,encoding='utf-8-sig')
        x2Data_df=sourceData_df[(sourceData_df['Local Neighboring Base Station ID']!='MACRO: NULL')&(~sourceData_df['Local Neighboring Base Station ID'].isna())].copy()
        x2Data_df=x2Data_df.drop_duplicates()
        x2Data_df.reset_index(drop=True,inplace=True)
        x2Data_df['abnormalCountPerSite']=x2Data_df.assign(is_abnormal=x2Data_df['Local X2 Interface Status']=='Abnormal').groupby('Local NE Name')['is_abnormal'].transform('sum')
        x2Data_df['allCountPerSite']=x2Data_df.groupby('Local NE Name')['Local NE Name'].transform('size')
        x2Data_df['abnormalPercentage']=100*x2Data_df['abnormalCountPerSite']/x2Data_df['allCountPerSite']
        x2Data_df['Local Neighboring Base Station Name']='TH'+x2Data_df['Local Neighboring Base Station ID'].str[-4:]
        # siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({},{'_id':False,'Site':True,'Longitude':True,'Latitude':True})))  
        arasData_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if arasData_df.empty:return('ResponceOK','Aras data not found.') 
        arasData_df.rename(columns={'LONGITUDE':'Longitude','LATITUDE':'Latitude'},inplace=True)
        arasData_df['Site']=arasData_df['SectorName'].str[:-1]
        arasData_df=arasData_df[['Site','Longitude','Latitude']].copy()
        arasData_df=arasData_df.drop_duplicates()
        arasData_df.reset_index(drop=True,inplace=True)
        x2Data_df=x2Data_df.merge(arasData_df,how='inner',left_on='Local NE Name',right_on='Site')
        x2Data_df.rename(columns={'Longitude':'LongitudeSourceSite','Latitude':'LatitudeSourceSite'},inplace=True)
        x2Data_df=x2Data_df.merge(arasData_df,how='inner',left_on='Local Neighboring Base Station Name',right_on='Site')
        x2Data_df.rename(columns={'Longitude':'LongitudeDestinationSite','Latitude':'LatitudeDestinationSite'},inplace=True)
        x2Data_df['distance_m']=x2Data_df.apply(lambda row: geodesic((row['LatitudeSourceSite'],row['LongitudeSourceSite']),(row['LatitudeDestinationSite'],row['LongitudeDestinationSite'])).m, axis=1) 
        x2Data_df=x2Data_df.sort_values('abnormalPercentage',ascending=False)
        print(fileAddress)
        if 'NR_X2_Interface_Report_202605250948320525' in fileAddress:
            dateKey=fileAddress.split('NR_X2_Interface_Report_202605250948320525')[1]
            dateKey=dateKey[:9]
            x2Data_df['X2ReaportDate']=dateKey
        x2Data_df=x2Data_df.drop_duplicates()
        x2Data_df.reset_index(drop=True,inplace=True)
        x2Data_df.to_csv(x2DataCSVFileAddress1,index=False,encoding='utf-8-sig')
        x2Data_df.to_csv(x2DataCSVFileAddress2,index=False,encoding='utf-8-sig')
        x2Data_df=pd.read_csv(x2DataCSVFileAddress1)
        x2Data_df.rename(columns={'Local NE Name':'SourceSite','Local Neighboring Base Station Name':'NeighborSite','Local X2 Interface Status':'LocalX2InterfaceStatus'},inplace=True)
        x2Data_df=x2Data_df[['SourceSite','NeighborSite','LocalX2InterfaceStatus','distance_m','abnormalPercentage']].copy()
        mainDict={}
        allDataList=[]
        for item in x2Data_df['SourceSite'].unique():
            tempDict={}
            temp_df=x2Data_df[x2Data_df['SourceSite']==str(item)].copy()
            temp_df.reset_index(drop=True,inplace=True)
            tempDict['SourceSite']=item
            tempDict['color']="#b6f04c"
            tempDict['NeighborSiteData']=temp_df.to_dict(orient='records')
            allDataList.append(tempDict)
        mainDict['NR_X2']=allDataList
        with open(jsonFileAddress1,'w',encoding='utf-8') as outfile: json.dump(mainDict,outfile,indent=4)
        return('ResponceOK','X2 data updated.') 
    except:return('ValueError')
# startTime=time.time()
# # cmDate='20251129'
# # OutputFolderAddress=os.getcwd()+'/Export(test)'.format(cmDate)
# # if not os.path.exists(OutputFolderAddress):os.makedirs(OutputFolderAddress)
# inputFolderAddress='input'
# print(nrX2PrepareData(inputFolderAddress,'mongodb://localhost:27017/','Tehran','TH_Planning','1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
# print(time.time()-startTime)


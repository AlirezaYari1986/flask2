import math,os,time,pymongo,json
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
import numpy as np
import pandas as pd
from decimal import Decimal
R,BeamW,poygonNode=6371000,360,36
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
 
def dbNameExport(provinceName:str):
    provinceName=provinceName.lower()
    provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
    provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
    province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
    provinceKey_df=province_df.loc[province_df['ProvinceName']==provinceName]
    if len(provinceKey_df)>0:
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        return(dbName)
    else:return('')

def polygonNode(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    latList,longList=[],[]
    latList.append(Lat)
    longList.append(Long)
    for q in range(1,(poygonNode+1),1):
        latList.append(Lat+(180*ringRadius/(math.pi*R))*math.cos(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180))
        longList.append(Long+(180*ringRadius/(math.pi*R*math.cos(latList[q-1]*math.pi/180)))*math.sin(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180))
    latList.append(Lat)
    longList.append(Long)
    latList=latList[1:-1]
    longList=longList[1:-1]
    return np.column_stack((longList,latList))
def polygonNodejson(Lat:float,Long:float,Azimuth:float,ringRadius:int):
    coordinatesList,returnList=[],[]
    for q in range(1,(poygonNode+1),1):
        Latitude=Lat+(180*ringRadius/(math.pi*R))*math.cos(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180)
        Longitude=Long+(180*ringRadius/(math.pi*R*math.cos(Latitude*math.pi/180)))*math.sin(math.pi*((Azimuth+BeamW/2)-((BeamW/(poygonNode-1))*(q-1)))/180)
        coordinatesList.append([Longitude,Latitude])
    returnList.append(coordinatesList)
    return returnList

def nrToNrRelation(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        ringRadius=dataFilter['distance']
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        while '' in siteNameList:
            if '' in siteNameList:siteNameList.remove('')
        while ' ' in siteNameList:
            if ' ' in siteNameList:siteNameList.remove(' ')
        if ('ALL' not in siteNameList)&(len(siteNameList)==1):csvFileAddress,jsonFileAddress='{}/{}.csv'.format(folderAddress,siteNameList[0]),'{}/{}.json'.format(folderAddress,siteNameList[0])
        else:csvFileAddress,jsonFileAddress='{}/nrRelation.csv'.format(folderAddress),'{}/nrRelation.json'.format(folderAddress)
        empty_df=pd.DataFrame(columns=['sourceSiteName','command'])
        empty_df.to_csv(csvFileAddress,index=False)
        empty_json={'type':'FeatureCollection','provinceName':provinceName,'requestID':requestID,'features':[]}
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:json.dump(empty_json,outfile,indent=4)
        if len(siteNameList)>0:
            nrData_df=pd.DataFrame()
            nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'Longitude':True,'Latitude':True,'CellName':True,'gNBId':True,'nRTAC':True,'PCI':True,'arfcnDl':True,'arfcnUl':True,'CellID':True})))
            if len(nrData_df)>0:
                nrSiteData_df=nrData_df[['nrSiteName','Longitude','Latitude']].copy()
                nrSiteData_df=nrSiteData_df.drop_duplicates()
                nrSiteData_df.reset_index(inplace=True,drop=True)
            if len(nrSiteData_df)>0:
                nrSiteData_df['point']=[Point(xy) for xy in zip(nrSiteData_df['Longitude'], nrSiteData_df['Latitude'])]
                relation_df=pd.DataFrame()
                for _,row in nrSiteData_df.iterrows():
                    sourceSiteName,sourceLong,sourceLat,radius=row['nrSiteName'],row['Longitude'],row['Latitude'],float(ringRadius)
                    temp_df=nrSiteData_df[Polygon(polygonNode(float(sourceLat),float(sourceLong),0,radius)).contains(nrSiteData_df['point'])].copy()
                    temp_df['sourceSiteName']=sourceSiteName
                    temp_df['destinationSiteName']=temp_df['nrSiteName']
                    temp_df=temp_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                    temp_df=temp_df.drop_duplicates()
                    temp_df.reset_index(inplace=True,drop=True)
                    while len(temp_df)==1:
                        radius+=500
                        temp_df=nrSiteData_df[Polygon(polygonNode(float(sourceLat),float(sourceLong),0,radius)).contains(nrSiteData_df['point'])].copy()
                        temp_df['sourceSiteName']=sourceSiteName
                        temp_df['destinationSiteName']=temp_df['nrSiteName']
                        temp_df=temp_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                        temp_df=temp_df.drop_duplicates()
                        temp_df.reset_index(inplace=True,drop=True)
                    temp_df['count']=len(temp_df)
                    relation_df=pd.concat([relation_df,temp_df],axis=0)
                relation_df=relation_df[relation_df['destinationSiteName']!=relation_df['sourceSiteName']].copy()
                relation_df=relation_df.drop_duplicates()
                relation_df.reset_index(inplace=True,drop=True)
                relation_df=relation_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                finalRelation_df=relation_df.copy()
                finalRelation_df.rename(columns={'sourceSiteName':'destinationSiteName','destinationSiteName':'sourceSiteName'},inplace=True)
                finalRelation_df=finalRelation_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                finalRelation_df=pd.concat([relation_df,finalRelation_df],axis=0)
                # finalRelation_df=finalRelation_df[finalRelation_df['sourceSiteName'].isin(siteNameList)].copy()
                finalRelation_df=finalRelation_df.drop_duplicates()
                finalRelation_df.reset_index(inplace=True,drop=True)
                if len(finalRelation_df)>0:
                    finalGeoJson_df=finalRelation_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                    nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':list(dict.fromkeys(list(finalGeoJson_df['sourceSiteName'])+list(finalGeoJson_df['destinationSiteName'])))}},{'_id':False,'nrSiteName':True,'Longitude':True,'Latitude':True})))
                    nrData_df=nrData_df.drop_duplicates()
                    nrData_df.reset_index(inplace=True,drop=True)
                    nrDataDict=nrData_df.to_dict(orient='records')
                    mainDict={}
                    mainDict['type']='FeatureCollection'
                    mainDict['provinceName']=provinceName
                    mainDict['layerType']='NrToNrRelation'
                    mainDict['requestID']=requestID
                    featuresDictList=[]
                    for item in nrDataDict:
                        destinationSiteNameList=[]
                        if ((item['nrSiteName'] in list(finalGeoJson_df['sourceSiteName']))&((item['nrSiteName'] in siteNameList)|('ALL' in siteNameList))):destinationSiteNameList=list(dict.fromkeys(list(finalGeoJson_df.loc[finalGeoJson_df['sourceSiteName']==item['nrSiteName'],'destinationSiteName'])))
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SiteName']=item['nrSiteName']
                        propertiesDict['PolygonCenter']=[item['Longitude'],item['Latitude']]
                        propertiesDict['destinationSiteNameList']=destinationSiteNameList
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonNodejson(float(item['Latitude']),float(item['Longitude']),0,100)
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    mainDict['features']=featuresDictList
                    with open(jsonFileAddress,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
                    return('ResponceOK',mainDict)
                else:return('ResponceOK','NoData')
            else:return('ResponceOK','NoData')
        else:return('ResponceOK','NoData')
    # except:return('ValueError','OperationError')
# reqBody={'provinceName':'Tehran','SiteName':['th0081'],'distance':1500}
# reqBody={'provinceName':'Tehran','SiteName':['all'],'distance':1500}
# nrToNrRelation('Export/NrToNrRelation','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b')

def nrToNrRelationOld(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName=dbNameExport(provinceName)
        ringRadius=dataFilter['distance']
        siteNameList=[str(element).upper() for element in dataFilter['SiteName']]
        while '' in siteNameList:
            if '' in siteNameList:siteNameList.remove('')
        while ' ' in siteNameList:
            if ' ' in siteNameList:siteNameList.remove(' ')
        if ('ALL' not in siteNameList)&(len(siteNameList)==1):csvFileAddress,jsonFileAddress='{}/{}.csv'.format(folderAddress,siteNameList[0]),'{}/{}.json'.format(folderAddress,siteNameList[0])
        else:csvFileAddress,jsonFileAddress='{}/nrRelation.csv'.format(folderAddress),'{}/nrRelation.json'.format(folderAddress)
        empty_df=pd.DataFrame(columns=['sourceSiteName','command'])
        empty_df.to_csv(csvFileAddress,index=False)
        empty_json={'type':'FeatureCollection','provinceName':provinceName,'requestID':requestID,'features':[]}
        with open(jsonFileAddress,'w',encoding='utf-8') as outfile:json.dump(empty_json,outfile,indent=4)
        if len(siteNameList)>0:
            nrData_df=pd.DataFrame()
            nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False,'nrSiteName':True,'Longitude':True,'Latitude':True,'CellName':True,'gNBId':True,'nRTAC':True,'PCI':True,'arfcnDl':True,'arfcnUl':True,'CellID':True})))
            if len(nrData_df)>0:
                nrSiteData_df=nrData_df[['nrSiteName','Longitude','Latitude']].copy()
                nrSiteData_df=nrSiteData_df.drop_duplicates()
                nrSiteData_df.reset_index(inplace=True,drop=True)
            if len(nrSiteData_df)>0:
                nrSiteData_df['point']=[Point(xy) for xy in zip(nrSiteData_df['Longitude'], nrSiteData_df['Latitude'])]
                relation_df=pd.DataFrame()
                for _,row in nrSiteData_df.iterrows():
                    sourceSiteName,sourceLong,sourceLat,radius=row['nrSiteName'],row['Longitude'],row['Latitude'],float(ringRadius)
                    temp_df=nrSiteData_df[Polygon(polygonNode(float(sourceLat),float(sourceLong),0,radius)).contains(nrSiteData_df['point'])].copy()
                    temp_df['sourceSiteName']=sourceSiteName
                    temp_df['destinationSiteName']=temp_df['nrSiteName']
                    temp_df=temp_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                    temp_df=temp_df.drop_duplicates()
                    temp_df.reset_index(inplace=True,drop=True)
                    while len(temp_df)==1:
                        radius+=500
                        temp_df=nrSiteData_df[Polygon(polygonNode(float(sourceLat),float(sourceLong),0,radius)).contains(nrSiteData_df['point'])].copy()
                        temp_df['sourceSiteName']=sourceSiteName
                        temp_df['destinationSiteName']=temp_df['nrSiteName']
                        temp_df=temp_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                        temp_df=temp_df.drop_duplicates()
                        temp_df.reset_index(inplace=True,drop=True)
                    temp_df['count']=len(temp_df)
                    relation_df=pd.concat([relation_df,temp_df],axis=0)
                relation_df=relation_df[relation_df['destinationSiteName']!=relation_df['sourceSiteName']].copy()
                relation_df=relation_df.drop_duplicates()
                relation_df.reset_index(inplace=True,drop=True)
                relation_df=relation_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                finalRelation_df=relation_df.copy()
                relation_df.rename(columns={'sourceSiteName':'destinationSiteName','destinationSiteName':'sourceSiteName'},inplace=True)
                relation_df=relation_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                finalRelation_df=pd.concat([relation_df,finalRelation_df],axis=0)
                finalRelation_df=finalRelation_df.drop_duplicates()
                finalRelation_df.reset_index(inplace=True,drop=True)
                if len(finalRelation_df)>0:
                    finalRelation_df=finalRelation_df.merge(nrData_df[['nrSiteName','CellName','gNBId','nRTAC','PCI','arfcnDl','arfcnUl','CellID']].copy(),how='inner',left_on='sourceSiteName',right_on='nrSiteName')
                    finalRelation_df.rename(columns={'CellName':'sourceCellName','gNBId':'sourceGNBId','nRTAC':'sourceNRTAC','PCI':'sourcePCI','arfcnDl':'sourceArfcnDl','arfcnUl':'sourceArfcnUl','CellID':'sourceCellID'},inplace=True)
                    finalRelation_df=(finalRelation_df[['sourceSiteName','sourceCellName','sourceGNBId','sourceNRTAC','sourcePCI','sourceArfcnDl','sourceArfcnUl','sourceCellID','destinationSiteName']]).merge(nrData_df[['nrSiteName','CellName','gNBId','nRTAC','PCI','arfcnDl','arfcnUl','CellID']].copy(),how='inner',left_on='destinationSiteName',right_on='nrSiteName')
                    finalRelation_df.rename(columns={'CellName':'destinationCellName','gNBId':'destinationGNBId','nRTAC':'destinationNRTAC','PCI':'destinationPCI','arfcnDl':'destinationArfcnDl','arfcnUl':'destinationArfcnUl','CellID':'destinationCellID'},inplace=True)
                    finalRelation_df=finalRelation_df.drop_duplicates()
                    finalRelation_df.reset_index(inplace=True,drop=True)
                    cellToCellRelationDefine_df=finalRelation_df.copy()
                    externalDefineTemp_df=finalRelation_df[['sourceSiteName','destinationSiteName','destinationGNBId','destinationCellID','destinationPCI','destinationNRTAC','destinationArfcnDl','destinationArfcnUl']].copy()
                    if ('ALL' not in siteNameList):
                        if len(siteNameList)==1:
                            cellToCellRelationDefine_df['command']='ADD NRCELLRELATION:NRCELLID='+cellToCellRelationDefine_df['sourceCellID']+',MCC="432",MNC="11",GNBID='+cellToCellRelationDefine_df['destinationGNBId']+',CELLID='+cellToCellRelationDefine_df['destinationCellID']+';'
                            cellToCellRelationDefine_df=cellToCellRelationDefine_df[cellToCellRelationDefine_df['sourceSiteName'].isin(siteNameList)].copy()
                            cellToCellRelationDefine_df=cellToCellRelationDefine_df.drop_duplicates()
                            cellToCellRelationDefine_df.reset_index(inplace=True,drop=True)
                            externalDefineTemp_df['command']='ADD NREXTERNALNCELL:MCC="432",MNC="11",GNBID='+externalDefineTemp_df['destinationGNBId']+',CELLID='+externalDefineTemp_df['destinationCellID']+',PHYSICALCELLID='+externalDefineTemp_df['destinationPCI']+',TAC='+externalDefineTemp_df['destinationNRTAC']+',SSBDESCMETHOD=SSB_DESC_TYPE_NARFCN,SSBFREQPOS='+externalDefineTemp_df['destinationArfcnDl']+',NRNETWORKINGOPTION=NSA,FREQUENCYBAND=N78;'
                            externalDefineTemp_df=externalDefineTemp_df[externalDefineTemp_df['sourceSiteName'].isin(siteNameList)].copy()
                            externalDefineTemp_df=externalDefineTemp_df.drop_duplicates()
                            externalDefineTemp_df.reset_index(inplace=True,drop=True)
                        else:
                            cellToCellRelationDefine_df['command']='ADD NRCELLRELATION:NRCELLID='+cellToCellRelationDefine_df['sourceCellID']+',MCC="432",MNC="11",GNBID='+cellToCellRelationDefine_df['destinationGNBId']+',CELLID='+cellToCellRelationDefine_df['destinationCellID']+';{'+cellToCellRelationDefine_df['sourceSiteName']+'}'
                            cellToCellRelationDefine_df=cellToCellRelationDefine_df[cellToCellRelationDefine_df['sourceSiteName'].isin(siteNameList)].copy()
                            cellToCellRelationDefine_df=cellToCellRelationDefine_df.drop_duplicates()
                            cellToCellRelationDefine_df.reset_index(inplace=True,drop=True)
                            externalDefineTemp_df['command']='ADD NREXTERNALNCELL:MCC="432",MNC="11",GNBID='+externalDefineTemp_df['destinationGNBId']+',CELLID='+externalDefineTemp_df['destinationCellID']+',PHYSICALCELLID='+externalDefineTemp_df['destinationPCI']+',TAC='+externalDefineTemp_df['destinationNRTAC']+',SSBDESCMETHOD=SSB_DESC_TYPE_NARFCN,SSBFREQPOS='+externalDefineTemp_df['destinationArfcnDl']+',NRNETWORKINGOPTION=NSA,FREQUENCYBAND=N78;{'+externalDefineTemp_df['sourceSiteName']+'}'
                            externalDefineTemp_df=externalDefineTemp_df[externalDefineTemp_df['sourceSiteName'].isin(siteNameList)].copy()
                            externalDefineTemp_df=externalDefineTemp_df.drop_duplicates()
                            externalDefineTemp_df.reset_index(inplace=True,drop=True)
                    elif ('ALL' in siteNameList):
                        cellToCellRelationDefine_df['command']='ADD NRCELLRELATION:NRCELLID='+cellToCellRelationDefine_df['sourceCellID']+',MCC="432",MNC="11",GNBID='+cellToCellRelationDefine_df['destinationGNBId']+',CELLID='+cellToCellRelationDefine_df['destinationCellID']+';{'+cellToCellRelationDefine_df['sourceSiteName']+'}'
                        cellToCellRelationDefine_df=cellToCellRelationDefine_df.drop_duplicates()
                        cellToCellRelationDefine_df.reset_index(inplace=True,drop=True)
                        externalDefineTemp_df['command']='ADD NREXTERNALNCELL:MCC="432",MNC="11",GNBID='+externalDefineTemp_df['destinationGNBId']+',CELLID='+externalDefineTemp_df['destinationCellID']+',PHYSICALCELLID='+externalDefineTemp_df['destinationPCI']+',TAC='+externalDefineTemp_df['destinationNRTAC']+',SSBDESCMETHOD=SSB_DESC_TYPE_NARFCN,SSBFREQPOS='+externalDefineTemp_df['destinationArfcnDl']+',NRNETWORKINGOPTION=NSA,FREQUENCYBAND=N78;{'+externalDefineTemp_df['sourceSiteName']+'}'
                        externalDefineTemp_df=externalDefineTemp_df.drop_duplicates()
                        externalDefineTemp_df.reset_index(inplace=True,drop=True)
                    finalOutput_df=pd.concat([externalDefineTemp_df,cellToCellRelationDefine_df],axis=0)
                    finalOutput_df=finalOutput_df.drop_duplicates()
                    finalOutput_df.reset_index(inplace=True,drop=True)
                    finalCommand_df=finalOutput_df.reindex(columns=['sourceSiteName','command'])                
                    finalCommand_df.reset_index(inplace=True,drop=True)
                    finalCommand_df.to_csv(csvFileAddress,index=False)
                    finalGeoJson_df=finalOutput_df.reindex(columns=['sourceSiteName','destinationSiteName'])
                    nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({'nrSiteName':{'$in':list(dict.fromkeys(list(finalGeoJson_df['sourceSiteName'])+list(finalGeoJson_df['destinationSiteName'])))}},{'_id':False,'nrSiteName':True,'Longitude':True,'Latitude':True})))
                    nrData_df=nrData_df.drop_duplicates()
                    nrData_df.reset_index(inplace=True,drop=True)
                    nrDataDict=nrData_df.to_dict(orient='records')
                    mainDict={}
                    mainDict['type']='FeatureCollection'
                    mainDict['provinceName']=provinceName
                    mainDict['layerType']='NrToNrRelation'
                    mainDict['requestID']=requestID
                    featuresDictList=[]
                    for item in nrDataDict:
                        destinationSiteNameList=[]
                        if item['nrSiteName'] in list(finalGeoJson_df['sourceSiteName']):destinationSiteNameList=list(dict.fromkeys(list(finalGeoJson_df.loc[finalGeoJson_df['sourceSiteName']==item['nrSiteName'],'destinationSiteName'])))
                        featuresDict={}
                        featuresDict['type']='Feature'
                        propertiesDict={}
                        propertiesDict['SiteName']=item['nrSiteName']
                        propertiesDict['PolygonCenter']=[item['Longitude'],item['Latitude']]
                        propertiesDict['destinationSiteNameList']=destinationSiteNameList
                        featuresDict['properties']=propertiesDict
                        geometryDict={}
                        geometryDict['type']='Polygon'
                        geometryDict['coordinates']=polygonNodejson(float(item['Latitude']),float(item['Longitude']),0,100)
                        featuresDict['geometry']=geometryDict
                        featuresDictList.append(featuresDict)
                    mainDict['features']=featuresDictList
                    with open(jsonFileAddress,'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
                    return('ResponceOK',mainDict)
                else:return('ResponceOK','NoData')
            else:return('ResponceOK','NoData')
        else:return('ResponceOK','NoData')
    # except:return('ValueError','OperationError')

# reqBody={'provinceName':'Tehran','SiteName':['th0008'],'distance':1500}
# reqBody={'provinceName':'Tehran','SiteName':['all'],'distance':1500}
# nrToNrRelationOld('Export/NrToNrRelation','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b')

def nrToNrCommandExport(folderAddress:str,mongoDbDataBaseUrl:str,data:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceName=data['provinceName']
        layerType=data['layerType']
        featuresData=data['features']
        dbName=dbNameExport(provinceName)
        allCommandCsvFileAddress,allCommandTxtFileAddress,tempTxtFileAddress='{}/5gTo5gRelationCommand.csv'.format(folderAddress),'{}/5gTo5gRelationCommand.txt'.format(folderAddress),'{}/temp5gTo5gRelationCommand.txt'.format(folderAddress)
        finalRelation_df=pd.DataFrame()
        for item in featuresData:
            itemProperties=item['properties']
            sourceSiteName,destinationSiteNameList=itemProperties['SiteName'],itemProperties['destinationSiteNameList']
            # if (len(destinationSiteNameList)>0)&(sourceSiteName=='TH0081'):
            if len(destinationSiteNameList)>0:
                temp_df=pd.DataFrame({'destinationSiteName':destinationSiteNameList})
                temp_df['sourceSiteName']=sourceSiteName
                finalRelation_df=pd.concat([finalRelation_df,temp_df],axis=0)
        finalRelation_df.reset_index(inplace=True,drop=True)
        if len(finalRelation_df)>0:
            nrData_df=pd.DataFrame(list(myclient['TH_Planning']['Nr'].find({'nrSiteName':{'$in':list(dict.fromkeys(list(finalRelation_df['sourceSiteName'])+list(finalRelation_df['destinationSiteName'])))}},{'_id':False,'nrSiteName':True,'CellName':True,'gNBId':True,'nRTAC':True,'PCI':True,'arfcnDl':True,'arfcnUl':True,'CellID':True})))
            if len(nrData_df)>0:
                nrSiteData_df=nrData_df[['nrSiteName','CellName','gNBId','nRTAC','PCI','arfcnDl','arfcnUl','CellID']].copy()
                finalRelation_df=finalRelation_df.merge(nrSiteData_df[['nrSiteName','CellName','gNBId','nRTAC','PCI','arfcnDl','arfcnUl','CellID']].copy(),how='inner',left_on='sourceSiteName',right_on='nrSiteName')
                finalRelation_df.rename(columns={'CellName':'sourceCellName','gNBId':'sourceGNBId','nRTAC':'sourceNRTAC','PCI':'sourcePCI','arfcnDl':'sourceArfcnDl','arfcnUl':'sourceArfcnUl','CellID':'sourceCellID'},inplace=True)
                finalRelation_df=(finalRelation_df[['sourceSiteName','sourceCellName','sourceGNBId','sourceNRTAC','sourcePCI','sourceArfcnDl','sourceArfcnUl','sourceCellID','destinationSiteName']]).merge(nrData_df[['nrSiteName','CellName','gNBId','nRTAC','PCI','arfcnDl','arfcnUl','CellID']].copy(),how='inner',left_on='destinationSiteName',right_on='nrSiteName')
                finalRelation_df.rename(columns={'CellName':'destinationCellName','gNBId':'destinationGNBId','nRTAC':'destinationNRTAC','PCI':'destinationPCI','arfcnDl':'destinationArfcnDl','arfcnUl':'destinationArfcnUl','CellID':'destinationCellID'},inplace=True)
                nrSiteData_df=nrSiteData_df.drop_duplicates()
                nrSiteData_df.reset_index(inplace=True,drop=True)
            if (len(nrSiteData_df)>0)&(len(finalRelation_df)>0):
                sourceSiteNameList=list(dict.fromkeys(list(finalRelation_df['sourceSiteName'])))
                cellToCellRelationDefine_df=finalRelation_df.copy()
                externalDefineTemp_df=finalRelation_df[['sourceSiteName','destinationSiteName','destinationGNBId','destinationCellID','destinationPCI','destinationNRTAC','destinationArfcnDl','destinationArfcnUl']].copy()
                if len(sourceSiteNameList)==1:
                    cellToCellRelationDefine_df['command']='ADD NRCELLRELATION:NRCELLID='+cellToCellRelationDefine_df['sourceCellID']+',MCC="432",MNC="11",GNBID='+cellToCellRelationDefine_df['destinationGNBId']+',CELLID='+cellToCellRelationDefine_df['destinationCellID']+';'
                    cellToCellRelationDefine_df=cellToCellRelationDefine_df[cellToCellRelationDefine_df['sourceSiteName'].isin(sourceSiteNameList)].copy()
                    cellToCellRelationDefine_df=cellToCellRelationDefine_df.drop_duplicates()
                    cellToCellRelationDefine_df.reset_index(inplace=True,drop=True)
                    externalDefineTemp_df['command']='ADD NREXTERNALNCELL:MCC="432",MNC="11",GNBID='+externalDefineTemp_df['destinationGNBId']+',CELLID='+externalDefineTemp_df['destinationCellID']+',PHYSICALCELLID='+externalDefineTemp_df['destinationPCI']+',TAC='+externalDefineTemp_df['destinationNRTAC']+',SSBDESCMETHOD=SSB_DESC_TYPE_NARFCN,SSBFREQPOS='+externalDefineTemp_df['destinationArfcnDl']+',NRNETWORKINGOPTION=NSA,FREQUENCYBAND=N78;'
                    externalDefineTemp_df=externalDefineTemp_df[externalDefineTemp_df['sourceSiteName'].isin(sourceSiteNameList)].copy()
                    externalDefineTemp_df=externalDefineTemp_df.drop_duplicates()
                    externalDefineTemp_df.reset_index(inplace=True,drop=True)
                else:
                    cellToCellRelationDefine_df['command']='ADD NRCELLRELATION:NRCELLID='+cellToCellRelationDefine_df['sourceCellID']+',MCC="432",MNC="11",GNBID='+cellToCellRelationDefine_df['destinationGNBId']+',CELLID='+cellToCellRelationDefine_df['destinationCellID']+';{'+cellToCellRelationDefine_df['sourceSiteName']+'}'
                    cellToCellRelationDefine_df=cellToCellRelationDefine_df[cellToCellRelationDefine_df['sourceSiteName'].isin(sourceSiteNameList)].copy()
                    cellToCellRelationDefine_df=cellToCellRelationDefine_df.drop_duplicates()
                    cellToCellRelationDefine_df.reset_index(inplace=True,drop=True)
                    externalDefineTemp_df['command']='ADD NREXTERNALNCELL:MCC="432",MNC="11",GNBID='+externalDefineTemp_df['destinationGNBId']+',CELLID='+externalDefineTemp_df['destinationCellID']+',PHYSICALCELLID='+externalDefineTemp_df['destinationPCI']+',TAC='+externalDefineTemp_df['destinationNRTAC']+',SSBDESCMETHOD=SSB_DESC_TYPE_NARFCN,SSBFREQPOS='+externalDefineTemp_df['destinationArfcnDl']+',NRNETWORKINGOPTION=NSA,FREQUENCYBAND=N78;{'+externalDefineTemp_df['sourceSiteName']+'}'
                    externalDefineTemp_df=externalDefineTemp_df[externalDefineTemp_df['sourceSiteName'].isin(sourceSiteNameList)].copy()
                    externalDefineTemp_df=externalDefineTemp_df.drop_duplicates()
                    externalDefineTemp_df.reset_index(inplace=True,drop=True)
                finalOutput_df=pd.concat([externalDefineTemp_df,cellToCellRelationDefine_df],axis=0)
                finalOutput_df=finalOutput_df.drop_duplicates()
                finalOutput_df.reset_index(inplace=True,drop=True)
                finalCommand_df=finalOutput_df.reindex(columns=['sourceSiteName','command'])  
                sourceSiteNameList.sort()
                index_df=pd.DataFrame({'sourceSiteName':sourceSiteNameList})
                finalCommand_df=index_df.merge(finalCommand_df,how='left',on='sourceSiteName')
                finalCommand_df.reset_index(inplace=True,drop=True)
                finalCommandCsv_df=finalCommand_df.loc[finalCommand_df['command']!='',['sourceSiteName','command']].copy()
                finalCommandCsv_df.to_csv(allCommandCsvFileAddress,index=False)
                finalCommandTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['command']].copy()
                finalCommandTxt_df.to_csv(allCommandTxtFileAddress,header=False,index=False,quoting=QUOTE_NONE,sep='\t',mode='w')
                finalCommandTempTxt_df=finalCommand_df.loc[finalCommand_df['command']!='',['sourceSiteName','command']].copy()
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
                                        newfile=open('{}/5gTo5gRelationCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                        newfile.write(fileData)
                                        newfile.close()
                                        fileData,fileNo='',fileNo+1
                                        fileData=tempFileData
                                        tempFileData=dataInLine
                        if len(fileData.encode('utf-8')):
                            if (len(tempFileData.encode('utf-8'))+len(fileData.encode('utf-8')))<maxFileSize:
                                fileData+=tempFileData
                                newfile=open('{}/5gTo5gRelationCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                newfile.write(fileData)
                                newfile.close()
                            else:
                                newfile=open('{}/5gTo5gRelationCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                newfile.write(fileData)
                                newfile.close()
                                fileNo+=1
                                fileData=tempFileData
                                newfile=open('{}/5gTo5gRelationCommand_part{}.txt'.format(folderAddress,fileNo),'w',encoding='utf-8')
                                newfile.write(fileData)
                                newfile.close()
                if os.path.exists(tempTxtFileAddress):os.remove(tempTxtFileAddress)
                return('ResponceOK','ResponceOK')
            else:return('NoData','NoData')
        else:return('NoData','NoData')
        # except:return('ValueError','OperationError')
# with open('nrRelation.json','r') as file:data=json.load(file)    
# nrToNrCommandExport('Export/NrToNrRelation','mongodb://localhost:27017/',data,'1a703a1d-932e-441b-9f9e-0ddafde0c38b')
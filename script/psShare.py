import warnings
warnings.filterwarnings('ignore')
import math,os,time,pymongo,zipfile,json,io
from csv import QUOTE_NONE
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from geopy.distance import geodesic
import geopandas as gpd
import numpy as np
import pandas as pd
from decimal import Decimal
from datetime import datetime,timedelta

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


def psShareDataExportOld(folderAddressJson:str,folderAddressCsvFiles:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        startDate,endDate=dataFilter['startDate'],dataFilter['endDate']
        finalNrData_df=pd.read_csv('DependencyFiles/5GSiteRNC.csv')
        finalNrData_df['SectorName']=finalNrData_df['nrCellName'].str[0:2]+finalNrData_df['nrCellName'].str[4:9]
        finalNrData_df=finalNrData_df[['SectorName','vendorName','RNC']].copy()
        finalNrData_df=finalNrData_df.drop_duplicates()
        finalNrData_df.reset_index(drop=True,inplace=True)
        finalLteData_df,finalUmtsData_df=finalNrData_df.copy(),finalNrData_df.copy()
        startDateTimeType=datetime.strptime(startDate,'%Y%m%d')
        endDateTimeType=datetime.strptime(endDate,'%Y%m%d')
        collectionNameList,dateList=[],[]
        currentDateTimeType=startDateTimeType
        while currentDateTimeType<=endDateTimeType:
            collectionNameList.append(datetime.strftime(currentDateTimeType,'%Y%m%d')[:-2])
            dateList.append(datetime.strftime(currentDateTimeType,'%Y%m%d'))
            currentDateTimeType+=timedelta(days=1)
        collectionNameList=list(dict.fromkeys(collectionNameList))
        if len(dateList)==0:return('NoData')
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','DATE_KEY':{'$in':dateList}},{'_id':False}))
        nrData_df=pd.DataFrame(dataList)
        if nrData_df.empty:return('NoData')
        columnsList=['SectorName','RNC']
        for item in dateList:
            temp_df=nrData_df[nrData_df['DATE_KEY']==str(item)].copy()
            if temp_df.empty:temp_df=pd.DataFrame(columns=['DATE_KEY','NE_NAME','KPI_NAME','VALUE'])
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalNrData_df=finalNrData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalNrData_df=finalNrData_df.drop_duplicates()
            finalNrData_df.reset_index(drop=True,inplace=True)
            finalNrData_df.fillna(0,inplace=True)
            finalNrData_df.rename(columns={'VALUE':'Nr_{}'.format(item)},inplace=True)
            finalNrData_df['RNCLevelNr_{}'.format(item)]=finalNrData_df.groupby('RNC')['Nr_{}'.format(item)].transform('sum')
            columnsList.append('Nr_{}'.format(item))
            columnsList.append('RNCLevelNr_{}'.format(item))
            finalNrData_df=finalNrData_df[columnsList].copy()
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':{'$in':['Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']},'DATE_KEY':{'$in':dateList},'NE_NAME':{'$in':list(finalNrData_df['SectorName'].unique())}},{'_id':False}))
        lteData_df=pd.DataFrame(dataList)
        columnsList=['SectorName','RNC']
        for item in dateList:
            temp_df=lteData_df[lteData_df['DATE_KEY']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalLteData_df=finalLteData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalLteData_df.fillna(0,inplace=True)
            finalLteData_df.rename(columns={'VALUE':'Lte_{}'.format(item)},inplace=True)
            finalLteData_df['RNCLevelLte_{}'.format(item)]=finalLteData_df.groupby('RNC')['Lte_{}'.format(item)].transform('sum')
            columnsList.append('Lte_{}'.format(item))
            columnsList.append('RNCLevelLte_{}'.format(item))
            finalLteData_df=finalLteData_df[columnsList].copy()
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':{'$in':['PS_Total_payload(GB)(Hu_Cell)','PS_Volume(GB)(UCell_Eric)']},'DATE_KEY':{'$in':dateList},'NE_NAME':{'$in':list(finalNrData_df['SectorName'].unique())}},{'_id':False}))
        umtsData_df=pd.DataFrame(dataList)
        columnsList=['SectorName','RNC']
        for item in dateList:
            temp_df=umtsData_df[umtsData_df['DATE_KEY']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalUmtsData_df=finalUmtsData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalUmtsData_df.fillna(0,inplace=True)
            finalUmtsData_df.rename(columns={'VALUE':'Umts_{}'.format(item)},inplace=True)
            finalUmtsData_df['RNCLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('RNC')['Umts_{}'.format(item)].transform('sum')
            columnsList.append('Umts_{}'.format(item))
            columnsList.append('RNCLevelUmts_{}'.format(item))
            finalUmtsData_df=finalUmtsData_df[columnsList].copy()
        del finalLteData_df['RNC']
        final_df=finalNrData_df.merge(finalLteData_df,how='inner',on='SectorName') 
        del finalUmtsData_df['RNC']
        final_df=final_df.merge(finalUmtsData_df,how='inner',on='SectorName')
        final_df['Site']=final_df['SectorName'].str[:-1]
        final_df['SiteInRNC']=final_df.groupby('RNC')['Site'].transform('nunique')
        final_df['SectorInRNC']=final_df.groupby('RNC')['SectorName'].transform('nunique')
        columnsList=['Site','SectorName','RNC','SiteInRNC','SectorInRNC']
        for item in dateList:
            final_df['SectorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')
            final_df['NrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['LtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['UmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['RNCLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['RNCLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['RNCLevelUmts_{}'.format(item)],errors='coerce')
            final_df['RNCLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            columnsList.append('Nr_{}'.format(item))
            columnsList.append('NrPSSharePer_{}'.format(item))
            columnsList.append('Lte_{}'.format(item))
            columnsList.append('LtePSSharePer_{}'.format(item))
            columnsList.append('Umts_{}'.format(item))
            columnsList.append('UmtsPSSharePer_{}'.format(item))
            columnsList.append('SectorLevelTotalTraffic_{}'.format(item))    
            columnsList.append('RNCLevelNr_{}'.format(item))
            columnsList.append('RNCLevelNrPSSharePer_{}'.format(item))
            columnsList.append('RNCLevelLte_{}'.format(item))
            columnsList.append('RNCLevelLtePSSharePer_{}'.format(item))
            columnsList.append('RNCLevelUmts_{}'.format(item))
            columnsList.append('RNCLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('RNCLevelTotalTraffic_{}'.format(item))
        final_df=final_df[columnsList].copy()
        final_df['SectorLevelNrAllTraffic']=final_df['Nr_{}'.format(dateList[0])]
        final_df['SectorLevelLteAllTraffic']=final_df['Lte_{}'.format(dateList[0])]
        final_df['SectorLevelUmtsAllTraffic']=final_df['Umts_{}'.format(dateList[0])]
        for item in dateList[1:]:
            final_df['SectorLevelNrAllTraffic']=pd.to_numeric(final_df['SectorLevelNrAllTraffic'],errors='coerce')+pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')
            final_df['SectorLevelLteAllTraffic']=pd.to_numeric(final_df['SectorLevelLteAllTraffic'],errors='coerce')+pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')
            final_df['SectorLevelUmtsAllTraffic']=pd.to_numeric(final_df['SectorLevelUmtsAllTraffic'],errors='coerce')+pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')
        final_df['SectorLevelAllTraffic']=pd.to_numeric(final_df['SectorLevelNrAllTraffic'],errors='coerce')+pd.to_numeric(final_df['SectorLevelLteAllTraffic'],errors='coerce')+pd.to_numeric(final_df['SectorLevelUmtsAllTraffic'],errors='coerce')
        final_df['SectorLevelAllNrPSSharePer']=100*pd.to_numeric(final_df['SectorLevelNrAllTraffic'],errors='coerce')/pd.to_numeric(final_df['SectorLevelAllTraffic'],errors='coerce')
        final_df['SectorLevelAllLtePSSharePer']=100*pd.to_numeric(final_df['SectorLevelLteAllTraffic'],errors='coerce')/pd.to_numeric(final_df['SectorLevelAllTraffic'],errors='coerce')
        final_df['SectorLevelAllUmtsPSSharePer']=100*pd.to_numeric(final_df['SectorLevelUmtsAllTraffic'],errors='coerce')/pd.to_numeric(final_df['SectorLevelAllTraffic'],errors='coerce')
        final_df['RNCLevelAllTraffic']=final_df.groupby('RNC')['SectorLevelAllTraffic'].transform('sum')
        final_df['RNCLevelNrAllTraffic']=final_df.groupby('RNC')['SectorLevelNrAllTraffic'].transform('sum')
        final_df['RNCLevelLteAllTraffic']=final_df.groupby('RNC')['SectorLevelLteAllTraffic'].transform('sum')
        final_df['RNCLevelUmtsAllTraffic']=final_df.groupby('RNC')['SectorLevelUmtsAllTraffic'].transform('sum')
        final_df['RNCLevelAllNrPSSharePer']=100*pd.to_numeric(final_df['RNCLevelNrAllTraffic'],errors='coerce')/pd.to_numeric(final_df['RNCLevelAllTraffic'],errors='coerce')
        final_df['RNCLevelAllLtePSSharePer']=100*pd.to_numeric(final_df['RNCLevelLteAllTraffic'],errors='coerce')/pd.to_numeric(final_df['RNCLevelAllTraffic'],errors='coerce')
        final_df['RNCLevelAllUmtsPSSharePer']=100*pd.to_numeric(final_df['RNCLevelUmtsAllTraffic'],errors='coerce')/pd.to_numeric(final_df['RNCLevelAllTraffic'],errors='coerce')
        # final_df.fillna('',inplace=True)
        # final_df=final_df.apply(pd.to_numeric, errors='coerce')
        exclude_cols = ['Site', 'SectorName', 'RNC']
        cols=final_df.columns.difference(exclude_cols)
        final_df[cols]=final_df[cols].apply(pd.to_numeric, errors='coerce')
        # cols=final_df.select_dtypes(include='object').columns
        # final_df[cols]=final_df[cols].apply(pd.to_numeric, errors='coerce')
        finalSiteData=final_df[['RNC','SiteInRNC','SectorInRNC']].copy()
        finalSiteData=finalSiteData.drop_duplicates()
        finalSiteData.reset_index(drop=True,inplace=True)
        finalSiteData.sort_values('RNC',inplace=True)
        finalSiteData.reset_index(drop=True,inplace=True)
        jsonSiteData=finalSiteData.to_dict(orient='records')
        finalAllRncLevel_df=final_df[['RNC','RNCLevelNrAllTraffic','RNCLevelAllNrPSSharePer','RNCLevelLteAllTraffic','RNCLevelAllLtePSSharePer','RNCLevelUmtsAllTraffic','RNCLevelAllUmtsPSSharePer','RNCLevelAllTraffic']].copy()
        finalAllRncLevel_df=finalAllRncLevel_df.drop_duplicates()
        finalAllRncLevel_df.reset_index(drop=True,inplace=True)
        finalAllRncLevel_df.sort_values('RNC',inplace=True)
        finalAllRncLevel_df.reset_index(drop=True,inplace=True)
        jsonAllRncLevelData=finalAllRncLevel_df.to_dict(orient='records')
        rncLevelColumnsList=['RNC']
        for item in dateList:
            rncLevelColumnsList.append('RNCLevelNr_{}'.format(item))
            rncLevelColumnsList.append('RNCLevelNrPSSharePer_{}'.format(item))
            rncLevelColumnsList.append('RNCLevelLte_{}'.format(item))
            rncLevelColumnsList.append('RNCLevelLtePSSharePer_{}'.format(item))
            rncLevelColumnsList.append('RNCLevelUmts_{}'.format(item))
            rncLevelColumnsList.append('RNCLevelUmtsPSSharePer_{}'.format(item))
        finalDailyRncLevel_df=final_df[rncLevelColumnsList].copy()
        finalDailyRncLevel_df=finalDailyRncLevel_df.drop_duplicates()
        finalDailyRncLevel_df.reset_index(drop=True,inplace=True)
        finalDailyRncLevel_df.sort_values('RNC',inplace=True)
        finalDailyRncLevel_df.reset_index(drop=True,inplace=True)
        finalDailyRncLevel_df.fillna('',inplace=True)
        jsonDailyRncLevelData=[]
        for element in finalDailyRncLevel_df.to_dict(orient='records'):
            subDict={}
            subDict['RNC']=element['RNC']
            for item in dateList:
                dailyDataDict={}
                dailyDataDict['RNCLevelNr']=element['RNCLevelNr_{}'.format(item)]
                dailyDataDict['RNCLevelNrPSSharePer']=element['RNCLevelNrPSSharePer_{}'.format(item)]
                dailyDataDict['RNCLevelLte']=element['RNCLevelLte_{}'.format(item)]
                dailyDataDict['RNCLevelLtePSSharePer']=element['RNCLevelLtePSSharePer_{}'.format(item)]
                dailyDataDict['RNCLevelUmts']=element['RNCLevelUmts_{}'.format(item)]
                dailyDataDict['RNCLevelUmtsPSSharePer']=element['RNCLevelUmtsPSSharePer_{}'.format(item)]
                subDict[item]=dailyDataDict
            jsonDailyRncLevelData.append(subDict)
        finalAllSectorLevel_df=final_df[['SectorName','RNC','SectorLevelNrAllTraffic','SectorLevelAllNrPSSharePer','SectorLevelLteAllTraffic','SectorLevelAllLtePSSharePer','SectorLevelUmtsAllTraffic','SectorLevelAllUmtsPSSharePer','SectorLevelAllTraffic']].copy()
        finalAllSectorLevel_df=finalAllSectorLevel_df.drop_duplicates()
        finalAllSectorLevel_df.reset_index(drop=True,inplace=True)
        finalAllSectorLevel_df.sort_values('SectorLevelAllNrPSSharePer',inplace=True,ascending=False)
        finalAllSectorLevel_df.reset_index(drop=True,inplace=True)
        finalAllSectorLevel_df.fillna('',inplace=True)
        jsonAllSectorLevelData=finalAllSectorLevel_df.to_dict(orient='records')
        sectorLevelColumnsList=['SectorName','RNC']
        for item in dateList:
            sectorLevelColumnsList.append('Nr_{}'.format(item))
            sectorLevelColumnsList.append('NrPSSharePer_{}'.format(item))
            sectorLevelColumnsList.append('Lte_{}'.format(item))
            sectorLevelColumnsList.append('LtePSSharePer_{}'.format(item))
            sectorLevelColumnsList.append('Umts_{}'.format(item))
            sectorLevelColumnsList.append('UmtsPSSharePer_{}'.format(item))
        finalDailySectorLevel_df=final_df[sectorLevelColumnsList].copy()
        finalDailySectorLevel_df=finalDailySectorLevel_df.drop_duplicates()
        finalDailySectorLevel_df.reset_index(drop=True,inplace=True)
        finalDailySectorLevel_df.fillna('',inplace=True)
        jsonDailySectorLevelData=[]
        for element in finalDailySectorLevel_df.to_dict(orient='records'):
            subDict={}
            subDict['SectorName']=element['SectorName']
            subDict['RNC']=element['RNC']
            for item in dateList:
                dailyDataDict={}
                dailyDataDict['Nr']=element['Nr_{}'.format(item)]
                dailyDataDict['NrPSSharePer']=element['NrPSSharePer_{}'.format(item)]
                dailyDataDict['Lte']=element['Lte_{}'.format(item)]
                dailyDataDict['LtePSSharePer']=element['LtePSSharePer_{}'.format(item)]
                dailyDataDict['Umts']=element['Umts_{}'.format(item)]
                dailyDataDict['UmtsPSSharePer']=element['UmtsPSSharePer_{}'.format(item)]
                subDict[item]=dailyDataDict
            jsonDailySectorLevelData.append(subDict)
        # jsonDailySectorLevelData=finalDailySectorLevel_df.to_dict(orient='records')
        mainDict={}
        mainDict['requestID']=requestID
        mainDict['SiteData']=jsonSiteData
        mainDict['AllRncLevelData']=jsonAllRncLevelData
        mainDict['DailyRncLevelData']=jsonDailyRncLevelData
        mainDict['AllSectorLevelData']=jsonAllSectorLevelData
        mainDict['DailySectorLevelData']=jsonDailySectorLevelData
        with open('{}/Export.json'.format(folderAddressJson),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddressJson),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddressJson):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddressJson)
                    zipf.write(fullPath,relativePath)
        final_df.to_csv('{}/AllData.csv'.format(folderAddressCsvFiles),index=False)
        finalAllRncLevel_df.to_csv('{}/RNCLevelWithoutDate.csv'.format(folderAddressCsvFiles),index=False)
        finalDailyRncLevel_df.to_csv('{}/RNCLevelDaily.csv'.format(folderAddressCsvFiles),index=False)
        finalAllSectorLevel_df.to_csv('{}/SectorLevelWithoutDate.csv'.format(folderAddressCsvFiles),index=False)
        finalDailySectorLevel_df.to_csv('{}/SectorLevelDaily.csv'.format(folderAddressCsvFiles),index=False)
        with zipfile.ZipFile('{}.zip'.format(folderAddressCsvFiles),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddressCsvFiles):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddressCsvFiles)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    #  except:return('ValueError')
# reqBody={'startDate':'20251223','endDate':'20251223'}
# print(psShareDataExport('Export/PSShareData/','Export/PSShareData/','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))

def arasDbRead(mongoDbDataBaseUrl:str,provinceName:str):
    try:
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
        # print(arasCollectionName)
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False,'node_code':True,'city_finglish':True})))
        arasData_df=arasData_df.drop_duplicates(subset='node_code',keep='first')
        arasData_df.reset_index(drop=True,inplace=True)
        return(arasData_df)
    except:return(pd.DataFrame())
# print(arasDbRead('mongodb://localhost:27017/','Tehran'))
'''
def psShareDataExportPlus(folderAddressJson:str,folderAddressCsvFiles:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    # try:
        print('psShareDataExport1')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        startDate,endDate=dataFilter['startDate'],dataFilter['endDate']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if not aras_df.empty:
            aras_df['City_nonCity']=aras_df['city_finglish'].apply(lambda x:'City' if str(x)=='Tehran' else 'nonCity')
            aras_df['SiteName']=aras_df['node_code']
            aras_df:pd.DataFrame=aras_df[['SiteName','City_nonCity']].copy()
            aras_df=aras_df.drop_duplicates(subset='SiteName',keep='first')
            aras_df.reset_index(drop=True,inplace=True)
        else:aras_df=pd.DataFrame(columns=['SiteName','City_nonCity'])
        finalNrData_df=pd.read_csv('DependencyFiles/5GSiteRNC.csv')
        finalNrData_df['SectorName']=finalNrData_df['nrCellName'].str[0:2]+finalNrData_df['nrCellName'].str[4:9]
        finalNrData_df['SiteName']=finalNrData_df['SectorName'].str[:-1]
        finalNrData_df=finalNrData_df.merge(aras_df,how='left',on='SiteName')
        finalNrData_df:pd.DataFrame=finalNrData_df[['SectorName','vendorName','RNC','City_nonCity']].copy()
        finalNrData_df=finalNrData_df.drop_duplicates()
        finalNrData_df.reset_index(drop=True,inplace=True)
        finalLteData_df,finalUmtsData_df=finalNrData_df.copy(),finalNrData_df.copy()
        startDateTimeType=datetime.strptime(startDate,'%Y%m%d')
        endDateTimeType=datetime.strptime(endDate,'%Y%m%d')
        collectionNameList,dateList=[],[]
        currentDateTimeType=startDateTimeType
        while currentDateTimeType<=endDateTimeType:
            collectionNameList.append(datetime.strftime(currentDateTimeType,'%Y%m%d')[:-2])
            dateList.append(datetime.strftime(currentDateTimeType,'%Y%m%d'))
            currentDateTimeType+=timedelta(days=1)
        collectionNameList=list(dict.fromkeys(collectionNameList))
        if len(dateList)==0:return('NoData')
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','DATE_KEY':{'$in':dateList}},{'_id':False}))
        nrData_df=pd.DataFrame(dataList)
        if nrData_df.empty:return('NoData')
        columnsList=['SectorName','vendorName','RNC','City_nonCity']
        for item in dateList:
            temp_df:pd.DataFrame=nrData_df[nrData_df['DATE_KEY']==str(item)].copy()
            if temp_df.empty:temp_df=pd.DataFrame(columns=['DATE_KEY','NE_NAME','KPI_NAME','VALUE'])
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalNrData_df=finalNrData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalNrData_df=finalNrData_df.drop_duplicates()
            finalNrData_df.reset_index(drop=True,inplace=True)
            finalNrData_df.fillna(0,inplace=True)
            finalNrData_df.rename(columns={'VALUE':'Nr_{}'.format(item)},inplace=True)
            finalNrData_df['RNCLevelNr_{}'.format(item)]=finalNrData_df.groupby('RNC')['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['CityLevelNr_{}'.format(item)]=finalNrData_df.groupby('City_nonCity')['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['VendorLevelNr_{}'.format(item)]=finalNrData_df.groupby('vendorName')['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['CityVendorLevelNr_{}'.format(item)]=finalNrData_df.groupby(['vendorName','City_nonCity'])['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['ProvinceLevelNr_{}'.format(item)]=finalNrData_df['Nr_{}'.format(item)].sum()
            columnsList.append('Nr_{}'.format(item))
            columnsList.append('RNCLevelNr_{}'.format(item))
            columnsList.append('CityLevelNr_{}'.format(item))
            columnsList.append('VendorLevelNr_{}'.format(item))
            columnsList.append('CityVendorLevelNr_{}'.format(item))
            columnsList.append('ProvinceLevelNr_{}'.format(item))
            finalNrData_df=finalNrData_df[columnsList].copy()
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':{'$in':['Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']},'DATE_KEY':{'$in':dateList},'NE_NAME':{'$in':list(finalNrData_df['SectorName'].unique())}},{'_id':False}))
        lteData_df=pd.DataFrame(dataList)
        columnsList=['SectorName','vendorName','RNC','City_nonCity']
        for item in dateList:
            temp_df=lteData_df[lteData_df['DATE_KEY']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalLteData_df=finalLteData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalLteData_df.fillna(0,inplace=True)
            finalLteData_df.rename(columns={'VALUE':'Lte_{}'.format(item)},inplace=True)
            finalLteData_df['RNCLevelLte_{}'.format(item)]=finalLteData_df.groupby('RNC')['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['CityLevelLte_{}'.format(item)]=finalLteData_df.groupby('City_nonCity')['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['VendorLevelLte_{}'.format(item)]=finalLteData_df.groupby('vendorName')['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['CityVendorLevelLte_{}'.format(item)]=finalLteData_df.groupby(['vendorName','City_nonCity'])['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['ProvinceLevelLte_{}'.format(item)]=finalLteData_df['Lte_{}'.format(item)].sum()
            columnsList.append('Lte_{}'.format(item))
            columnsList.append('RNCLevelLte_{}'.format(item))
            columnsList.append('CityLevelLte_{}'.format(item))
            columnsList.append('VendorLevelLte_{}'.format(item))
            columnsList.append('CityVendorLevelLte_{}'.format(item))
            columnsList.append('ProvinceLevelLte_{}'.format(item))
            finalLteData_df=finalLteData_df[columnsList].copy()
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':{'$in':['PS_Total_payload(GB)(Hu_Cell)','PS_Volume(GB)(UCell_Eric)']},'DATE_KEY':{'$in':dateList},'NE_NAME':{'$in':list(finalNrData_df['SectorName'].unique())}},{'_id':False}))
        umtsData_df=pd.DataFrame(dataList)
        columnsList=['SectorName','vendorName','RNC','City_nonCity']
        for item in dateList:
            temp_df=umtsData_df[umtsData_df['DATE_KEY']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalUmtsData_df=finalUmtsData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalUmtsData_df.fillna(0,inplace=True)
            finalUmtsData_df.rename(columns={'VALUE':'Umts_{}'.format(item)},inplace=True)
            finalUmtsData_df['RNCLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('RNC')['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['CityLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('City_nonCity')['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['VendorLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('vendorName')['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['CityVendorLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby(['vendorName','City_nonCity'])['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['ProvinceLevelUmts_{}'.format(item)]=finalUmtsData_df['Umts_{}'.format(item)].sum()
            columnsList.append('Umts_{}'.format(item))
            columnsList.append('RNCLevelUmts_{}'.format(item))
            columnsList.append('CityLevelUmts_{}'.format(item))
            columnsList.append('VendorLevelUmts_{}'.format(item))
            columnsList.append('CityVendorLevelUmts_{}'.format(item))
            columnsList.append('ProvinceLevelUmts_{}'.format(item))
            finalUmtsData_df=finalUmtsData_df[columnsList].copy()
        finalLteData_df.drop(columns=['RNC','vendorName','City_nonCity'],axis=1,inplace=True)
        final_df=finalNrData_df.merge(finalLteData_df,how='inner',on='SectorName') 
        finalUmtsData_df.drop(columns=['RNC','vendorName','City_nonCity'],axis=1,inplace=True)
        final_df=final_df.merge(finalUmtsData_df,how='inner',on='SectorName')
        final_df['Site']=final_df['SectorName'].str[:-1]
        final_df['SiteInRNC']=final_df.groupby('RNC')['Site'].transform('nunique')
        final_df['SectorInRNC']=final_df.groupby('RNC')['SectorName'].transform('nunique')
        columnsList=['Site','SectorName','vendorName','RNC','City_nonCity','SiteInRNC','SectorInRNC']
        for item in dateList:
            final_df['SectorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')
            final_df['NrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['LtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['UmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['RNCLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['RNCLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['RNCLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['RNCLevelUmts_{}'.format(item)],errors='coerce')
            final_df['RNCLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['CityLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['CityLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityLevelUmts_{}'.format(item)],errors='coerce')
            final_df['CityLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['VendorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['VendorLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['VendorLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['VendorLevelUmts_{}'.format(item)],errors='coerce')
            final_df['VendorLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['VendorLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['VendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['VendorLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['VendorLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['VendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['VendorLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['VendorLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['VendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['CityVendorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['CityVendorLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityVendorLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityVendorLevelUmts_{}'.format(item)],errors='coerce')
            final_df['CityVendorLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityVendorLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityVendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityVendorLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityVendorLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityVendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityVendorLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityVendorLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityVendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['ProvinceLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['ProvinceLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['ProvinceLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['ProvinceLevelUmts_{}'.format(item)],errors='coerce')
            final_df['ProvinceLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['ProvinceLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['ProvinceLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['ProvinceLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['ProvinceLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['ProvinceLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['ProvinceLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['ProvinceLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['ProvinceLevelTotalTraffic_{}'.format(item)],errors='coerce')

            columnsList.append('Nr_{}'.format(item))
            columnsList.append('NrPSSharePer_{}'.format(item))
            columnsList.append('Lte_{}'.format(item))
            columnsList.append('LtePSSharePer_{}'.format(item))
            columnsList.append('Umts_{}'.format(item))
            columnsList.append('UmtsPSSharePer_{}'.format(item))
            columnsList.append('SectorLevelTotalTraffic_{}'.format(item)) 
               
            columnsList.append('RNCLevelNr_{}'.format(item))
            columnsList.append('RNCLevelNrPSSharePer_{}'.format(item))
            columnsList.append('RNCLevelLte_{}'.format(item))
            columnsList.append('RNCLevelLtePSSharePer_{}'.format(item))
            columnsList.append('RNCLevelUmts_{}'.format(item))
            columnsList.append('RNCLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('RNCLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('CityLevelNr_{}'.format(item))
            columnsList.append('CityLevelNrPSSharePer_{}'.format(item))
            columnsList.append('CityLevelLte_{}'.format(item))
            columnsList.append('CityLevelLtePSSharePer_{}'.format(item))
            columnsList.append('CityLevelUmts_{}'.format(item))
            columnsList.append('CityLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('CityLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('VendorLevelNr_{}'.format(item))
            columnsList.append('VendorLevelNrPSSharePer_{}'.format(item))
            columnsList.append('VendorLevelLte_{}'.format(item))
            columnsList.append('VendorLevelLtePSSharePer_{}'.format(item))
            columnsList.append('VendorLevelUmts_{}'.format(item))
            columnsList.append('VendorLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('VendorLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('CityVendorLevelNr_{}'.format(item))
            columnsList.append('CityVendorLevelNrPSSharePer_{}'.format(item))
            columnsList.append('CityVendorLevelLte_{}'.format(item))
            columnsList.append('CityVendorLevelLtePSSharePer_{}'.format(item))
            columnsList.append('CityVendorLevelUmts_{}'.format(item))
            columnsList.append('CityVendorLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('CityVendorLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('ProvinceLevelNr_{}'.format(item))
            columnsList.append('ProvinceLevelNrPSSharePer_{}'.format(item))
            columnsList.append('ProvinceLevelLte_{}'.format(item))
            columnsList.append('ProvinceLevelLtePSSharePer_{}'.format(item))
            columnsList.append('ProvinceLevelUmts_{}'.format(item))
            columnsList.append('ProvinceLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('ProvinceLevelTotalTraffic_{}'.format(item))
        
        final_df.fillna('',inplace=True)
        
        mainDict={'requestID':requestID}
        # Province level data export
        provinceLevelDataColumnsList=[]
        for item in dateList:provinceLevelDataColumnsList+=['ProvinceLevelNr_{}'.format(item),'ProvinceLevelLte_{}'.format(item),'ProvinceLevelUmts_{}'.format(item),'ProvinceLevelNrPSSharePer_{}'.format(item),'ProvinceLevelLtePSSharePer_{}'.format(item),'ProvinceLevelUmtsPSSharePer_{}'.format(item)]
        provinceLevelData_df=final_df.copy()
        provinceLevelData_df['ProvinceName']=provinceName.title()
        provinceLevelDataColumnsList.insert(0,'ProvinceName')
        provinceLevelData_df:pd.DataFrame=provinceLevelData_df[provinceLevelDataColumnsList].copy()
        provinceLevelData_df=provinceLevelData_df.drop_duplicates()
        provinceLevelData_df.reset_index(drop=True,inplace=True)
        provinceLevelData_df.to_csv('{}/ProvinceLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyProvinceLevelData=[]
        for element in provinceLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['Province']=element['ProvinceName']
            for item in dateList:subDict[item]={'ProvinceLevelNr':element['ProvinceLevelNr_{}'.format(item)],'ProvinceLevelNrPSSharePer':element['ProvinceLevelNrPSSharePer_{}'.format(item)],'ProvinceLevelLte':element['ProvinceLevelLte_{}'.format(item)],'ProvinceLevelLtePSSharePer':element['ProvinceLevelLtePSSharePer_{}'.format(item)],'ProvinceLevelUmts':element['ProvinceLevelUmts_{}'.format(item)],'ProvinceLevelUmtsPSSharePer':element['ProvinceLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyProvinceLevelData.append(subDict)
        mainDict['AllProvinceLevelData']=jsonDailyProvinceLevelData
        # Vendor level data export
        vendorLevelDataColumnsList=[]
        for item in dateList:vendorLevelDataColumnsList+=['VendorLevelNr_{}'.format(item),'VendorLevelLte_{}'.format(item),'VendorLevelUmts_{}'.format(item),'VendorLevelNrPSSharePer_{}'.format(item),'VendorLevelLtePSSharePer_{}'.format(item),'VendorLevelUmtsPSSharePer_{}'.format(item)]
        vendorLevelData_df=final_df.copy()
        vendorLevelDataColumnsList.insert(0,'vendorName')
        vendorLevelData_df:pd.DataFrame=vendorLevelData_df[vendorLevelDataColumnsList].copy()
        vendorLevelData_df=vendorLevelData_df.drop_duplicates()
        vendorLevelData_df.reset_index(drop=True,inplace=True)
        vendorLevelData_df.to_csv('{}/VendorLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyVendorLevelData=[]
        for element in vendorLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['Vendor']=element['vendorName']
            for item in dateList:subDict[item]={'VendorLevelNr':element['VendorLevelNr_{}'.format(item)],'VendorLevelNrPSSharePer':element['VendorLevelNrPSSharePer_{}'.format(item)],'VendorLevelLte':element['VendorLevelLte_{}'.format(item)],'VendorLevelLtePSSharePer':element['VendorLevelLtePSSharePer_{}'.format(item)],'VendorLevelUmts':element['VendorLevelUmts_{}'.format(item)],'VendorLevelUmtsPSSharePer':element['VendorLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyVendorLevelData.append(subDict)
        mainDict['AllVendorLevelData']=jsonDailyVendorLevelData
        # City/nonCity level data export
        cityLevelDataColumnsList=[]
        for item in dateList:cityLevelDataColumnsList+=['CityLevelNr_{}'.format(item),'CityLevelLte_{}'.format(item),'CityLevelUmts_{}'.format(item),'CityLevelNrPSSharePer_{}'.format(item),'CityLevelLtePSSharePer_{}'.format(item),'CityLevelUmtsPSSharePer_{}'.format(item)]
        cityLevelData_df=final_df.copy()
        cityLevelDataColumnsList.insert(0,'City_nonCity')
        cityLevelData_df:pd.DataFrame=cityLevelData_df[cityLevelDataColumnsList].copy()
        cityLevelData_df=cityLevelData_df.drop_duplicates()
        cityLevelData_df.reset_index(drop=True,inplace=True)
        cityLevelData_df.to_csv('{}/CityLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyCityLevelData=[]
        for element in cityLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['City']=element['City_nonCity']
            for item in dateList:subDict[item]={'CityLevelNr':element['CityLevelNr_{}'.format(item)],'CityLevelNrPSSharePer':element['CityLevelNrPSSharePer_{}'.format(item)],'CityLevelLte':element['CityLevelLte_{}'.format(item)],'CityLevelLtePSSharePer':element['CityLevelLtePSSharePer_{}'.format(item)],'CityLevelUmts':element['CityLevelUmts_{}'.format(item)],'CityLevelUmtsPSSharePer':element['CityLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyCityLevelData.append(subDict)
        mainDict['AllCityLevelData']=jsonDailyCityLevelData
        # City/nonCity per Vendor level data export
        cityVendorLevelDataColumnsList=[]
        for item in dateList:cityVendorLevelDataColumnsList+=['CityVendorLevelNr_{}'.format(item),'CityVendorLevelLte_{}'.format(item),'CityVendorLevelUmts_{}'.format(item),'CityVendorLevelNrPSSharePer_{}'.format(item),'CityVendorLevelLtePSSharePer_{}'.format(item),'CityVendorLevelUmtsPSSharePer_{}'.format(item)]
        cityVendorLevelData_df=final_df.copy()
        cityVendorLevelDataColumnsList.insert(0,'vendorName')
        cityVendorLevelDataColumnsList.insert(0,'City_nonCity')
        cityVendorLevelData_df:pd.DataFrame=cityVendorLevelData_df[cityVendorLevelDataColumnsList].copy()
        cityVendorLevelData_df=cityVendorLevelData_df.drop_duplicates()
        cityVendorLevelData_df.reset_index(drop=True,inplace=True)
        cityVendorLevelData_df.to_csv('{}/City_nonCityPerVendorLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyCityVendorLevelData=[]
        for element in cityVendorLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['City_nonCity']=element['City_nonCity']
            subDict['Vendor']=element['vendorName']
            for item in dateList:subDict[item]={'CityVendorLevelNr':element['CityVendorLevelNr_{}'.format(item)],'CityVendorLevelNrPSSharePer':element['CityVendorLevelNrPSSharePer_{}'.format(item)],'CityVendorLevelLte':element['CityVendorLevelLte_{}'.format(item)],'CityVendorLevelLtePSSharePer':element['CityVendorLevelLtePSSharePer_{}'.format(item)],'CityVendorLevelUmts':element['CityVendorLevelUmts_{}'.format(item)],'CityVendorLevelUmtsPSSharePer':element['CityVendorLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyCityVendorLevelData.append(subDict)
        mainDict['AllCity_nonCityPerVendorLevelData']=jsonDailyCityVendorLevelData
        # RNC level data export
        rncLevelDataColumnsList=[]
        for item in dateList:rncLevelDataColumnsList+=['RNCLevelNr_{}'.format(item),'RNCLevelLte_{}'.format(item),'RNCLevelUmts_{}'.format(item),'RNCLevelNrPSSharePer_{}'.format(item),'RNCLevelLtePSSharePer_{}'.format(item),'RNCLevelUmtsPSSharePer_{}'.format(item)]
        rncLevelData_df=final_df.copy()
        rncLevelDataColumnsList.insert(0,'RNC')
        rncLevelData_df:pd.DataFrame=rncLevelData_df[rncLevelDataColumnsList].copy()
        rncLevelData_df=rncLevelData_df.drop_duplicates()
        rncLevelData_df.reset_index(drop=True,inplace=True)
        rncLevelData_df.to_csv('{}/RNCLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyRncLevelData=[]
        for element in rncLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['RNC']=element['RNC']
            for item in dateList:subDict[item]={'RNCLevelNr':element['RNCLevelNr_{}'.format(item)],'RNCLevelNrPSSharePer':element['RNCLevelNrPSSharePer_{}'.format(item)],'RNCLevelLte':element['RNCLevelLte_{}'.format(item)],'RNCLevelLtePSSharePer':element['RNCLevelLtePSSharePer_{}'.format(item)],'RNCLevelUmts':element['RNCLevelUmts_{}'.format(item)],'RNCLevelUmtsPSSharePer':element['RNCLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyRncLevelData.append(subDict)
        mainDict['AllRNCLevelData']=jsonDailyRncLevelData
        # Sector level data export
        sectorLevelDataColumnsList=[]
        for item in dateList:sectorLevelDataColumnsList+=['Nr_{}'.format(item),'Lte_{}'.format(item),'Umts_{}'.format(item),'NrPSSharePer_{}'.format(item),'LtePSSharePer_{}'.format(item),'UmtsPSSharePer_{}'.format(item)]
        sectorLevelData_df=final_df.copy()
        sectorLevelDataColumnsList.insert(0,'SectorInRNC')
        sectorLevelDataColumnsList.insert(0,'SiteInRNC')
        sectorLevelDataColumnsList.insert(0,'City_nonCity')
        sectorLevelDataColumnsList.insert(0,'RNC')
        sectorLevelDataColumnsList.insert(0,'vendorName')
        sectorLevelDataColumnsList.insert(0,'SectorName')
        sectorLevelData_df:pd.DataFrame=sectorLevelData_df[sectorLevelDataColumnsList].copy()
        sectorLevelData_df=sectorLevelData_df.drop_duplicates()
        sectorLevelData_df.reset_index(drop=True,inplace=True)
        sectorLevelData_df.to_csv('{}/SectorLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailySectorLevelData=[]
        for element in sectorLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['SectorName']=element['SectorName']
            subDict['RNC']=element['RNC']
            for item in dateList:subDict[item]={'Nr':element['Nr_{}'.format(item)],'NrPSSharePer':element['NrPSSharePer_{}'.format(item)],'Lte':element['Lte_{}'.format(item)],'LtePSSharePer':element['LtePSSharePer_{}'.format(item)],'Umts':element['Umts_{}'.format(item)],'UmtsPSSharePer':element['UmtsPSSharePer_{}'.format(item)]}
            jsonDailySectorLevelData.append(subDict)
        mainDict['AllSectorLevelData']=jsonDailySectorLevelData
        #  Site/Sector in RNC
        siteData_df=final_df[['RNC','SiteInRNC','SectorInRNC']].copy()
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(drop=True,inplace=True)
        jsonSiteData=siteData_df.to_dict(orient='records')
        mainDict['SiteData']=jsonSiteData
        with open('{}/Export.json'.format(folderAddressJson),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddressCsvFiles),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddressCsvFiles):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddressCsvFiles)
                    zipf.write(fullPath,relativePath)
        with zipfile.ZipFile('{}.zip'.format(folderAddressJson),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddressJson):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddressJson)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    # except:return('ValueError')
# reqBody={'startDate':'20251201','endDate':'20251227'}
# print(psShareDataExport1('Export/PSShareData/Json','Export/PSShareData/CsvFiles','mongodb://localhost:27017/','Tehran',reqBody,'1a703a1d-932e-441b-9f9e-0ddafde0c38b'))
'''
def psShareDataExport(folderAddressJson:str,folderAddressCsvFiles:str,mongoDbDataBaseUrl:str,provinceName:str,dataFilter:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        startDate,endDate=dataFilter['startDate'],dataFilter['endDate']
        aras_df=arasDbRead('mongodb://localhost:27017/','Tehran')
        if not aras_df.empty:
            aras_df['City_nonCity']=aras_df['city_finglish'].apply(lambda x:'City' if str(x)=='Tehran' else 'nonCity')
            aras_df['SiteName']=aras_df['node_code']
            aras_df:pd.DataFrame=aras_df[['SiteName','City_nonCity']].copy()
            aras_df=aras_df.drop_duplicates(subset='SiteName',keep='first')
            aras_df.reset_index(drop=True,inplace=True)
        else:aras_df=pd.DataFrame(columns=['SiteName','City_nonCity'])
        finalNrData_df=pd.read_csv('DependencyFiles/5GSiteRNC.csv')
        finalNrData_df['SectorName']=finalNrData_df['nrCellName'].str[0:2]+finalNrData_df['nrCellName'].str[4:9]
        finalNrData_df['SiteName']=finalNrData_df['SectorName'].str[:-1]
        finalNrData_df=finalNrData_df.merge(aras_df,how='left',on='SiteName')
        finalNrData_df:pd.DataFrame=finalNrData_df[['SectorName','vendorName','RNC','City_nonCity']].copy()
        finalNrData_df=finalNrData_df.drop_duplicates()
        finalNrData_df.reset_index(drop=True,inplace=True)
        finalLteData_df,finalUmtsData_df=finalNrData_df.copy(),finalNrData_df.copy()
        startDateTimeType=datetime.strptime(startDate,'%Y%m%d')
        endDateTimeType=datetime.strptime(endDate,'%Y%m%d')
        collectionNameList,dateList=[],[]
        currentDateTimeType=startDateTimeType
        while currentDateTimeType<=endDateTimeType:
            collectionNameList.append(datetime.strftime(currentDateTimeType,'%Y%m%d')[:-2])
            dateList.append(datetime.strftime(currentDateTimeType,'%Y%m%d'))
            currentDateTimeType+=timedelta(days=1)
        collectionNameList=list(dict.fromkeys(collectionNameList))
        if len(dateList)==0:return('NoData')
        dataList=[]
        print(collectionNameList)
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':'Total_Traffic_GB_RLC_Layer(HU_5G_CELL)','DATE_KEY':{'$in':dateList}},{'_id':False}))
        nrData_df=pd.DataFrame(dataList)
        if nrData_df.empty:return('NoData')
        columnsList=['SectorName','vendorName','RNC','City_nonCity']
        for item in dateList:
            temp_df:pd.DataFrame=nrData_df[nrData_df['DATE_KEY']==str(item)].copy()
            if temp_df.empty:temp_df=pd.DataFrame(columns=['DATE_KEY','NE_NAME','KPI_NAME','VALUE'])
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalNrData_df=finalNrData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalNrData_df=finalNrData_df.drop_duplicates()
            finalNrData_df.reset_index(drop=True,inplace=True)
            finalNrData_df.fillna(0,inplace=True)
            finalNrData_df.rename(columns={'VALUE':'Nr_{}'.format(item)},inplace=True)
            finalNrData_df['RNCLevelNr_{}'.format(item)]=finalNrData_df.groupby('RNC')['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['CityLevelNr_{}'.format(item)]=finalNrData_df.groupby('City_nonCity')['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['VendorLevelNr_{}'.format(item)]=finalNrData_df.groupby('vendorName')['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['CityVendorLevelNr_{}'.format(item)]=finalNrData_df.groupby(['vendorName','City_nonCity'])['Nr_{}'.format(item)].transform('sum')
            finalNrData_df['ProvinceLevelNr_{}'.format(item)]=finalNrData_df['Nr_{}'.format(item)].sum()
            columnsList.append('Nr_{}'.format(item))
            columnsList.append('RNCLevelNr_{}'.format(item))
            columnsList.append('CityLevelNr_{}'.format(item))
            columnsList.append('VendorLevelNr_{}'.format(item))
            columnsList.append('CityVendorLevelNr_{}'.format(item))
            columnsList.append('ProvinceLevelNr_{}'.format(item))
            finalNrData_df=finalNrData_df[columnsList].copy()
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':{'$in':['Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']},'DATE_KEY':{'$in':dateList},'NE_NAME':{'$in':list(finalNrData_df['SectorName'].unique())}},{'_id':False}))
        lteData_df=pd.DataFrame(dataList)
        columnsList=['SectorName','vendorName','RNC','City_nonCity']
        for item in dateList:
            temp_df=lteData_df[lteData_df['DATE_KEY']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalLteData_df=finalLteData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalLteData_df.fillna(0,inplace=True)
            finalLteData_df.rename(columns={'VALUE':'Lte_{}'.format(item)},inplace=True)
            finalLteData_df['RNCLevelLte_{}'.format(item)]=finalLteData_df.groupby('RNC')['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['CityLevelLte_{}'.format(item)]=finalLteData_df.groupby('City_nonCity')['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['VendorLevelLte_{}'.format(item)]=finalLteData_df.groupby('vendorName')['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['CityVendorLevelLte_{}'.format(item)]=finalLteData_df.groupby(['vendorName','City_nonCity'])['Lte_{}'.format(item)].transform('sum')
            finalLteData_df['ProvinceLevelLte_{}'.format(item)]=finalLteData_df['Lte_{}'.format(item)].sum()
            columnsList.append('Lte_{}'.format(item))
            columnsList.append('RNCLevelLte_{}'.format(item))
            columnsList.append('CityLevelLte_{}'.format(item))
            columnsList.append('VendorLevelLte_{}'.format(item))
            columnsList.append('CityVendorLevelLte_{}'.format(item))
            columnsList.append('ProvinceLevelLte_{}'.format(item))
            finalLteData_df=finalLteData_df[columnsList].copy()
        dataList=[]
        for item in collectionNameList:dataList+=list(myclient['ParsKPIData'][item].find({'KPI_NAME':{'$in':['PS_Total_payload(GB)(Hu_Cell)','PS_Volume(GB)(UCell_Eric)']},'DATE_KEY':{'$in':dateList},'NE_NAME':{'$in':list(finalNrData_df['SectorName'].unique())}},{'_id':False}))
        umtsData_df=pd.DataFrame(dataList)
        columnsList=['SectorName','vendorName','RNC','City_nonCity']
        for item in dateList:
            temp_df=umtsData_df[umtsData_df['DATE_KEY']==str(item)].copy()
            temp_df=temp_df.drop_duplicates()
            temp_df.reset_index(drop=True,inplace=True)
            finalUmtsData_df=finalUmtsData_df.merge(temp_df[['NE_NAME','VALUE']].copy(),how='left',left_on='SectorName',right_on='NE_NAME')
            finalUmtsData_df.fillna(0,inplace=True)
            finalUmtsData_df.rename(columns={'VALUE':'Umts_{}'.format(item)},inplace=True)
            finalUmtsData_df['RNCLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('RNC')['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['CityLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('City_nonCity')['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['VendorLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby('vendorName')['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['CityVendorLevelUmts_{}'.format(item)]=finalUmtsData_df.groupby(['vendorName','City_nonCity'])['Umts_{}'.format(item)].transform('sum')
            finalUmtsData_df['ProvinceLevelUmts_{}'.format(item)]=finalUmtsData_df['Umts_{}'.format(item)].sum()
            columnsList.append('Umts_{}'.format(item))
            columnsList.append('RNCLevelUmts_{}'.format(item))
            columnsList.append('CityLevelUmts_{}'.format(item))
            columnsList.append('VendorLevelUmts_{}'.format(item))
            columnsList.append('CityVendorLevelUmts_{}'.format(item))
            columnsList.append('ProvinceLevelUmts_{}'.format(item))
            finalUmtsData_df=finalUmtsData_df[columnsList].copy()
        finalLteData_df.drop(columns=['RNC','vendorName','City_nonCity'],axis=1,inplace=True)
        final_df=finalNrData_df.merge(finalLteData_df,how='inner',on='SectorName') 
        finalUmtsData_df.drop(columns=['RNC','vendorName','City_nonCity'],axis=1,inplace=True)
        final_df=final_df.merge(finalUmtsData_df,how='inner',on='SectorName')
        final_df['Site']=final_df['SectorName'].str[:-1]
        final_df['SiteInRNC']=final_df.groupby('RNC')['Site'].transform('nunique')
        final_df['SectorInRNC']=final_df.groupby('RNC')['SectorName'].transform('nunique')
        columnsList=['Site','SectorName','vendorName','RNC','City_nonCity','SiteInRNC','SectorInRNC']
        for item in dateList:
            final_df['SectorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')
            final_df['NrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Nr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['LtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Lte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['UmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['Umts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['SectorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['RNCLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['RNCLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['RNCLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['RNCLevelUmts_{}'.format(item)],errors='coerce')
            final_df['RNCLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['RNCLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['RNCLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['RNCLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['CityLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['CityLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityLevelUmts_{}'.format(item)],errors='coerce')
            final_df['CityLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['VendorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['VendorLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['VendorLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['VendorLevelUmts_{}'.format(item)],errors='coerce')
            final_df['VendorLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['VendorLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['VendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['VendorLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['VendorLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['VendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['VendorLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['VendorLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['VendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['CityVendorLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['CityVendorLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityVendorLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['CityVendorLevelUmts_{}'.format(item)],errors='coerce')
            final_df['CityVendorLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityVendorLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityVendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityVendorLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityVendorLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityVendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['CityVendorLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['CityVendorLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['CityVendorLevelTotalTraffic_{}'.format(item)],errors='coerce')
            
            final_df['ProvinceLevelTotalTraffic_{}'.format(item)]=pd.to_numeric(final_df['ProvinceLevelNr_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['ProvinceLevelLte_{}'.format(item)],errors='coerce')+pd.to_numeric(final_df['ProvinceLevelUmts_{}'.format(item)],errors='coerce')
            final_df['ProvinceLevelNrPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['ProvinceLevelNr_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['ProvinceLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['ProvinceLevelLtePSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['ProvinceLevelLte_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['ProvinceLevelTotalTraffic_{}'.format(item)],errors='coerce')
            final_df['ProvinceLevelUmtsPSSharePer_{}'.format(item)]=100*pd.to_numeric(final_df['ProvinceLevelUmts_{}'.format(item)],errors='coerce')/pd.to_numeric(final_df['ProvinceLevelTotalTraffic_{}'.format(item)],errors='coerce')

            columnsList.append('Nr_{}'.format(item))
            columnsList.append('NrPSSharePer_{}'.format(item))
            columnsList.append('Lte_{}'.format(item))
            columnsList.append('LtePSSharePer_{}'.format(item))
            columnsList.append('Umts_{}'.format(item))
            columnsList.append('UmtsPSSharePer_{}'.format(item))
            columnsList.append('SectorLevelTotalTraffic_{}'.format(item)) 
               
            columnsList.append('RNCLevelNr_{}'.format(item))
            columnsList.append('RNCLevelNrPSSharePer_{}'.format(item))
            columnsList.append('RNCLevelLte_{}'.format(item))
            columnsList.append('RNCLevelLtePSSharePer_{}'.format(item))
            columnsList.append('RNCLevelUmts_{}'.format(item))
            columnsList.append('RNCLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('RNCLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('CityLevelNr_{}'.format(item))
            columnsList.append('CityLevelNrPSSharePer_{}'.format(item))
            columnsList.append('CityLevelLte_{}'.format(item))
            columnsList.append('CityLevelLtePSSharePer_{}'.format(item))
            columnsList.append('CityLevelUmts_{}'.format(item))
            columnsList.append('CityLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('CityLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('VendorLevelNr_{}'.format(item))
            columnsList.append('VendorLevelNrPSSharePer_{}'.format(item))
            columnsList.append('VendorLevelLte_{}'.format(item))
            columnsList.append('VendorLevelLtePSSharePer_{}'.format(item))
            columnsList.append('VendorLevelUmts_{}'.format(item))
            columnsList.append('VendorLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('VendorLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('CityVendorLevelNr_{}'.format(item))
            columnsList.append('CityVendorLevelNrPSSharePer_{}'.format(item))
            columnsList.append('CityVendorLevelLte_{}'.format(item))
            columnsList.append('CityVendorLevelLtePSSharePer_{}'.format(item))
            columnsList.append('CityVendorLevelUmts_{}'.format(item))
            columnsList.append('CityVendorLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('CityVendorLevelTotalTraffic_{}'.format(item))
            
            columnsList.append('ProvinceLevelNr_{}'.format(item))
            columnsList.append('ProvinceLevelNrPSSharePer_{}'.format(item))
            columnsList.append('ProvinceLevelLte_{}'.format(item))
            columnsList.append('ProvinceLevelLtePSSharePer_{}'.format(item))
            columnsList.append('ProvinceLevelUmts_{}'.format(item))
            columnsList.append('ProvinceLevelUmtsPSSharePer_{}'.format(item))
            columnsList.append('ProvinceLevelTotalTraffic_{}'.format(item))
    
        final_df.fillna('',inplace=True)
        
        mainDict={'requestID':requestID}
        # Province level data export
        provinceLevelDataColumnsList=[]
        for item in dateList:provinceLevelDataColumnsList+=['ProvinceLevelNr_{}'.format(item),'ProvinceLevelLte_{}'.format(item),'ProvinceLevelUmts_{}'.format(item),'ProvinceLevelNrPSSharePer_{}'.format(item),'ProvinceLevelLtePSSharePer_{}'.format(item),'ProvinceLevelUmtsPSSharePer_{}'.format(item)]
        provinceLevelData_df=final_df.copy()
        provinceLevelData_df['ProvinceName']=provinceName.title()
        provinceLevelDataColumnsList.insert(0,'ProvinceName')
        provinceLevelData_df:pd.DataFrame=provinceLevelData_df[provinceLevelDataColumnsList].copy()
        provinceLevelData_df=provinceLevelData_df.drop_duplicates()
        provinceLevelData_df.reset_index(drop=True,inplace=True)
        provinceLevelData_df.to_csv('{}/ProvinceLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyProvinceLevelData=[]
        for element in provinceLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['Province']=element['ProvinceName']
            for item in dateList:subDict[item]={'ProvinceLevelNr':element['ProvinceLevelNr_{}'.format(item)],'ProvinceLevelNrPSSharePer':element['ProvinceLevelNrPSSharePer_{}'.format(item)],'ProvinceLevelLte':element['ProvinceLevelLte_{}'.format(item)],'ProvinceLevelLtePSSharePer':element['ProvinceLevelLtePSSharePer_{}'.format(item)],'ProvinceLevelUmts':element['ProvinceLevelUmts_{}'.format(item)],'ProvinceLevelUmtsPSSharePer':element['ProvinceLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyProvinceLevelData.append(subDict)
        mainDict['AllProvinceLevelData']=jsonDailyProvinceLevelData
        # Vendor level data export
        vendorLevelDataColumnsList=[]
        for item in dateList:vendorLevelDataColumnsList+=['VendorLevelNr_{}'.format(item),'VendorLevelLte_{}'.format(item),'VendorLevelUmts_{}'.format(item),'VendorLevelNrPSSharePer_{}'.format(item),'VendorLevelLtePSSharePer_{}'.format(item),'VendorLevelUmtsPSSharePer_{}'.format(item)]
        vendorLevelData_df=final_df.copy()
        vendorLevelDataColumnsList.insert(0,'vendorName')
        vendorLevelData_df:pd.DataFrame=vendorLevelData_df[vendorLevelDataColumnsList].copy()
        vendorLevelData_df=vendorLevelData_df.drop_duplicates()
        vendorLevelData_df.reset_index(drop=True,inplace=True)
        vendorLevelData_df.to_csv('{}/VendorLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyVendorLevelData=[]
        for element in vendorLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['Vendor']=element['vendorName']
            for item in dateList:subDict[item]={'VendorLevelNr':element['VendorLevelNr_{}'.format(item)],'VendorLevelNrPSSharePer':element['VendorLevelNrPSSharePer_{}'.format(item)],'VendorLevelLte':element['VendorLevelLte_{}'.format(item)],'VendorLevelLtePSSharePer':element['VendorLevelLtePSSharePer_{}'.format(item)],'VendorLevelUmts':element['VendorLevelUmts_{}'.format(item)],'VendorLevelUmtsPSSharePer':element['VendorLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyVendorLevelData.append(subDict)
        mainDict['AllVendorLevelData']=jsonDailyVendorLevelData
        # City/nonCity level data export
        cityLevelDataColumnsList=[]
        for item in dateList:cityLevelDataColumnsList+=['CityLevelNr_{}'.format(item),'CityLevelLte_{}'.format(item),'CityLevelUmts_{}'.format(item),'CityLevelNrPSSharePer_{}'.format(item),'CityLevelLtePSSharePer_{}'.format(item),'CityLevelUmtsPSSharePer_{}'.format(item)]
        cityLevelData_df=final_df.copy()
        cityLevelDataColumnsList.insert(0,'City_nonCity')
        cityLevelData_df:pd.DataFrame=cityLevelData_df[cityLevelDataColumnsList].copy()
        cityLevelData_df=cityLevelData_df.drop_duplicates()
        cityLevelData_df.reset_index(drop=True,inplace=True)
        cityLevelData_df.to_csv('{}/CityLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyCityLevelData=[]
        for element in cityLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['City']=element['City_nonCity']
            for item in dateList:subDict[item]={'CityLevelNr':element['CityLevelNr_{}'.format(item)],'CityLevelNrPSSharePer':element['CityLevelNrPSSharePer_{}'.format(item)],'CityLevelLte':element['CityLevelLte_{}'.format(item)],'CityLevelLtePSSharePer':element['CityLevelLtePSSharePer_{}'.format(item)],'CityLevelUmts':element['CityLevelUmts_{}'.format(item)],'CityLevelUmtsPSSharePer':element['CityLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyCityLevelData.append(subDict)
        mainDict['AllCityLevelData']=jsonDailyCityLevelData
        # City/nonCity per Vendor level data export
        cityVendorLevelDataColumnsList=[]
        for item in dateList:cityVendorLevelDataColumnsList+=['CityVendorLevelNr_{}'.format(item),'CityVendorLevelLte_{}'.format(item),'CityVendorLevelUmts_{}'.format(item),'CityVendorLevelNrPSSharePer_{}'.format(item),'CityVendorLevelLtePSSharePer_{}'.format(item),'CityVendorLevelUmtsPSSharePer_{}'.format(item)]
        cityVendorLevelData_df=final_df.copy()
        cityVendorLevelDataColumnsList.insert(0,'vendorName')
        cityVendorLevelDataColumnsList.insert(0,'City_nonCity')
        cityVendorLevelData_df:pd.DataFrame=cityVendorLevelData_df[cityVendorLevelDataColumnsList].copy()
        cityVendorLevelData_df=cityVendorLevelData_df.drop_duplicates()
        cityVendorLevelData_df.reset_index(drop=True,inplace=True)
        cityVendorLevelData_df.to_csv('{}/City_nonCityPerVendorLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyCityVendorLevelData=[]
        for element in cityVendorLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['City_nonCity']=element['City_nonCity']
            subDict['Vendor']=element['vendorName']
            for item in dateList:subDict[item]={'CityVendorLevelNr':element['CityVendorLevelNr_{}'.format(item)],'CityVendorLevelNrPSSharePer':element['CityVendorLevelNrPSSharePer_{}'.format(item)],'CityVendorLevelLte':element['CityVendorLevelLte_{}'.format(item)],'CityVendorLevelLtePSSharePer':element['CityVendorLevelLtePSSharePer_{}'.format(item)],'CityVendorLevelUmts':element['CityVendorLevelUmts_{}'.format(item)],'CityVendorLevelUmtsPSSharePer':element['CityVendorLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyCityVendorLevelData.append(subDict)
        mainDict['AllCity_nonCityPerVendorLevelData']=jsonDailyCityVendorLevelData
        # RNC level data export
        rncLevelDataColumnsList=[]
        for item in dateList:rncLevelDataColumnsList+=['RNCLevelNr_{}'.format(item),'RNCLevelLte_{}'.format(item),'RNCLevelUmts_{}'.format(item),'RNCLevelNrPSSharePer_{}'.format(item),'RNCLevelLtePSSharePer_{}'.format(item),'RNCLevelUmtsPSSharePer_{}'.format(item)]
        rncLevelData_df=final_df.copy()
        rncLevelDataColumnsList.insert(0,'RNC')
        rncLevelData_df:pd.DataFrame=rncLevelData_df[rncLevelDataColumnsList].copy()
        rncLevelData_df=rncLevelData_df.drop_duplicates()
        rncLevelData_df.reset_index(drop=True,inplace=True)
        rncLevelData_df.to_csv('{}/RNCLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailyRncLevelData=[]
        for element in rncLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['RNC']=element['RNC']
            for item in dateList:subDict[item]={'RNCLevelNr':element['RNCLevelNr_{}'.format(item)],'RNCLevelNrPSSharePer':element['RNCLevelNrPSSharePer_{}'.format(item)],'RNCLevelLte':element['RNCLevelLte_{}'.format(item)],'RNCLevelLtePSSharePer':element['RNCLevelLtePSSharePer_{}'.format(item)],'RNCLevelUmts':element['RNCLevelUmts_{}'.format(item)],'RNCLevelUmtsPSSharePer':element['RNCLevelUmtsPSSharePer_{}'.format(item)]}
            jsonDailyRncLevelData.append(subDict)
        mainDict['AllRNCLevelData']=jsonDailyRncLevelData
        # Sector level data export
        sectorLevelDataColumnsList=[]
        for item in dateList:sectorLevelDataColumnsList+=['Nr_{}'.format(item),'Lte_{}'.format(item),'Umts_{}'.format(item),'NrPSSharePer_{}'.format(item),'LtePSSharePer_{}'.format(item),'UmtsPSSharePer_{}'.format(item)]
        sectorLevelData_df=final_df.copy()
        sectorLevelDataColumnsList.insert(0,'SectorInRNC')
        sectorLevelDataColumnsList.insert(0,'SiteInRNC')
        sectorLevelDataColumnsList.insert(0,'City_nonCity')
        sectorLevelDataColumnsList.insert(0,'RNC')
        sectorLevelDataColumnsList.insert(0,'vendorName')
        sectorLevelDataColumnsList.insert(0,'SectorName')
        sectorLevelData_df:pd.DataFrame=sectorLevelData_df[sectorLevelDataColumnsList].copy()
        sectorLevelData_df=sectorLevelData_df.drop_duplicates()
        sectorLevelData_df.reset_index(drop=True,inplace=True)
        sectorLevelData_df.to_csv('{}/SectorLevelData.csv'.format(folderAddressCsvFiles),index=False)
        jsonDailySectorLevelData=[]
        for element in sectorLevelData_df.to_dict(orient='records'):
            subDict={}
            subDict['SectorName']=element['SectorName']
            subDict['RNC']=element['RNC']
            for item in dateList:subDict[item]={'Nr':element['Nr_{}'.format(item)],'NrPSSharePer':element['NrPSSharePer_{}'.format(item)],'Lte':element['Lte_{}'.format(item)],'LtePSSharePer':element['LtePSSharePer_{}'.format(item)],'Umts':element['Umts_{}'.format(item)],'UmtsPSSharePer':element['UmtsPSSharePer_{}'.format(item)]}
            jsonDailySectorLevelData.append(subDict)
        mainDict['AllSectorLevelData']=jsonDailySectorLevelData
        #  Site/Sector in RNC
        siteData_df=final_df[['RNC','SiteInRNC','SectorInRNC']].copy()
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(drop=True,inplace=True)
        jsonSiteData=siteData_df.to_dict(orient='records')
        mainDict['SiteData']=jsonSiteData
        with open('{}/Export.json'.format(folderAddressJson),'w',encoding='utf-8') as outfile:json.dump(mainDict,outfile,indent=4)
        with zipfile.ZipFile('{}.zip'.format(folderAddressCsvFiles),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddressCsvFiles):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddressCsvFiles)
                    zipf.write(fullPath,relativePath)
        with zipfile.ZipFile('{}.zip'.format(folderAddressJson),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddressJson):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddressJson)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')  
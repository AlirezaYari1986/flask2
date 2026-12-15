from app.utils.workers import offload
from geopy.distance import geodesic
import pandas as pd
import pymongo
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
def arasDbRead(mongoDbDataBaseUrl:str='mongodb://localhost:27017/',provinceName:str='Tehran'):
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
        # arasCollectionName='TehranArasData_20251222'
        arasData_df=pd.DataFrame(list(myclient['ArasData'][arasCollectionName].find({},{'_id':False})))
        # arasData_df=pd.DataFrame(list(myclient['ArasData']['ArasRawData'].find({},{'_id':False})))
        arasData_df['city_on_country_divisions']='NonCity'
        arasData_df.loc[arasData_df['city_on_country_divisions']=='تهران','city_on_country_divisions']='City'
        arasData_df.loc[arasData_df['cella_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cella_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['cellb_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cellb_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['cellc_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cellc_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['celld_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'celld_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['celle_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'celle_first_antenna_azimuth']='0'
        arasData_df.loc[arasData_df['cellf_first_antenna_azimuth'].isin(['OMNI','Direction(Internal)']),'cellf_first_antenna_azimuth']='0'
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
        arasSectorData_df=pd.merge(arasSectorData_df,arasData_df[['node_code','city_on_country_divisions']],how='inner',on='node_code')
        arasSectorData_df.rename(columns={'city_on_country_divisions':'City'},inplace=True)
        arasSectorData_df=arasSectorData_df[['SectorName','City','LONGITUDE','LATITUDE','AZIMUTH']].copy()
        arasSectorData_df.fillna('',inplace=True)
        arasSectorData_df=arasSectorData_df[(arasSectorData_df['LONGITUDE']!='')&(arasSectorData_df['LATITUDE']!='')&(arasSectorData_df['AZIMUTH']!='')].copy()
        arasSectorData_df.reset_index(inplace=True,drop=True)
        # arasSectorData_df.to_csv('aras.csv',index=False,encoding='utf-8-sig')
        return(arasSectorData_df)
    except:return(pd.DataFrame(columns=['SectorName','City','LONGITUDE','LATITUDE','AZIMUTH']))

@offload
def siteToSiteDistanceCalculator(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        sourceFilePath=dataFilter['sourceFilePath']
        outputFolderPath=dataFilter['outputFolderPath']
        data_df=pd.read_csv(sourceFilePath)
        if data_df.empty:return(404,'Not found data.')
        aras_df=arasDbRead()
        aras_df['Site']=aras_df['SectorName'].str[:-1]
        data_df=pd.merge(data_df[['sourceSite','TargetSite']].copy(),aras_df[['Site','LONGITUDE','LATITUDE']].copy(),how='inner',left_on='sourceSite',right_on='Site')
        data_df.rename(columns={'LONGITUDE':'SourceLong','LATITUDE':'SourceLat'},inplace=True)
        data_df=pd.merge(data_df[['sourceSite','TargetSite','SourceLat','SourceLong']].copy(),aras_df[['Site','LONGITUDE','LATITUDE']].copy(),how='inner',left_on='TargetSite',right_on='Site')
        data_df.rename(columns={'LONGITUDE':'TargetLong','LATITUDE':'TargetLat'},inplace=True)
        data_df:pd.DataFrame=data_df[['sourceSite','TargetSite','SourceLat','SourceLong','TargetLat','TargetLong']].copy()
        data_df=data_df.drop_duplicates()
        data_df.reset_index(drop=True,inplace=True)
        data_df['Distance']=data_df.apply(lambda row: geodesic((row['SourceLat'], row['SourceLong']),(row['TargetLat'], row['TargetLong'])).m,axis=1)
        data_df.to_csv('{}/data.csv'.format(outputFolderPath),index=False,encoding='utf-8-sig')
        return(200,'data.csv')
    except:return(500,serverErrorMsg)
# print(siteToSiteDistanceCalculator({'folderPath':'Export','sourceFilePath':'df.csv'},'test'))


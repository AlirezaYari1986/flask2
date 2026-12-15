from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
from datetime import datetime,timezone
from calendar import monthrange
import pandas as pd
import numpy as np
from decimal import Decimal
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
def tzInfo(dateKey:str,timeKey:str):
    try:return(datetime(int(dateKey[:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(timeKey),0,tzinfo=timezone.utc))
    except:return('')
def getDbList(start_ts,end_ts):
    result=[]
    y,m=start_ts.year,start_ts.month
    end_y,end_m=end_ts.year,end_ts.month
    while (y < end_y) or (y==end_y and m <= end_m):
        prefix=f'{y}{m:02d}'
        if y==start_ts.year and m==start_ts.month:start_shard=start_ts.day//10
        else:start_shard=0
        if y==end_y and m==end_m:end_shard=end_ts.day//10
        else:end_shard=monthrange(y,m)[1]//10
        for i in range(start_shard,end_shard+1):result.append(f'{prefix}{i}')
        m+=1
        if m>12:m,y=1,y+1
    return result
@offload
def exportKpiForGraph(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        print(dataFilter)
        kpiLevel,CellNameListInit,technology,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('KpiLevel','').lower(),dataFilter.get('CellNameList',[]),dataFilter.get('technology','').upper(),dataFilter.get('kpiName',''),dataFilter.get('agg','').title(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        if kpiLevel=='cell':collectionKey='CellLevel'
        elif kpiLevel=='sector':collectionKey='SectorLevel'
        elif kpiLevel=='site':collectionKey='SiteLevel'
        elif kpiLevel=='rnc/bsc':collectionKey='RNCBSCLevel'
        elif kpiLevel=='tac/lac':collectionKey='TACLACLevel'
        elif kpiLevel=='province':collectionKey='VendorLevel'
        if kpiLevel!='province':CellNameList=[str(element).upper() for element in CellNameListInit]
        else:CellNameList=[str(element).title() for element in CellNameListInit]
        if len(CellNameList)==0:return(404,[])
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_{}_{}_{}'.format(collectionKey,aggType,item))
        pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            # print(df)
            df['x']=pd.to_datetime(df['x']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
        else:result=[]
        return(200,result)
    except:return(500,[])
@offload
def exportCellNameForKpi(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        cellNameListInit,kpiLevel,tec,vendor=dataFilter.get('CellNameList',[]),dataFilter.get('kpiLevel',[]).lower(),dataFilter.get('technology','').upper(),dataFilter.get('vendor','').title()
        if kpiLevel in ['cell','sector','site']:cellNameList=[item.upper() for item in cellNameListInit if len(item)>3]
        # elif kpiLevel in ['rnc/bsc']:cellNameList=[item.upper() for item in cellNameListInit if ((item.upper().startswith('R'))|(item.upper().startswith('B')))]
        elif kpiLevel in ['rnc/bsc']:cellNameList=[item.upper() for item in cellNameListInit if len(item)>3]
        elif kpiLevel in ['tac/lac']:cellNameList=cellNameListInit
        elif kpiLevel in ['province']:cellNameList=[item for item in cellNameListInit]
        else:cellNameList=[]
        huaweiMaster_df=pd.DataFrame()
        ericssonMaster_df=pd.DataFrame()
        if tec in ['5G']:
            if vendor=='Huawei':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('HuaweiNrMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='HuaweiNrMasterDB-{}'.format(masterDate)
                huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True,'siteName':True,'RNC':True,'Tac':True})))
                if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CellName','SectorName','indexName','siteName','RNC','Tac'])
            if vendor=='Ericsson':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('EricssonNrMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='EricssonNrMasterDB-{}'.format(masterDate)
                ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True,'SiteName':True,'RNC':True,'nRTAC':True})))
                if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CellName','SiteName','SectorName','indexName','RNC','Tac'])
                ericssonMaster_df.rename(columns={'nRTAC':'Tac','SiteName':'siteName'},inplace=True)
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            if not master_df.empty:
                master_df[master_df['CellName'].str.startswith('TH',na=False)].copy()
                master_df['SectorName']=master_df['CellName'].str[0:2]+master_df['CellName'].str[4:9]
                master_df['indexName']=master_df['CellName'].str[4:8]
            master_df.reset_index(inplace=True,drop=True)
            master_df.rename(columns={'SiteName':'siteName','RNC':'RNC/BSC','Tac':'TAC/LAC'},inplace=True)
        elif tec in ['4G']:
            if vendor=='Huawei':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('HuaweiLteMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='HuaweiLteMasterDB-{}'.format(masterDate)
                huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True,'siteName':True,'RNC':True,'Tac':True})))
                if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CellName','SectorName','indexName','siteName','RNC','Tac'])
            if vendor=='Ericsson':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('EricssonLteMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='EricssonLteMasterDB-{}'.format(masterDate)
                ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True,'SiteName':True,'RNC':True,'tac':True})))
                if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CellName','SiteName','SectorName','indexName','RNC','Tac'])
                ericssonMaster_df.rename(columns={'tac':'Tac','SiteName':'siteName'},inplace=True)
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            if not master_df.empty:
                master_df[master_df['CellName'].str.startswith('TH',na=False)].copy()
                master_df['SectorName']=master_df['CellName'].str[0:2]+master_df['CellName'].str[4:9]
                master_df['indexName']=master_df['CellName'].str[4:8]
            master_df.reset_index(inplace=True,drop=True)
            master_df.rename(columns={'SiteName':'siteName','RNC':'RNC/BSC','Tac':'TAC/LAC'},inplace=True)
        elif tec in ['3G']:
            if vendor=='Huawei':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('HuaweiUmtsMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='HuaweiUmtsMasterDB-{}'.format(masterDate)
                huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'UTRANCELL':True,'SiteName':True,'RNC':True,'LAC':True})))
                if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['UTRANCELL','SectorName','indexName','SiteName','RNC','Lac'])
            if vendor=='Ericsson':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('EricssonUmtsMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='EricssonUmtsMasterDB-{}'.format(masterDate)
                ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'UTRANCELL':True,'SiteName':True,'RNC':True,'LAC':True})))
                if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['UTRANCELL','SectorName','indexName','SiteName','RNC','Lac'])
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            if not master_df.empty:
                master_df[master_df['UTRANCELL'].str.startswith('TH')].copy()
                master_df['SectorName']=master_df['UTRANCELL'].str[0:2]+master_df['UTRANCELL'].str[4:9]
                master_df['indexName']=master_df['UTRANCELL'].str[4:8]
            master_df.reset_index(inplace=True,drop=True)
            master_df.rename(columns={'UTRANCELL':'CellName','SiteName':'siteName','RNC':'RNC/BSC','LAC':'TAC/LAC'},inplace=True)
        elif tec in ['2G']:
            if vendor=='Huawei':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('HuaweiGsmMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='HuaweiGsmMasterDB-{}'.format(masterDate)
                huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CELL':True,'BSC':True,'LAC':True})))
                if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CELL','SectorName','indexName','BSC','LAC'])
                huaweiMaster_df['siteName']=huaweiMaster_df['CELL'].str[:-1]
                huaweiMaster_df=huaweiMaster_df[['CELL','siteName','BSC','LAC']].copy()
            if vendor=='Ericsson':
                masterDate,masterCollectionName='',''
                for item in myclient['TH_MasterDB'].list_collection_names():
                    if item.startswith('EricssonGsmMasterDB'):
                        if masterDate=='':
                            try:masterDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>masterDate:masterDate=int(str(item)[-8:])
                            except:continue
                masterCollectionName='EricssonGsmMasterDB-{}'.format(masterDate)
                ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CELL':True,'BSC':True,'LAC':True})))
                if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CELL','SectorName','indexName','BSC','LAC'])
                ericssonMaster_df['siteName']=ericssonMaster_df['CELL'].str[:-1]
                ericssonMaster_df=ericssonMaster_df[['CELL','siteName','BSC','LAC']]
            master_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            if not master_df.empty:
                master_df[master_df['CELL'].str.startswith('TH')].copy()
                master_df['SectorName']=master_df['CELL']
                master_df['indexName']=master_df['CELL'].str[2:6]
            master_df.reset_index(inplace=True,drop=True)
            master_df.rename(columns={'CELL':'CellName','BSC':'RNC/BSC','LAC':'TAC/LAC'},inplace=True)
        else:master_df=pd.DataFrame(columns=['CellName','siteName','RNC/BSC','TAC/LAC'])
        if master_df.empty:return(200,[])
        if kpiLevel in ['cell','sector','site']:
            master_df:pd.DataFrame=master_df[master_df['CellName'].str.contains('|'.join(cellNameList),na=False)]
            master_df.reset_index(drop=True,inplace=True)
            master_df['indexName']=master_df['indexName'].apply(int)
            master_df=master_df.sort_values(['indexName','CellName'])
            master_df.reset_index(drop=True,inplace=True)
        if kpiLevel=='cell':result=master_df['CellName'].unique().tolist()
        elif kpiLevel=='sector':
            if tec=='2G':result=master_df['CellName'].unique().tolist()
            else:
                master_df:pd.DataFrame=master_df[master_df['CellName'].str.contains('|'.join(cellNameList),na=False)]
                if tec=='2G':master_df['indexName']=master_df['CellName'].str[2:6]
                else:master_df['indexName']=master_df['CellName'].str[4:8]
                master_df['indexName']=master_df['indexName'].apply(int)
                master_df=master_df.sort_values(['indexName','CellName'])
                master_df.reset_index(drop=True,inplace=True)
                result=master_df['SectorName'].unique().tolist()
                # print(result)
        elif kpiLevel=='site':result=master_df['siteName'].unique().tolist()
        elif kpiLevel=='tac/lac':
            if tec=='2G':master_df=master_df[master_df['TAC/LAC'].str.len()==54].copy()
            else:master_df=master_df[master_df['TAC/LAC'].str.len()==5].copy()
            master_df.reset_index(inplace=True,drop=True)
            master_df:pd.DataFrame=master_df[master_df['TAC/LAC'].str.contains('|'.join(cellNameList),na=False)]
            master_df.reset_index(inplace=True,drop=True)
            master_df.sort_values('TAC/LAC',inplace=True)
            master_df.reset_index(inplace=True,drop=True)
            result=master_df['TAC/LAC'].unique().tolist()
        elif kpiLevel=='rnc/bsc':
            master_df=master_df[(master_df['RNC/BSC'].str.startswith('R'))|(master_df['RNC/BSC'].str.startswith('B'))]
            master_df.reset_index(inplace=True,drop=True)
            master_df:pd.DataFrame=master_df[master_df['RNC/BSC'].str.contains('|'.join(cellNameList),na=False)]
            master_df.reset_index(inplace=True,drop=True)
            master_df.sort_values('RNC/BSC',inplace=True)
            master_df.reset_index(inplace=True,drop=True)
            result=master_df['RNC/BSC'].unique().tolist()
        elif kpiLevel=='province':result=[vendor]
        else:result=[]
        return(200,result)
    except:return(500,serverErrorMsg)

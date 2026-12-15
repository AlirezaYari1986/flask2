import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,zipfile,math,shutil,requests,json
from datetime import datetime,timezone
from collections import defaultdict
import pandas as pd
import numpy as np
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
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
def tzInfo(dateKey:str,timeKey:str):
    try:return(datetime(int(dateKey[:4]),int(dateKey[4:6]),int(dateKey[6:8]),int(timeKey),0,tzinfo=timezone.utc))
    except:return('')
def getDbList(start_ts,end_ts):
    result=[]
    y,m=start_ts.year,start_ts.month
    end_y,end_m=end_ts.year,end_ts.month
    while (y<end_y)|((y==end_y)&(m<=end_m)):
        result.append(f'{y}{m:02d}')
        m+=1
        if m>12:
            m=1
            y+=1
    return result
def exportCellLevelHourlyKpi(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        CellNameListInit,technology,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('CellNameList',''),dataFilter.get('technology','').upper(),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        if technology=='5G':CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('TH'))&(len(cell)==11)]
        if technology=='4G':CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('TH'))&(len(cell)==10)]
        if len(CellNameList)==0:return('NoData','NoData')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CellLevel_Hourly_{}'.format(item))
        # print(time.time()-start)
        # pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        # print(time.time()-start)
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        # print(time.time()-start)
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['x']=pd.to_datetime(df['x']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
        else:result=[]
        # print(result)
        # finalJson=json.dumps(result,ensure_ascii=False)
        # with open('output.json','w',encoding='utf-8') as outfile:json.dump(result,outfile,ensure_ascii=False,indent=4)
        return('ResponceOK',result)
    except:return('ValueError','Error')
# CellNameList=['TH1L0001A1','TH1L0001A2','TH1L0001B1','TH1L0001B2','TH1L0001D1','TH1L0001D2','TH1L0002A1','TH1L0002A2','TH1L0002C1','TH1L0002C2','TH1L0002D1','TH1L0002D2','TH1L0003A1','TH1L0003A2','TH1L0006A1','TH1L0006A2','TH1L0006B1','TH1L0006B2','TH1L0006C1','TH1L0006C2','TH1L0007A1','TH1L0007A2','TH1L0007B1','TH1L0007B2','TH1L0007C1','TH1L0007C2','TH1L0010A1','TH1L0010A2','TH1L0010B1','TH1L0010B2','TH1L0010C1','TH1L0010C2','TH1L0013A1','TH1L0013A2','TH1L0013B1','TH1L0013B2','TH1L0013C1','TH1L0013C2','TH1L0016A1','TH1L0016A2','TH1L0016B1','TH1L0016B2','TH1L0016C1','TH1L0016C2']
# agg='Hourly'
# startDate='20260215'
# endDate='20260215'
# startTime='00'
# endTime='00'
# reqDict={'CellNameList':CellNameList,'KpiLevel':'cell','kpiName':'RSSI_PUSCH(Huawei_LTE_Cell)','agg':agg,'startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime}
# print(exportCellLevelHourlyKpi('mongodb://localhost:27017/',reqDict,'03e6151f-cf95-4999-afaf-be73c8f61440')[0])
def exportSectorLevelHourlyKpi(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        CellNameListInit,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('CellNameList',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('TH'))&(len(cell)==7)]
        if len(CellNameList)==0:return('NoData','NoData')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_SectorLevel_Hourly_{}'.format(item))
        pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['x']=pd.to_datetime(df['x']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
        else:result=[]
        return('ResponceOK',result)
    except:return('ValueError','Error')
def exportSiteLevelHourlyKpi(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        CellNameListInit,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('CellNameList',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('TH'))&(len(cell)==6)]
        if len(CellNameList)==0:return('NoData','NoData')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_SiteLevel_Hourly_{}'.format(item))
        pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['x']=pd.to_datetime(df['x']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
        else:result=[]
        return('ResponceOK',result)
    except:return('ValueError','Error')
def exportRncLevelHourlyKpi(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        CellNameListInit,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('CellNameList',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('R'))&((cell.endswith('H'))|(cell.endswith('E'))|(cell.endswith('N')))]
        if len(CellNameList)==0:return('NoData','NoData')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_RNCLevel_Hourly_{}'.format(item))
        pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['x']=pd.to_datetime(df['x']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
        else:result=[]
        return('ResponceOK',result)
    except:return('ValueError','Error')
def exportTacLevelHourlyKpi(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        CellNameListInit,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('CellNameList',''),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if True]
        if len(CellNameList)==0:return('NoData','NoData')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_TacLevel_Hourly_{}'.format(item))
        pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$sort':{'ne_name':1,'ts':1}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','y':'$value'}}}}]
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][kpiName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            df=pd.json_normalize(all_docs,record_path='data',meta=['_id'])
            df=df.rename(columns={'_id':'name'})
            df['x']=pd.to_datetime(df['x']).dt.strftime('%Y-%m-%dT%H:%M:%S')
            df=df.drop_duplicates(subset=['name','x'],keep='first')
            df.reset_index(drop=True,inplace=True)
            result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
        else:result=[]
        return('ResponceOK',result)
    except:return('ValueError','Error')
def exportAggregatedHourlyKpi(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    # try:
        CellNameListInit,technology,kpiName,aggType,startDate,startTime,endDate,endTime=dataFilter.get('CellNameList',[]),dataFilter.get('technology','').upper(),dataFilter.get('kpiName',''),dataFilter.get('agg','').upper(),dataFilter.get('startDate',''),dataFilter.get('startTime',''),dataFilter.get('endDate',''),dataFilter.get('endTime','')
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        start_ts=tzInfo(startDate,startTime)
        end_ts=tzInfo(endDate,endTime)
        kpiDbList=[]
        if technology=='5G':CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('TH'))&(len(cell)==11)]
        elif technology=='4G':CellNameList=[cell for cell in [str(element).upper() for element in CellNameListInit] if (cell.startswith('TH'))&(len(cell)==10)]
        else:CellNameList=[]
        if (len(CellNameList)==0)|(kpiName not in ['DL_Traffic(GB)(HUAWEI_CELL_4G)','UL_Traffic(GB)(HUAWEI_CELL_4G)','Total_Traffic(GB)(Hu_Cell)','DL_Traffic(GB)(EUCell_Eric)','UL_Traffic(GB)(EUCell_Eric)','Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)','Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)','Average_RRC_Connected_Users(EUCell_Eric)']):return('NoData','NoData')
        if kpiName in ['DL_Traffic(GB)(EUCell_Eric)','UL_Traffic(GB)(EUCell_Eric)','Total_Traffic(UL+DL)(GB)(EUCell_Eric)']:
            for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CounterLevel_Hourly_{}'.format(item))
            pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','dl_value':'$dl_value','ul_value':'$ul_value'}}}}]
            collectionName='Total_Traffic(UL+DL)(GB)(EUCell_Eric)'
        elif kpiName in ['DL_Traffic(GB)(HUAWEI_CELL_4G)','UL_Traffic(GB)(HUAWEI_CELL_4G)','Total_Traffic(GB)(Hu_Cell)']:
            for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CounterLevel_Hourly_{}'.format(item))
            pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','dl_value':'$dl_value','ul_value':'$ul_value'}}}}]
            collectionName='Total_Traffic(GB)(Hu_Cell)'
        elif kpiName in ['Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)']:
            for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CounterLevel_Hourly_{}'.format(item))
            pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','denum_value':'$denum_value','num_value':'$num_value'}}}}]
            collectionName=kpiName
        elif kpiName in ['Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)','Average_RRC_Connected_Users(EUCell_Eric)']:
            for item in getDbList(start_ts,end_ts):kpiDbList.append('ParsKPIData_CellLevel_Hourly_{}'.format(item))
            pipeline=[{'$match':{'ne_name':{'$in':CellNameList},'ts':{'$gte':start_ts,'$lte':end_ts}}},{'$group':{'_id':'$ne_name','data':{'$push':{'x':'$ts','value':'$value'}}}}]
            collectionName=kpiName
        all_docs=[
            doc
            for db in kpiDbList
            for doc in myclient[db][collectionName].aggregate(pipeline,allowDiskUse=True)
            ]
        if all_docs:
            if kpiName in ['Average_UE_DL_Throughput(Mbps)(EUCell_Eric)','Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)']:
                rows=[
                    {'CellName':item['_id'],'num_value':record['num_value'],'denum_value':record['denum_value'],'ts':record['x']}
                    for item in all_docs
                    for record in item['data']
                ]
                df=pd.DataFrame(rows)
                df['value']=(pd.to_numeric(df.groupby('ts')['num_value'].transform('sum'),errors='coerce')/pd.to_numeric(df.groupby('ts')['denum_value'].transform('sum'),errors='coerce')).replace([np.inf,-np.inf],np.nan).round(5)
                df.rename(columns={'ts':'x','value':'y'},inplace=True)
                df['name']='TH'
                df=df[['name','x','y']].copy()
                df=df.drop_duplicates(subset=['name','x'],keep='first')
                df.reset_index(drop=True,inplace=True)
                result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
            elif kpiName in ['DL_Traffic(GB)(EUCell_Eric)','DL_Traffic(GB)(HUAWEI_CELL_4G)','UL_Traffic(GB)(EUCell_Eric)','UL_Traffic(GB)(HUAWEI_CELL_4G)','Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']:
                if kpiName in ['DL_Traffic(GB)(EUCell_Eric)','DL_Traffic(GB)(HUAWEI_CELL_4G)']:
                    rows=[
                        {'CellName':item['_id'],'dl_value':record['dl_value'],'ul_value':record['ul_value'],'ts':record['x']}
                        for item in all_docs
                        for record in item['data']
                    ]
                    df=pd.DataFrame(rows)
                    df['value']=pd.to_numeric(df.groupby('ts')['dl_value'].transform('sum'),errors='coerce')
                elif kpiName in ['UL_Traffic(GB)(EUCell_Eric)','UL_Traffic(GB)(HUAWEI_CELL_4G)']:
                    rows=[
                        {'CellName':item['_id'],'dl_value':record['dl_value'],'ul_value':record['ul_value'],'ts':record['x']}
                        for item in all_docs
                        for record in item['data']
                    ]
                    df=pd.DataFrame(rows)
                    df['value']=pd.to_numeric(df.groupby('ts')['ul_value'].transform('sum'),errors='coerce')
                    print(df)
                elif kpiName in ['Total_Traffic(UL+DL)(GB)(EUCell_Eric)','Total_Traffic(GB)(Hu_Cell)']:
                    rows=[
                        {'CellName':item['_id'],'dl_value':record['dl_value'],'ul_value':record['ul_value'],'ts':record['x']}
                        for item in all_docs
                        for record in item['data']
                    ]
                    df=pd.DataFrame(rows)
                    df['value']=pd.to_numeric(df.groupby('ts')['dl_value'].transform('sum'),errors='coerce')+pd.to_numeric(df.groupby('ts')['ul_value'].transform('sum'),errors='coerce')
                df.rename(columns={'ts':'x','value':'y'},inplace=True)
                df['name']='TH'
                df=df[['name','x','y']].copy()
                df=df.drop_duplicates(subset=['name','x'],keep='first')
                df.reset_index(drop=True,inplace=True)
                result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
            elif kpiName in ['Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)','Average_RRC_Connected_Users(EUCell_Eric)']:
                rows=[
                    {'CellName':item['_id'],'value':record['value'],'ts':record['x']}
                    for item in all_docs
                    for record in item['data']
                ]
                df=pd.DataFrame(rows)
                df['value']=pd.to_numeric(df.groupby('ts')['value'].transform('sum'),errors='coerce')
                df.rename(columns={'ts':'x','value':'y'},inplace=True)
                df['name']='TH'
                df=df[['name','x','y']].copy()
                df=df.drop_duplicates(subset=['name','x'],keep='first')
                df.reset_index(drop=True,inplace=True)
                result=(df.sort_values(['name','x']).groupby('name')[['x','y']].apply(lambda g:g.to_dict('records')).reset_index(name='data').assign(kpiName=kpiName).to_dict('records'))
            else:result=[]
        else:result=[]
        return(result)
    # except:return(pd.DataFrame())
# kpiName='DL_Traffic(GB)(EUCell_Eric)'
# kpiName='UL_Traffic(GB)(HUAWEI_CELL_4G)'
# kpiName='DL_Traffic(GB)(HUAWEI_CELL_4G)'
# kpiName='Total_Traffic(UL+DL)(GB)(EUCell_Eric)'
# kpiName='Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)'
# # kpiName='Average_UE_DL_Throughput(Mbps)(EUCell_Eric)'
# # kpiName='Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)'
# # kpiName='Average_RRC_Connected_Users(EUCell_Eric)'
# thrData_df:pd.DataFrame=exportAggregatedHourlyKpi({'CellNameList':['TH1L0006A1','TH1L0006A2','TH1L0006B1','TH1L0006B2','TH1L0006C1','TH1L0006C2','TH1L0007A1','TH1L0007A2','TH1L0007B1','TH1L0007B2','TH1L0007C1','TH1L0007C2','TH1L0010A1','TH1L0010A2','TH1L0010B1','TH1L0010B2','TH1L0010C1','TH1L0010C2','TH1L0013A1','TH1L0013A2','TH1L0013B1','TH1L0013B2','TH1L0013C1','TH1L0013C2','TH1L0016A1','TH1L0016A2','TH1L0016B1','TH1L0016B2','TH1L0016C1','TH1L0016C2','TH1L0016D1','TH1L0016D2','TH1L0017A1','TH1L0017A2','TH1L0017B1','TH1L0017B2','TH1L0017C1','TH1L0017C2','TH1L0018A1','TH1L0018A2','TH1L0018B1','TH1L0018B2','TH1L0018C1','TH1L0018C2','TH1L0020A1','TH1L0020A2','TH1L0020B1','TH1L0020B2','TH1L0020C1','TH1L0020C2','TH1L0020D1','TH1L0020D2','TH1L0021A1','TH1L0021A2','TH1L0021B1','TH1L0021B2','TH1L0045A1','TH1L0045A2','TH1L0045B1','TH1L0045B2','TH1L0045C1','TH1L0045C2','TH1L0047A1','TH1L0047A2','TH1L0047B1','TH1L0047B2','TH1L0047C1','TH1L0047C2','TH1L0054A1','TH1L0054A2','TH1L0054B1','TH1L0054B2','TH1L0054C1','TH1L0054C2','TH1L0055A1','TH1L0055A2','TH1L0055B1','TH1L0055B2','TH1L0055C1','TH1L0055C2','TH1L0056A1','TH1L0056A2','TH1L0056B1','TH1L0056B2','TH1L0056C1','TH1L0056C2','TH1L0056D1','TH1L0056D2','TH1L0057A1','TH1L0057A2','TH1L0057B1','TH1L0057B2','TH1L0057C1','TH1L0057C2'],'kpiName':kpiName,'technology':'4G','startDate':'20260501','startTime':'0','endDate':'20260531','endTime':'23'})
# print(thrData_df)
def ExportKpiGraph(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    try:
        if ((dataFilter.get('KpiLevel','').upper()=='CELL')&(dataFilter.get('agg','').upper()=='HOURLY')):
            return(exportCellLevelHourlyKpi(mongoDbDataBaseUrl,dataFilter,requestID))
        if ((dataFilter.get('KpiLevel','').upper()=='SECTOR')&(dataFilter.get('agg','').upper()=='HOURLY')):
            return(exportSectorLevelHourlyKpi(mongoDbDataBaseUrl,dataFilter,requestID))
        if ((dataFilter.get('KpiLevel','').upper()=='SITE')&(dataFilter.get('agg','').upper()=='HOURLY')):
            return(exportSiteLevelHourlyKpi(mongoDbDataBaseUrl,dataFilter,requestID))
        if ((dataFilter.get('KpiLevel','').upper()=='RNC')&(dataFilter.get('agg','').upper()=='HOURLY')):
            return(exportRncLevelHourlyKpi(mongoDbDataBaseUrl,dataFilter,requestID))
        if ((dataFilter.get('KpiLevel','').upper()=='TAC')&(dataFilter.get('agg','').upper()=='HOURLY')):
            return(exportTacLevelHourlyKpi(mongoDbDataBaseUrl,dataFilter,requestID))
    except:return('ValueError','Error')
# reqDict={'CellNameList':CellNameList,'KpiLevel':'cell','kpiName':'RSSI_PUSCH(Huawei_LTE_Cell)','agg':agg,'startDate':startDate,'startTime':startTime,'endDate':endDate,'endTime':endTime}
# print(exportCellLevelHourlyKpi('mongodb://localhost:27017/',reqDict,'03e6151f-cf95-4999-afaf-be73c8f61440'))

def ExportCellNameForKpi(dataFilter:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        cellNameListInit,technology=dataFilter.get('CellNameList',[]),dataFilter.get('technology','').upper()
        cellNameList=[item.upper() for item in cellNameListInit if len(item)>3]
        if len(cellNameList)==0:return(200,[])
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        if technology=='4G':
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
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CellName'])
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
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CellName'])
            masterData_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            masterData_df=masterData_df.drop_duplicates()
            masterData_df.reset_index(drop=True,inplace=True)
            masterData_df:pd.DataFrame=masterData_df[masterData_df['CellName'].str.contains('|'.join(cellNameList),na=False)]
            masterData_df['indexName']=masterData_df['CellName'].str[4:8]
            masterData_df['indexName']=masterData_df['indexName'].apply(int)
            masterData_df=masterData_df.sort_values(['indexName','CellName'])
            masterData_df.reset_index(drop=True,inplace=True)
            if masterData_df.empty:return(200,[])
            else:return(200,masterData_df['CellName'].tolist())
        elif technology=='5G':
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
            ericssonMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if ericssonMaster_df.empty:ericssonMaster_df=pd.DataFrame(columns=['CellName'])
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
            huaweiMaster_df=pd.DataFrame(list(myclient['TH_MasterDB'][masterCollectionName].find({},{'_id':False,'CellName':True})))
            if huaweiMaster_df.empty:huaweiMaster_df=pd.DataFrame(columns=['CellName'])
            masterData_df=pd.concat([ericssonMaster_df,huaweiMaster_df])
            masterData_df=masterData_df.drop_duplicates()
            masterData_df.reset_index(drop=True,inplace=True)
            masterData_df:pd.DataFrame=masterData_df[masterData_df['CellName'].str.contains('|'.join(cellNameList),na=False)]
            masterData_df['indexName']=masterData_df['CellName'].str[4:8]
            masterData_df['indexName']=masterData_df['indexName'].apply(int)
            masterData_df=masterData_df.sort_values(['indexName','CellName'])
            masterData_df.reset_index(drop=True,inplace=True)
            if masterData_df.empty:return(200,[])
            else:return(200,masterData_df['CellName'].tolist())
        else:return(200,[])
    except:return(500,serverErrorMsg)
# print(ExportCellNameForKpi({'technology':'4G','CellNameList':['1053d']}))
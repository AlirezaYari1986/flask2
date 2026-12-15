from app.utils.workers import offload
import math,os,time,pymongo,zipfile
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
    except:return(str(s))
def to_float(s):
    try:return(float(s))
    except:return(str(s))
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')

@offload
def niActivityAddLayerSector(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendorName=reqBody['vendorName']
        provinceKey=provinceKeyExport(provinceName.lower())
        if str(vendorName).lower()=='huawei':
            exportLteXlsxFileAddress,exportNreXlsxFileAddress='{}/HuaweiLTEExpansionProgress.xlsx'.format(folderAddress),'{}/HuaweiNRExpansionProgress.xlsx'.format(folderAddress)
            preDate=reqBody['cmDate1']
            postDate=reqBody['cmDate2']
            # LTE
            preData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['HuaweiLteMasterDB-{}'.format(preDate)].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'RNC':True,'City':True})))
            postData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['HuaweiLteMasterDB-{}'.format(postDate)].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'RNC':True,'City':True})))
            preData_df['Layer']=preData_df['CellName'].str[0:8]
            postData_df['Layer']=postData_df['CellName'].str[0:8]
            diffData_df=preData_df.copy()
            diffData_df['Comment']='Old'
            diffData_df.loc[~diffData_df['CellName'].isin(list(postData_df['CellName'].unique())),'Comment']='addCarrier'
            diffData_df.loc[~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())),'Comment']='addSector'
            diffData_df.loc[~diffData_df['Layer'].isin(list(postData_df['Layer'].unique())),'Comment']='addLayer'
            diffData_df.loc[(~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())))&(~diffData_df['Layer'].isin(list(postData_df['Layer'].unique()))),'Comment']='addSector,addLayer'
            diffData_df.loc[~diffData_df['siteName'].isin(list(postData_df['siteName'].unique())),'Comment']='newSite'
            diffData_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']!='Old'].copy()
            diffData_df=diffData_df[['siteName','SectorName','CellName','Layer','RNC','City','Comment']].copy()
            diffData_df=diffData_df.drop_duplicates(subset=['CellName'],keep='first') 
            diffData_df.reset_index(inplace=True,drop=True)
            overView_df=diffData_df.copy()
            if not overView_df.empty:
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
                overView_df['ActivityType']=overView_df['Comment']
                overView_df.loc[ overView_df['ActivityType']=='addCarrier','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addCarrier','CellName']))))
                overView_df.loc[ overView_df['ActivityType']=='addSector','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addSector','SectorName']))))
                overView_df.loc[ overView_df['ActivityType']=='addLayer','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addLayer','Layer']))))
                overView_df.loc[ overView_df['ActivityType']=='newSite','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='newSite','siteName']))))
                overView_df:pd.DataFrame=overView_df[['ActivityType','ActivityCount']].copy()
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
            else:overView_df=pd.DataFrame(columns=['ActivityType','ActivityCount'])
            newSite_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='newSite',['siteName','RNC','City']].copy()
            if not newSite_df.empty:
                newSite_df=newSite_df.drop_duplicates(subset=['siteName'],keep='first') 
                newSite_df.reset_index(inplace=True,drop=True)
            else:newSite_df=pd.DataFrame(columns=['SiteName','NodeId','RNC','nRTAC','City'])
            addSectorDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addSector',['siteName','SectorName','RNC','City']].copy()
            if not addSectorDate_df.empty:
                addSectorDate_df=addSectorDate_df.drop_duplicates(subset=['SectorName'],keep='first') 
                addSectorDate_df.reset_index(inplace=True,drop=True)
            else:addSectorDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','RNC','nRTAC','City'])
            addLayerDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addLayer',['siteName','Layer','RNC','City']].copy()
            if not addLayerDate_df.empty:
                addLayerDate_df=addLayerDate_df.drop_duplicates(subset=['Layer'],keep='first') 
                addLayerDate_df.reset_index(inplace=True,drop=True)
            else:addLayerDate_df=pd.DataFrame(columns=['SiteName','NodeId','Layer','RNC','nRTAC','City'])
            addCarrierDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addCarrier',['siteName','SectorName','CellName','RNC','City']].copy()
            if not addCarrierDate_df.empty:
                addCarrierDate_df=addCarrierDate_df.drop_duplicates(subset=['CellName'],keep='first') 
                addCarrierDate_df.reset_index(inplace=True,drop=True)
            else:addCarrierDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','CellName','RNC','nRTAC','City'])
            with pd.ExcelWriter(exportLteXlsxFileAddress,engine='xlsxwriter') as writer:
                overView_df.to_excel(writer,sheet_name='OverView',index=False)
                newSite_df.to_excel(writer,sheet_name='NewSite',index=False)
                addSectorDate_df.to_excel(writer,sheet_name='AddSector',index=False)
                addLayerDate_df.to_excel(writer,sheet_name='AddLayer',index=False)
                addCarrierDate_df.to_excel(writer,sheet_name='AddCarrier',index=False)
                diffData_df.to_excel(writer,sheet_name='AllActivity',index=False)
            # NR
            preData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['HuaweiNrMasterDB-{}'.format(preDate)].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'RNC':True,'City':True})))
            postData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['HuaweiNrMasterDB-{}'.format(postDate)].find({},{'_id':False,'siteName':True,'SectorName':True,'CellName':True,'RNC':True,'City':True})))
            preData_df['Layer']=preData_df['CellName'].str[0:8]
            postData_df['Layer']=postData_df['CellName'].str[0:8]
            diffData_df=preData_df.copy()
            diffData_df['Comment']='Old'
            diffData_df.loc[~diffData_df['CellName'].isin(list(postData_df['CellName'].unique())),'Comment']='addCarrier'
            diffData_df.loc[~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())),'Comment']='addSector'
            diffData_df.loc[~diffData_df['Layer'].isin(list(postData_df['Layer'].unique())),'Comment']='addLayer'
            diffData_df.loc[(~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())))&(~diffData_df['Layer'].isin(list(postData_df['Layer'].unique()))),'Comment']='addSector,addLayer'
            diffData_df.loc[~diffData_df['siteName'].isin(list(postData_df['siteName'].unique())),'Comment']='newSite'
            diffData_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']!='Old'].copy()
            diffData_df=diffData_df[['siteName','SectorName','CellName','Layer','RNC','City','Comment']].copy()
            diffData_df=diffData_df.drop_duplicates(subset=['CellName'],keep='first') 
            diffData_df.reset_index(inplace=True,drop=True)
            overView_df=diffData_df.copy()
            if not overView_df.empty:
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
                overView_df['ActivityType']=overView_df['Comment']
                overView_df.loc[ overView_df['ActivityType']=='addCarrier','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addCarrier','CellName']))))
                overView_df.loc[ overView_df['ActivityType']=='addSector','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addSector','SectorName']))))
                overView_df.loc[ overView_df['ActivityType']=='addLayer','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addLayer','Layer']))))
                overView_df.loc[ overView_df['ActivityType']=='newSite','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='newSite','siteName']))))
                overView_df:pd.DataFrame=overView_df[['ActivityType','ActivityCount']].copy()
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
            else:overView_df=pd.DataFrame(columns=['ActivityType','ActivityCount'])
            newSite_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='newSite',['siteName','RNC','City']].copy()
            if not newSite_df.empty:
                newSite_df=newSite_df.drop_duplicates(subset=['siteName'],keep='first') 
                newSite_df.reset_index(inplace=True,drop=True)
            else:newSite_df=pd.DataFrame(columns=['SiteName','NodeId','RNC','nRTAC','City'])
            addSectorDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addSector',['siteName','SectorName','RNC','City']].copy()
            if not addSectorDate_df.empty:
                addSectorDate_df=addSectorDate_df.drop_duplicates(subset=['SectorName'],keep='first') 
                addSectorDate_df.reset_index(inplace=True,drop=True)
            else:addSectorDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','RNC','nRTAC','City'])
            addLayerDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addLayer',['siteName','Layer','RNC','City']].copy()
            if not addLayerDate_df.empty:
                addLayerDate_df=addLayerDate_df.drop_duplicates(subset=['Layer'],keep='first') 
                addLayerDate_df.reset_index(inplace=True,drop=True)
            else:addLayerDate_df=pd.DataFrame(columns=['SiteName','NodeId','Layer','RNC','nRTAC','City'])
            addCarrierDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addCarrier',['siteName','SectorName','CellName','RNC','City']].copy()
            if not addCarrierDate_df.empty:
                addCarrierDate_df=addCarrierDate_df.drop_duplicates(subset=['CellName'],keep='first') 
                addCarrierDate_df.reset_index(inplace=True,drop=True)
            else:addCarrierDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','CellName','RNC','nRTAC','City'])
            with pd.ExcelWriter(exportNreXlsxFileAddress,engine='xlsxwriter') as writer:
                overView_df.to_excel(writer,sheet_name='OverView',index=False)
                newSite_df.to_excel(writer,sheet_name='NewSite',index=False)
                addSectorDate_df.to_excel(writer,sheet_name='AddSector',index=False)
                addLayerDate_df.to_excel(writer,sheet_name='AddLayer',index=False)
                addCarrierDate_df.to_excel(writer,sheet_name='AddCarrier',index=False)
                diffData_df.to_excel(writer,sheet_name='AllActivity',index=False)
        if str(vendorName).lower()=='ericsson':
            exportLteXlsxFileAddress,exportNreXlsxFileAddress='{}/EricssonLTEExpansionProgress.xlsx'.format(folderAddress),'{}/EricssonNRExpansionProgress.xlsx'.format(folderAddress)
            preDate=reqBody['cmDate1']
            postDate=reqBody['cmDate2']
            # LTE
            preData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['EricssonLteMasterDB-{}'.format(preDate)].find({},{'_id':False,'SiteName':True,'NodeId':True,'SectorName':True,'CellName':True,'RNC':True,'tac':True,'City':True})))
            postData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['EricssonLteMasterDB-{}'.format(postDate)].find({},{'_id':False,'SiteName':True,'NodeId':True,'SectorName':True,'CellName':True,'RNC':True,'tac':True,'City':True})))
            preData_df['Layer']=preData_df['CellName'].str[0:8]
            postData_df['Layer']=postData_df['CellName'].str[0:8]
            preData_df['tac']=preData_df['tac'].apply(lambda x:int(x) if isInt(x) else float(x) if isDecimal(x) else x)
            postData_df['tac']=postData_df['tac'].apply(lambda x:int(x) if isInt(x) else float(x) if isDecimal(x) else x)
            diffData_df=preData_df.copy()
            diffData_df['Comment']='Old'
            diffData_df.loc[~diffData_df['CellName'].isin(list(postData_df['CellName'].unique())),'Comment']='addCarrier'
            diffData_df.loc[~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())),'Comment']='addSector'
            diffData_df.loc[~diffData_df['Layer'].isin(list(postData_df['Layer'].unique())),'Comment']='addLayer'
            diffData_df.loc[(~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())))&(~diffData_df['Layer'].isin(list(postData_df['Layer'].unique()))),'Comment']='addSector,addLayer'
            diffData_df.loc[~diffData_df['NodeId'].isin(list(postData_df['NodeId'].unique())),'Comment']='newSite'
            diffData_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']!='Old'].copy()
            diffData_df=diffData_df[['SiteName','NodeId','SectorName','CellName','Layer','RNC','tac','City','Comment']].copy()
            diffData_df=diffData_df.drop_duplicates(subset=['CellName'],keep='first') 
            diffData_df.reset_index(inplace=True,drop=True)
            overView_df=diffData_df.copy()
            if not overView_df.empty:
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
                overView_df['ActivityType']=overView_df['Comment']
                overView_df.loc[ overView_df['ActivityType']=='addCarrier','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addCarrier','CellName']))))
                overView_df.loc[ overView_df['ActivityType']=='addSector','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addSector','SectorName']))))
                overView_df.loc[ overView_df['ActivityType']=='addLayer','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addLayer','Layer']))))
                overView_df.loc[ overView_df['ActivityType']=='newSite','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='newSite','NodeId']))))
                overView_df:pd.DataFrame=overView_df[['ActivityType','ActivityCount']].copy()
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
            else:
                overView_df=pd.DataFrame(columns=['ActivityType','ActivityCount'])
            newSite_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='newSite',['SiteName','NodeId','RNC','tac','City']].copy()
            if not newSite_df.empty:
                newSite_df=newSite_df.drop_duplicates(subset='NodeId',keep='first') 
                newSite_df.reset_index(inplace=True,drop=True)
            else:
                newSite_df=pd.DataFrame(columns=['SiteName','NodeId','RNC','nRTAC','City'])
            addSectorDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addSector',['SiteName','NodeId','SectorName','RNC','tac','City']].copy()
            if not addSectorDate_df.empty:
                addSectorDate_df=addSectorDate_df.drop_duplicates(subset=['SectorName'],keep='first') 
                addSectorDate_df.reset_index(inplace=True,drop=True)
            else:
                addSectorDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','RNC','nRTAC','City'])
            addLayerDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addLayer',['SiteName','NodeId','Layer','RNC','tac','City']].copy()
            if not addLayerDate_df.empty:
                addLayerDate_df=addLayerDate_df.drop_duplicates(subset=['Layer'],keep='first') 
                addLayerDate_df.reset_index(inplace=True,drop=True)
            else:
                addLayerDate_df=pd.DataFrame(columns=['SiteName','NodeId','Layer','RNC','nRTAC','City'])
            addCarrierDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addCarrier',['SiteName','NodeId','SectorName','CellName','RNC','tac','City']].copy()
            if not addCarrierDate_df.empty:
                addCarrierDate_df=addCarrierDate_df.drop_duplicates(subset=['CellName'],keep='first') 
                addCarrierDate_df.reset_index(inplace=True,drop=True)
            else:
                addCarrierDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','CellName','RNC','nRTAC','City'])
            with pd.ExcelWriter(exportLteXlsxFileAddress,engine='xlsxwriter') as writer:
                overView_df.to_excel(writer,sheet_name='OverView',index=False)
                newSite_df.to_excel(writer,sheet_name='NewSite',index=False)
                addSectorDate_df.to_excel(writer,sheet_name='AddSector',index=False)
                addLayerDate_df.to_excel(writer,sheet_name='AddLayer',index=False)
                addCarrierDate_df.to_excel(writer,sheet_name='AddCarrier',index=False)
                diffData_df.to_excel(writer,sheet_name='AllActivity',index=False)
            # NR
            preData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['EricssonNrMasterDB-{}'.format(preDate)].find({},{'_id':False,'SiteName':True,'NodeId':True,'SectorName':True,'CellName':True,'RNC':True,'nRTAC':True,'City':True})))
            postData_df=pd.DataFrame(list(myclient['{}_MasterDB'.format(provinceKey)]['EricssonNrMasterDB-{}'.format(postDate)].find({},{'_id':False,'SiteName':True,'NodeId':True,'SectorName':True,'CellName':True,'RNC':True,'nRTAC':True,'City':True})))
            preData_df['Layer']=preData_df['CellName'].str[0:8]
            postData_df['Layer']=postData_df['CellName'].str[0:8]
            preData_df['nRTAC']=preData_df['nRTAC'].apply(lambda x:int(x) if isInt(x) else float(x) if isDecimal(x) else x)
            postData_df['nRTAC']=postData_df['nRTAC'].apply(lambda x:int(x) if isInt(x) else float(x) if isDecimal(x) else x)
            diffData_df=preData_df.copy()
            diffData_df['Comment']='Old'
            diffData_df.loc[~diffData_df['CellName'].isin(list(postData_df['CellName'].unique())),'Comment']='addCarrier'
            diffData_df.loc[~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())),'Comment']='addSector'
            diffData_df.loc[~diffData_df['Layer'].isin(list(postData_df['Layer'].unique())),'Comment']='addLayer'
            diffData_df.loc[(~diffData_df['SectorName'].isin(list(postData_df['SectorName'].unique())))&(~diffData_df['Layer'].isin(list(postData_df['Layer'].unique()))),'Comment']='addSector,addLayer'
            diffData_df.loc[~diffData_df['NodeId'].isin(list(postData_df['NodeId'].unique())),'Comment']='newSite'
            diffData_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']!='Old'].copy()
            diffData_df=diffData_df[['SiteName','NodeId','SectorName','CellName','Layer','RNC','nRTAC','City','Comment']].copy()
            diffData_df=diffData_df.drop_duplicates(subset=['CellName'],keep='first') 
            diffData_df.reset_index(inplace=True,drop=True)
            overView_df=diffData_df.copy()
            if not overView_df.empty:
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
                overView_df['ActivityType']=overView_df['Comment']
                overView_df.loc[ overView_df['ActivityType']=='addCarrier','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addCarrier','CellName']))))
                overView_df.loc[ overView_df['ActivityType']=='addSector','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addSector','SectorName']))))
                overView_df.loc[ overView_df['ActivityType']=='addLayer','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='addLayer','Layer']))))
                overView_df.loc[ overView_df['ActivityType']=='newSite','ActivityCount']=len(list(dict.fromkeys(list(overView_df.loc[ overView_df['ActivityType']=='newSite','NodeId']))))
                overView_df:pd.DataFrame=overView_df[['ActivityType','ActivityCount']].copy()
                overView_df=overView_df.drop_duplicates() 
                overView_df.reset_index(inplace=True,drop=True)
            else:
                overView_df=pd.DataFrame(columns=['ActivityType','ActivityCount'])
            newSite_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='newSite',['SiteName','NodeId','RNC','nRTAC','City']].copy()
            if not newSite_df.empty:
                newSite_df=newSite_df.drop_duplicates(subset='NodeId',keep='first') 
                newSite_df.reset_index(inplace=True,drop=True)
            else:
                newSite_df=pd.DataFrame(columns=['SiteName','NodeId','RNC','nRTAC','City'])
            addSectorDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addSector',['SiteName','NodeId','SectorName','RNC','nRTAC','City']].copy()
            if not addSectorDate_df.empty:
                addSectorDate_df=addSectorDate_df.drop_duplicates(subset=['SectorName'],keep='first') 
                addSectorDate_df.reset_index(inplace=True,drop=True)
            else:
                addSectorDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','RNC','nRTAC','City'])
            addLayerDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addLayer',['SiteName','NodeId','Layer','RNC','nRTAC','City']].copy()
            if not addLayerDate_df.empty:
                addLayerDate_df=addLayerDate_df.drop_duplicates(subset=['Layer'],keep='first') 
                addLayerDate_df.reset_index(inplace=True,drop=True)
            else:
                addLayerDate_df=pd.DataFrame(columns=['SiteName','NodeId','Layer','RNC','nRTAC','City'])
            addCarrierDate_df:pd.DataFrame=diffData_df.loc[diffData_df['Comment']=='addCarrier',['SiteName','NodeId','SectorName','CellName','RNC','nRTAC','City']].copy()
            if not addCarrierDate_df.empty:
                addCarrierDate_df=addCarrierDate_df.drop_duplicates(subset=['CellName'],keep='first') 
                addCarrierDate_df.reset_index(inplace=True,drop=True)
            else:
                addCarrierDate_df=pd.DataFrame(columns=['SiteName','NodeId','SectorName','CellName','RNC','nRTAC','City'])
            with pd.ExcelWriter(exportNreXlsxFileAddress,engine='xlsxwriter') as writer:
                overView_df.to_excel(writer,sheet_name='OverView',index=False)
                newSite_df.to_excel(writer,sheet_name='NewSite',index=False)
                addSectorDate_df.to_excel(writer,sheet_name='AddSector',index=False)
                addLayerDate_df.to_excel(writer,sheet_name='AddLayer',index=False)
                addCarrierDate_df.to_excel(writer,sheet_name='AddCarrier',index=False)
                diffData_df.to_excel(writer,sheet_name='AllActivity',index=False)
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')

# mongoDbDataBaseUrl='mongodb://localhost:27017/'
# print(niActivityAddLayerSector('Export/test','mongodb://localhost:27017/','tehran',{'vendorName':'Ericsson','cmDate1':'20260126','cmDate2':'20260104'},'4e3bff96-3942-4f67-a24b-ce4929eef420'))
# print(niActivityAddLayerSector('Export/test','mongodb://localhost:27017/','tehran',{'vendorName':'Huawei','cmDate1':'20260127','cmDate2':'20260104'},'4e3bff96-3942-4f67-a24b-ce4929eef420'))
 
@offload
def niActivityDateListExport(provinceName:str,mongoDbDataBaseUrl:str,reqBody:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        provinceKey=provinceKeyExport(provinceName.lower())
        vendorName=reqBody['vendorName']
        cmDateList=[]
        collectionNameList=myclient['{}_MasterDB'.format(provinceKey)].list_collection_names()
        collectionNameList.sort(reverse=True)
        for item in collectionNameList:
            if (vendorName.lower()=='huawei')&(str(item).startswith('HuaweiLteMasterDB-')):
                try:cmDateList.append(item.split('-')[1])
                except:continue
            elif (vendorName.lower()=='ericsson')&(str(item).startswith('EricssonLteMasterDB-')):
                try:cmDateList.append(item.split('-')[1])
                except:continue
        return('ResponceOK',{'cmDate':cmDateList})
    except:return('ValueError','OperationError')
# print(niActivityDateListExport('tehran','mongodb://localhost:27017/',{'vendorName':'Ericsson'},'requestID'))
# print(niActivityDateListExport('tehran','mongodb://localhost:27017/',{'vendorName':'Huawei'},'requestID'))

'''
def niActivityAddLayerSector(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,reqBody:dict,requestID:str):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        vendorName=reqBody['vendorName']
        cmDate1=reqBody['cmDate1']
        cmDate2=reqBody['cmDate2']
        dumpDbName1='Ericsson_{}'.format(cmDate1)
        dumpDbName2='Ericsson_{}'.format(cmDate2)
        addSectorCsvFileAddress,addLayerCsvFileAddress,newSiteCsvFileAddress='{}/AddSector.csv'.format(folderAddress),'{}/AddLayer.csv'.format(folderAddress),'{}/NewSite.csv'.format(folderAddress)
        ericssonEutranCellFddMODictList=list(myclient[dumpDbName1]['EUTRANCELLFDD'].find({},{'_id':False,'MeContext':True,'MO':True}))
        if len(ericssonEutranCellFddMODictList):ericssonEutranCellFddMO_df=pd.DataFrame(ericssonEutranCellFddMODictList)
        else:ericssonEutranCellFddMO_df=pd.DataFrame(columns=['MO'])
        ericssonEutranCellTddMODictList=list(myclient[dumpDbName1]['EUTRANCELLTDD'].find({},{'_id':False,'MeContext':True,'MO':True}))
        if len(ericssonEutranCellTddMODictList):ericssonEutranCellTddMO_df=pd.DataFrame(ericssonEutranCellTddMODictList)
        else:ericssonEutranCellTddMO_df=pd.DataFrame(columns=['MeContext','MO'])
        ericssonEutranCell_df=pd.concat([ericssonEutranCellFddMO_df,ericssonEutranCellTddMO_df],axis=0)
        ericssonEutranCell_df['CellName']=ericssonEutranCell_df['MO'].str.split(',').str[-1].str.split('=').str[-1]
        ericssonEutranCell_df['SiteName']=ericssonEutranCell_df['CellName'].str[0:2]+ericssonEutranCell_df['CellName'].str[4:8]
        ericssonEutranCell_df['SectorName']=ericssonEutranCell_df['CellName'].str[0:2]+ericssonEutranCell_df['CellName'].str[4:9]
        ericssonEutranCell_df['BandKey']=ericssonEutranCell_df['CellName'].str[2:4]
        addLayerDate1_df=ericssonEutranCell_df[['SiteName','BandKey']].copy()
        addLayerDate1_df=addLayerDate1_df.drop_duplicates()
        addLayerDate1_df.reset_index(inplace=True,drop=True)
        addSectorDate1_df=ericssonEutranCell_df[['SiteName','SectorName']].copy()
        addSectorDate1_df=addSectorDate1_df.drop_duplicates()
        addSectorDate1_df.reset_index(inplace=True,drop=True)
        ericssonEutranCellFddMODictList=list(myclient[dumpDbName2]['EUTRANCELLFDD'].find({},{'_id':False,'MeContext':True,'MO':True}))
        if len(ericssonEutranCellFddMODictList):ericssonEutranCellFddMO_df=pd.DataFrame(ericssonEutranCellFddMODictList)
        else:ericssonEutranCellFddMO_df=pd.DataFrame(columns=['MO'])
        ericssonEutranCellTddMODictList=list(myclient[dumpDbName2]['EUTRANCELLTDD'].find({},{'_id':False,'MeContext':True,'MO':True}))
        if len(ericssonEutranCellTddMODictList):ericssonEutranCellTddMO_df=pd.DataFrame(ericssonEutranCellTddMODictList)
        else:ericssonEutranCellTddMO_df=pd.DataFrame(columns=['MeContext','MO'])
        ericssonEutranCell_df=pd.concat([ericssonEutranCellFddMO_df,ericssonEutranCellTddMO_df],axis=0)
        ericssonEutranCell_df['CellName']=ericssonEutranCell_df['MO'].str.split(',').str[-1].str.split('=').str[-1]
        ericssonEutranCell_df['SiteName']=ericssonEutranCell_df['CellName'].str[0:2]+ericssonEutranCell_df['CellName'].str[4:8]
        ericssonEutranCell_df['SectorName']=ericssonEutranCell_df['CellName'].str[0:2]+ericssonEutranCell_df['CellName'].str[4:9]
        ericssonEutranCell_df['BandKey']=ericssonEutranCell_df['CellName'].str[2:4]
        addLayerDate2_df=ericssonEutranCell_df[['SiteName','BandKey']].copy()
        addLayerDate2_df=addLayerDate2_df.drop_duplicates()
        addLayerDate2_df.reset_index(inplace=True,drop=True)
        addSectorDate2_df=ericssonEutranCell_df[['SiteName','SectorName']].copy()
        addSectorDate2_df=addSectorDate2_df.drop_duplicates()
        addSectorDate2_df.reset_index(inplace=True,drop=True)
        addSectorDate_df=addSectorDate1_df[~addSectorDate1_df['SectorName'].isin(list(addSectorDate2_df['SectorName']))].copy()
        addSectorDate_df=addSectorDate_df[((addSectorDate_df['SiteName'].str[2].isin(['0','1','2','3'])))].copy()
        addSectorDate_df=addSectorDate_df.sort_values('SiteName')
        addSectorDate_df=addSectorDate_df.drop_duplicates()
        addSectorDate_df['count']=addSectorDate_df.groupby('SiteName')['SiteName'].transform('size')
        addSectorDate_df['Comment']='AddSector'
        addSectorDate_df.loc[addSectorDate_df['count']>1,'Comment']='NewSite'
        addSectorDate_df=addSectorDate_df[['SiteName','SectorName','Comment']].copy()
        addSectorDate_df.reset_index(inplace=True,drop=True)
        addLayerDate1_df['BandList_{}'.format(cmDate1)]=addLayerDate1_df.groupby('SiteName')['BandKey'].transform(lambda x:','.join(map(str,sorted(x))))
        addLayerDate1_df['mergeKey']=addLayerDate1_df['SiteName']+'_'+addLayerDate1_df['BandList_{}'.format(cmDate1)]
        addLayerDate2_df['BandList_{}'.format(cmDate2)]=addLayerDate2_df.groupby('SiteName')['BandKey'].transform(lambda x:','.join(map(str,sorted(x))))
        addLayerDate2_df['mergeKey']=addLayerDate2_df['SiteName']+'_'+addLayerDate2_df['BandList_{}'.format(cmDate2)]
        addLayerDate_df=addLayerDate1_df[~addLayerDate1_df['mergeKey'].isin(list(addLayerDate2_df['mergeKey']))].copy()
        addLayerDate_df=(addLayerDate_df[['SiteName','BandList_{}'.format(cmDate1)]].copy()).merge(addLayerDate2_df[['SiteName','BandList_{}'.format(cmDate2)]].copy(),how='left',on='SiteName')
        addLayerDate_df.fillna('',inplace=True)
        addLayerDate_df=addLayerDate_df.drop_duplicates()
        addLayerDate_df.reset_index(inplace=True,drop=True)
        addLayerDate_df['layerAdd']=addLayerDate_df.apply(lambda row:','.join(map(str,sorted(list(set(str(row['BandList_{}'.format(cmDate1)]).split(','))-set(str(row['BandList_{}'.format(cmDate2)]).split(',')))))),axis=1)
        addLayerDate_df=addLayerDate_df[((addLayerDate_df['SiteName'].str[2].isin(['0','1','2','3'])))&(addLayerDate_df['layerAdd']!='')].copy()
        addLayerDate_df['Comment']='AddLayer'
        addLayerDate_df.loc[addLayerDate_df['SiteName'].isin(addSectorDate_df.loc[addSectorDate_df['Comment']=='NewSite','SiteName'].values.tolist()),'Comment']='NewSite'
        addLayerDate_df=addLayerDate_df.sort_values('SiteName')
        addLayerDate_df=addLayerDate_df.drop_duplicates()
        addLayerDate_df.reset_index(inplace=True,drop=True)
        newSite_df=pd.concat([addSectorDate_df[['SiteName','Comment']].copy(),addLayerDate_df[['SiteName','Comment']].copy()],axis=0)
        arasData_df=pd.DataFrame(list(myclient['ArasData']['TehranArasData'].find({},{'_id':False,'node_code':True,'city_on_country_divisions':True})))
        if not newSite_df.empty:
            newSite_df=newSite_df[newSite_df['Comment']=='NewSite'].copy()
            newSite_df=newSite_df.merge(arasData_df,how='left',left_on='SiteName',right_on='node_code')
            newSite_df['CountryDivisions']=newSite_df['city_on_country_divisions']
            newSite_df=newSite_df[['SiteName','Comment','CountryDivisions']].copy()
            newSite_df=newSite_df.drop_duplicates()
            newSite_df.reset_index(inplace=True,drop=True)
        else:newSite_df=pd.DataFrame(columns=['SiteName','Comment','CountryDivisions'])
        if not addSectorDate_df.empty:
            addSectorDate_df=addSectorDate_df[addSectorDate_df['Comment']!='NewSite'].copy()
            addSectorDate_df=addSectorDate_df.merge(arasData_df,how='left',left_on='SiteName',right_on='node_code')
            addSectorDate_df['CountryDivisions']=addSectorDate_df['city_on_country_divisions']
            addSectorDate_df=addSectorDate_df[['SiteName','SectorName','Comment','CountryDivisions']].copy()
            addSectorDate_df=addSectorDate_df.drop_duplicates()
            addSectorDate_df.reset_index(inplace=True,drop=True)
        else:addSectorDate_df=pd.DataFrame(columns=['SiteName','SectorName','Comment','CountryDivisions'])
        if not addLayerDate_df.empty:
            addLayerDate_df=addLayerDate_df[addLayerDate_df['Comment']!='NewSite'].copy()
            addLayerDate_df=addLayerDate_df.merge(arasData_df,how='left',left_on='SiteName',right_on='node_code')
            addLayerDate_df['CountryDivisions']=addLayerDate_df['city_on_country_divisions']
            addLayerDate_df=addLayerDate_df[['SiteName','BandList_{}'.format(cmDate1),'BandList_{}'.format(cmDate2),'layerAdd','Comment','CountryDivisions']].copy()
            addLayerDate_df=addLayerDate_df.drop_duplicates()
            addLayerDate_df.reset_index(inplace=True,drop=True)
        else:addLayerDate_df=pd.DataFrame(columns=['SiteName','BandList_{}'.format(cmDate1),'BandList_{}'.format(cmDate2),'layerAdd','Comment','CountryDivisions'])
        addSectorDate_df.to_csv(addSectorCsvFileAddress,index=False,encoding='utf-8-sig')
        addLayerDate_df.to_csv(addLayerCsvFileAddress,index=False,encoding='utf-8-sig')
        newSite_df.to_csv(newSiteCsvFileAddress,index=False,encoding='utf-8-sig')
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
        return('ResponceOK')
    except:return('ValueError')

mongoDbDataBaseUrl='mongodb://localhost:27017/'
# print(niActivityAddLayerSector('Export/','mongodb://localhost:27017/','tehran',{'vendorName':'Ericsson','cmDate1':'20250810','cmDate2':'20250803'},'4e3bff96-3942-4f67-a24b-ce4929eef420'))
print(niActivityAddLayerSector('Export/test','mongodb://localhost:27017/','tehran',{'vendorName':'Huawei','cmDate1':'20260127','cmDate2':'20251230'},'4e3bff96-3942-4f67-a24b-ce4929eef420'))
'''
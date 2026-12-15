import warnings,pymongo,os,time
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
    except:return(str(s))
def to_float(s):
    try:return(float(s))
    except:return(str(s))


def PowerSiteData(sheetName:str,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        dbName='TH_Planning'
        siteColumnsList=['Site','Longitude','Latitude','Region','Province','City','SiteType','TowerType','IndoorOutdoor','SiteName','TowerHeight','BuildType','SiteAddress','SiteStatus','Comments']
        gsmColumnsList=['CellName','BSC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        umtsColumnsList=['CellName','RNC','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','LAC','PSC','URA','UarfcnDl','UarfcnUl','MaxPower','PilotPower','CellRange','CellID','MTilt','ETilt','CallSource','CellStatus','PlanStatus']
        lteColumnsList=['CellName','eNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        nrColumnsList=['CellName','gNBId','Vendor','Longitude','Latitude','Azimuth','AntennaHeight','AntennaType','nRTAC','PRACH','PCI','arfcnDL','arfcnUL','Bandwidth','Technology','MaxPower','CellRange','CellID','MTilt','ETilt','CellStatus','PlanStatus']
        repeaterColumnsList=['Name','Longitude','Latitude','Region','Province','City','SiteType','IndoorOutdoor','SiteName','TowerHeight','Address','SiteLocationStatus','Technology','NumberOfAntenna','BSC','RNC','Comments']
        if sheetName=='Site':
            siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({},{'_id':False})))
            siteData_df=siteData_df[siteColumnsList].copy()
            # print(siteData_df.to_json(orient='records'))
            return('ResponceOK',siteData_df.to_json(orient='records'))
        elif sheetName=='Gsm':
            gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({},{'_id':False})))
            gsmData_df=gsmData_df[gsmColumnsList].copy()
            gsmData_df.to_json(orient='records')
            return('ResponceOK',gsmData_df.to_json(orient='records'))
        elif sheetName=='Umts':
            umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({},{'_id':False})))
            umtsData_df=umtsData_df[umtsColumnsList].copy()
            umtsData_df.to_json(orient='records')
            return('ResponceOK',umtsData_df.to_json(orient='records'))
        elif sheetName=='Lte':
            lteData_df=pd.DataFrame(list(myclient[dbName]['lte'].find({},{'_id':False})))
            lteData_df=lteData_df[lteColumnsList].copy()
            lteData_df.to_json(orient='records')
            return('ResponceOK',lteData_df.to_json(orient='records'))
        elif sheetName=='Nr':
            nrData_df=pd.DataFrame(list(myclient[dbName]['Nr'].find({},{'_id':False})))
            nrData_df=nrData_df[nrColumnsList].copy()
            nrData_df.to_json(orient='records')
            return('ResponceOK',nrData_df.to_json(orient='records'))
        elif sheetName=='Repeater':
            repeaterData_df=pd.DataFrame(list(myclient[dbName]['Repeater'].find({},{'_id':False})))
            repeaterData_df=repeaterData_df[repeaterColumnsList].copy()
            repeaterData_df.to_json(orient='records')
            return('ResponceOK',repeaterData_df.to_json(orient='records'))
        else:
            return('ResponceOK',[])
    except:return('ValueError','OperationError')

# print(PowerSiteData('Site'))
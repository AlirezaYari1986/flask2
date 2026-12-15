import os
import time
import warnings
from datetime import datetime
import numpy as np
import pandas as pd
import pymongo

warnings.filterwarnings("ignore")
todate = datetime.now().strftime("%Y%m%d")
def lastdbname():
    dbname = "ParsKPIData_CellLevel_Daily_2026111"   #   #ParsKPIData_CellLevel_Daily_2026101
    return (dbname)

def dumpDBNameExport(myclient):
    try:
        dblist = myclient["TH_MasterDB"].list_collection_names()
        prefixes = ("EricssonGsmMasterDB-", "EricssonUmtsMasterDB-", "EricssonLteMasterDB-")
        names = []
        for prefix in prefixes:
            dates = []
            for db in dblist:
                if db.startswith(prefix):
                    try:
                        dates.append(int(db[len(prefix):]))
                    except ValueError:
                        continue
            names.append(f"{prefix}{max(dates)}" if dates else "")
        return tuple(names)
    except Exception:
        return ("EricssonGsmMasterDB-", "EricssonUmtsMasterDB-", "EricssonLteMasterDB-")
def createRegion(df):

    province_names = {
        "AS": "East Azerbaijan","AG": "West Azerbaijan","AR": "Ardabil","ES": "Esfahan","KH": "Khorasan Razavi",
        "SB": "Sistan Baluchestan","FS": "Fars","MA": "Mazandaran", "IL": "Ilam","BU": "Bushehr","CH": "Chaharmahal Bakhtiari","NK": "North Khorasan","KZ": "Khuzestan",
        "ZN": "Zanjan","SM": "Semnan","QN": "Qazvin","QM": "Qom","GN": "Golestan","GL": "Gilan","LN": "Lorestan","MK": "Markazi",
        "HZ": "Hormozgan","HN": "Hamedan","KS": "Kermanshah","TH": "Tehran","KD": "Kurdistan","KM": "Kerman","KB": "Kohgiluyeh Boyer Ahmad","YZ": "Yazd","SK": "South Khorasan","KJ": "Alborz"}
    df["Region"] = df["ProvinceCode"].map(province_names)
    tehran = df["ProvinceCode"] == "TH"
    df.loc[tehran & (df["City"] == "تهران"), "Region"] = "TehranInsideCity"
    df.loc[tehran & (df["City"] != "تهران"), "Region"] = "TehranOutOfCity"

    return df

def load_4Gpayload(myclient,lastdbname):
    dbname = lastdbname()
    collection = myclient[dbname]["Total_Traffic(UL+DL)(GB)(EUCell_Eric)"]
    last_record = collection.find_one({},{"ts": 1, "_id": 0},sort=[("ts", -1)])
    last_date = last_record["ts"].strftime("%Y%m%d")
    rows = list(collection.find({"ts": last_record["ts"]},{"ts": 1, "ne_name": 1, "value": 1, "_id": 0}))
    return pd.DataFrame(rows), last_date
   
def loadallmasterdb(myclient):                  
    try:
        EricssonGsmMasterDB,EricssonUmtsMasterDB,EricssonLteMasterDB=dumpDBNameExport(myclient)
        dbname="TH_MasterDB"
        FIELDS = {"2G": ["CELL", "CellName", "BSC","DU_productName", "DU_serialNumber","RRU_productName", "RRU_serialNumber"],
                  "3G": ["SiteName", "MeContext", "UTRANCELL","BBU_productName", "BBU_serialNumber","RRU_productName", "RRU_serialNumber"],
                  "4G": ["SiteName", "SectorName", "CellName", "noOfTxAntennas","BBU_productName", "BBU_serialNumber", "BBU_productRevision",
                  "RRU_productName", "RRU_serialNumber", "RRU_productRevision","City","OSS","Layer","TDD/FDD"],}

        gsm_df=list(myclient[dbname][EricssonGsmMasterDB].find({},{'_id': False, **{field: True for field in FIELDS["2G"]}}))       
        gsm_df = pd.DataFrame(gsm_df) if gsm_df else pd.DataFrame()

        wcdma_df=list(myclient[dbname][EricssonUmtsMasterDB].find({},{'_id': False, **{field: True for field in FIELDS["3G"]}}))       
        wcdma_df = pd.DataFrame(wcdma_df) if wcdma_df else pd.DataFrame()

        lteHW_df=list(myclient[dbname][EricssonLteMasterDB].find({},{'_id': False, **{field: True for field in FIELDS["4G"]}}))       
        lteHW_df = pd.DataFrame(lteHW_df) if lteHW_df else pd.DataFrame()

        return(gsm_df,wcdma_df,lteHW_df)          
                    
        
    except pymongo.errors.ConnectionFailure:
        print("Error: Could not connect to MongoDB (loadallmasterdb)")          
    except Exception as e:
        print(f"Error in processing loadallmasterdbTDD : {str(e)}")
        raise

def ltedash_df(myclient):
    unit_div = 1000          # GB -> TB
    ltepayload_df, date = load_4Gpayload(myclient, lastdbname)
    ltepayload_df = ltepayload_df.rename(columns={"ne_name": "CellName"})
    ltepayload_df = ltepayload_df[ltepayload_df["ts"] == date]
    ltepayload_df = ltepayload_df.groupby("CellName", as_index=False)["value"].sum()
    ltepayload_df["value"] = ltepayload_df["value"] / unit_div 
    ltepayload_df=ltepayload_df.rename(columns={"value":"value_TB"})

    _, _, lteHW_df = loadallmasterdb(myclient)
    lteHW_df = lteHW_df[lteHW_df["OSS"] != "Offline"].copy()

    site_type_map = {0: "Macro", 1: "Macro", 2: "Macro", 3: "Macro",4: "Micro", 5: "IBS", 6: "SubWAY"}
    digit = pd.to_numeric(lteHW_df["SiteName"].str[2], errors="coerce")
    lteHW_df["SiteType"] = digit.map(site_type_map).fillna("Others")

    lteHW_df["ProvinceCode"] = (lteHW_df["SiteName"].astype(str).str[:2].str.upper())
    lteHW_df["City"] = (lteHW_df["City"].fillna("").astype(str).str.strip().str.replace("ي", "ی").str.replace("ك", "ک"))

    lteHW_df = createRegion(lteHW_df)

    lte_df = pd.merge(lteHW_df, ltepayload_df, how="left", on=["CellName"])


    e1, e2 = 1, 3            # fixed thresholds (TB)

    cells = lte_df.drop_duplicates("CellName")
    site_tb = cells.groupby("SiteName")["value_TB"].sum() 

    lte_df["Site_Traffic_TB"] = lte_df["SiteName"].map(site_tb).fillna(0)
    lte_df["TrafficRange"] = pd.cut(lte_df["Site_Traffic_TB"],bins=[-np.inf, e1, e2, np.inf],
        #labels=[f"<{e1}", f"{e1}to{e2}", f">{e2}"],
        labels=["P3", "P2", "P1"],right=False,).astype(str)


    lte_df["date"] = date
    lte_df.to_csv("D:\lte_dftest.csv")
    print(lte_df)
    return lte_df

def main(mongoDbDataBaseUrl):
    myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
    db = myclient["DashboardHW_Ericsson"]

    lte_df = ltedash_df(myclient)
    date = lte_df["date"].iloc[0]

    records = lte_df.astype(object).where(lte_df.notna(), None).to_dict("records")

    col = db[f"LTEHWData_{date}"]
    col.delete_many({})
    col.insert_many(records)
    col.create_index("SiteName")
    col.create_index("CellName")

    return lte_df

if __name__ == "__main__":
    main("mongodb://localhost:27017/")
    print("Operation completed successfully")
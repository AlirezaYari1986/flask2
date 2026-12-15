# pip install flask flask-cors pymongo pandas
import json
import os
import uuid
from datetime import datetime
import pandas as pd
import pymongo
def parseDate(value) -> str:
    s = str(value).strip()
    if len(s) != 8 or not s.isdigit():
        raise ValueError("date must be in YYYYMMDD format, e.g. 20261014")
    datetime.strptime(s, "%Y%m%d")  
    return s
def provinceKeyExport(provinceName:str):
    provinceNameToKey={'eastazerbaijan':'AS','westazerbaijan':'AG','ardabil':'AR','esfahan':'ES','khorasanrazavi':'KH','sistanbaluchestan':'SB','fars':'FS','mazandaran':'MA','ilam':'IL','bushehr':'BU','chaharmahalbakhtiari':'CH','northkhorasan':'NK','khouzestan':'KZ','zanjan':'ZN','semnan':'SM','qazvin':'QN','qom':'QM','golestan':'GN','gilan':'GL','lorestan':'LN','markazi':'MK','hormozgan':'HZ','hamedan':'HN','kermanshah':'KS','tehran':'TH','kordestan':'KD','kerman':'KM','kohgiluyehboyerahmad':'KB','yazd':'YZ','southkhorasan':'SK','alborz':'KJ'}
    return provinceNameToKey.get(provinceName.lower(),'')

def buildFilter(reqBody: dict) -> dict:

    siteType = reqBody.get("siteType",["Macro", "Micro", "IBS", "SubWAY", "Others"])

    region_names = {
        "tehraninsidecity": "TehranInsideCity",
        "tehranoutofcity": "TehranOutOfCity",
        "eastazerbaijan": "East Azerbaijan",
        "westazerbaijan": "West Azerbaijan",
        "ardabil": "Ardabil",
        "esfahan": "Esfahan",
        "khorasanrazavi": "Khorasan Razavi",
        "sistanbaluchestan": "Sistan Baluchestan",
        "fars": "Fars",
        "mazandaran": "Mazandaran",
        "ilam": "Ilam",
        "bushehr": "Bushehr",
        "chaharmahalbakhtiari": "Chaharmahal Bakhtiari",
        "northkhorasan": "North Khorasan",
        "khouzestan": "Khuzestan",
        "zanjan": "Zanjan",
        "semnan": "Semnan",
        "qazvin": "Qazvin",
        "qom": "Qom",
        "golestan": "Golestan",
        "gilan": "Gilan",
        "lorestan": "Lorestan",
        "markazi": "Markazi",
        "hormozgan": "Hormozgan",
        "hamedan": "Hamedan",
        "kermanshah": "Kermanshah",
        "tehran": "Tehran",
        "kordestan": "Kurdistan",
        "kerman": "Kerman",
        "kohgiluyehboyerahmad": "Kohgiluyeh Boyer Ahmad",
        "yazd": "Yazd",
        "southkhorasan": "South Khorasan",
        "alborz": "Alborz"
    }

    province = reqBody.get("provinceName",["tehraninsidecity", "tehranoutofcity","alborz", "gilan", "golestan", "mazandaran"])

    regions = [
        region_names[str(p).strip().lower()]
        for p in province
        if str(p).strip().lower() in region_names
    ]

    return {"SiteType": {"$in": siteType},"Region": {"$in": regions}}

def countvalue(reqBody:dict,mongoDbDataBaseUrl:str='mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))        
        df["value_TB"] = pd.to_numeric(df["value_TB"], errors="coerce").fillna(0)
        df["Layer"] = df["Layer"].fillna("Unknown")
        df["SiteType"] = df["SiteType"].fillna("Others")
        cells = df.drop_duplicates("CellName")
        sector = df.drop_duplicates("SectorName")
        bbuUnits = df.dropna(subset=["BBU_serialNumber"]).drop_duplicates(["SiteName", "BBU_serialNumber"])
        rruUnits = df.dropna(subset=["RRU_serialNumber"]).drop_duplicates(["SiteName", "RRU_serialNumber"]) 
        print(df)       
        res = {"Date": int(pd.to_datetime(df["date"].iloc[0]).strftime("%Y%m%d")),
            "Sites": int(df["SiteName"].nunique()),
            "Cells": int(len(cells)),
            "sectors": int(len(sector)),
            "FDD_Cells": int(cells["TDD/FDD"].str.contains("FDD", case=False, na=False).sum()),
            "TDD_Cells": int(cells["TDD/FDD"].str.contains("TDD", case=False, na=False).sum()),
            "BBU": int(len(bbuUnits)),
            "RRU": int(len(rruUnits)),
            "Daily_Traffic_TB": round(float(cells["value_TB"].sum()), 2),}
        return 200, res
    except Exception as e:
        return 500, {"error": str(e)}
# print(countvalue({}

def CarrierDistributLayer(reqBody: dict,mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))

        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        d = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))

        if d.empty:
            return 200, json.dumps([])

        cells = d.drop_duplicates("CellName").copy()
        cells["Layer"] = cells["Layer"].fillna("Unknown")
        print(cells)

        t = (cells.groupby(["Layer", "Region"]) .size().rename("Cells").reset_index())

        return 200, json.dumps(t.to_dict("records"))

    except Exception as e:
        return 500, json.dumps({"error": str(e)})



def siteTypeDistribut(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list( myclient["DashboardHW_Ericsson"]["LTE_CellData"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        sites = df.drop_duplicates("SiteName").copy()
        sites["SiteType"] = sites["SiteType"].fillna("Others")

        isTehran = (sites["ProvinceCode"] == "TH") & (sites["City"] == "تهران")
        sites["Region"] = isTehran.map({True: "Tehran", False: "Out of Tehran"})

        t = sites.groupby(["SiteType", "Region"]).size().rename("Sites").reset_index()
        return 200, json.dumps(t.to_dict("records"))
    except Exception as e:
        return 500, json.dumps({"error": str(e)})

def trafficDistribution(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"]["LTE_CellData"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()
        cells["value_TB"] = pd.to_numeric(cells["value_TB"], errors="coerce").fillna(0)
        cells["Site_Traffic_TB"] = pd.to_numeric(cells["Site_Traffic_TB"], errors="coerce").fillna(0)

        cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        cells.loc[~cells["Tech"].isin(["L900", "L1800", "L2100", "L2300", "L2600"]), "Tech"] = "Other"

        def priority(x):
            if x > 3:
                return "P1"      # > 3 TB
            if x >= 2:
                return "P2"      # 2 - 3 TB
            return "P3"          # < 2 TB
        cells["Priority"] = cells["Site_Traffic_TB"].apply(priority)

        t = (cells.groupby(["Priority", "Tech"]).agg(Traffic_TB=("value_TB", "sum"), 
                                                    Cells=("CellName", "count")).reset_index())

        t["Traffic_TB"] = t["Traffic_TB"].round(2)

        return 200, json.dumps(t.to_dict("records"))
    except Exception as e:
        return 500, json.dumps({"error": str(e)})


def mimoTrafficByBand(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"]["LTE_CellData"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()
        cells["value_TB"] = pd.to_numeric(cells["value_TB"], errors="coerce").fillna(0)

        antena = pd.to_numeric(cells["noOfTxAntennas"], errors="coerce")
        cells["MIMO"] = antena.map({1: "1*1", 2: "2*2", 4: "4*4", 8: "8*8"}).fillna("Other")

        bands = ["L900", "L1800", "L2100", "L2300", "L2600", "Other"]
        mimos = ["1*1", "2*2", "4*4", "8*8", "Other"]

        cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        cells.loc[~cells["Tech"].isin(bands[:-1]), "Tech"] = "Other"

        # سطر = باند، ستون = MIMO، مقدار = مجموع ترافیک
        pv = (cells.pivot_table(index="Tech", columns="MIMO", values="value_TB",
                                aggfunc="sum", fill_value=0).reindex(index=bands, columns=mimos, fill_value=0).round(2))
        pv["Total_TB"] = pv.sum(axis=1).round(2)
        #print(pv)

        return 200, json.dumps(pv.reset_index().to_dict("records"))
    except Exception as e:
        return 500, json.dumps({"error": str(e)})


def mimoTrafficAndCellsByBandwithregion(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()
        cells["value_TB"] = pd.to_numeric(cells["value_TB"], errors="coerce").fillna(0)
        cells["TrafficRange"] = cells["TrafficRange"].fillna("Unknown")
        cells["Region"] = cells["Region"].fillna("Unknown")                      # (1) new

        antenna = pd.to_numeric(cells["noOfTxAntennas"], errors="coerce")
        cells["MIMO"] = antenna.map({1: "1*1", 2: "2*2", 4: "4*4", 8: "8*8"}).fillna("Other")

        bands = ["L900", "L1800", "L2100", "L2300", "L2600", "Other"]
        mimos = ["1*1", "2*2", "4*4", "8*8", "Other"]
        keys = ["Region", "TrafficRange", "Tech"]                                # (2) Region added

        cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        cells.loc[~cells["Tech"].isin(bands[:-1]), "Tech"] = "Other"

        # 1. Traffic per Region & TrafficRange & Tech & MIMO
        traffic = (cells.pivot_table(index=keys, columns="MIMO", values="value_TB", aggfunc="sum", fill_value=0)
            .reindex(columns=mimos, fill_value=0))
        traffic.columns = [f"Traffic_{c}" for c in traffic.columns]
        traffic["Traffic_Total_TB"] = traffic.sum(axis=1)

        # 2. Unique sectors per Region & TrafficRange & Tech & MIMO
        sectors = cells.drop_duplicates(["SectorName", "Region", "Tech", "TrafficRange", "MIMO"])   # (3) Region added
        count = (
            sectors.pivot_table(index=keys, columns="MIMO", values="SectorName",
                                aggfunc="count", fill_value=0)
            .reindex(columns=mimos, fill_value=0)
        )
        count.columns = [f"Sector_{c}" for c in count.columns]
        count["Sector_Total"] = count.sum(axis=1)

        result = count.join(traffic, how="outer").fillna(0).round(2).reset_index()

        # sort: Region, TrafficRange (P1, P2, P3), then band order
        result["_t"] = result["Tech"].map({b: i for i, b in enumerate(bands)}).fillna(len(bands))
        result = result.sort_values(["Region", "TrafficRange", "_t"]).drop(columns="_t")      # (4) Region first

        return 200, result.to_dict("records")

    except Exception as e:
        return 500, json.dumps({"error": str(e)})
def mimoCellsByBand(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(
            myclient["DashboardHW_Ericsson"]["LTE_CellData"].find(buildFilter(reqBody), {"_id": False})
        ))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()

        antenna = pd.to_numeric(cells["noOfTxAntennas"], errors="coerce")
        cells["MIMO"] = antenna.map({1: "1*1", 2: "2*2", 4: "4*4", 8: "8*8"}).fillna("Other")

        bands = ["L900", "L1800", "L2100", "L2300", "L2600", "Other"]
        mimos = ["1*1", "2*2", "4*4", "8*8", "Other"]

        cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        cells.loc[~cells["Tech"].isin(bands[:-1]), "Tech"] = "Other"

        # کریرهای یک سکتور در یک باند => یک واحد
        cells = cells.drop_duplicates(["SectorName", "Tech", "MIMO"])

        pv = (cells.pivot_table(index="Tech", columns="MIMO", values="CellName",
                                aggfunc="count", fill_value=0)
                   .reindex(index=bands, columns=mimos, fill_value=0))
        pv["Total"] = pv.sum(axis=1)
        #print(pv)

        return 200, json.dumps(pv.reset_index().to_dict("records"))
    except Exception as e:
        return 500, json.dumps({"error": str(e)})
def hardwareUnits(reqBody: dict, unit: str, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        d = pd.DataFrame(list(myclient["DashboardHW_Ericsson"]["LTE_CellData"].find(buildFilter(reqBody), {"_id": False})))
        if d.empty:
            return 200, json.dumps({"models": [], "revisions": []})

        serial, name, rev = f"{unit}_serialNumber", f"{unit}_productName", f"{unit}_productRevision"

        u = d.dropna(subset=[serial]).drop_duplicates(["SiteName", serial]).copy()
        u[name] = u[name].fillna("Unknown")
        u[rev] = u[rev].fillna("Unknown")

        isTehran = (u["ProvinceCode"] == "TH") & (u["City"] == "تهران")
        u["Region"] = isTehran.map({True: "Tehran", False: "Out of Tehran"})

        models = (u.groupby([name, "Region"]).size().rename("Count").reset_index().rename(columns={name: "Model"}))

        revisions = (u.groupby([name, rev]).size().rename("Count").reset_index().rename(columns={name: "Model", rev: "Revision"}))

        return 200, json.dumps({"models": models.to_dict("records"),
                                "revisions": revisions.to_dict("records")})
    except Exception as e:
        return 500, json.dumps({"error": str(e)})



if __name__ == "__main__":
    reqBody = {
        "provinceName": ["tehraninsidecity","Gilan"],  #   ["Tehran", "Gilan",tehraninsidecity]
        "siteType": ["Macro", "Micro", "IBS", "SubWAY", "Others"],
    }

    mongoUrl = "mongodb://localhost:27017/"

    # status, res = countvalue(reqBody, mongoUrl)
    # print("countvalue:", status)
    # print(json.dumps(res, indent=2, ensure_ascii=False))

    status, res = CarrierDistributLayer(reqBody, mongoUrl)
    print("\nCarrierDistributLayer:", status)
    print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))

    # status, res = siteTypeDistribut(reqBody, mongoUrl)
    # print("\nsiteType:", status)
    # print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))

    # status, res = trafficDistribution(reqBody, mongoUrl)
    # print("\nsiteType:", status)
    # print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))
    # status, res = bbu(reqBody, mongoUrl)
    # print("\nbbu:", status)
    # print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))

    # status, res = rru(reqBody, mongoUrl)
    # print("\nrru:", status)
    # print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))

    # status, res = mimoTrafficByBand(reqBody, mongoUrl)
    # print("mimoTrafficByBand:", status)
    # print(json.dumps(res, indent=2, ensure_ascii=False))  

    # status, res = mimoCellsByBand(reqBody, mongoUrl)
    # print("mimoCellsByBand:", status)
    # print(json.dumps(res, indent=2, ensure_ascii=False))       
from app.utils.workers import offload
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

    siteType = reqBody.get("siteTypes",["Macro", "Micro", "IBS", "SubWAY", "Others"])
    regions = reqBody.get("provinceName",["TehranInsideCity", "TehranOutOfCity","Alborz", "Gilan", "Golestan", "Mazandaran"])
    return {"SiteType": {"$in": siteType},"Region": {"$in": regions}}

#### default date
from datetime import datetime, timedelta

FALLBACK_DATE = "20261118"

@offload
def defaultDate(reqBody: dict = None, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        client = pymongo.MongoClient(mongoDbDataBaseUrl)
        existing = client["DashboardHW_Ericsson"].list_collection_names()

        if f"LTEHWData_{yesterday}" in existing:
            return 200, {"date": yesterday, "isFallback": False}
        return 200, {"date": FALLBACK_DATE, "isFallback": True}
    except Exception as e:
        return 500, {"error": str(e)}

####
@offload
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

        fddCells = int(cells["TDD/FDD"].str.contains("FDD", case=False, na=False).sum())
        tddCells = int(cells["TDD/FDD"].str.contains("TDD", case=False, na=False).sum())
        totalCells = int(len(cells))

        fddPercentage = round((fddCells / totalCells) * 100, 2) if totalCells else 0
        tddPercentage = round((tddCells / totalCells) * 100, 2) if totalCells else 0
        #df.to_csv("D:\dfsite.csv")

        res = {
            "Date": int(pd.to_datetime(df["date"].iloc[0]).strftime("%Y%m%d")),
            "Sites": int(df["SiteName"].nunique()),
            "Cells": totalCells,
            "sectors": int(len(sector)),

            "FDD_Cells": fddCells,
            "FDD_Percentage": fddPercentage,

            "TDD_Cells": tddCells,
            "TDD_Percentage": tddPercentage,

            "BBU": int(len(bbuUnits)),
            "RRU": int(len(rruUnits)),
            "Daily_Traffic_TB": round(float(cells["value_TB"].sum()), 2)
        }
        return 200, res
    except Exception as e:
        return 500, {"error": str(e)}
# print(countvalue({}

@offload
def CarrierDistributLayer(reqBody: dict,mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))        
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        d = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))   

        if d.empty:
            return 200, json.dumps([])

        cells = d.drop_duplicates("CellName").copy()
        cells["Layer"] = cells["Layer"].fillna("Unknown")

        t = (
            cells.groupby(["Layer", "Region"])
            .size()
            .rename("Cells")
            .reset_index()
        )

        return 200, t.to_dict("records")

    except Exception as e:
        return 500, json.dumps({"error": str(e)})

@offload
def siteTypeDistribut(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))        
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        d = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))    
        if d.empty:
            return 200, json.dumps([])
        sites = d.drop_duplicates("SiteName").copy()
        sites["SiteType"] = sites["SiteType"].fillna("Others")
        t = (sites.groupby(["SiteType", "Region"]).size().rename("Sites").reset_index())
        return 200, t.to_dict("records")
    except Exception as e:
        return 500, json.dumps({"error": str(e)})

@offload
def trafficDistribution(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()
        cells["value_TB"] = pd.to_numeric(cells["value_TB"], errors="coerce").fillna(0)
        cells["Site_Traffic_TB"] = pd.to_numeric(cells["Site_Traffic_TB"], errors="coerce").fillna(0)

        # cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        # cells.loc[~cells["Tech"].isin(["L900", "L1800", "L2100", "L2300", "L2600"]), "Tech"] = "Other"



        t = (cells.groupby(["TrafficRange", "Layer"]).agg(Traffic_TB=("value_TB", "sum"), Cells=("CellName", "count")).reset_index())

        t["Traffic_TB"] = t["Traffic_TB"].round(2)

        return 200, t.to_dict("records")
    except Exception as e:
        return 500, json.dumps({"error": str(e)})

# def mimoTrafficAndCellsByBand(reqBody: dict,mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
#     try:
#        date = parseDate(reqBody.get("date", "20261113"))
#         myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
#         df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))
#         if df.empty:
#             return 200, json.dumps([])
#         cells = df.drop_duplicates("CellName").copy()
#         cells["value_TB"] = pd.to_numeric(cells["value_TB"], errors="coerce").fillna(0)
#         antenna = pd.to_numeric(cells["noOfTxAntennas"], errors="coerce")
#         cells["MIMO"] = antenna.map({1: "1*1",2: "2*2", 4: "4*4",8: "8*8"}).fillna("Other")

#         bands = ["L900", "L1800", "L2100", "L2300", "L2600", "Other"]
#         mimos = ["1*1", "2*2", "4*4", "8*8", "Other"]

#         cells["Tech"] = ( cells["Layer"].fillna("Other").str.split("-").str[0])

#         cells.loc[ ~cells["Tech"].isin(bands[:-1]), "Tech"] = "Other"
#         # -------------------------
#         # 1. Traffic per Band & MIMO
#         # -------------------------
#         traffic = (
#             cells.groupby(["Tech", "MIMO"])["value_TB"]
#             .sum()
#             .unstack(fill_value=0)
#             .reindex(index=bands, columns=mimos, fill_value=0))

#         traffic.columns = [f"Traffic_{col}" for col in traffic.columns]
#         traffic["Traffic_Total_TB"] = traffic.sum(axis=1)

#         # -------------------------
#         # 2. Unique Sector per Band & MIMO
#         # -------------------------
#         sectors = cells.drop_duplicates(["SectorName", "Tech"]).copy()
#         count = (
#             sectors.groupby(["Tech", "MIMO"])["SectorName"]
#             .count()
#             .unstack(fill_value=0)
#             .reindex(index=bands, columns=mimos, fill_value=0)
#         )

#         count.columns = [f"Sector_{col}" for col in count.columns]
#         count["Sector_Total"] = count.sum(axis=1)
#         result = traffic.join(count).round(2)
#         result=result.reset_index()
#         return 200, result.to_dict("records")


#     except Exception as e:
#         return 500, json.dumps({"error": str(e)})
@offload
def mimoTrafficAndCellsByBand(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()
        cells["value_TB"] = pd.to_numeric(cells["value_TB"], errors="coerce").fillna(0)
        cells["TrafficRange"] = cells["TrafficRange"].fillna("Unknown")

        antenna = pd.to_numeric(cells["noOfTxAntennas"], errors="coerce")
        cells["MIMO"] = antenna.map({1: "1*1", 2: "2*2", 4: "4*4", 8: "8*8"}).fillna("Other")

        bands = ["L900", "L1800", "L2100", "L2300", "L2600", "Other"]
        mimos = ["1*1", "2*2", "4*4", "8*8", "Other"]
        keys = ["TrafficRange", "Tech"]

        cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        cells.loc[~cells["Tech"].isin(bands[:-1]), "Tech"] = "Other"

        # 1. Traffic per TrafficRange & Tech & MIMO
        traffic = (cells.pivot_table(index=keys, columns="MIMO", values="value_TB",aggfunc="sum", fill_value=0)
            .reindex(columns=mimos, fill_value=0))
        traffic.columns = [f"Traffic_{c}" for c in traffic.columns]
        traffic["Traffic_Total_TB"] = traffic.sum(axis=1)

        # 2. Unique sectors per TrafficRange & Tech & MIMO
        sectors = cells.drop_duplicates(["SectorName", "Tech", "TrafficRange", "MIMO"])
        count = (
            sectors.pivot_table(index=keys, columns="MIMO", values="SectorName",
                                aggfunc="count", fill_value=0)
            .reindex(columns=mimos, fill_value=0)
        )
        count.columns = [f"Sector_{c}" for c in count.columns]
        count["Sector_Total"] = count.sum(axis=1)

        result = count.join(traffic, how="outer").fillna(0).round(2).reset_index()

        # sort: TrafficRange as stored in Mongo (P1, P2, P3), then band order
        result["_t"] = result["Tech"].map({b: i for i, b in enumerate(bands)}).fillna(len(bands))
        result = result.sort_values(["TrafficRange", "_t"]).drop(columns="_t")
        #result.to_csv("D://result.csv")

        return 200, result.to_dict("records")

    except Exception as e:
        return 500, json.dumps({"error": str(e)})


def mimoTrafficByBand(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))

        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))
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
        pv = (cells.pivot_table(index="Tech", columns="MIMO", values="value_TB", aggfunc="sum", fill_value=0).reindex(index=bands, columns=mimos, fill_value=0).round(2))
        pv["Total_TB"] = pv.sum(axis=1).round(2)
        pv=pv.reset_index()
        #print(pv)
        return 200, pv.to_dict("records")

    except Exception as e:
        return 500, json.dumps({"error": str(e)})

def mimoCellsByBand(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:
        date = parseDate(reqBody.get("date"))

        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False})))
        if df.empty:
            return 200, json.dumps([])

        cells = df.drop_duplicates("CellName").copy()

        antenna = pd.to_numeric(cells["noOfTxAntennas"], errors="coerce")
        cells["MIMO"] = antenna.map({1: "1*1", 2: "2*2", 4: "4*4", 8: "8*8"}).fillna("Other")

        bands = ["L900", "L1800", "L2100", "L2300", "L2600", "Other"]
        mimos = ["1*1", "2*2", "4*4", "8*8", "Other"]

        cells["Tech"] = cells["Layer"].fillna("Other").str.split("-").str[0]
        cells.loc[~cells["Tech"].isin(bands[:-1]), "Tech"] = "Other"

        cells = cells.drop_duplicates(["SectorName", "Tech", "MIMO"])

        pv = (cells.pivot_table(index="Tech", columns="MIMO", values="CellName",
                                aggfunc="count", fill_value=0)
                   .reindex(index=bands, columns=mimos, fill_value=0))
        pv["Total"] = pv.sum(axis=1)
        #print(pv)

        return 200, json.dumps(pv.reset_index().to_dict("records"))
    except Exception as e:
        return 500, json.dumps({"error": str(e)})
@offload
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

@offload
def hardwareUnits(reqBody: dict, mongoDbDataBaseUrl: str = 'mongodb://localhost:27017/'):
    try:

        date = parseDate(reqBody.get("date"))        
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        d = pd.DataFrame(list(myclient["DashboardHW_Ericsson"][f"LTEHWData_{date}"].find(buildFilter(reqBody), {"_id": False}))) 
        if d.empty:
            return 200, json.dumps({
                "BBU": {"models": [], "revisions": []},
                "RRU": {"models": [], "revisions": []}})

        result = {}
        for unit in ["BBU", "RRU"]:
            serial = f"{unit}_serialNumber"
            name = f"{unit}_productName"
            rev = f"{unit}_productRevision"
            u = ( d.dropna(subset=[serial]).drop_duplicates(["SiteName", serial]).copy())
            u[name] = u[name].fillna("Unknown")
            u[rev] = u[rev].fillna("Unknown")

            models = (u.groupby([name, "Region"]).size().rename("Count").reset_index().rename(columns={name: "Model"}))
            #revisions = (u.groupby([name, rev]).size().rename("Count").reset_index().rename(columns={name: "Model", rev: "Revision"}))
            revisions = (
                u.groupby([name, rev])
                .size()
                .rename("Count")
                .reset_index()
                .rename(columns={name: "Model", rev: "Revision"})
            )

            # Top 5 revisions for each Model
            top5 = (
                revisions.sort_values("Count", ascending=False)
                .groupby("Model")
                .head(5)
                .copy()
            )

            # Remaining revisions -> Others
            others = (
                revisions.drop(top5.index)
                .groupby("Model")["Count"]
                .sum()
                .reset_index()
            )

            others["Revision"] = "Others"

            # Combine Top 5 + Others
            revisions = pd.concat(
                [top5, others],
                ignore_index=True
            )

            revisions = revisions.sort_values(
                ["Model", "Count"],
                ascending=[True, False]
            ).reset_index(drop=True)
            result[unit] = { "models": models.to_dict("records"),"revisions": revisions.to_dict("records")}

        return 200, result

    except Exception as e:
        return 500, json.dumps({"error": str(e)})





if __name__ == "__main__":
    reqBody = {
        "date":"20261116",
        "provinceName": ["TehranInsideCity","TehranOutOfCity"],  #   ["Tehran", "Gilan",tehraninsidecity]
        "siteTypes": ["Macro"],}

    mongoUrl = "mongodb://localhost:27017/"

    import asyncio
    status, res = asyncio.run(hardwareUnits(reqBody, mongoUrl))
    print("countvalue:", status)
    print(json.dumps(res, indent=2, ensure_ascii=False))


#     # status, res = CarrierDistributLayer(reqBody, mongoUrl)
#     # print("\nCarrierDistributLayer:", status)
#     # print(json.dumps(res, indent=2, ensure_ascii=False))
    
#     # status, res = siteTypeDistribut(reqBody, mongoUrl)
#     # print("\nCarrierDistributLayer:", status)
#     # print(json.dumps(res, indent=2, ensure_ascii=False))    


#     # status, res = trafficDistribution(reqBody, mongoUrl)
#     # print("\nsiteType:", status)
#     # print(json.dumps(res, indent=2, ensure_ascii=False)) 
    
#     # status, res = bbu(reqBody, mongoUrl)
#     # print("\nbbu:", status)
#     # print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))

#     # status, res = rru(reqBody, mongoUrl)
#     # print("\nrru:", status)
#     # print(json.dumps(json.loads(res), indent=2, ensure_ascii=False))

#     # status, res = mimoTrafficAndCellsByBand(reqBody, mongoUrl)
#     # print("mimoTrafficAndCellsByBand:", status)
#     # print(json.dumps(res, indent=2, ensure_ascii=False))  

    # status, res = mimoTrafficAndCellsByBand(reqBody, mongoUrl)
    # print("mimoCellsByBand:", status)
    # print(json.dumps(res, indent=2, ensure_ascii=False))       

import re
import warnings
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import pymongo
import os
import glob
import pandas as pd
warnings.filterwarnings("ignore")

#####################

# folder_pathoutput = r"D://Backend//ServerDependency//serverTask//dashboardericssonltehw-datainput"
# folder_pathinput = r"D://Backend//ServerDependency//serverTask//OtherOldPSMasterDB"

# output_file = os.path.join(folder_pathoutput,"ALL_EricssonLteMasterDB-20261117.xlsx")
# excel_files = glob.glob(os.path.join(folder_pathinput, "*.xlsx"))

# excel_files = [f for f in excel_files
# if os.path.abspath(f) != os.path.abspath(output_file)]

# df_list = [pd.read_excel(file) for file in excel_files]

# if df_list:
#     final_df = pd.concat(df_list, ignore_index=True)

#     final_df.to_excel(output_file, index=False)

#     print(f"Total files merged: {len(excel_files)}")
#     print(f"Total rows: {len(final_df)}")
#     print(f"Output saved: {output_file}")

# else:
#     print("No Excel files found!")



#######################
BASE_DIR = Path("D://Backend//ServerDependency//serverTask//dashboardericssonltehw-datainput")
KPI_PATH = BASE_DIR / "kpi" / "4G Traffic-20261118.xlsx"
MASTER_PATH = BASE_DIR / "masterdb"

def load_4Gpayload():
    df = pd.read_excel(KPI_PATH)
    # Rename columns to MongoDB standard
    df = df.rename(columns={"datetime": "ts","enodeb": "ne_name","Total_Volume(UL+DL)(GB)": "value"})
    required = ["ts", "ne_name", "value"]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing KPI columns: {missing}")

    # Convert datetime
    df["ts"] = pd.to_datetime(df["ts"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["ts", "ne_name", "value"]).copy()

    if df.empty:
        raise ValueError("KPI file contains no valid records.")

    # Find latest date
    last_ts = df["ts"].max()
    last_date = last_ts.strftime("%Y%m%d")

    # Filter latest date
    df = df[df["ts"].dt.normalize() == last_ts.normalize()].copy()
    print(df)

    return df, last_date

def load_master_file():

    files = list(MASTER_PATH.glob("*.xlsx"))

    if not files:
        raise FileNotFoundError(
            f"No Excel files found in {MASTER_PATH}"
        )

    df_list = []

    for file in files:
        print(f"Loading: {file.name}")

        df = pd.read_excel(file)
        df_list.append(df)

    final_df = pd.concat(df_list, ignore_index=True)

    print(f"\nTotal files loaded: {len(files)}")
    print(f"Total rows: {len(final_df)}")

    return final_df


def loadallmasterdb():
    lteHW_df = load_master_file()

    lteHW_df = lteHW_df[lteHW_df["OSS"] != "Offline"].copy()
    print(lteHW_df)

    lteHW_df.to_csv("lteHW_df.csv")

    return lteHW_df

def createRegion(df):
    province_names = {
        "AS": "East Azerbaijan","AG": "West Azerbaijan","AR": "Ardabil","ES": "Esfahan","KH": "Khorasan Razavi",
        "SB": "Sistan Baluchestan","FS": "Fars","MA": "Mazandaran", "IL": "Ilam","BU": "Bushehr","CH": "Chaharmahal Bakhtiari","NK": "North Khorasan","KZ": "Khuzestan",
        "ZN": "Zanjan","SM": "Semnan","QN": "Qazvin","QM": "Qom","GN": "Golestan","GL": "Gilan","LN": "Lorestan","MK": "Markazi",
        "HZ": "Hormozgan","HN": "Hamedan","KS": "Kermanshah","TH": "Tehran","KD": "Kurdistan","KM": "Kerman","KB": "Kohgiluyeh Boyer Ahmad","YZ": "Yazd","SK": "South Khorasan","KJ": "Alborz"}


    df["Region"] = df["ProvinceCode"].map(province_names)
    tehran = df["ProvinceCode"] == "TH"
    df.loc[tehran & (df["City"] == "تهران"),"Region"] = "TehranInsideCity"
    df.loc[ tehran & (df["City"] != "تهران"),"Region"] = "TehranOutOfCity"

    return df

def ltedash_df():

    unit_div = 1000  # GB -> TB

    ltepayload_df, date = load_4Gpayload()
    ltepayload_df = ltepayload_df.rename(columns={"ne_name": "CellName"})

    ltepayload_df = (ltepayload_df.groupby("CellName", as_index=False)["value"].sum())
    ltepayload_df["value_TB"] = (ltepayload_df["value"] / unit_div)
    ltepayload_df = ltepayload_df[["CellName", "value_TB"]]

    lteHW_df = loadallmasterdb()

    FIELDS = ["SiteName","SectorName","CellName","noOfTxAntennas","BBU_productName","BBU_serialNumber","BBU_productRevision","RRU_productName","RRU_serialNumber",
               "RRU_productRevision","City","OSS","Layer","TDD/FDD","DumpLastUpdate"]

    missing = [col for col in FIELDS if col not in lteHW_df.columns]

    if missing:
        raise ValueError(f"Missing MasterDB columns: {missing}")
    lteHW_df = lteHW_df[FIELDS].copy()
    site_type_map = {0: "Macro",1: "Macro",2: "Macro",3: "Macro",4: "Micro",5: "IBS", 6: "SubWAY"}

    digit = pd.to_numeric(lteHW_df["SiteName"].astype(str).str[2],errors="coerce")
    lteHW_df["SiteType"] = (digit.map(site_type_map).fillna("Others"))

    lteHW_df["ProvinceCode"] = ( lteHW_df["SiteName"].astype(str).str[:2].str.upper())
    lteHW_df["City"] = (lteHW_df["City"].fillna("").astype(str).str.strip().str.replace("ي", "ی").str.replace("ك", "ک"))
    lteHW_df = createRegion(lteHW_df)

    # Merge MasterDB and KPI
    lte_df = pd.merge(lteHW_df,ltepayload_df,how="left",on="CellName")
    lte_df["value_TB"] = lte_df["value_TB"].fillna(0)
    e1, e2 = 1, 3

    cells = lte_df.drop_duplicates("CellName")
    site_tb = (cells.groupby("SiteName")["value_TB"].sum())

    lte_df["Site_Traffic_TB"] = (lte_df["SiteName"].map(site_tb).fillna(0))

    # Traffic Range
    lte_df["TrafficRange"] = pd.cut(lte_df["Site_Traffic_TB"],
        bins=[-np.inf, e1, e2, np.inf],
        labels=["P3", "P2", "P1"],
        right=False
    ).astype(str)

    # Date
    lte_df["date"] = date

    print(f"KPI Date: {date}")
    print(f"Total Cells: {lte_df['CellName'].nunique()}")
    print(f"Total Sites: {lte_df['SiteName'].nunique()}")

    return lte_df



def main(mongoDbDataBaseUrl):

    myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
    db = myclient["DashboardHW_Ericsson"]
    lte_df = ltedash_df()
    lte_df.to_csv("D://Backend//ServerDependency//serverTask//lte_final.csv")

    date = lte_df["date"].iloc[0]
    records = (lte_df.astype(object).where(lte_df.notna(), None).to_dict("records"))
    col = db[f"LTEHWData_{date}"]
    col.delete_many({})

    if records:
        col.insert_many(records)

    col.create_index("SiteName")
    col.create_index("CellName")

    myclient.close()

    return lte_df

# --------------------------------------------------
# 7. Run
# --------------------------------------------------

if __name__ == "__main__":

    main("mongodb://localhost:27017/")

    print("Operation completed successfully")

import pandas as pd
import numpy as np
import pymongo
import re
from pathlib import Path


def RetCheckDefinition(dumpDbName, mongoDbDataBaseUrl: str, filepath):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df_Ericsson_UTRANCELL = list(myclient[dumpDbName]['UTRANCELL'].find({}, {'_id': False,
                                                                                 'UtranCellId': True,
                                                                                 'MeContext': True}))
        df_Ericsson_UTRANCELL = pd.DataFrame(
            df_Ericsson_UTRANCELL) if df_Ericsson_UTRANCELL else pd.DataFrame()
        if not df_Ericsson_UTRANCELL.empty:
            df_Ericsson_UTRANCELL[["UtranCellId", "MeContext"]]
        df_Ericsson_UTRANCELL['UtranCellId'] = df_Ericsson_UTRANCELL['UtranCellId'].str.upper(
        )
        df_Ericsson_UTRANCELL['Site'] = "TH" + \
            df_Ericsson_UTRANCELL['UtranCellId'].str.extract(r"(\d{4})")
        df_Ericsson_UTRANCELL.drop(columns={"UtranCellId"}, inplace=True)
        df_Ericsson_UTRANCELL = df_Ericsson_UTRANCELL.drop_duplicates().reset_index(drop=True)
    except pymongo.errors.ConnectionFailure:
        print("Error: Could not connect to MongoDB (UMTS_UTRANCELL)")
    except Exception as e:
        print(f"Error in processing UTRANCELL MO : {str(e)}")

    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        df_retconfig = list(myclient[dumpDbName]['ANTENNANEARUNIT'].find(
            {}, {'_id': False, 'antennaNearUnitId': True, 'serialNumber': True}
        ))
        df_retconfig = pd.DataFrame(
            df_retconfig) if df_retconfig else pd.DataFrame()

        if df_retconfig.empty:
            print("No data found!")
            return df_retconfig

        #
        df_retconfig['antennaNearUnitId'] = df_retconfig['antennaNearUnitId'].str.replace(
            "_", "-", regex=False)
        df_retconfig['antennaNearUnitId'] = df_retconfig['antennaNearUnitId'].str.upper()
        df_retconfig['CELLNAME'] = df_retconfig['antennaNearUnitId'].str.extract(
            r'(TH\d{4}\w)')
        # .str.replace("GL1800UL2100", "GUL18002100", regex=False).str.replace("UL1800", "GUL1800", regex=False).str.replace("9001", "900", regex=False).str.replace("UL1002100", "UL18002100", regex=False).str.replace("UL8002100", "UL18002100", regex=False)
        df_retconfig['TECH'] = df_retconfig['antennaNearUnitId'].str.replace(
            r'(TH\d{4}\w)', '', regex=True).str.replace("-", "", regex=False).str.replace("/", "", regex=False)
        df_retconfig['PORT'] = df_retconfig['antennaNearUnitId'].str.extract(
            r'(P\d{1})')
        df_retconfig = df_retconfig.dropna(subset=['serialNumber'])
        df_retconfig = df_retconfig[['CELLNAME', 'TECH', 'PORT', 'serialNumber',
                                     "antennaNearUnitId"]].drop_duplicates().reset_index(drop=True)
        df_retconfig['serialNumber'] = df_retconfig['serialNumber'].replace(
            ['', ' ', '  ', 'nan', 'NaN', None], pd.NA)
        # df_retconfig=df_retconfig.dropna(subset=['serialNumber'])
        to_remove = ["RESERVE", "RESERVED", "RESERVED1", "SP11", "SP12",
                     "SP21", "SP22", "SP31", "SP32", "SPARE"]

        #  filtering and
        df_retconfig = df_retconfig[~df_retconfig["TECH"].isin(to_remove)]
        df_retconfig["2G"] = np.where(
            df_retconfig["TECH"].str.contains(
                "G") & df_retconfig["TECH"].str.contains("900"), "G900",
            np.where(
                df_retconfig["TECH"].str.contains(
                    "G") & df_retconfig["TECH"].str.contains("1800"), "G1800",
                None
            )
        )

        df_retconfig["3G"] = np.where(
            df_retconfig["TECH"].str.contains(
                "U") & df_retconfig["TECH"].str.contains("900"), "U900",
            np.where(
                df_retconfig["TECH"].str.contains(
                    "U") & df_retconfig["TECH"].str.contains("2100"), "U2100",
                None
            )
        )
        tech = df_retconfig["TECH"]
        df_retconfig["4G"] = np.select(
            [
                tech.str.contains("L") & tech.str.contains(
                    "1800") & tech.str.contains("2100"),
                tech.str.contains("L") & tech.str.contains("1800"),
                tech.str.contains("L") & tech.str.contains("2100"),
                tech.str.contains("L") & tech.str.contains("2600"),
                tech.str.contains("L") & tech.str.contains("2300"),
                tech.str.contains("L") & tech.str.contains("900")
            ],
            ["L18002100", "L1800", "L2100", "L2600", "L2300", "L900"],
            default=None
        )

        def make_technology(row):
            tech = ''
            # 2G
            g = row['2G'] if pd.notna(row['2G']) else ''
            # 3G
            u = row['3G'] if pd.notna(row['3G']) else ''
            # 4G
            l = row['4G'] if pd.notna(row['4G']) else ''

            if g and u and l:
                # exist 3 technology
                tech = g[0] + u[0] + l[0] + l
            elif g and u:
                tech = g[0] + u
            elif g and l:
                tech = g + l
            elif u and l:
                tech = u[0] + l
            elif g:
                tech = g
            elif u:
                tech = u
            elif l:
                tech = l
            else:
                tech = np.nan
            return tech

        df_retconfig['TECHNOLOGY_ret'] = df_retconfig.apply(
            make_technology, axis=1)
        rename_dict = {
            'G1800L1800': 'GL1800',
            'GULL18002100': 'GUL18002100',
            'G1800L18002100': 'GL18002100',
            'G900L900': 'GL900'
        }

        df_retconfig['TECHNOLOGY_ret'] = df_retconfig['TECHNOLOGY_ret'].replace(
            rename_dict)
        df_retconfig = df_retconfig.sort_values(
            by=["CELLNAME", "TECHNOLOGY_ret", "PORT"])
        df_retconfig['PORT'] = df_retconfig['PORT'].astype(str)
        df_retconfig['PORT'] = df_retconfig.groupby(["CELLNAME", "TECHNOLOGY_ret"])[
            'PORT'].transform(lambda x: ','.join(x))
        df_retconfig['Currect_RetConfig'] = df_retconfig.groupby(
            ['CELLNAME'])['TECH'].transform(lambda x: ','.join(set(x)))

        # df_retconfig.to_csv("RETCONFIG.csv", index=False)
    except pymongo.errors.ConnectionFailure:
        print("Error: Could not connect to MongoDB (UMTS_ANTENNANEARUNIT)")
    except Exception as e:
        print(f"Error: {str(e)}")

    try:
        basepath = Path.cwd()
        datapath = basepath / filepath
        if not datapath.exists():
            raise FileNotFoundError("file not found")
        DF_RRU = pd.read_csv(datapath)[["Site", "Shared", "BAND", "SEC", "RRU",
                                        "serialNumber", "noOfTxAntennas"]].drop_duplicates().reset_index(drop=True)
        DF_RRU['CELLNAME'] = "TH" + DF_RRU['SEC'].str.extract(r'(\d{4}\w)')
        DF_RRU["2G"] = np.where(
            DF_RRU["BAND"].str.contains(
                "G") & DF_RRU["BAND"].str.contains("900"), "G900",
            np.where(
                DF_RRU["BAND"].str.contains(
                    "G") & DF_RRU["BAND"].str.contains("1800"), "G1800",
                None
            )
        )

        DF_RRU["3G"] = np.where(
            DF_RRU["BAND"].str.contains(
                "U") & DF_RRU["BAND"].str.contains("900"), "U900",
            np.where(
                DF_RRU["BAND"].str.contains(
                    "U") & DF_RRU["BAND"].str.contains("2100"), "U2100",
                None
            )
        )

        tech = DF_RRU["BAND"]
        DF_RRU["4G"] = np.select(
            [
                tech.str.contains("L") & tech.str.contains(
                    "1800") & tech.str.contains("2100"),
                tech.str.contains("L") & tech.str.contains("1800"),
                tech.str.contains("L") & tech.str.contains("2100"),
                tech.str.contains("L") & tech.str.contains("2600"),
                tech.str.contains("L") & tech.str.contains("2300"),
                tech.str.contains("L") & tech.str.contains("900")
            ],
            ["L18002100", "L1800", "L2100", "L2600", "L2300", "L900"],
            default=None
        )

        DF_RRU['Exist_Technology'] = DF_RRU.apply(make_technology, axis=1)
        DF_RRU['Exist_Technology'] = DF_RRU['Exist_Technology'].replace(
            rename_dict)
        DF_RRU['noOfTxAntennas'] = pd.to_numeric(
            DF_RRU['noOfTxAntennas'], errors='coerce')

        def extract_pattern(tech):
            #  extreact alpha
            letters = list(re.findall(r'[A-Z]', tech))

            # 1800، 2100، 900 extract
            numbers = re.findall(r'\d{3,4}', tech)

            #
            return ",".join(letters + numbers)
        print(DF_RRU)
        DF_RRU['Exist_Technology'] = DF_RRU['Exist_Technology'].fillna('').astype(str)
        DF_RRU['PATTERN'] = DF_RRU['Exist_Technology'].apply(extract_pattern)
        print(DF_RRU)

        # DF_RRU.to_csv("SHARERRU.csv", index=False)
    except Exception as e:
        print(f"Error: {str(e)}")

    try:

        df_retconfig = df_retconfig[['CELLNAME', 'Currect_RetConfig']].drop_duplicates().reset_index(drop=True)
        print(df_retconfig)
        df_share_check = pd.merge(
            DF_RRU, df_retconfig, how="left", on=["CELLNAME"])
        df_share_check['PATTERN'] = df_share_check['PATTERN'].fillna('').astype(str)
        df_share_check['Currect_RetConfig'] = df_share_check['Currect_RetConfig'].fillna(
            '').astype(str)
        df_share_check['PATTERN'] = df_share_check['PATTERN'].fillna('')

        def find_items_dynamic(retconfig, pattern_string):
            items = retconfig.split(',')

            #  "U,L,1800,2100" → ['U','L','1800','2100']
            patterns = pattern_string.split(',')

            result = []
            for item in items:
                ok = True
                for p in patterns:
                    if not re.search(p, item):
                        ok = False
                        break
                if ok:
                    result.append(item)

            return ",".join(result)

        df_share_check['MatchedItems'] = df_share_check.apply(
            lambda row: find_items_dynamic(
                row['Currect_RetConfig'], row['PATTERN']),
            axis=1
        )

        def filter_matched_items(row):
            if row['noOfTxAntennas'] == 4 and row['Exist_Technology'] != 'L2300':
                items = row['MatchedItems'].split(
                    ',') if row['MatchedItems'] else []
                #  endswith P1 or P2
                filtered = [item for item in items if item.endswith(
                    'P1') or item.endswith('P2')]
                return ','.join(filtered)
            else:
                return ''

        df_share_check['MatchedItems2'] = df_share_check.apply(
            filter_matched_items, axis=1)
        df_share_check['MatchedItems2_count'] = df_share_check['MatchedItems2'].apply(
            lambda x: len(x.split(',')) if x else 0)
        df_share_check['TYPE'] = df_share_check['Site'].str[0]
        df_share_check['TYPE'] = np.where(
            df_share_check['Site'].astype(str).str[2].isin(
                ["4", "5", "6", "7", "9"]),
            "Micro",
            "Macro"
        )
        df_share_check = df_share_check[df_share_check['TYPE'] == "Macro"]
        df_share_check['check_RetConfig'] = np.where(
            (~df_share_check['Exist_Technology'].str.contains("900", na=False)) &
            (df_share_check['MatchedItems'] == ""),
            "RETDefiinition_Issue",
            ""
        )
        df_share_check['check_Retport'] = np.where(

            (df_share_check['MatchedItems2_count'] == 1),
            "RETPORT_Issue",
            ""
        )
        df_share_check = df_share_check.drop(columns=[
            "noOfTxAntennas",
            "2G",
            "3G",
            "4G",
            "MatchedItems",
            "MatchedItems2",
            "MatchedItems2_count",
            "TYPE", "PATTERN"
        ]).drop_duplicates().reset_index(drop=True)
        df_share_check['SEC'] = df_share_check['SEC'].str.findall(
            r'TH[A-Z0-9]+')
        df_share_check['BAND'] = df_share_check['BAND'].str.findall(
            r'[A-Z]+\d+')
        df_share_check['BAND'] = df_share_check['BAND'].apply(
            lambda x: ','.join(x) if x else '')
        df_share_check['SEC'] = df_share_check['SEC'].apply(
            lambda x: ','.join(x) if x else '')
        df_share_check = df_share_check.merge(
            df_Ericsson_UTRANCELL, how="left", on=["Site"])

        columns_list = ["MeContext",
                        "Site",
                        "CELLNAME",
                        "SEC",
                        "BAND",
                        "Shared",
                        "RRU",
                        "serialNumber",
                        "Exist_Technology",
                        "Currect_RetConfig",
                        "check_RetConfig",
                        "check_Retport"
                        ]
        df_share_check = df_share_check[columns_list]
        df_share_check = df_share_check.sort_values(
            by=["Site", "CELLNAME"]).rename(columns={"MeContext": "RNC"})
        df_share_check = df_share_check[df_share_check["Site"].str.startswith(
            "TH")]
        return df_share_check

    except Exception as e:
        print(f"Error: {str(e)}")
        raise


if __name__ == "__main__":
    filepath = "D:\Backend\Backend_V1.1\script\maryam\Extract-MISSPOWER-Master_20261123.csv"
    dumpDbName = 'Ericsson_20261122'
    mongoDbDataBaseUrl = 'mongodb://localhost:27017/'
    df = RetCheckDefinition(dumpDbName, mongoDbDataBaseUrl, filepath)
    print(df)
    df.to_csv("D:\Backend\Backend_V1.1\script\maryam\RET_DefinitionCheck.csv", index=False)
    print("Done! data printed succesfully")

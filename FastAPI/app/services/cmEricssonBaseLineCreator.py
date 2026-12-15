from app.utils.workers import offload
from pathlib import Path
import pymongo
import zipfile
import re
import json
import os
import shutil
import datetime
import pandas as pd
serverErrorMsg = 'Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
class BaselineCreatorMongobase:
    def __init__(self, ericssonDBName, myclient, site_name=None):
        self.categories = {
            "4L_All4x4": lambda l18, l21, l26, l23: (l18 and l18[0] > 2 and l26 and l26[0] > 2),
            "4L_OnlyL184x4": lambda l18, l21, l26, l23: (l18 and l18[0] > 2 and l26 and l26[0] > 0),
            "4L_OnlyL264x4": lambda l18, l21, l26, l23: (l18 and l18[0] > 0 and l26 and l26[0] > 2),
            "4L_All2x2": lambda l18, l21, l26, l23: (l18 and l18[0] > 0 and l26 and l26[0] > 0),
            "2L_All2x2": lambda l18, l21, l26, l23: True, }
        self.ericssonDBName = ericssonDBName
        self.myclient = myclient
        self.db = self.myclient[self.ericssonDBName]
        self.commands = []
        self.TDDcommands = []
        self.fdd_cells = []
        self.tdd_cells = []
        self.site_name = site_name
        self.L2100_earfcn = None
        self.load_enodeb_info()
        self.load_cells_fdd()
        self.load_cells_tdd()
        self.load_3L_cell_fdd()
        self.load_externaltdd()
        self.load_externalfdd()
        self.determine_area()

    def parse_config(self, config_str):
        self.config_str = config_str
        if pd.isna(config_str):
            return None
        m = re.match(r'([A-Z]\d+)\((\d+)x(\d+)\)', self.config_str)
        return (m.group(1), (int(m.group(2)), int(m.group(3)))) if m else None

    def process_layer(self, layer):
        self.layer = layer
        if pd.isna(self.layer):
            return None, None, None, None
        configs = [self.parse_config(p.strip()) for p in str(
            self.layer).split(',') if p.strip()]
        l18 = next((v for k, v in configs if k == 'L1800'), None)
        l21 = next((v for k, v in configs if k == 'L2100'), None)
        l26 = next((v for k, v in configs if k == 'L2600'), None)
        l23 = next((v for k, v in configs if k == 'L2300'), None)
        return l18, l21, l26, l23

    def classify_layer(self, layer):
        self.layer = layer
        l18, l21, l26, l23 = self.process_layer(self.layer)
        for cat, cond in self.categories.items():
            if cond(l18, l21, l26, l23):
                return cat
        return "2L_All2x2"

    def build_sitename_regex(self):
        m = re.match(r"([A-Z]{2})(\d{4})", self.site_name)
        if not m:
            raise ValueError("Invalid site format")
        prefix, NBdigit = m.group(1), m.group(2)
        return rf"{prefix}[A-Z0-9]*{NBdigit}"

    def get_site_info(self):
        NBdigit = re.search(r"(\d{4})$", self.site_name).group(1)
        nbid1 = int(f"9{NBdigit}")
        nbid2 = int(f"99{NBdigit}")
        return NBdigit, nbid1, nbid2

    def determine_area(self):
        NBdigit, _, _ = self.get_site_info()
        local_3l_freq = self.L2100_earfcn
        ext_freqs = []
        all_external = self.externalfdd + self.externaltdd
        patterns = [
            f"43211-9{NBdigit}-2",
            f"43211-99{NBdigit}-2",
            f"TH3L{NBdigit}"
        ]
        for ext in all_external:
            ext_cell = ext["extcell"]
            ext_freq = ext["extfreq"]
            for pat in patterns:
                if ext_cell.startswith(pat):
                    ext_freqs.append(ext_freq)
                    break
        if local_3l_freq == "450" or any(f == "450" for f in ext_freqs):
            self.area = "Tehran"
        elif local_3l_freq == "425" or any(f == "425" for f in ext_freqs):
            self.area = "Tehran"
        elif local_3l_freq == "500" or any(f == "500" for f in ext_freqs):
            self.area = "OutofCity"
        else:
            self.area = "noTH3Lfoundsite"
        # print(f"{self.area} (3L freq={local_3l_freq}, ext_freqs={ext_freqs})")
        return self.area

    def load_enodeb_info(self):
        pattern = self.build_sitename_regex()
        collection = self.db["ENODEBFUNCTION"]
        docs = list(
            collection.find(
                {"MeContext": {"$regex": pattern}},
                {"_id": False, "MeContext": True, "eNBId": True}))
        if docs:
            self.enodebs = docs
        else:
            self.enodebs = []

    def load_noOfTxAntennas(self):
        pattern = self.build_sitename_regex()
        collection = self.db["SECTORCARRIER"]
        docs = list(collection.find({"MeContext": {"$regex": pattern}}, {"_id": False, "MO": True, "MeContext": True, "noOfTxAntennas": True,
                                                                         "reservedBy": True}))
        if docs:
            df = pd.DataFrame(docs)
            df['CellName'] = df['reservedBy'].str.extract(
                r"DataEUtranCell[FT]DD=(\w{2}\d\w\d{4}\w\d)")
            df = df[df['CellName'] != '']
            self.noOfTx = df[['CellName', 'noOfTxAntennas']
                             ].drop_duplicates().dropna().to_dict('records')
        else:
            self.noOfTx = []

    def determine_category(self):
        df_fdd = pd.DataFrame(self.fdd_cells)
        df_tdd = pd.DataFrame(self.tdd_cells)
        if not df_fdd.empty:
            df_fdd = df_fdd.rename(columns={"eUtranCellFDDId": "CellName"})
        if not df_tdd.empty:
            df_tdd = df_tdd.rename(columns={"eUtranCellTDDId": "CellName"})
        df = pd.concat([df_fdd, df_tdd], ignore_index=True, sort=False)
        df["Sector"] = (df["CellName"].str[:2] +
                        df["CellName"].str.extract(r"(\d{4}\w)")[0])
        layerTypeMap = {
            '1L': 'L2600',
            '4L': 'L2600',
            '7L': 'L2600',
            '2L': 'L1800',
            '8L': 'L1800',
            '3L': 'L2100',
            '6L': 'L2100',
            '9L': 'L2100',
            '5L': 'L2300'}
        df["Layer"] = (df["CellName"].str.extract(
            r"TH(\dL)")[0].map(layerTypeMap))
        df["layerType"] = (df["Layer"] + "(" + df["noOfTxAntennas"].astype(str) +
                           "x" + df["noOfTxAntennas"].astype(str) + ")")
        df["ExistedLayer"] = (df.groupby("Sector")["layerType"].transform(
            lambda x: ",".join(sorted(x.drop_duplicates()))))
        df["category"] = (
            df["ExistedLayer"].str.strip().map(self.classify_layer))

        self.cell_category = (df[["Sector", "category"]]
                              .drop_duplicates()
                              .set_index("Sector")["category"]
                              .to_dict())

    def load_cells_fdd(self):
        pattern = self.build_sitename_regex()
        cell_docs = list(self.db["EUTRANCELLFDD"].find({"MeContext": {"$regex": pattern}}, {"_id": False, "MO": True, "MeContext": True,
                                                                                            "earfcndl": True, "cellId": True, "eUtranCellFDDId": True, "dlChannelBandwidth": True,
                                                                                            "physicalLayerCellIdGroup": True, "physicalLayerSubCellId": True, "tac": True, }))
        df_cell = pd.DataFrame(cell_docs)
        df_cell = df_cell.rename(
            columns={"dlChannelBandwidth": "channelBandwidth"})

        tx_docs = list(self.db["SECTORCARRIER"].find(
            {"MeContext": {"$regex": pattern}}, {"_id": False, "reservedBy": True, "noOfTxAntennas": True}))
        df_tx = pd.DataFrame(tx_docs)
        if not df_tx.empty:
            df_tx["eUtranCellFDDId"] = df_tx["reservedBy"].str.extract(
                r"DataEUtranCellFDD=(\w+)")
            df_tx = df_tx[["eUtranCellFDDId",
                           "noOfTxAntennas"]].drop_duplicates()
        if not df_cell.empty:
            df = df_cell.merge(df_tx, on="eUtranCellFDDId", how="left")
            df['type'] = "FDD"
            self.fdd_cells = df.to_dict("records")

    def load_cells_tdd(self):
        pattern = self.build_sitename_regex()
        cell_docs = list(self.db["EUTRANCELLTDD"].find({"MeContext": {"$regex": pattern}}, {"_id": False, "eUtranCellTDDId": True,
                                                                                            "cellId": True, "earfcn": True, "MeContext": True, "channelBandwidth": True,
                                                                                            "physicalLayerCellIdGroup": True, "physicalLayerSubCellId": True, "tac": True, }))
        df_cell = pd.DataFrame(cell_docs)
        if not df_cell.empty:
            df_cell.rename(columns={"earfcn": "earfcndl"}, inplace=True)
        tx_docs = list(self.db["SECTORCARRIER"].find({"MeContext": {"$regex": pattern}}, {
                       "_id": False, "reservedBy": True, "noOfTxAntennas": True}))
        df_tx = pd.DataFrame(tx_docs)
        if not df_tx.empty:
            df_tx["eUtranCellTDDId"] = df_tx["reservedBy"].str.extract(
                r"DataEUtranCellTDD=(\w+)")
            df_tx = df_tx[["eUtranCellTDDId",
                           "noOfTxAntennas"]].drop_duplicates()
        if not df_cell.empty:
            df = df_cell.merge(df_tx, on="eUtranCellTDDId", how="left")
            df['type'] = "TDD"
            self.tdd_cells = df.to_dict("records")

            # self.tdd_cells = df[['type',"eUtranCellTDDId","cellId", "earfcndl"]].dropna().to_dict('records')
        else:
            self.tdd_cells = []

    def load_3L_cell_fdd(self):
        self.th3l_freq_by_sector = {}
        freqs = set()
        for cell in self.fdd_cells:
            cell_name = cell["eUtranCellFDDId"]
            if "TH3L" in cell_name:
                freq = cell["earfcndl"]
                sector = cell_name[-2]
                self.th3l_freq_by_sector[sector] = freq
                freqs.add(freq)
        if "500" in freqs:
            self.L2100_earfcn = "500"
        elif "425" in freqs:
            self.L2100_earfcn = "425"
        else:
            self.L2100_earfcn = "450"
        # print(self.th3l_freq_by_sector)

    def load_externaltdd(self):
        pattern = self.build_sitename_regex()
        collection = self.db["EXTERNALEUTRANCELLTDD"]
        docs = list(collection.find({"MeContext": {"$regex": pattern}}, {
                    "_id": 0, "externalEUtranCellTDDId": 1, "eutranFrequencyRef": 1}))
        if docs:
            df = pd.DataFrame(docs)
            df['extfreq'] = df['eutranFrequencyRef'].str.extract(
                r'vsDataEUtranFrequency=(\d+)')[0].astype(int).astype(str)
            df['extcell'] = df['externalEUtranCellTDDId']
            df = df[df["extcell"].str.startswith("TH")]
            df = df[["extcell", "extfreq"]].drop_duplicates()
            self.externaltdd = df.dropna().to_dict('records')

        else:
            self.externaltdd = []

    def load_externalfdd(self):
        pattern = self.build_sitename_regex()
        collection = self.db["EXTERNALEUTRANCELLFDD"]
        docs = list(collection.find({"MeContext": {"$regex": pattern}}, {
                    "_id": 0, "externalEUtranCellFDDId": 1, "eutranFrequencyRef": 1}))
        if docs:
            df = pd.DataFrame(docs)
            df['extfreq'] = df['eutranFrequencyRef'].str.extract( r'vsDataEUtranFrequency=(\d+)')[0].astype(int).astype(str)
            df['extcell'] = df['externalEUtranCellFDDId']
            df = df[df["extcell"].str.startswith("TH")]
            df = df[["extcell", "extfreq"]].drop_duplicates()
            self.externalfdd = df.dropna().to_dict('records')
            #print(self.externalfdd)
        else:
            self.externalfdd = []

    def generate_cvmbefore(self):
        self.commands.append("$date = `date +%d%m%y`")
        self.commands.append("$time = `date +%H%M%S`")
        self.commands.append("cvms before_BL_1_$date_$time")

    def generate_cvmafter(self):
        self.commands.append("$date = `date +%d%m%y`")
        self.commands.append("$time = `date +%H%M%S`")
        self.commands.append("cvms After_BL_1_$date_$time")

    def generate_common(self):
        self.commands.append(
            "//////////////////////////////////////common//////////////////////////////////////")
        with open("DependencyFiles\EricssonPSBaseline\common_v9D.mos", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)
        # Check maximum Tx antennas for TDD cells
        if self.tdd_cells:
            max_tx = max(int(cell.get("noOfTxAntennas", 0)) for cell in self.tdd_cells)

            if max_tx == 8:
                self.commands.append("set CXC4011840 FeatureState 1")

    def generate_correction(self):
        self.commands.append(
            "//////////////////////////////////////correction//////////////////////////////////////")
        with open("DependencyFiles\EricssonPSBaseline\correction_v10C.mos", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)
            # total_cells = len(self.fdd_cells) + len(self.tdd_cells)
            # if total_cells > 22:
            #     self.commands.append(
            #         "setm EUtranCell.DD noOfPucchCqiUsers 120 noOfPucchSrUsers 120")
            # else:
            #     self.commands.append("setm EUtranCellTDD noOfPucchCqiUsers 220 noOfPucchSrUsers 220")
            #     self.commands.append( "setm EUtranCellFDD noOfPucchCqiUsers 320 noOfPucchSrUsers 320")

    def generate_G_U_Relation_v2(self):
        self.commands.append(
            "//////////////////////////////////////_G_U_Relation_v2A//////////////////////////////////////")

        # 2. make UtraNetwork & UtranFrequency
        self.commands.append("cr ENodeBFunction=1,UtraNetwork=1")
        utran_freqs = [3021, 3046, 10838, 10813]
        for freq in utran_freqs:
            self.commands.append(
                f"cr ENodeBFunction=1,UtraNetwork=1,UtranFrequency={freq}")
            self.commands.append(
                f"set ENodeBFunction=1,UtraNetwork=1,UtranFrequency={freq} userlabel W_{freq}")

        # 3. make UtranFreqRelation for all cell for all fdd freq
        for cell in self.fdd_cells:
            cell_name = cell["eUtranCellFDDId"]
            for freq in utran_freqs:
                self.commands.append(
                    f"cr ENodeBFunction=1,EUtranCellFDD={cell_name},UtranFreqRelation={freq}")
                self.commands.append(
                    f"ENodeBFunction=1,UtraNetwork=1,UtranFrequency={freq}")
                if freq in [10813, 10838]:
                    meas_qty = 4
                else:
                    meas_qty = 3
                self.commands.append(f"  {meas_qty}")

        # for TDD
        for cell in self.tdd_cells:
            cell_name = cell["eUtranCellTDDId"]
            for freq in utran_freqs:
                self.commands.append(
                    f"cr ENodeBFunction=1,EUtranCellTDD={cell_name},UtranFreqRelation={freq}")
                self.commands.append(
                    f"ENodeBFunction=1,UtraNetwork=1,UtranFrequency={freq}")
                if freq in [10813, 10838]:
                    meas_qty = 4
                else:
                    meas_qty = 3
                self.commands.append(f"  {meas_qty}")

        # 4. L2100_earfcn  FOR UtranFreqRelation
        self.commands.append("lset ,UtranFreqRelation anrMeasOn true")
        self.commands.append("lset ,UtranFreqRelation qRxLevMin -115")
        self.commands.append("lset ,UtranFreqRelation qQualMin -18")
        self.commands.append("lset ,UtranFreqRelation mobilityAction 2")
        self.commands.append("lset ,UtranFreqRelation mobilityActionCsfb 1")
        self.commands.append("lset ,UtranFreqRelation threshXHigh 6")
        self.commands.append("lset ,UtranFreqRelation threshXLow 8")
        self.commands.append("lset ,UtranFreqRelation pmaxUtra 24")

        # 5. L2100_earfcn Priority FOR EACH FREQ
        # FOR 10813
        self.commands.append(
            "set ,UtranFreqRelation=10813 altCsfbTargetPrio 0")
        self.commands.append(
            "set ,UtranFreqRelation=10813 altCsfbTargetPrioEc 0")
        self.commands.append(
            "lset ,UtranFreqRelation=10813 cellReselectionPriority 4")
        self.commands.append(
            "lset ,UtranFreqRelation=10813 connectedModeMobilityPrio 4")
        self.commands.append("lset ,UtranFreqRelation=10813 csFallbackPrio 4")
        self.commands.append(
            "lset ,UtranFreqRelation=10813 csFallbackPrioEC 4")
        self.commands.append("lset ,UtranFreqRelation=10813 voicePrio 4")

        # FOR 10838
        self.commands.append(
            "set ,UtranFreqRelation=10838 altCsfbTargetPrio 0")
        self.commands.append(
            "set ,UtranFreqRelation=10838 altCsfbTargetPrioEc 0")
        self.commands.append(
            "lset ,UtranFreqRelation=10838 cellReselectionPriority 4")
        self.commands.append(
            "lset ,UtranFreqRelation=10838 connectedModeMobilityPrio 4")
        self.commands.append("lset ,UtranFreqRelation=10838 csFallbackPrio 4")
        self.commands.append(
            "lset ,UtranFreqRelation=10838 csFallbackPrioEC 4")
        self.commands.append("lset ,UtranFreqRelation=10838 voicePrio 4")

        # FOR 3021
        self.commands.append("set ,UtranFreqRelation=3021 altCsfbTargetPrio 0")
        self.commands.append(
            "set ,UtranFreqRelation=3021 altCsfbTargetPrioEc 0")
        self.commands.append(
            "lset ,UtranFreqRelation=3021 cellReselectionPriority 3")
        self.commands.append(
            "lset ,UtranFreqRelation=3021 connectedModeMobilityPrio 3")
        self.commands.append("lset ,UtranFreqRelation=3021 csFallbackPrio 3")
        self.commands.append("lset ,UtranFreqRelation=3021 csFallbackPrioEC 3")
        self.commands.append("lset ,UtranFreqRelation=3021 voicePrio 3")

        # FOR 3046
        self.commands.append("set ,UtranFreqRelation=3046 altCsfbTargetPrio 0")
        self.commands.append(
            "set ,UtranFreqRelation=3046 altCsfbTargetPrioEc 0")
        self.commands.append(
            "lset ,UtranFreqRelation=3046 cellReselectionPriority 3")
        self.commands.append(
            "lset ,UtranFreqRelation=3046 connectedModeMobilityPrio 3")
        self.commands.append("lset ,UtranFreqRelation=3046 csFallbackPrio 3")
        self.commands.append("lset ,UtranFreqRelation=3046 csFallbackPrioEC 3")
        self.commands.append("lset ,UtranFreqRelation=3046 voicePrio 3")

        # 6. Priority GERAN  GeranCellRelation

        self.commands.append("### GeranCellRelation###")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionGeran=1 anrGeranRacMeasOn false")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionGeran=1 anrStateGsm 0")
        self.commands.append(
            "set EUtranCellFDD=TH.L.*,GeranFreqGroupRelation=.* anrMeasOn false")

        #  rdel pirior  GERAN
        self.commands.append("rdel ^GeranCellRelation")
        self.commands.append("rdel ^ExternalGeranCell")
        self.commands.append("rdel ^GeranFrequency")
        self.commands.append("rdel ^GeranFreqGroup")
        self.commands.append("rdel ^GeranFreqGroupRelation")
        # MAKE GeraNetwork
        self.commands.append("cr ENodeBFunction=1,GeraNetwork=1")

        # MAKE GeranFreqGroup
        self.commands.append(
            "crn ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=900F")
        self.commands.append("frequencyGroupId 1")
        self.commands.append("userLabel G_900F")
        self.commands.append("end")

        self.commands.append(
            "crn ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=1800F")
        self.commands.append("frequencyGroupId 4")
        self.commands.append("userLabel G_1800F")
        self.commands.append("end")

        #  craet ARFCN  based on  earfcndl TH3L
        if self.L2100_earfcn == "450" or self.L2100_earfcn == "425":  # change this code based on arineh req
            gsm900_range = range(86, 105)  # 86-104
            gsm1800_range = range(537, 555)  # 537- 554 (Tehran)
        else:
            gsm900_range = range(86, 105)
            gsm1800_range = range(512, 538)  # 512-537 (outofcity)

        # MAKE GeranFrequency FOR  900
        for arfcn in gsm900_range:
            self.commands.append(
                f"crn ENodeBFunction=1,GeraNetwork=1,GeranFrequency=900F_{arfcn}")
            self.commands.append(f"arfcnValueGeranDl {arfcn}")
            self.commands.append("bandIndicator 0")
            self.commands.append(
                "geranFreqGroupRef ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=900F")
            self.commands.append("userLabel")
            self.commands.append("end")

        # MAKE GeranFrequency  FOR 1800
        for arfcn in gsm1800_range:
            self.commands.append(
                f"crn ENodeBFunction=1,GeraNetwork=1,GeranFrequency=1800F_{arfcn}")
            self.commands.append(f"arfcnValueGeranDl {arfcn}")
            self.commands.append("bandIndicator 0")
            self.commands.append(
                "geranFreqGroupRef ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=1800F")
            self.commands.append("userLabel")
            self.commands.append("end")

        # 7. MAKE GeranFreqGroupRelation FOR EACH FDD و TDD
        for cellfdd in self.fdd_cells:
            cell = cellfdd["eUtranCellFDDId"]
            self.commands.append(
                f"cr ENodeBFunction=1,EUtranCellFDD={cell},GeranFreqGroupRelation=900F")
            self.commands.append(
                "ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=900F")
            self.commands.append("1")  # measReportQuantity
            self.commands.append(
                f"cr ENodeBFunction=1,EUtranCellFDD={cell},GeranFreqGroupRelation=1800F")
            self.commands.append(
                "ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=1800F")
            self.commands.append("1")

        for celltdd in self.tdd_cells:
            cell = celltdd["eUtranCellTDDId"]

            self.commands.append(
                f"cr ENodeBFunction=1,EUtranCellTDD={cell},GeranFreqGroupRelation=900F")
            self.commands.append(
                "ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=900F")
            self.commands.append("1")

            self.commands.append(
                f"cr ENodeBFunction=1,EUtranCellTDD={cell},GeranFreqGroupRelation=1800F")
            self.commands.append(
                "ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup=1800F")
            self.commands.append("1")

        # 8.GeranFreqGroupRelation
        self.commands.append("lset ,GeranFreqGroupRelation anrMeasOn true")
        self.commands.append("lset ,GeranFreqGroupRelation mobilityAction 0")
        self.commands.append(
            "lset ,GeranFreqGroupRelation mobilityActioncsfb 1")
        self.commands.append("lset ,GeranFreqGroupRelation threshXHigh 4")
        self.commands.append("lset ,GeranFreqGroupRelation threshXLow 4")
        self.commands.append("lset ,GeranFreqGroupRelation pMaxGeran 1000")
        self.commands.append("lset ,GeranFreqGroupRelation voicePrio 1")
        self.commands.append(
            "lset ,GeranFreqGroupRelation cellReselectionPriority 1")
        self.commands.append(
            "lset ,GeranFreqGroupRelation connectedModeMobilityPrio 1")
        self.commands.append("lset ,GeranFreqGroupRelation csFallbackPrio 1")
        self.commands.append("lset ,GeranFreqGroupRelation csFallbackPrioEc 1")
        self.commands.append("lset ,GeranFreqGroupRelation qRxLevMin -101")
        self.commands.append(
            "lset ,GeranFreqGroupRelation b2Thr1RsrpGeranFreqOffset 0")

        # 9.   ANR
        self.commands.append(
            "set AnrFunction=1,AnrFunctionGeran=1 anrGeranRacMeasOn true")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionGeran=1 anrStateGsm 1")

        return self.commands
    def generate_external_relations_basedmecontex(self):
        self.commands.append("///PART2 )///")

        mecontexts = sorted({enb["MeContext"] for enb in self.enodebs})

        if len(mecontexts) != 2:
            self.commands.append(f"//External relation skipped: found {len(mecontexts)} MeContext(s)//")
            return

        all_cells = self.fdd_cells + self.tdd_cells
        cells_by_mc = {
            mc: [c for c in all_cells if c.get("MeContext") == mc]
            for mc in mecontexts
        }

        mc_a, mc_b = mecontexts

        for own_mc, other_mc in [(mc_a, mc_b), (mc_b, mc_a)]:
            own_cells = cells_by_mc[own_mc]
            other_cells = cells_by_mc[other_mc]

            for cell in own_cells:
                is_fdd = cell["type"] == "FDD"
                own_name = cell["eUtranCellFDDId"] if is_fdd else cell["eUtranCellTDDId"]
                own_mo_type = "EUtranCellFDD" if is_fdd else "EUtranCellTDD"

                for other in other_cells:
                    other_is_fdd = other["type"] == "FDD"
                    other_name = other["eUtranCellFDDId"] if other_is_fdd else other["eUtranCellTDDId"]
                    other_freq = other["earfcndl"]
                    other_mecontex = other["MeContext"]
                    ext_mo_type = "ExternalEUtranCellFDD" if other_is_fdd else "ExternalEUtranCellTDD"

                    self.commands.append(
                        f"cr {own_mo_type}={own_name},"
                        f"EUtranFreqRelation={other_freq},"
                        f"EutranCellRelation={other_name}"
                    )
                    self.commands.append(f"ENodeBFunction=1,EUtraNetwork=1,ExternalENodeBFunction={other_mecontex},{ext_mo_type}={other_name}")

        self.commands.append("///PART2 End///")
    def generate_relation_v4(self):
        self.commands.append(
            "//////////////////////////////////////relation_v4//////////////////////////////////////")
        # freq_vars = {}
        # self.commands=[]
        # FDD
        # "TH1L_F1": 3300,
        # "TH1L_F2": 3102,
        # "TH2L_F1": 1500,
        # "TH2L_F2": 1329,
        # "TH3L_F1": 450,
        # # TDD
        # "TH5L_F1": 38750,
        # "TH5L_F2": 38950,
        # "TH5L_F3": 39525,
        # # extra
        # "TH5L_F4": 38752,
        # "TH3L_F2": 500,

        freq_vars = {
            # FDD
            "TH1L_F1": "3300",
            "TH1L_F2": "3102",
            "TH2L_F1": "1500",
            "TH2L_F2": "1329",
            "TH3L_F1": "450",
            # TDD
            "TH5L_F1": "38750",
            "TH5L_F2": "38950",
            "TH5L_F3": "39525",
            # extra
            "TH5L_F4": "38752",
            "TH3L_F2": "500",
            "TH3L_F3": "425"}

        fdd_patterns = {
            "TH1L_F1": r"^TH1L.*1$",
            "TH1L_F2": r"^TH1L.*2$",
            "TH2L_F1": r"^TH2L.*1$",
            "TH2L_F2": r"^TH2L.*2$",
            "TH3L_F1": r"^TH3L.*1$",
            # "TH3L_F2": r"^TH3L.*1$",
            # "TH3L_F3": r"^TH3L.*1$",
        }

        for var_name, pattern in fdd_patterns.items():
            for cell in self.fdd_cells:
                cellname = cell["eUtranCellFDDId"]
                freq = cell["earfcndl"]
                if re.match(pattern, cellname):
                    freq_vars[var_name] = freq
                    break

        tdd_patterns = {
            "TH5L_F1": r"^TH5L.*1$",
            "TH5L_F2": r"^TH5L.*2$",
            "TH5L_F3": r"^TH5L.*3$",
            # "TH5L_F4": r"^TH5L.*1$",
        }
        for var_name, pattern in tdd_patterns.items():
            for cell in self.tdd_cells:
                cellname = cell["eUtranCellTDDId"]
                freq = cell["earfcndl"]

                if re.match(pattern, cellname):
                    freq_vars[var_name] = freq
                    break

        # for var_name, value in freq_vars.items():
        #     self.commands.append(f"${var_name} = {value}")
        # CREAT BASEC COMMAND
        self.commands.append("set Lm=1,FeatureState=CXC4011983 featurestate 0")
        self.commands.append("set AnrFunction=1,AnrFunctionEUtran=1 anrInterFreqState 0")
        self.commands.append( "set AnrFunction=1,AnrFunctionEUtran=1  anrIntraFreqState 0")
        self.commands.append("set CXC4010620 FeatureState 0")
        self.commands.append("set CXC4011443 FeatureState 0")
        self.commands.append("//")

        # 4. make EUtranFrequency  for each freq
        self.commands.append("//Frequency Relations")
        self.commands.append("cr ENodeBFunction=1,EUtraNetwork=1")
        for freq in set(freq_vars.values()):
            self.commands.append(f"cr ENodeBFunction=1,EUtraNetwork=1,EUtranFrequency={freq}")
            self.commands.append(str(freq))
        self.commands.append("")

        # 5. make EUtranFreqRelation for each  FDD
        # self.commands.append("mr FDDcellgroup")
        # self.commands.append("ma FDDcellgroup ENodeBFunction=1,EUtranCellFDD=")
        for cell in self.fdd_cells:
            cellname = cell["eUtranCellFDDId"]
            for freq in set(freq_vars.values()):
                self.commands.append(f"cr ENodeBFunction=1,EUtranCellFDD={cellname},EUtranFreqRelation={freq}")
                self.commands.append(f"ENodeBFunction=1,EUtraNetwork=1,EUtranFrequency={freq}")
                self.commands.append("6")
        self.commands.append("")

        # 6. make EUtranFreqRelation  for each TDD
        # self.commands.append("mr TDDcellgroup")
        # self.commands.append("ma TDDcellgroup ENodeBFunction=1,EUtranCellTDD=")
        for cell in self.tdd_cells:
            cellname = cell["eUtranCellTDDId"]
            for freq in set(freq_vars.values()):
                self.commands.append(
                    f"cr ENodeBFunction=1,EUtranCellTDD={cellname},EUtranFreqRelation={freq}")
                self.commands.append(
                    f"ENodeBFunction=1,EUtraNetwork=1,EUtranFrequency={freq}")
                self.commands.append("6")
        self.commands.append("")

        # 7.  eNBId NBdigit NBID
        NBdigit, nbid1, nbid2 = self.get_site_info()
        self.commands.append(f"rdel ,EUtranCellRelation=TH.L{NBdigit}")
        self.commands.append(f"rdel ,EUtranCellRelation=43211-{nbid1}-")
        self.commands.append(f"rdel ,EUtranCellRelation=43211-{nbid2}-")
        self.commands.append(
            f"bl ExternalENodeBFunction=43211-{nbid1},TermPointToENB=")
        self.commands.append(
            f"bl ExternalENodeBFunction=43211-{nbid2},TermPointToENB=")

        self.commands.append(
            "//////////////////////////////////////External_Relation_v4//////////////////////////////////////")
        if not self.enodebs:
            print("No enodeb found for external relation")
            return self.commands
        for enb in self.enodebs:
            mecontext = enb["MeContext"]
            ext_enb = mecontext

            for cell in self.fdd_cells + self.tdd_cells:
                if cell.get("MeContext") != mecontext:
                    continue

                is_fdd = cell["type"] == "FDD"
                cell_name = cell["eUtranCellFDDId"] if is_fdd else cell["eUtranCellTDDId"]
                freq = cell["earfcndl"]
                ext_cell_type = "ExternalEutranCellFDD" if is_fdd else "ExternalEutranCellTDD"

                local_cell_id = cell.get("cellId")
                pci_group = cell.get("physicalLayerCellIdGroup")
                pci_sub = cell.get("physicalLayerSubCellId")
                tac = cell.get("tac")

                self.commands.append(
                    f"crn ENodeBFunction=1,EUtraNetwork=1,ExternalENodeBFunction={ext_enb},"f"{ext_cell_type}={cell_name}")
                self.commands.append(
                    f"eutranFrequencyRef ENodeBFunction=1,EUtraNetwork=1,EUtranFrequency={freq}")
                self.commands.append(f"localCellId {local_cell_id}")
                self.commands.append(f"physicalLayerCellIdGroup {pci_group}")
                self.commands.append(f"physicalLayerSubCellId {pci_sub}")
                self.commands.append(f"tac {tac}")
                self.commands.append("end")

        for enb in self.enodebs:
            enbid = int(enb["eNBId"])
            mecontext = enb["MeContext"]
            prefix = mecontext[:5]

            if enbid == nbid1 and prefix == "THCDL":
                self.commands.append(
                    f"rset ExternalENodeBFunction=43211-{nbid2} "f"externalENodeBFunctionId THCML{NBdigit}")
                self.commands.append(
                    f"rset TermPointToENB=43211-{nbid2} "f"TermPointToENBId THCML{NBdigit}")
            elif enbid == nbid1 and prefix == "THCML":
                self.commands.append(
                    f"rset ExternalENodeBFunction=43211-{nbid2} "f"externalENodeBFunctionId THCDL{NBdigit}")
                self.commands.append(
                    f"rset TermPointToENB=43211-{nbid2} "f"TermPointToENBId THCDL{NBdigit}")
            elif enbid == nbid2 and prefix == "THCML":
                self.commands.append(
                    f"rset ExternalENodeBFunction=43211-{nbid1} "f"externalENodeBFunctionId THCDL{NBdigit}")
                self.commands.append(
                    f"rset TermPointToENB=43211-{nbid1} "f"TermPointToENBId THCDL{NBdigit}")
            elif enbid == nbid2 and prefix == "THCDL":
                self.commands.append(
                    f"rset ExternalENodeBFunction=43211-{nbid1} "f"externalENodeBFunctionId THCML{NBdigit}")
                self.commands.append(
                    f"rset TermPointToENB=43211-{nbid1} "f"TermPointToENBId THCML{NBdigit}")

        # FDD - layer 1
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-1$ ExternalEutranCellFDDID TH1L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-1$ ExternalEutranCellFDDID TH1L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-2$ ExternalEutranCellFDDID TH1L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-2$ ExternalEutranCellFDDID TH1L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-3$ ExternalEutranCellFDDID TH1L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-3$ ExternalEutranCellFDDID TH1L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-4$ ExternalEutranCellFDDID TH1L{NBdigit}D1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-4$ ExternalEutranCellFDDID TH1L{NBdigit}D1")

        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-11$ ExternalEutranCellFDDID TH2L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-11$ ExternalEutranCellFDDID TH2L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-12$ ExternalEutranCellFDDID TH2L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-12$ ExternalEutranCellFDDID TH2L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-13$ ExternalEutranCellFDDID TH2L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-13$ ExternalEutranCellFDDID TH2L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-14$ ExternalEutranCellFDDID TH2L{NBdigit}D1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-14$ ExternalEutranCellFDDID TH2L{NBdigit}D1")

        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-21$ ExternalEutranCellFDDID TH3L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-21$ ExternalEutranCellFDDID TH3L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-22$ ExternalEutranCellFDDID TH3L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-22$ ExternalEutranCellFDDID TH3L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-23$ ExternalEutranCellFDDID TH3L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-23$ ExternalEutranCellFDDID TH3L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-24$ ExternalEutranCellFDDID TH3L{NBdigit}D1")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-24$ ExternalEutranCellFDDID TH3L{NBdigit}D1")

        # TDD - layer 1
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-41$ ExternalEutranCellTDDID TH5L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-41$ ExternalEutranCellTDDID TH5L{NBdigit}A1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-42$ ExternalEutranCellTDDID TH5L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-42$ ExternalEutranCellTDDID TH5L{NBdigit}B1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-43$ ExternalEutranCellTDDID TH5L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-43$ ExternalEutranCellTDDID TH5L{NBdigit}C1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-44$ ExternalEutranCellTDDID TH5L{NBdigit}D1")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-44$ ExternalEutranCellTDDID TH5L{NBdigit}D1")

        # FDD - layer 2
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-51$ ExternalEutranCellFDDID TH1L{NBdigit}A2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-51$ ExternalEutranCellFDDID TH1L{NBdigit}A2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-52$ ExternalEutranCellFDDID TH1L{NBdigit}B2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-52$ ExternalEutranCellFDDID TH1L{NBdigit}B2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-53$ ExternalEutranCellFDDID TH1L{NBdigit}C2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-53$ ExternalEutranCellFDDID TH1L{NBdigit}C2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-54$ ExternalEutranCellFDDID TH1L{NBdigit}D2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-54$ ExternalEutranCellFDDID TH1L{NBdigit}D2")

        # TDD - layer 2
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-91$ ExternalEutranCellTDDID TH5L{NBdigit}A2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-91$ ExternalEutranCellTDDID TH5L{NBdigit}A2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-92$ ExternalEutranCellTDDID TH5L{NBdigit}B2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-92$ ExternalEutranCellTDDID TH5L{NBdigit}B2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-93$ ExternalEutranCellTDDID TH5L{NBdigit}C2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-93$ ExternalEutranCellTDDID TH5L{NBdigit}C2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-94$ ExternalEutranCellTDDID TH5L{NBdigit}D2")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-94$ ExternalEutranCellTDDID TH5L{NBdigit}D2")

        # TDD - layer 3
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-141$ ExternalEutranCellTDDID TH5L{NBdigit}A3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-141$ ExternalEutranCellTDDID TH5L{NBdigit}A3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-142$ ExternalEutranCellTDDID TH5L{NBdigit}B3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-142$ ExternalEutranCellTDDID TH5L{NBdigit}B3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-143$ ExternalEutranCellTDDID TH5L{NBdigit}C3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-143$ ExternalEutranCellTDDID TH5L{NBdigit}C3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid2}-144$ ExternalEutranCellTDDID TH5L{NBdigit}D3")
        self.commands.append(
            f"rset ExternalEutranCellTDD=43211-{nbid1}-144$ ExternalEutranCellTDDID TH5L{NBdigit}D3")

        # FDD - layer 2
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-61$ ExternalEutranCellFDDID TH2L{NBdigit}A2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-61$ ExternalEutranCellFDDID TH2L{NBdigit}A2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-62$ ExternalEutranCellFDDID TH2L{NBdigit}B2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-62$ ExternalEutranCellFDDID TH2L{NBdigit}B2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-63$ ExternalEutranCellFDDID TH2L{NBdigit}C2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-63$ ExternalEutranCellFDDID TH2L{NBdigit}C2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid2}-64$ ExternalEutranCellFDDID TH2L{NBdigit}D2")
        self.commands.append(
            f"rset ExternalEutranCellFDD=43211-{nbid1}-64$ ExternalEutranCellFDDID TH2L{NBdigit}D2")

###########

        self.commands.append(
            f"ldeb ExternalENodeBFunction=43211-{nbid1},TermPointToENB=")
        self.commands.append(
            f"ldeb ExternalENodeBFunction=43211-{nbid2},TermPointToENB=")
        self.commands.append(f"ldeb TermPointToENB=THC")
        self.commands.append(f"ldeb ExternalENodeBFunction=THC")
##########  inja
        self.commands.append(f"///External, THCML- THCDL///")


        self.commands.append(f"///PART1///")
        all_cells = self.fdd_cells + self.tdd_cells
        # -------- FDD side --------
        for cell in self.fdd_cells:
            for target in all_cells:
                if cell == target:
                    continue
                if target["type"] == "FDD":
                    target_name = target["eUtranCellFDDId"]
                    target_freq = target["earfcndl"]
                    self.commands.append(f"cr EUtranCellFDD={cell['eUtranCellFDDId']},"f"EUtranFreqRelation={target_freq},"f"EutranCellRelation={target_name}")
                    self.commands.append(f"EUtranCellFDD={target_name}")
                else:
                    target_name = target["eUtranCellTDDId"]
                    target_freq = target["earfcndl"]
                    self.commands.append(f"cr EUtranCellFDD={cell['eUtranCellFDDId']},"
                                         f"EUtranFreqRelation={target_freq},"f"EutranCellRelation={target_name}")
                    self.commands.append(f"EUtranCellTDD={target_name}")

        # -------- TDD side --------
        for cell in self.tdd_cells:
            for target in all_cells:
                if target["type"] == "TDD":
                    target_name = target["eUtranCellTDDId"]
                    target_freq = target["earfcndl"]
                    self.commands.append(f"cr EUtranCellTDD={cell['eUtranCellTDDId']}," f"EUtranFreqRelation={target_freq}," f"EutranCellRelation={target_name}")
                    self.commands.append(f"EUtranCellTDD={target_name}")

                else:
                    target_name = target["eUtranCellFDDId"]
                    target_freq = target["earfcndl"]

                    self.commands.append(f"cr EUtranCellTDD={cell['eUtranCellTDDId']},"
                        f"EUtranFreqRelation={target_freq},"
                        f"EutranCellRelation={target_name}")
                    self.commands.append(f"EUtranCellFDD={target_name}")

##########
        self.generate_external_relations_basedmecontex()
        # self.commands.append(f"///PART2///")

        # internal_cells = self.fdd_cells + self.tdd_cells

        # # ---------- External FDD ----------
        # for ext in self.externaltdd:
        #     print("ext")
        #     print(ext)
        #     ext_name = ext["extcell"]
        #     ext_freq = ext["extfreq"]

        #     for cell in internal_cells:
        #         print("cell")
        #         print(cell)

        #         if cell["type"] == "FDD":
        #             self.commands.append(f"cr EUtranCellFDD={cell['eUtranCellFDDId']},"f"EUtranFreqRelation={ext_freq},"f"EutranCellRelation={ext_name}")
        #             self.commands.append(f"ExternalEUtranCellTDD={ext_name}")

        #         else:
        #             self.commands.append( f"cr EUtranCellTDD={cell['eUtranCellTDDId']},"
        #                 f"EUtranFreqRelation={ext_freq},"
        #                 f"EutranCellRelation={ext_name}"
        #             )
        #             self.commands.append(f"ExternalEUtranCellTDD={ext_name}")

        # # ---------- External fDD ----------
        # for ext in self.externalfdd:
        #     ext_name = ext["extcell"]
        #     ext_freq = ext["extfreq"]

        #     for cell in internal_cells:
        #         if cell["type"] == "FDD":
        #             self.commands.append(f"cr EUtranCellFDD={cell['eUtranCellFDDId']},"
        #                 f"EUtranFreqRelation={ext_freq},"
        #                 f"EutranCellRelation={ext_name}")
        #             self.commands.append(f"ExternalEUtranCellFDD={ext_name}")

        #         else:
        #             self.commands.append(f"cr EUtranCellTDD={cell['eUtranCellTDDId']},"f"EUtranFreqRelation={ext_freq},"f"EutranCellRelation={ext_name}")
        #             self.commands.append(f"ExternalEUtranCellFDD={ext_name}")
        self.commands.append("//External, THCML- THCDL end//")
##########
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-1$ EutranCellRelationID TH1L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-1$ EutranCellRelationID TH1L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-2$ EutranCellRelationID TH1L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-2$ EutranCellRelationID TH1L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-3$ EutranCellRelationID TH1L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-3$ EutranCellRelationID TH1L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-4$ EutranCellRelationID TH1L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-4$ EutranCellRelationID TH1L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-11$ EutranCellRelationID TH2L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-11$ EutranCellRelationID TH2L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-12$ EutranCellRelationID TH2L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-12$ EutranCellRelationID TH2L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-13$ EutranCellRelationID TH2L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-13$ EutranCellRelationID TH2L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-14$ EutranCellRelationID TH2L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-14$ EutranCellRelationID TH2L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-21$ EutranCellRelationID TH3L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-21$ EutranCellRelationID TH3L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-22$ EutranCellRelationID TH3L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-22$ EutranCellRelationID TH3L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-23$ EutranCellRelationID TH3L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-23$ EutranCellRelationID TH3L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-24$ EutranCellRelationID TH3L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-24$ EutranCellRelationID TH3L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-41$ EutranCellRelationID TH5L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-41$ EutranCellRelationID TH5L{NBdigit}A1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-42$ EutranCellRelationID TH5L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-42$ EutranCellRelationID TH5L{NBdigit}B1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-43$ EutranCellRelationID TH5L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-43$ EutranCellRelationID TH5L{NBdigit}C1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-44$ EutranCellRelationID TH5L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-44$ EutranCellRelationID TH5L{NBdigit}D1")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-51$ EutranCellRelationID TH1L{NBdigit}A2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-51$ EutranCellRelationID TH1L{NBdigit}A2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-52$ EutranCellRelationID TH1L{NBdigit}B2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-52$ EutranCellRelationID TH1L{NBdigit}B2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-53$ EutranCellRelationID TH1L{NBdigit}C2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-53$ EutranCellRelationID TH1L{NBdigit}C2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-54$ EutranCellRelationID TH1L{NBdigit}D2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-54$ EutranCellRelationID TH1L{NBdigit}D2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-91$ EutranCellRelationID TH5L{NBdigit}A2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-91$ EutranCellRelationID TH5L{NBdigit}A2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-92$ EutranCellRelationID TH5L{NBdigit}B2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-92$ EutranCellRelationID TH5L{NBdigit}B2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-93$ EutranCellRelationID TH5L{NBdigit}C2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-93$ EutranCellRelationID TH5L{NBdigit}C2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-94$ EutranCellRelationID TH5L{NBdigit}D2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-94$ EutranCellRelationID TH5L{NBdigit}D2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-141$ EutranCellRelationID TH5L{NBdigit}A3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-141$ EutranCellRelationID TH5L{NBdigit}A3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-142$ EutranCellRelationID TH5L{NBdigit}B3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-142$ EutranCellRelationID TH5L{NBdigit}B3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-143$ EutranCellRelationID TH5L{NBdigit}C3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-143$ EutranCellRelationID TH5L{NBdigit}C3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-144$ EutranCellRelationID TH5L{NBdigit}D3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-144$ EutranCellRelationID TH5L{NBdigit}D3")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-61$ EutranCellRelationID TH2L{NBdigit}A2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-61$ EutranCellRelationID TH2L{NBdigit}A2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-62$ EutranCellRelationID TH2L{NBdigit}B2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-62$ EutranCellRelationID TH2L{NBdigit}B2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-63$ EutranCellRelationID TH2L{NBdigit}C2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-63$ EutranCellRelationID TH2L{NBdigit}C2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid2}-64$ EutranCellRelationID TH2L{NBdigit}D2")
        self.commands.append(
            f"rset EutranCellRelation=43211-{nbid1}-64$ EutranCellRelationID TH2L{NBdigit}D2")

        self.commands.append(
            f"set EUtranCellRelation=.*{NBdigit} sCellCandidate 1")
        self.commands.append(
            f"set EUtranCell.DD=TH1L{NBdigit}.1,EUtranFreqRelation=.*,EUtranCellRelation=TH1L{NBdigit}.1 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH1L{NBdigit}.2,EUtranFreqRelation=.*,EUtranCellRelation=TH1L{NBdigit}.2 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH2L{NBdigit}.1,EUtranFreqRelation=.*,EUtranCellRelation=TH2L{NBdigit}.1 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH2L{NBdigit}.2,EUtranFreqRelation=.*,EUtranCellRelation=TH2L{NBdigit}.2 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH3L{NBdigit}.1,EUtranFreqRelation=.*,EUtranCellRelation=TH3L{NBdigit}.1 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH5L{NBdigit}.1,EUtranFreqRelation=.*,EUtranCellRelation=TH5L{NBdigit}.1 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH5L{NBdigit}.2,EUtranFreqRelation=.*,EUtranCellRelation=TH5L{NBdigit}.2 sCellCandidate 0")
        self.commands.append(
            f"set EUtranCell.DD=TH5L{NBdigit}.3,EUtranFreqRelation=.*,EUtranCellRelation=TH5L{NBdigit}.3 sCellCandidate 0")

        self.commands.append(
            f"set EUtranCell.DD=TH.L{NBdigit}A.,EUtranFreqRelation=.*,EUtranCellRelation=TH.L{NBdigit}A. loadbalancing 1")
        self.commands.append(
            f"set EUtranCell.DD=TH.L{NBdigit}B.,EUtranFreqRelation=.*,EUtranCellRelation=TH.L{NBdigit}B. loadbalancing 1")
        self.commands.append(
            f"set EUtranCell.DD=TH.L{NBdigit}C.,EUtranFreqRelation=.*,EUtranCellRelation=TH.L{NBdigit}C. loadbalancing 1")
        self.commands.append(
            f"set EUtranCell.DD=TH.L{NBdigit}D.,EUtranFreqRelation=.*,EUtranCellRelation=TH.L{NBdigit}D. loadbalancing 1")

        # self.commands.append("//ishoallowed")
        self.commands.append(f"set EUtranCell.DD=TH.L{NBdigit}..,EUtranFreqRelation=.*,EUtranCellRelation=TH.L{NBdigit}.. isHoAllowed 1")
        self.commands.append(f"set EUtranCell.DD=TH.L{NBdigit}..,EUtranFreqRelation=.*,EUtranCellRelation=TH.L{NBdigit}.. isRemoveAllowed 0")
        # self.commands.append("")
        ca_settings = {
            "TH1L_F1": (7, 70),  # 3300
            "TH1L_F2": (7, 70),  # 3102
            "TH2L_F1": (7, 70),  # 1500
            "TH2L_F2": (7, 70),  # 1329
            "TH3L_F1": (6, 60),  # 425,450,500
            "TH3L_F2": (6, 60),  # 425,450,500
            "TH3L_F3": (6, 60),  # 425,450,500

            "TH5L_F1": (3, 60),  # 38750,38725
            "TH5L_F4": (3, 60),  # 38725
            "TH5L_F2": (3, 60),  # 38950
            "TH5L_F3": (1, 40),  # 39525
            # "TH5L_F4": "38752",

        }

        for var_name, (priority, proportion) in ca_settings.items():
            if var_name not in freq_vars:
                continue

            freq = freq_vars[var_name]

            self.commands.append(
                f"setm EutranCell.DD=TH.*,EutranFreqRelation={freq} "
                f"caFreqPriority {priority} "
                f"caFreqProportion {proportion}"
            )

        self.commands.append("set Lm=1,FeatureState=CXC4011983 featurestate 1")
        self.commands.append("set InterENBCarrierAggregation featurestate 1")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionEUtran=1  anrInterFreqState 1")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionEUtran=1  anrIntraFreqState 1")
        self.commands.append("set CXC4010620 FeatureState 1")
        self.commands.append("set CXC4011443 FeatureState 1")
        self.commands.append(
            "set NodeBFunction=1,AnrFunction=1,AnrFunctionUtran=1 anrStateUtran     1")
        self.commands.append(
            "set NodeBFunction=1,AnrFunction=1,AnrFunctionUtran=1   anrUtranAcMeasOn  true")
        self.commands.append(
            "set UtranCellFDD=TH.*,UtranFreqRelation=.*  anrMeasOn   true")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionGeran=1  anrGeranRacMeasOn true")
        self.commands.append(
            "set AnrFunction=1,AnrFunctionGeran=1  anrStateGsm       1")
        self.commands.append(
            "set EUtranCellFDD=TH.L.*,GeranFreqGroupRelation=.* anrMeasOn  true")
        self.commands.append("")

        date = datetime.datetime.now().strftime("%d%m%y")
        time = datetime.datetime.now().strftime("%H%M%S")
        self.commands.append(f"cvms THC_new_Relation_{date}_{time}")
        # self.save_to_file("baseline_commands222.txt")

        return "\n".join(self.commands)

    def generate_nr_freqrelation_v2(self):
        self.commands.append(
            "//////////////////////////////////////NR_freqrelation_v2//////////////////////////////////////")

        NBdigit, _, _ = self.get_site_info()

        extra = [

            f"//Command to get IP to add on Huawei side",
            f"get Router=S1CP,InterfaceIPv4=TN_A_S1CP,AddressIPv4=1       usedAddress",

            f"//Before X2 addition on Huawei and Ericsson side",
            f"set . endcX2IpAddrViaS1Active 1",
            f"set . sctpEndcX2Ref SctpEndpoint=S1CP",

            f"//Basic intelligent connectivity",
            f"set CXC4012218 featurestate 1",
            f"//ENDC triggered HO during setup ",
            f"set CXC4012381 featurestate 1",
            f"//ENDC triggered HO during connected mode mobility",
            f"set CXC4012504 featurestate 1",

            f"//Once X2 is UP and externalGUtranCells are created by X2, run below commands",

            f"SET . primaryUpperLayerInd 0",
        ]
        self.commands.extend(extra)

        guFreq = "650000-30"
        # FDD cells
        for cell in self.fdd_cells:
            managed_element = cell["MeContext"]
            cell_name = cell["eUtranCellFDDId"]
            self.commands.append(
                f"CR ManagedElement={managed_element},ENodeBFunction=1,EUtranCellFDD={cell_name},GUtranFreqRelation={guFreq}")
            self.commands.append(
                f"ManagedElement={managed_element},ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}")

        # TDD cells
        for cell in self.tdd_cells:
            managed_element = cell["MeContext"]
            cell_name = cell["eUtranCellTDDId"]
            self.commands.append(
                f"CR ManagedElement={managed_element},ENodeBFunction=1,EUtranCellTDD={cell_name},GUtranFreqRelation={guFreq}")
            self.commands.append(
                f"ManagedElement={managed_element},ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}")

        extra = [
            f"SET ,GUtranFreqRelation={guFreq} endcB1MeasPriority 7",

            f"SET ,EUtranFreqRelation=1500 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=1329 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=450 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=425 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=500 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=3300 endcHoFreqPriority 5",
            f"SET ,EUtranFreqRelation=3102 endcHoFreqPriority 5",
            f"SET ,EUtranFreqRelation=38750 endcHoFreqPriority 4",
            f"SET ,EUtranFreqRelation=38950 endcHoFreqPriority 4",
            f"SET ,EUtranFreqRelation=39525 endcHoFreqPriority 4",

            f"set ^enodebfunction inhibitEndcFr2Volte true",
            f"set ^enodebfunction endcSplitAllowedMoVoice false",
            f"set ENodeBFunction=1 endcDataUsageReportEnabled true",

            f"set ^eutrancell.dd endcAllowedPlmnList mcc=432,mnc=11,mnclength=2",

            f"cr ENodeBFunction=1,EndcProfile=1",

            f"SET EndcProfile=1 meNbS1TermReqArpLev 0",
            f"SET EndcProfile=1 splitNotAllowedUeArpLev 0",

            f"cr eNodeBfunction=1,endcUserProfile=qci1",
            f"set ENodeBFunction=1,EndcUserProfile=qci1 endcAllowedOverride false",
            f"cr eNodebFunction=1,subscriberGroupProfile=qci1",
            f"set SubscriberGroupProfile=qci1 bearerTriggerList qci=1",
            f"setm SubscriberGroupProfile=qci1 profilePriority 10 dlHarqBlerTarget 2",
            f"set SubscriberGroupProfile=qci1 endcUserProfileRef endcUserProfile=qci1",

            f"set rcs=1 tInactivityTimer 4",

            f"set ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci9 endcProfileRef EndcProfile=1",
            # f"set ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci1 endcProfileRef EndcProfile=1",
            f"set ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci5 endcProfileRef EndcProfile=1",

            f"setm EutranCell.dd=TH.*,UemeasControl=1,ReportConfigB1GUtra=1 b1ThresholdRsrp -110 hysteresisB1 2 timeToTriggerB1 40",
            f"Set EUtranCell.*DD=TH.*,UeMeasControl=1                endcMeasRestartTime  10000",
            f"set QciTable=default,QciProfilePredefined=qci1              endcProfileRef    ENodeBFunction=1,EndcProfilePredefined=3",
            f"set  ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}  band     78",

            f"set . extgutrancellref",

            f"set ExternalGNodeBFunction=TH1N{NBdigit},ExternalGUtranCell=43211-.* isRemoveAllowed false",

            f"//Should be set after X2 addition",
            f"SET ANRFUNCTIONNR ANRSTATENR 0",
        ]
        self.commands.extend(extra)
        return self.commands

    # def generate_Inside_Tehran_v2(self):
    #     self.commands.append(
    #         "//////////////////////////////////////Inside_Tehran_v2//////////////////////////////////////")

    #     extra = [
    #         "set EUtranCellFdd=TH1L* crsGain 300",
    #         "set EUtranCellFdd=TH2L.....1 crsGain 300",
    #         "set EUtranCellFdd=TH2L.....2 crsGain 177",
    #         "set EUtranCellFdd pdschTypeBGain 1",
    #     ]
    #     self.commands.extend(extra)

    #     if self.L2100_earfcn == "425":
    #         self.commands.append("set EUtranCellFdd=TH3L.....1 crsGain 177")
    #         self.commands.append("setm EUtranCellFdd=TH3L.....1 dlChannelBandwidth 15000 ulChannelBandwidth 15000")
    #     else:
    #         self.commands.append("set EUtranCellFdd=TH3L.....1 crsGain 0")
    #         self.commands.append( "setm EUtranCellFdd=TH3L.....1 dlChannelBandwidth 10000 ulChannelBandwidth 10000")
    #         self.commands.append("set EUtranCellFDD=TH3L.....1 pdschTypeBGain 0")

    def generate_Inside_Tehran_v2(self):
        self.commands.append(
            "//////////////////////////////////////Inside_Tehran_v2//////////////////////////////////////")

        extra = ["set EUtranCellFdd=TH1L* crsGain 300",
                 "set EUtranCellFdd=TH2L.....1 crsGain 300",
                 "set EUtranCellFdd=TH2L.....2 crsGain 177",
                 "set EUtranCellFdd pdschTypeBGain 1",]
        self.commands.extend(extra)

        for sector_letter, freq in self.th3l_freq_by_sector.items():
            cell_pattern = f"TH3L....{sector_letter}1"
            if freq == "425":
                self.commands.append(
                    f"set EUtranCellFdd={cell_pattern} crsGain 177")
                self.commands.append(
                    f"setm EUtranCellFdd={cell_pattern} dlChannelBandwidth 15000 ulChannelBandwidth 15000")
            else:
                self.commands.append(
                    f"set EUtranCellFdd={cell_pattern} crsGain 0")
                self.commands.append(
                    f"setm EUtranCellFdd={cell_pattern} dlChannelBandwidth 10000 ulChannelBandwidth 10000")
                self.commands.append(
                    f"set EUtranCellFDD={cell_pattern} pdschTypeBGain 0")

    def generate_Outside_Tehran_v3(self):
        self.commands.append(
            "//////////////////////////////////////Outside_Tehran_v3//////////////////////////////////////")
        NBdigit, _, _ = self.get_site_info()
        extra = [
            f"setm EUtranCellFdd=TH3L{NBdigit}.1 dlChannelBandwidth 20000 ulChannelBandwidth 20000",
            f"set EUtranCellFdd=TH1L.* crsGain 300",
            f"set EUtranCellFdd=TH2L{NBdigit}.1 crsGain 300",
            f"set EUtranCellFdd=TH2L{NBdigit}.2 crsGain 177",
            f"set EUtranCellFdd=TH3L{NBdigit}.* crsGain 300",
            f"set EUtranCellFdd pdschTypeBGain 1",
            f"lset EutranFreqRelation=450 Voiceprio 5",
            f"lset EutranFreqRelation=425 Voiceprio 5",
        ]

        self.commands.extend(extra)

    def generate_noTH3Lfoundsite_v1(self):
        # noTH3Lfoundsite_v1.mos: no TH3L site matches known frequencies (450/425/500),
        # so it falls back to the same master file used inside Tehran.
        self.commands.append(
            "//////////////////////////////////////noTH3Lfoundsite_v1//////////////////////////////////////")

    def generate_tdd_specific_v3(self):
        with open("DependencyFiles\\EricssonPSBaseline\\tdd_specific_v3A.mos", encoding="utf-8") as f:
            self.commands.append(
                "//////////////////////////////////////tdd_specific_v3//////////////////////////////////////")
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)

    def generate_TM9_deact(self):
        self.commands.append(
            "//////////////////////////////////////TM9_deact//////////////////////////////////////")
        with open("DependencyFiles\EricssonPSBaseline\TM9_deact.mos", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)

    def generate_TM9(self):
        if not self.tdd_cells:
            return
        max_tx = max(
            int(cell.get("noOfTxAntennas", 0))
            for cell in self.tdd_cells)
        if max_tx != 8:
            return
        with open("DependencyFiles\EricssonPSBaseline\TM9.txt", encoding="utf-8") as f:
            self.TDDcommands.append(
                "//////////////////////////////////////TM9//////////////////////////////////////")
            for line in f:
                line = line.strip()
                if line:
                    self.TDDcommands.append(line)

    def generate_mobility(self):
        base_path = Path("DependencyFiles/EricssonPSBaseline/mobility")
        for sector, category in self.cell_category.items():
            sector_letter = sector[-1]
            if self.area == "OutofCity":
                folder = base_path / "Outside_City"
            else:
                freq = self.th3l_freq_by_sector.get(sector_letter, "450")
                if freq == "450":
                    folder = base_path / "Inside_City_450"
                elif freq == "425":
                    folder = base_path / "Inside_City_425"
                else:
                    folder = base_path / "Inside_City_450"
                    # print(f"Unknown area: {self.area}")

            filename = folder / f"{category}_{sector_letter}.txt"
            if not filename.exists():
                # print(f"{filename} not found")
                continue
            self.commands.append(
                f"//////////////////////////////////////{filename.name}//////////////////////////////////////")
            with open(filename, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self.commands.append(line)

    def generate_cellsubscriptioncapacity(self):
        for cell in self.fdd_cells + self.tdd_cells:
            tx = int(cell.get("noOfTxAntennas", 0))
            bw = int(cell.get("channelBandwidth", 0))
            if not tx or not bw:
                continue
            capacity = tx * bw
            cell_name = (cell.get("eUtranCellFDDId")
                         or cell.get("eUtranCellTDDId"))
            self.commands.append(
                f"set {cell_name} cellSubscriptionCapacity {capacity}")

    def generate_userlabel(self):
        self.commands.append(
            "//////////////////////////////////////userLabel//////////////////////////////////////")
        for cell in self.fdd_cells + self.tdd_cells:
            if cell["type"] == "FDD":
                cell_type = "EUtranCellFDD"
                cell_name = cell["eUtranCellFDDId"]
            else:
                cell_type = "EUtranCellTDD"
                cell_name = cell["eUtranCellTDDId"]

            m = re.search(r"(\d{4}\w)", cell_name)
            if not m:
                continue
            sector_key = "TH" + m.group(1)
            sector_letter = m.group(1)[-1]
            category = self.cell_category.get(sector_key)
            if not category:
                # print(f"category not found for {sector_key}")
                continue

            if self.area == "OutofCity":
                area_label = "Outside_City"
            else:
                freq = self.th3l_freq_by_sector.get(sector_letter, "450")
                if freq == "450":
                    area_label = "Inside_City_450"
                elif freq == "425":
                    area_label = "Inside_City_425"
                else:
                    area_label = "Inside_City_450"

            user_label = f"SmartSite_2026-10-19_{area_label}_{category}_{sector_letter}"
            self.commands.append(
                f"set {cell_type}={cell_name} userLabel {user_label}")

    def generate_all_commands(self):
        self.generate_cvmbefore()
        self.generate_relation_v4()
        self.generate_G_U_Relation_v2()
        self.generate_nr_freqrelation_v2()
        self.generate_common()
        if len(self.tdd_cells) > 0:
            self.generate_tdd_specific_v3()
        if (self.area) == "OutofCity":
            self.generate_Outside_Tehran_v3()
        elif (self.area) == "Tehran" or (self.area) == "Tehran":
            self.generate_Inside_Tehran_v2()
        elif (self.area) == "noTH3Lfoundsite":
            self.generate_noTH3Lfoundsite_v1()
        self.determine_category()
        self.generate_mobility()
        self.generate_cellsubscriptioncapacity()
        self.generate_TM9_deact()
        self.generate_correction()
        self.generate_TM9()
        self.generate_userlabel()
        self.generate_cvmafter()

    @staticmethod
    def dumpDBNameExport(mongoDbDataBaseUrl: str):
        try:
            if os.path.exists('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json'):
                with open('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json', 'r', encoding='utf-8') as outfile:
                    dumpDateKeyDict = json.load(outfile)
                huaweiCmDate = dumpDateKeyDict.get('HuaweiCfgmmlDump', '')
                huaweinokiaDBNameame = 'Huawei_{}'.format(huaweiCmDate)
                ericssonCmDate = dumpDateKeyDict.get('EricssonENMDump', '')
                ericssonnokiaDBNameame = 'Ericsson_{}'.format(ericssonCmDate)
                nokiaCmDate = dumpDateKeyDict.get('NokiaXmlDump', '')
                nokianokiaDBNameame = 'Nokia_{}'.format(nokiaCmDate)
                ericssonGsmCmDate = dumpDateKeyDict.get('EricssonGsmDump', '')
                ericssonGsmnokiaDBNameame = 'EricssonGSM_{}'.format(
                    ericssonGsmCmDate)
                # print(huaweinokiaDBNameame, ericssonnokiaDBNameame, nokianokiaDBNameame, ericssonGsmnokiaDBNameame)
                return (huaweinokiaDBNameame, ericssonnokiaDBNameame, nokianokiaDBNameame, ericssonGsmnokiaDBNameame)
            else:
                return ('Huawei_', 'Ericsson_', 'Nokia_', 'EricssonGSM_')
        except:
            return ('Huawei_', 'Ericsson_', 'Nokia_', 'EricssonGSM_')
        # huaweiDBName,ericssonDBName,nokiaDBName,ericssonGsmDBName=dumpDBNameExport('mongodb://localhost:27017/')
    # print(dumpDBNameExport('mongodb://localhost:27017/'))

    def save_to_file(self, folderAddress=None, filename=None, filenametdd=None):
        if folderAddress:
            outputfolder = Path(folderAddress)
            outputfolder.mkdir(parents=True, exist_ok=True)

        else:
            outputfolder = Path(".")
        if filename is None:
            filename = outputfolder / \
                f"{self.site_name}_SiteCode_baselineCommand.txt"
        if filenametdd is None:
            filenametdd = outputfolder / \
                f"{self.site_name}_SiteCode_baselineCommandTDD8_8.txt"
        with open(filename, "w", encoding="utf-8") as f:
            for cmd in self.commands:
                f.write(cmd + "\n")
        # print(f"Commands saved to {filename}")
        with open(filenametdd, "w", encoding="utf-8") as f:
            for cmd in self.TDDcommands:
                f.write(cmd + "\n")
        # print(f"TDDcommands saved to {filenametdd}")
class BaselineCreatorUserbase:
    def __init__(self, user_data):
        self.user_data = user_data
        self.site_name = user_data["site_code"]
        self.commands = []
        self.TDDcommands = []
        self.cells = []
        self.fdd_cells = []
        self.tdd_cells = []
        self.area = None
        self.cell_category = {}
        self.th3l_freq_by_sector = {}

    def build_cells(self):
        self.categories = {
            "4L_All4x4": lambda l18, l21, l26, l23: (l18 and l18[0] > 2 and l26 and l26[0] > 2),
            "4L_OnlyL184x4": lambda l18, l21, l26, l23: (l18 and l18[0] > 2 and l26 and l26[0] > 0),
            "4L_OnlyL264x4": lambda l18, l21, l26, l23: (l18 and l18[0] > 0 and l26 and l26[0] > 2),
            "4L_All2x2": lambda l18, l21, l26, l23: (l18 and l18[0] > 0 and l26 and l26[0] > 0),
            "2L_All2x2": lambda l18, l21, l26, l23: True, }
        self.cells = []
        self.fdd_cells = []
        self.tdd_cells = []
        for sector_name, layers in self.user_data["sectors"].items():
            for layer in layers:
                cell = {"sector": sector_name,
                        "layer": layer["layer"],
                        "tx": layer["tx"],
                        "freq": layer.get("freq")}
                self.cells.append(cell)
                if layer["layer"] == "L2300":
                    self.tdd_cells.append(cell)
                else:
                    self.fdd_cells.append(cell)
    '''
    def determine_area(self):
        self.th3l_freq_by_sector = {}
        for sector_name, layers in self.user_data["sectors"].items():
            for layer in layers:
                if layer["layer"] == "L2100":
                    freq = layer.get("freq")
                    self.th3l_freq_by_sector[sector_name] = str(freq)
                    if freq in ["500"]:
                        self.area = "OutofCity"
                    elif freq in ["425", "450"]:
                        self.area = "Tehran"
                    else:
                        self.area = "Tehran"
    '''
    def determine_area(self):
        self.th3l_freq_by_sector = {}
        self.area = "Tehran"          
        for sector_name, layers in self.user_data["sectors"].items():
            for layer in layers:
                if layer["layer"] == "L2100":
                    freq = str(layer.get("freq"))
                    self.th3l_freq_by_sector[sector_name] = freq
                    if freq == "500":
                        self.area = "OutofCity"

    def determine_cellcategory(self):
        self.cell_category = {}
        for sector_name, layers in self.user_data["sectors"].items():
            l18 = None
            l21 = None
            l23 = None
            l26 = None
            for layer in layers:
                tx = layer["tx"]
                if layer["layer"] == "L1800":
                    l18 = (tx,)
                elif layer["layer"] == "L2100":
                    l21 = (tx,)
                elif layer["layer"] == "L2300":
                    l23 = (tx,)
                elif layer["layer"] == "L2600":
                    l26 = (tx,)
            category = "Unknown"
            for name, rule in self.categories.items():
                if rule(l18, l21, l26, l23):
                    category = name
                    break
            self.cell_category[sector_name] = category

    def prepare_site(self):
        self.build_cells()
        self.determine_area()
        self.determine_cellcategory()

    def generate_cvmbefore(self):
        self.commands.append("$date = `date +%d%m%y`")
        self.commands.append("$time = `date +%H%M%S`")
        self.commands.append("cvms before_BL_1_$date_$time")

    def generate_cvmafter(self):
        self.commands.append("$date = `date +%d%m%y`")
        self.commands.append("$time = `date +%H%M%S`")
        self.commands.append("cvms After_BL_1_$date_$time")

    def generate_common(self):
        self.commands.append("//////////////////////////////////////common//////////////////////////////////////")
        with open("DependencyFiles\EricssonPSBaseline\common_v9D.mos", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)

        if self.tdd_cells:
            tx_values = [int(cell["tx"])
                for cell in self.tdd_cells
                if cell.get("tx") is not None]

            if tx_values and max(tx_values) == 8:
                self.commands.append("set CXC4011840 FeatureState 1")

    def generate_correction(self):
        self.commands.append(
            "//////////////////////////////////////correction//////////////////////////////////////")
        with open("DependencyFiles\EricssonPSBaseline\correction_v10C.mos", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)

    def generate_G_U_Relation_v2(self):
        path = Path("DependencyFiles")/"EricssonPSBaseline" / \
            "G_U_Relation_v2A.mos"
        self.commands.append(
            "//////////////////////////////////////G_U_Relation_v2//////////////////////////////////////")
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)
        return self.commands

    def generate_nr_freqrelation_v2(self):
        self.commands.append(
            "//////////////////////////////////////NR_freqrelation_v2//////////////////////////////////////")

        managed_element = self.site_name
        NBdigit = self.site_name[-4:]

        layer_prefix = {
            "L2600": "TH1L",
            "L1800": "TH2L",
            "L2100": "TH3L",
            "L2300": "TH5L",
        }

        extra = [
            f"get 0 ^managedElementId > $ManagedElement",

            f"//Command to get IP to add on Huawei side",
            f"get Router=S1CP,InterfaceIPv4=TN_A_S1CP,AddressIPv4=1       usedAddress",

            f"//Before X2 addition on Huawei and Ericsson side",
            f"set . endcX2IpAddrViaS1Active 1",
            f"set . sctpEndcX2Ref SctpEndpoint=S1CP",

            f"//Basic intelligent connectivity",
            f"set CXC4012218 featurestate 1",
            f"//ENDC triggered HO during setup ",
            f"set CXC4012381 featurestate 1",
            f"//ENDC triggered HO during connected mode mobility",
            f"set CXC4012504 featurestate 1",

            f"//Once X2 is UP and externalGUtranCells are created by X2, run below commands",

            f"SET . primaryUpperLayerInd 0",
        ]
        self.commands.extend(extra)

        guFreq = "650000-30"

        # only cells whose layer actually exists in this site's sectors are processed
        for cell in self.fdd_cells:
            prefix = layer_prefix.get(cell["layer"])
            if not prefix:
                continue
            cell_name = f"{prefix}{NBdigit}{cell['sector']}1"
            self.commands.append(
                f"CR ManagedElement=$ManagedElement,ENodeBFunction=1,EUtranCellFDD={cell_name},GUtranFreqRelation={guFreq}")
            self.commands.append(
                f"ManagedElement=$ManagedElement,ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}")
            cell_name = f"{prefix}{NBdigit}{cell['sector']}2"
            self.commands.append(
                f"CR ManagedElement=$ManagedElement,ENodeBFunction=1,EUtranCellFDD={cell_name},GUtranFreqRelation={guFreq}")
            self.commands.append(
                f"ManagedElement=$ManagedElement,ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}")

        for cell in self.tdd_cells:
            prefix = layer_prefix.get(cell["layer"])
            if not prefix:
                continue
            cell_name = f"{prefix}{NBdigit}{cell['sector']}1"
            self.commands.append(
                f"CR ManagedElement=$ManagedElement,ENodeBFunction=1,EUtranCellTDD={cell_name},GUtranFreqRelation={guFreq}")
            self.commands.append(
                f"ManagedElement=$ManagedElement,ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}")
            cell_name = f"{prefix}{NBdigit}{cell['sector']}2"
            self.commands.append(
                f"CR ManagedElement=$ManagedElement,ENodeBFunction=1,EUtranCellTDD={cell_name},GUtranFreqRelation={guFreq}")
            self.commands.append(
                f"ManagedElement=$ManagedElement,ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}")

        extra = [
            f"SET ,GUtranFreqRelation={guFreq} endcB1MeasPriority 7",
            f"SET ,EUtranFreqRelation=1500 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=1329 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=450 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=425 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=500 endcHoFreqPriority 6",
            f"SET ,EUtranFreqRelation=3300 endcHoFreqPriority 5",
            f"SET ,EUtranFreqRelation=3102 endcHoFreqPriority 5",
            f"SET ,EUtranFreqRelation=38750 endcHoFreqPriority 4",
            f"SET ,EUtranFreqRelation=38950 endcHoFreqPriority 4",
            f"SET ,EUtranFreqRelation=39525 endcHoFreqPriority 4",

            f"set ^enodebfunction inhibitEndcFr2Volte true",
            f"set ^enodebfunction endcSplitAllowedMoVoice false",
            f"set ENodeBFunction=1 endcDataUsageReportEnabled true",

            f"set ^eutrancell.dd endcAllowedPlmnList mcc=432,mnc=11,mnclength=2",

            f"cr ENodeBFunction=1,EndcProfile=1",

            f"SET EndcProfile=1 meNbS1TermReqArpLev 0",
            f"SET EndcProfile=1 splitNotAllowedUeArpLev 0",

            f"cr eNodeBfunction=1,endcUserProfile=qci1",
            f"set ENodeBFunction=1,EndcUserProfile=qci1 endcAllowedOverride false",
            f"cr eNodebFunction=1,subscriberGroupProfile=qci1",
            f"set SubscriberGroupProfile=qci1 bearerTriggerList qci=1",
            f"setm SubscriberGroupProfile=qci1 profilePriority 10 dlHarqBlerTarget 2",
            f"set SubscriberGroupProfile=qci1 endcUserProfileRef endcUserProfile=qci1",

            f"set rcs=1 tInactivityTimer 4",

            f"set ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci9 endcProfileRef EndcProfile=1",
            # f"set ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci1 endcProfileRef EndcProfile=1",
            f"set ENodeBFunction=1,QciTable=default,QciProfilePredefined=qci5 endcProfileRef EndcProfile=1",

            f"setm EutranCell.dd=TH.*,UemeasControl=1,ReportConfigB1GUtra=1 b1ThresholdRsrp -110 hysteresisB1 2 timeToTriggerB1 40",
            f"Set EUtranCell.*DD=TH.*,UeMeasControl=1                endcMeasRestartTime  10000",
            f"set QciTable=default,QciProfilePredefined=qci1              endcProfileRef    ENodeBFunction=1,EndcProfilePredefined=3",
            f"set  ENodeBFunction=1,GUtraNetwork=1,GUtranSyncSignalFrequency={guFreq}  band     78",

            f"set . extgutrancellref",

            f"set ExternalGNodeBFunction=TH1N{NBdigit},ExternalGUtranCell=43211-.* isRemoveAllowed false",

            f"//Should be set after X2 addition",
            f"SET ANRFUNCTIONNR ANRSTATENR 0",
        ]
        self.commands.extend(extra)

        return self.commands

    def generate_relation_v4(self):
        path = Path("DependencyFiles")/"EricssonPSBaseline"/"relation_v4A.mos"
        self.commands.append(
            "//////////////////////////////////////relation_v4//////////////////////////////////////")
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)
        return self.commands

    # def generate_Inside_Tehran_v2(self):
    #     self.commands.append(
    #         "//////////////////////////////////////Inside_Tehran_v2//////////////////////////////////////")
    #     with open("DependencyFiles\EricssonPSBaseline\Inside_Tehran_v2.mos", encoding="utf-8") as f:
    #         for line in f:
    #             line = line.strip()
    #             if line:
    #                 self.commands.append(line)
    #     return self.commands
    def generate_Inside_Tehran_v2(self):
        self.commands.append(
            "//////////////////////////////////////Inside_Tehran_v2//////////////////////////////////////")
        NBdigit = self.site_name[-4:]

        extra = [
            f"set EUtranCellFdd=TH1L{NBdigit}.* crsGain 300",
            f"set EUtranCellFdd=TH2L{NBdigit}.1 crsGain 300",
            f"set EUtranCellFdd=TH2L{NBdigit}.2 crsGain 177",
            f"set EUtranCellFdd pdschTypeBGain 1",
        ]
        self.commands.extend(extra)

        for sector_name, freq in self.th3l_freq_by_sector.items():
            cell_pattern = f"TH3L{NBdigit}{sector_name}1"
            if freq == "425":
                self.commands.append(
                    f"set EUtranCellFdd={cell_pattern} crsGain 177")
                self.commands.append(
                    f"setm EUtranCellFdd={cell_pattern} dlChannelBandwidth 15000 ulChannelBandwidth 15000")
            else:
                self.commands.append(
                    f"set EUtranCellFdd={cell_pattern} crsGain 0")
                self.commands.append(
                    f"setm EUtranCellFdd={cell_pattern} dlChannelBandwidth 10000 ulChannelBandwidth 10000")
                self.commands.append(
                    f"set EUtranCellFDD={cell_pattern} pdschTypeBGain 0")

    def generate_Outside_Tehran_v3(self):
        self.commands.append(
            "//////////////////////////////////////Outside_Tehran_v3//////////////////////////////////////")
        with open("DependencyFiles\EricssonPSBaseline\Outside_Tehran_v3.mos", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)
        return self.commands

    def generate_tdd_specific_v3(self):
        with open("DependencyFiles\\EricssonPSBaseline\\tdd_specific_v3A.mos", encoding="utf-8") as f:
            self.commands.append(
                "//////////////////////////////////////tdd_specific_v3//////////////////////////////////////")
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)

    def generate_TM9_deact(self):
        path = Path("DependencyFiles")/"EricssonPSBaseline"/"TM9_deact.mos"
        self.commands.append(
            "//////////////////////////////////////TM9_deact//////////////////////////////////////")
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    self.commands.append(line)

    def generate_TM9(self):
        if not self.tdd_cells:
            return
        max_tx = max(
            cell.get("tx", 0)
            for cell in self.tdd_cells)
        if max_tx != 8:
            return
        path = Path("DependencyFiles") / "EricssonPSBaseline" / "TM9.txt"
        path = Path("DependencyFiles")/"EricssonPSBaseline"/"TM9.txt"
        with open(path, encoding="utf-8") as f:
            self.TDDcommands.append(
                "//////////////////////////////////////TM9//////////////////////////////////////")
            for line in f:
                line = line.strip()
                if line:
                    self.TDDcommands.append(line)

    def generate_mobility_sector_v1(self):
        base_path = Path(
            "DependencyFiles/EricssonPSBaseline/mobility/Mobility_Script_v4")
        self.commands.append(
            "//////////////////////////////////////Mobility_Sector_v1//////////////////////////////////////")
        for sector_name in self.user_data["sectors"].keys():
            sector_letter = sector_name.strip().upper()
            filename = base_path / f"Mobility_Sector_{sector_letter}_v1.mos"
            if not filename.exists():
                # print(f"{filename} not found")
                continue
            self.commands.append(
                f"//////////////////////////////////////{filename.name}//////////////////////////////////////")
            with open(filename, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self.commands.append(line)

    def generate_mobility(self):
        base_path = Path("DependencyFiles/EricssonPSBaseline/mobility")
        for sector, category in self.cell_category.items():
            freq = self.th3l_freq_by_sector.get(sector, "450")
            if self.area == "OutofCity":
                folder = base_path / "Outside_City"
            else:
                if freq == "450":
                    folder = base_path / "Inside_City_450"
                elif freq == "425":
                    folder = base_path / "Inside_City_425"
                else:
                    folder = base_path / "Inside_City_450"
            filename = folder / f"{category}_{sector}.txt"
            if filename.exists():
                self.commands.append(
                    f"////////////////////////////////////// {filename.name} //////////////////////////////////////")
                with open(filename, encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            self.commands.append(line)
            # else:
            #     print("Missing:", filename)

    def generate_userlabel(self):
        self.commands.append(
            "//////////////////////////////////////userLabel//////////////////////////////////////")
        NBdigit = self.site_name[-4:]
        for sector_name, category in self.cell_category.items():
            if category == "Unknown":
                print(f"category unknown for  {sector_name}")
                continue

            if self.area == "OutofCity":
                area_label = "Outside_City"
            else:
                freq = self.th3l_freq_by_sector.get(sector_name, "450")
                if freq == "450":
                    area_label = "Inside_City_450"
                elif freq == "425":
                    area_label = "Inside_City_425"
                else:
                    area_label = "Inside_City_450"

            user_label = f"SamrtUser_2026-10-19_{area_label}_{category}_{sector_name}"

            self.commands.append(
                f"set ^EutranCell.DD=TH.L{NBdigit}{sector_name}. userlabel {user_label}-smartuser")

    def generate_all_commands(self):
        self.generate_cvmbefore()
        self.generate_relation_v4()
        self.generate_G_U_Relation_v2()
        self.generate_nr_freqrelation_v2()
        self.generate_common()
        if self.tdd_cells:
            self.generate_tdd_specific_v3()
        if self.area == "Tehran":
            self.generate_Inside_Tehran_v2()
        else:
            self.generate_Outside_Tehran_v3()
        self.generate_mobility_sector_v1()
        self.generate_mobility()
        # self.generate_cellsubscriptioncapacity()
        self.generate_TM9_deact()
        self.generate_correction()
        self.generate_TM9()
        self.generate_userlabel()
        self.generate_cvmafter()

    @staticmethod
    def validate_user_data(reqBody: dict):

        sectors = reqBody.get("sectors")
        if not sectors or not isinstance(sectors, dict) or len(sectors) == 0:
            return "Please select at least one sector."

        has_any_layer = False
        for sector_name, layers in sectors.items():
            if not layers:
                # This sector has no selected cells, skip it
                continue

            for layer in layers:
                has_any_layer = True

                layer_type = layer.get("layer")
                tx = layer.get("tx")
                freq = layer.get("freq")

                if not layer_type:
                    return f"Please select a layer for the selected cell in sector {sector_name}."

                if tx in (None, "", 0) or not tx:
                    return f"Please select MIMO configuration for {layer_type} cell in sector {sector_name}."
                    # .

                if layer_type == "L2100" and (freq in (None, "", 0) or not freq):
                    return f"Please select frequency for L2100 cell in sector {sector_name}."

        if not has_any_layer:
            return "Please select at least one sector."

        return None

    def save_to_file(self, folderAddress=None, filename=None, filenametdd=None):
        if folderAddress:
            outputfolder = Path(folderAddress)
            outputfolder.mkdir(parents=True, exist_ok=True)

        else:
            outputfolder = Path(".")
        if filename is None:
            filename = outputfolder / \
                f"{self.site_name}_UserInput_baselineCommand.txt"
        if filenametdd is None:
            filenametdd = outputfolder / \
                f"{self.site_name}_UserInput_baselineCommandTDD8_8.txt"
        with open(filename, "w", encoding="utf-8") as f:
            for cmd in self.commands:
                f.write(cmd + "\n")
        # print(f"Commands saved to {filename}")
        with open(filenametdd, "w", encoding="utf-8") as f:
            for cmd in self.TDDcommands:
                f.write(cmd + "\n")
        # print(f"TDDcommands saved to {filenametdd}")

@offload
def cmEricssonBaseLineCreate(folderAddress, reqBody: dict, mongoDbDataBaseUrl: str = "mongodb://localhost:27017/"):
    try:
        myclient = pymongo.MongoClient(mongoDbDataBaseUrl)
        baseLineType: str = reqBody.get('baseLineType', 'SITE')
        baseLineType = baseLineType.upper()
        site_code: str = reqBody.get('site_code', '')
        site_code = site_code.upper()
        if (site_code[0:2] != 'TH') | (len(site_code) != 6):
            return (404, "Invalid site_code format. It must start with 'TH' and be exactly 6 characters long (e.g. TH1234)")
        if baseLineType == 'SITE':
            huaweiDBName, ericssonDBName, nokiaDBName, ericssonGsmDBName = BaselineCreatorMongobase.dumpDBNameExport(
                "mongodb://localhost:27017/")
            creator = BaselineCreatorMongobase(
                ericssonDBName=ericssonDBName,
                myclient=myclient,
                site_name=site_code)
            creator.determine_category()
            creator.generate_all_commands()
            creator.save_to_file(folderAddress)
        else:
            if "sectors" not in reqBody:
                return (404, "Please select at least one sector")
            validationError = BaselineCreatorUserbase.validate_user_data(
                reqBody)
            if validationError:
                return (404, validationError)
            creator = BaselineCreatorUserbase(reqBody)
            creator.prepare_site()
            creator.generate_all_commands()
            creator.save_to_file(folderAddress)
        with zipfile.ZipFile('{}.zip'.format(folderAddress), 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(folderAddress):
                for file in files:
                    fullPath = os.path.join(root, file)
                    relativePath = os.path.relpath(fullPath, folderAddress)
                    zipf.write(fullPath, relativePath)
        shutil.rmtree(folderAddress)
        return (200, 'Success')
    except:
        return (500, serverErrorMsg)
# if __name__ == "__main__":
#     mongoDbDataBaseUrl = "mongodb://localhost:27017/"
#     OutputFolderAddress = "output_MONGO_TH3149"
#     reqBody = {
#         "baseLineType": "SITE",
#         "site_code": "TH3149"
#     }
#     resState, zipFile = cmEricssonBaseLineCreate(
#         OutputFolderAddress,
#         reqBody,
#         mongoDbDataBaseUrl
#     )
#     print(resState, zipFile)

# if __name__ == "__main__":
#     mongoDbDataBaseUrl = "mongodb://localhost:27017/"
#     OutputFolderAddress = "output_USER"

#     reqBody = {
#         "baseLineType": "USER",
#         "site_code": "TH1011",
#         "sectors": {
#             "A": [
#                 {"layer": "L1800", "tx": 4},
#                 {"layer": "L2600", "tx": 4},
#                 {"layer": "L2100", "tx": 2, "freq": "450"},
#             ],
#             "B": [
#                 {"layer": "L1800", "tx": 4},
#                 {"layer": "L2600", "tx": 2},
#             ],
#             "C": [
#                 {"layer": "L1800", "tx": 2},
#                 {"layer": "L2300", "tx": 8, "freq": "38750"},
#             ],
#             "D": [
#                 {"layer": "L1800", "tx": 2},
#             ],
#         },
#     }

#     resState, zipFile = cmEricssonBaseLineCreate(
#         OutputFolderAddress,
#         reqBody,
#         mongoDbDataBaseUrl
#     )
#     print(resState, zipFile)

from app.utils.workers import offload
import warnings
warnings.filterwarnings('ignore')
import sys,os,pymongo,time,random,math,shutil
import pandas as pd
import numpy as np
from shapely.geometry.polygon import Polygon,Point
# from pyScript.borderDetection import callSourceDetection,uraDetection
# from pyScript.cellID import lteLocalCellID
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
def dbNameExport(provinceName:str):
    provinceName=provinceName.lower()
    provinceNameList=['eastazerbaijan','westazerbaijan','ardabil','esfahan','khorasanrazavi','sistanbaluchestan','fars','mazandaran','ilam','bushehr','chaharmahalbakhtiari','northkhorasan','khouzestan','zanjan','semnan','qazvin','qom','golestan','gilan','lorestan','markazi','hormozgan','hamedan','kermanshah','tehran','kordestan','kerman','kohgiluyehboyerahmad','yazd','southkhorasan','alborz']
    provinceKeyList=['AS','AG','AR','ES','KH','SB','FS','MA','IL','BU','CH','NK','KZ','ZN','SM','QN','QM','GN','GL','LN','MK','HZ','HN','KS','TH','KD','KM','KB','YZ','SK','KJ']
    province_df=pd.DataFrame({'ProvinceName':provinceNameList,'ProvinceKey':provinceKeyList})
    provinceKey_df=province_df.loc[province_df['ProvinceName']==provinceName]
    if len(provinceKey_df)>0:
        provinceKey=list(province_df.loc[province_df['ProvinceName']==provinceName,'ProvinceKey'])[0]
        provinceKey=str(provinceKey)
        dbName='{}_Planning'.format(provinceKey)
        return(dbName)
    else:return('')

def huaweiGsmCDDEmpty(siteName:str,gsmCddAddress:str):
    try:
         # ************************************************ Cell ************************************************#
        finalCell_df=pd.DataFrame(columns=['BSC','Cell Name','Site Name','Cell ID','LAC','NCC','BCC','BCCH900','BCCH1800','HSN (900)','HSN (1800)','Hoping type','MAL 900','MAL 1800','RZ','CRH','CRO','PT','LAYER','POWT 900','POWT 1800','POWL','TO','RXMIN (900)','RXMIN (1800)','FMSMAXOPCC (900)','FMSMAXOPCC(1800)','MAXTA','HRATESPT (Support Half Rate)','RLT','ACCMIN'])
        # ********************************************* RED-LINES **********************************************#
        finalRedLines_df=pd.DataFrame(columns=['Command'])
        # ***************************************** GCELLPRIEUTRANSYS ******************************************#
        finalgCellPrieutransys_df=pd.DataFrame(columns=['BSC','CELLNAME','GERANPRI','UTRANPRI','EUTRANPRI','SI2QUATEROPTFORLTESW','Command'])
        # ******************************************* GCELLCCUTRANSYS ******************************************#
        finalgcellccutransys_df=pd.DataFrame(columns=['BSC','CELL','QI','QP','QC','FDDQMIN','FDDQMINOFFSET','FDDQOFF','FDDRSCPMIN','Command'])
        # ******************************************** GCELLHOBASIC ********************************************#
        finalgCellhoba_df=pd.DataFrame(columns=['BSC','CELLNAME','INTERRATINBSCHOEN','INTERRATCELLRESELEN','LTECELLRESELEN','Command'])
        # ********************************************** G2GNCELL **********************************************#
        finalG2gNcell_df=pd.DataFrame(columns=['SRC2GNCELLNAME','NBR2GNCELLNAME','Command'])
        # ********************************************** G3GNCELL **********************************************# 
        finalG3gNcell_df=pd.DataFrame(columns=['SRC3GNCELLNAME','NBR3GNCELLNAME','Command'])
        # ********************************************** GLTENCELL **********************************************#
        finalGLteNcell_df=pd.DataFrame(columns=['SRCLTENCELLNAME','NBRLTENCELLNAME','Command'])
        # ********************************************** GEXT2GCELL **********************************************#
        finalgExt2Gcell_df=pd.DataFrame(columns=['BSC','EXT2GCELLNAME','MCC','MNC','LAC','CI','BCCH','NCC','BCC','Command'])
        # ********************************************* GEXT3GCELL *********************************************#
        finalgExt3Gcell_df=pd.DataFrame(columns=['EXT3GCELLNAME','MCC','MNC','LAC','CI','RNCID','DF','SCRAMBLE','DIVERSITY','UTRANCELLTYPE','RA','Command'])
        # ******************************************** GEXTLTECELL *********************************************#           
        finalgExtLteCell_df=pd.DataFrame(columns=['EXTLTECELLNAME','MCC','MNC','ENODEBTYPE','CI','TAC','FREQ','PCID','EUTRANTYPE','Command'])
        # ************************************** UEXT2GCELL (RNC Huawei) ***************************************#
        finaluExt2Gcell_df=pd.DataFrame(columns=['RNC','LOGICRNCID','GSMCELLINDEX','GSMCELLNAME','MCC','MNC','CNOPGRPINDEX','LAC','CFGRACIND','CID','NCC','BCC','BCCHARFCN','RATCELLTYPE','USEOFHCS','Command'])
        # **************************************** U2GNCELL (RNC Huawei) ***************************************#
        finalu2gNcell_df=pd.DataFrame(columns=['RNCID','CELLID','GSMCELLINDEX','Command'])
        # *************************************** 2G to 2G (BSC Ericson) ***************************************#
        finalEricBSC2gto2g_df=pd.DataFrame(columns=['BSC','BSC Name','Cell Name','MCC','MNC','LAC','CI','NCC','BCC','BCCH','Target BSC Name','Target Cell Name','Target MCC','Target MNC','Target LAC','Target CI','Target NCC','Target BCC','Target BCCH','DIR','AWOFFSET','BQOFFSET','HIHYST','LOHYST','CS'])
        # ************************************* 2G External (BSC Ericson) **************************************#
        finalEricBSC2gExternal_df=pd.DataFrame(columns=['BSC','Name','LAC','CELL ID','CGI','BSIC','BCCHNO'])
        # ************************************** 3G to 2G (RNC Ericson) ***************************************#
        finalEricRNC3gto2g_df=pd.DataFrame(columns=['MO','GsmRelationId','mobilityRelationType','qOffset1sn','selectionPriority','RNC Location','RNC Name','RNC ID'])        
        # ************************************** 2G External(RNC Ericson) **************************************#
        finalEricRNC2gExternal_df=pd.DataFrame(columns=['ExternalGsmCellId','bandIndicator','bcc','bcchFrequency','cellIdentity','individualOffset','lac','maxTxPowerUl','ncc','qRxLevMin','ExtCELL-RNC','RNC Location','RNC Name','RNC ID'])
        # ******************************************************************************************************#
        # ******************************************************************************************************#
        with pd.ExcelWriter(gsmCddAddress,engine='xlsxwriter') as writer:
            finalCell_df.to_excel(writer,sheet_name='Cell',index=False) 
            finalRedLines_df.to_excel(writer,sheet_name='RED-LINES',index=False) 
            finalgCellPrieutransys_df.to_excel(writer,sheet_name='GCELLPRIEUTRANSYS',index=False) 
            finalgcellccutransys_df.to_excel(writer,sheet_name='GCELLCCUTRANSYS',index=False) 
            finalgCellhoba_df.to_excel(writer,sheet_name='GCELLHOBASIC',index=False) 
            finalG2gNcell_df.to_excel(writer,sheet_name='G2GNCELL',index=False) 
            finalG3gNcell_df.to_excel(writer,sheet_name='G3GNCELL',index=False) 
            finalGLteNcell_df.to_excel(writer,sheet_name='GLTENCELL',index=False)
            finalgExt2Gcell_df.to_excel(writer,sheet_name='GEXT2GCELL',index=False)
            finalgExt3Gcell_df.to_excel(writer,sheet_name='GEXT3GCELL',index=False)
            finalgExtLteCell_df.to_excel(writer,sheet_name='GEXTLTECELL',index=False)
            finaluExt2Gcell_df.to_excel(writer,sheet_name='UEXT2GCELL (RNC Huawei)',index=False)
            finalu2gNcell_df.to_excel(writer,sheet_name='U2GNCELL (RNC Huawei)',index=False)
            finalEricBSC2gto2g_df.to_excel(writer,sheet_name='2G to 2G (BSC Ericson)',index=False)
            finalEricBSC2gExternal_df.to_excel(writer,sheet_name='2G External (BSC Ericson)',index=False)
            finalEricRNC3gto2g_df.to_excel(writer,sheet_name='3G to 2G (RNC Ericson)',index=False)
            finalEricRNC2gExternal_df.to_excel(writer,sheet_name='2G External(RNC Ericson)',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def huaweiUmtsCDDEmpty(siteName:str,umtsCddAddress:str):
    try:
        # ****************************************** NodeB Parameters ******************************************#
        finalNodebParameters_df=pd.DataFrame(columns=['Region','Province','City','Node Name','SITE_ID_3G','Scheduling Method','16QAM Switch','DynCodeSw','HSPAPLUSSWITCH','RNC ID','NE Type','UL CE  (Planed)','DL CE  (Planed)'])
        # ********************************************** RED-LINES *********************************************#
        finalRedLines_df=pd.DataFrame(columns=['Command'])
        # ************************************* NODEBMULTICELLGRP (H NODE) *************************************#
        finalNodebMultiCellGRP_df=pd.DataFrame(columns=['NodeB','Sector','NODEBMULTICELLGRP','Command'])
        # *********************************** NODEBMULTICELLGRPITEM (H NODE) ***********************************#
        finalNodebMultiCellGRPItem_df=pd.DataFrame(columns=['NodeB','CELLNAME','MULTICELLGRPID','ULOCELLID','Command'])
        # *************************************** UCELL Radio Parameters ***************************************#
        finalUCellRadioParameters_df=pd.DataFrame(columns=['Cell Name','MCC','MNC','LAC','RAC','CI','PSCRAMBCODE','RRU Type','SAC','URAID','Locall cellID','service priority group','E Tilt','URANUM','PCPICHPOWER','MAXTXPOWER','SSCHPOWER','PSCHPOWER','BCHPOWER','TCELL','UARFCNDOWNLINK','UARFCNUPLINK','DLCONVAMRTHD','HSSCCHCODENUM','CONSTANTVALUE','POWEROFFSETPPM','CELLINDIVIDUALOFFSET(CIO)','QQUALMIN','QRXLEVMIN','MAXALLOWEDULTXPOWER','treselections','IDLESINTERSEARCH','IDLESINTRASEARCH','SSEARCHRAT','IDLEQHYST1S','IDLEQHYST2S','ALLOCCODEMODE','MAXHSUPAUSERNUM','MAXHSDPAUSERNUM','HSPDSCHMAXCODENUM','HSPDSCHMINCODENUM','InterRATCSThd2DEcN0','InterRATCSThd2FEcN0','InterRATR99PsThd2DEcN0','InterRATR99PsThd2FEcN0','InterRATHThd2DEcN0','InterRATHThd2FEcN0','InterRATCSThd2DRSCP','InterRATCSThd2FRSCP','InterRATR99PsThd2DRSCP','InterRATR99PsThd2FRSCP','InterRATHThd2DRSCP','InterRATHThd2FRSCP','TargetRatCsThd','TargetRatR99PsThd'])
        # ******************************************* UINTERFREQNCELL ******************************************#
        finalUInterFreqNcell_df=pd.DataFrame(columns=['RNCID','CELLNAME','CELLID','NCELLNAME','NCELLRNCID','NCELLID','IDLEQOFFSET2SN','Command'])
        # ******************************************* UINTRAFREQNCELL ******************************************#
        finalUIntraFreqNcell_df=pd.DataFrame(columns=['RNCID','CELLNAME','CELLID','NCELLNAME','NCELLRNCID','NCELLID','Command'])
        # ****************************************** UCELLFSTDRMTIMER ******************************************#
        finalUCellFstdrmtimet_df=pd.DataFrame(columns=['LOGICRNCID','CELLNAME','CELLID','PSINACTTMRFORPREFSTDRM','Command'])
        # ********************************************** U2GNCELL **********************************************#
        finalU2GNcell_df=pd.DataFrame(columns=['RNCID','CELLNAME','CELLID','BSC','GSMCELLNAME','GSMCELLINDEX','Command'])
        # ********************************************* UEXT2GCELL *********************************************#
        finalUExt2GCell_df=pd.DataFrame(columns=['RNC','LOGICRNCID','GSMCELLINDEX','GSMCELLNAME','MCC','MNC','CNOPGRPINDEX','LAC','CFGRACIND','CID','NCC','BCC','BCCHARFCN','RATCELLTYPE','USEOFHCS','Command'])
        # ********************************************* UEXT3GCELL *********************************************#
        finalUext3GCell_df=pd.DataFrame(columns=['RNCID','NRNCID','CELLID','CELLNAME','PSCRAMBCODE','BANDIND','UARFCNDOWNLINK','LAC','Command'])
        # ***************************************** UCELLNFREQPRIOINFO *****************************************#
        finalUcellNfreqPrioinfo_df=pd.DataFrame(columns=['LOGICRNCID','CELLNAME','CELLID','EARFCN','NPRIORITY','EMEASBW','Command'])
        # ********************************************** ULTECELL **********************************************#
        finalLteCell_df=pd.DataFrame(columns=['RNC','LTECELLINDEX','LTECELLNAME','EUTRANCELLID','MCC','MNC','TAC','CELLPHYID','LTEBAND','LTEARFCN','Command'])
        # ********************************************* ULTENCELL **********************************************#
        finalULteNcell_df=pd.DataFrame(columns=['RNCID','CELLNAME','CELLID','LTECELLNAME','LTECELLINDEX','Command'])
        # ******************************************** UCELLHOCOMM *********************************************#
        finalUcellHocomm_df=pd.DataFrame(columns=['LOGICRNCID','CELLNAME','CELLID','HO_UMTS_TO_LTE_FAST_RETURN_SWITCH','PERFENH_PS_FAST_RETURN_LTE_SWITCH','Command'])
        # *************************************** GEXT3GCELL (Huawei BSC) **************************************#
        finalHuaweiBscGext3Gcell_df=pd.DataFrame(columns=['BSC','EXT3GCELLNAME','MCC','MNC','LAC','CI','RNCID','DF','SCRAMBLE','DIVERSITY','UTRANCELLTYPE','Command'])
        # **************************************** G3GNCELL (Huawei BSC) ***************************************#
        finalHuaweiBscG3Ncell_df=pd.DataFrame(columns=['BSC','SRC3GNCELLNAME','NBR3GNCELLNAME','Command'])
        # ************************************ GCELLCCUTRANSYS (Huawei BSC) ************************************#
        finalHuaweiBscGcellCutranSys_df=pd.DataFrame(columns=['BSC','CELL','QI','QP','QC','FDDQMIN','FDDQMINOFFSET','FDDQOFF','FDDRSCPMIN','Command'])
        # ************************************ UtranRelation (Ericsson RNC) ************************************#
        finalEricssonRncUtranRelation_df=pd.DataFrame(columns=['Source','UtranRelationId','mobilityRelationType','qOffset1sn','qOffset2sn','selectionPriority','loadSharingCandidate','RNC Location','Source RNC Name','RNC ID','Target RNC Name','Relation Type'])
        # ********************************** ExternalUtranCell(Ericsson RNC) ***********************************#
        finalEricssonRncExternalUtran_df=pd.DataFrame(columns=['ExternalUtranCellId','cId','uarfcnDl','uarfcnUl','individualOffset','lac','rac','maxTxPowerUl','primaryCpichPower','primaryScramblingCode','qQualMin','qRxLevMin','External RNC','ExtCell-RNC','RNC Location','RNC Name','RNC ID'])
        # *************************************** Relation (Ericsson BSC) **************************************#
        finalEricssonBscRelation_df=pd.DataFrame(columns=['GSM_Cell','UMTS_Cell','UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)','FDDARFCN','SCRCODE','UTRANID (MCC-MNC-LAC-CI-RNC)','LAC','CI','RNC ID','BSC Name','Comment'])
        # ******************************************************************************************************#
        # ******************************************************************************************************#
        with pd.ExcelWriter(umtsCddAddress,engine='xlsxwriter') as writer:
            finalNodebParameters_df.to_excel(writer,sheet_name='NodeB Parameters',index=False) 
            finalRedLines_df.to_excel(writer,sheet_name='RED-LINES',index=False) 
            finalNodebMultiCellGRP_df.to_excel(writer,sheet_name='NODEBMULTICELLGRP (H NODE)',index=False) 
            finalNodebMultiCellGRPItem_df.to_excel(writer,sheet_name='NODEBMULTICELLGRPITEM (H NODE)',index=False) 
            finalUCellRadioParameters_df.to_excel(writer,sheet_name='UCELL Radio Parameters',index=False) 
            finalUInterFreqNcell_df.to_excel(writer,sheet_name='UINTERFREQNCELL',index=False) 
            finalUIntraFreqNcell_df.to_excel(writer,sheet_name='UINTRAFREQNCELL',index=False) 
            finalUCellFstdrmtimet_df.to_excel(writer,sheet_name='UCELLFSTDRMTIMER',index=False)
            finalU2GNcell_df.to_excel(writer,sheet_name='U2GNCELL',index=False)
            finalUExt2GCell_df.to_excel(writer,sheet_name='UEXT2GCELL',index=False)
            finalUext3GCell_df.to_excel(writer,sheet_name='UEXT3GCELL',index=False)
            finalUcellNfreqPrioinfo_df.to_excel(writer,sheet_name='UCELLNFREQPRIOINFO',index=False)
            finalLteCell_df.to_excel(writer,sheet_name='ULTECELL',index=False)
            finalULteNcell_df.to_excel(writer,sheet_name='ULTENCELL',index=False)
            finalUcellHocomm_df.to_excel(writer,sheet_name='UCELLHOCOMM',index=False)
            finalHuaweiBscGext3Gcell_df.to_excel(writer,sheet_name='GEXT3GCELL (Huawei BSC)',index=False)
            finalHuaweiBscG3Ncell_df.to_excel(writer,sheet_name='G3GNCELL (Huawei BSC)',index=False)
            finalHuaweiBscGcellCutranSys_df.to_excel(writer,sheet_name='GCELLCCUTRANSYS (Huawei BSC)',index=False)
            finalEricssonRncUtranRelation_df.to_excel(writer,sheet_name='UtranRelation (Ericsson RNC)',index=False)
            finalEricssonRncExternalUtran_df.to_excel(writer,sheet_name='ExternalUtranCell(Ericsson RNC)',index=False)
            finalEricssonBscRelation_df.to_excel(writer,sheet_name='Relation (Ericsson BSC)',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def huaweiLteCDDEmpty(siteName:str,lteCddAddress:str):
    try:
        # ***************************************** E-NodeB Parameters *****************************************#
        finalEnodeBParameters_df=pd.DataFrame(columns=['eNodeB ID','UtranCsfbSwitch','GeranCsfbSwitch','UtranServiceHoSwitch','GeranServiceHoSwitch','UtranPsHoSwitch','GeranPsHoSwitch','UtranRedirectSwitch','EUTRANVOIPSUPPORTSWITCH','INTRAFREQCOVERHOSWITCH','INTRARATANRAUTODELSWITCH','INTRARATEVENTANRSWITCH'])
        # ********************************************* RED-LINES **********************************************#
        finalRedLines_df=pd.DataFrame(columns=['Command'])
        # ********************************************* BASE-LINE **********************************************#
        finalBaseLine_df=pd.DataFrame(columns=['Command'])
        # ***************************************** RRCCONNSTATETIMER ******************************************#
        finalRrcConnStateTimer_df=pd.DataFrame(columns=['NODE','UEINACTIVETIMER','Command'])
        # *************************************** CELL Radio Parameters ****************************************# 
        finalCellRadioParameters_df=pd.DataFrame(columns=['4G Site ID','4G Transmitter ID','Cell Name','4G Local Cell ID','LTE BAND','TxRxMode','downlink EARFCN','PCI','Root sequence','TAC','Cell Radius','Subframe assignment','Special subframe patterns','Cell FDD TDD indication','power','CSFBHOUTRANTIMETOTRIG','CSFBHOGERANTIMETOTRIG','CSFBHOUTRANB1THDRSCP','CSFBHOUTRANB1THDECN0','CSFBHOGERANB1THD','QRXLEVMIN(ADD CELLSEL)','QRXLEVMIN(ADD CELLRESEL)','SNONINTRASEARCHCFGIND','SNONINTRASEARCH','THRSHSERVLOW','CELLRESELPRIORITY (MOD CELLRESEL)','PMAXCFGIND','SINTRASEARCHCFGIND','SINTRASEARCH','CELLRESELPRIORITYCFGIND','CELLRESELPRIORITY(ADD UTRANNFREQ)','QRxLevMin (ADD UTRANNFREQ)','THRESHXLOW','SPEEDSTATESFCFGIND','INTERRATHOCOMMGROUPID','INTERRATHOA1THDRSRP','INTERRATHOA2THDRSRP','INTERRATHOUTRANGROUPID','INTERRATHOUTRANB1THDRSCP','INTERRATHOUTRANB1HYST','INTERRATHOUTRANB1TIMETOTRIG','CellReselPriority (ADD GERANNFREQGROUP)','QRxLevMin (ADD GERANNFREQGROUP)'])
        # ******************************************* CELLALGOSWITCH *******************************************#
        finalCellAlgoSwitch_df=pd.DataFrame(columns=['4G Site ID','4G Transmitter ID','Cell Name','4G Local Cell ID','CQIADJALGOSWITCH','FREQPRIORIFBLINDHOSWITCH','FREQSELSWITCH','HORASWITCH','INNERLOOPPUCCHSWITCH','INNERLOOPPUSCHSWITCH','MRCIRCADPTSWITCH','PDCCHPCSWITCH','PUCCHSWITCH','SINRADJUSTSWITCH','SMARTPREALLOCATIONSWITCH','SRSALGOSWITCH','UlJointReceptionSwitch','UNSYNCRASWITCH',' RACH algorithm switch'])
        # ******************************************** CELLHOPARACFG *******************************************#
        finalCellHoparacfg_df=pd.DataFrame(columns=['4G Site Name','4G cell Name','BlindHoSwitch','UtranPsHoSwitch','UtranSrvccSwitch','GeranSrvccSwitch','UtranRedirectSwitch','GeranRedirectSwitch','InterFreqCoverHoSwitch'])
        # ************************************************ ANR *************************************************#
        finalAnr_df=pd.DataFrame(columns=['4G Site Name','4G cell Name','IntraRatEventAnrSwitch','IntraRatFastAnrSwitch','IntraRatAnrAutoDelSwitch','UtranEventAnrSwitch','GeranEventAnrSwitch','UtranFastAnrSwitch','GeranFastAnrSwitch','CdmaFastAnrSwitch','UtranAutoNrtDeleteSwitch','GeranAutoNrtDeleteSwitch','CdmaAutoNrtDeleteSwitch','ExtendIntraRatAnrSwitch','CdmaEventAnrSwitch','MlbBasedEventAnrSwitch','IntraRatNoHoSetAnrSwitch','IntraRatDoubleThdAnrSwitch','ServiceBasedEventAnrSwitch','ServiceReqEventAnrSwitch','IntraRatEnhancedEventAnrSwitch'])
        # ********************************************* CELLRESEL **********************************************#
        finalCellResel_df=pd.DataFrame(columns=['eNodeB Name','LOCALCELLID','QHYST','SPEEDDEPRESELCFGIND','TEVALUATION','THYSTNORMAL','NCELLCHANGEMEDIUM','NCELLCHANGEHIGH','QHYSTSFMEDIUM','QHYSTSFHIGH','SNONINTRASEARCHCFGIND','SNONINTRASEARCH','THRSHSERVLOW','CELLRESELPRIORITY','QRXLEVMIN','PMAXCFGIND','SINTRASEARCHCFGIND','SINTRASEARCH','MEASBANDWIDTHCFGIND','TRESELEUTRAN','SPEEDSTATESFCFGIND','TRESELEUTRANSFMEDIUM','TRESELEUTRANSFHIGH','NEIGHCELLCONFIG','PRESENCEANTENNAPORT1','SINTRASEARCHQ','SNONINTRASEARCHQ','THRSHSERVLOWQCFGIND','QQUALMINCFGIND','QQUALMIN'])
        # ********************************************** PDSCHCFG **********************************************#
        finalPdschcfg_df=pd.DataFrame(columns=['NODE','CELLNAME','LOCALCELLID','REFERENCESIGNALPWR','PB','REFERENCESIGNALPWRMARGIN','Command'])
        # ******************************************* GERANNFREQGROUP ******************************************#
        finalGeRannFreqGroup_df=pd.DataFrame(columns=['NODE','CELLNAME','LOCALCELLID','BCCHGROUPID','STARTINGARFCN','GERANVERSION','QRXLEVMIN','THRESHXHIGH','THRESHXLOW','Command'])
        # **************************************** GERANNFREQGROUPARFCN ****************************************#
        finalGeRannFreqGroupArfcn_df=pd.DataFrame(columns=['NODE','CELLNAME','LOCALCELLID','BCCHGROUPID','GERANARFCN','Command'])
        # **************************************** GERANEXTERNALCELL ****************************************#
        finalGeRanExternalCell_df=pd.DataFrame(columns=['NODE','CELLNAME','GERANCELLID','LAC','GERANARFCN','NETWORKCOLOURCODE','BASESTATIONCOLOURCODE','Command'])
        # ********************************************* GERANNCELL *********************************************#
        finalGeRannCell_df=pd.DataFrame(columns=['NODE','LOCALCELLNAME','LOCALCELLID','LAC','NEIGHBOURCELLNAME','GERANCELLID','NORMVFLAG','BLINDHOPRIORITY','OVERLAPIND','Command'])
        # ********************************************* UTRANNFREQ *********************************************#
        finalUtRanFreq_df=pd.DataFrame(columns=['NODE','CELLNAME','LOCALCELLID','UTRANDLARFCN','CELLRESELPRIORITY','QQUALMIN','SRVCCPRIORITY','THRESHXLOW','Command'])
        # ***************************************** UTRANEXTERNALCELL ******************************************#
        finalUtRanExternalCell_df=pd.DataFrame(columns=['NODE','RNCID','CELLNAME','CELLID','UTRANDLARFCN','PSCRAMBCODE','LAC','CSPSHOIND','Command'])
        # ********************************************* UTRANNCELL *********************************************#
        finalUtRannCell_df=pd.DataFrame(columns=['NODE','LOCALCELLNAME','LOCALCELLID','RNCID','NEIGHBOURCELLNAME','CELLID','BLINDHOPRIORITY','OVERLAPIND','Command'])
        # ************************************** GEXTLTECELL (Huawei BSC) **************************************#
        finalHuaweiBscGextLteCell_df=pd.DataFrame(columns=['BSC','EXTLTECELLNAME','MCC','MNC','ENODEBTYPE','CI','TAC','FREQ','PCID','EUTRANTYPE','Command'])
        # *************************************** GLTENCELL (Huawei BSC) ***************************************#
        finalHuaweiBscGLteNCell_df=pd.DataFrame(columns=['BSC','SRCLTENCELLNAME','NBRLTENCELLNAME','Command'])
        # **************************************** ULTECELL (Huawei RNC) ***************************************#
        finalHuaweiRncULteCell_df=pd.DataFrame(columns=['RNC','LTECELLINDEX','LTECELLNAME','EUTRANCELLID','MCC','MNC','TAC','CELLPHYID','LTEBAND','LTEARFCN','Command'])
        # *************************************** ULTENCELL (Huawei RNC) ***************************************#
        finalHuaweiRncULteNCell_df=pd.DataFrame(columns=['RNCID','CELLNAME','CELLID','LTECELLNAME','LTECELLINDEX','Command'])
        # ***************************************** Carrier Aggrigate ******************************************#
        finalCarrierAggrigate_df=pd.DataFrame(columns=['Node','Command'])
        # ******************************************************************************************************#
        # ******************************************************************************************************#
        with pd.ExcelWriter(lteCddAddress,engine='xlsxwriter') as writer:
            finalEnodeBParameters_df.to_excel(writer,sheet_name='E-NodeB Parameters',index=False)
            finalRedLines_df.to_excel(writer,sheet_name='RED-LINES',index=False)
            finalBaseLine_df.to_excel(writer,sheet_name='BASE-LINE',index=False)
            finalRrcConnStateTimer_df.to_excel(writer,sheet_name='RRCCONNSTATETIMER',index=False)
            finalCellRadioParameters_df.to_excel(writer,sheet_name='CELL Radio Parameters',index=False)
            finalCellAlgoSwitch_df.to_excel(writer,sheet_name='CELLALGOSWITCH',index=False)
            finalCellHoparacfg_df.to_excel(writer,sheet_name='CELLHOPARACFG',index=False)
            finalAnr_df.to_excel(writer,sheet_name='ANR',index=False)
            finalCellResel_df.to_excel(writer,sheet_name='CELLRESEL',index=False)
            finalPdschcfg_df.to_excel(writer,sheet_name='PDSCHCFG',index=False)
            finalGeRannFreqGroup_df.to_excel(writer,sheet_name='GERANNFREQGROUP',index=False)
            finalGeRannFreqGroupArfcn_df.to_excel(writer,sheet_name='GERANNFREQGROUPARFCN',index=False)
            finalGeRanExternalCell_df.to_excel(writer,sheet_name='GERANEXTERNALCELL',index=False)
            finalGeRannCell_df.to_excel(writer,sheet_name='GERANNCELL',index=False)
            finalUtRanFreq_df.to_excel(writer,sheet_name='UTRANNFREQ',index=False)
            finalUtRanExternalCell_df.to_excel(writer,sheet_name='UTRANEXTERNALCELL',index=False)
            finalUtRannCell_df.to_excel(writer,sheet_name='UTRANNCELL',index=False)
            finalHuaweiBscGextLteCell_df.to_excel(writer,sheet_name='GEXTLTECELL (Huawei BSC)',index=False)
            finalHuaweiBscGLteNCell_df.to_excel(writer,sheet_name='GLTENCELL (Huawei BSC)',index=False)
            finalHuaweiRncULteCell_df.to_excel(writer,sheet_name='ULTECELL (Huawei RNC)',index=False)
            finalHuaweiRncULteNCell_df.to_excel(writer,sheet_name='ULTENCELL (Huawei RNC)',index=False)
            finalCarrierAggrigate_df.to_excel(writer,sheet_name='Carrier Aggrigate',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def huaweiGsmCGIEmpty(siteName:str,gsmCgiAddress:str):
    try:
        finalGsmCgi_df=pd.DataFrame(columns=['LAC','CID','BSC Name','Home BSC DPC 1','Call source name','LA cell name','Lat.','Long.'])
        finalGsmCgi_df.to_excel(gsmCgiAddress,sheet_name='2G CGI',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def huaweiUmtsCGIEmpty(siteName:str,umtsCgiAddress:str):
    try:
        finalUmtsCgi_df=pd.DataFrame(columns=['RNC_Name','RNC ID','Utran CELL_ID(SAI)','Call Source','UtranCell_NAME','LAC','Lat.','Long.'])
        finalUmtsCgi_df.to_excel(umtsCgiAddress,sheet_name='3G CGI',index=False)
        return('ResponceOK.')
    except:return('ValueError')

def huaweiGsmCDD(siteName:str,gsmCddAddress:str,neighbourDataDict:list,siteDataDict:list,gsmDataDict:list,umtsDataDict:list,lteDataDict:list,umtsFreqDict:list,urfcnDlList:list,urfcnUlList:list,lteFreqDict:list,earfcnDlList:list,earfcnUlList:list):
    # try:
        gsmMsg=''
        umtsFreq_df=pd.DataFrame(umtsFreqDict)
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        lteFreq_df=pd.DataFrame(lteFreqDict)
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        neighbourData_df=pd.DataFrame(neighbourDataDict)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        if ((len(gsmData_df)>0)&(siteName in list(dict.fromkeys(list(gsmData_df['gsmSiteName']))))):
            # ************************************************ Cell ************************************************#
            cell_df=gsmData_df[gsmData_df['gsmSiteName']==siteName].copy()
            cell_df[['Hoping type','CRH','CRO','PT','LAYER','POWT 900','POWT 1800','POWL','TO','RXMIN (900)','RXMIN (1800)','FMSMAXOPCC (900)','FMSMAXOPCC(1800)','MAXTA','HRATESPT (Support Half Rate)','RLT','ACCMIN']]=['BASEBAND',6,0,0,3,20,20,0,0,'5 (-105)','15 (-95)','5( 33dBm)','0 (30dBm)',63,'yes',28,-105]
            cell_df.loc[(cell_df['BCCH900']==''),'BCCH900']=-1
            cell_df.loc[(cell_df['BCCH1800']==''),'BCCH1800']=-1
            cell_df.loc[(cell_df['HSN900']==''),'HSN900']=-1
            cell_df.loc[(cell_df['HSN1800']==''),'HSN1800']=-1
            cell_df['NCC']=cell_df['BSIC'].apply(int)//10
            cell_df['BCC']=cell_df['BSIC'].apply(int)%10
            cell_df.rename(columns={'gsmSiteName':'Site Name','CellName':'Cell Name','CellID':'Cell ID','MAL900':'MAL 900','MAL1800':'MAL 1800','HSN900':'HSN (900)','HSN1800':'HSN (1800)','CallSource':'RZ'},inplace=True)
            finalCell_df=cell_df.reindex(columns=['BSC','Cell Name','Site Name','Cell ID','LAC','NCC','BCC','BCCH900','BCCH1800','HSN (900)','HSN (1800)','Hoping type','MAL 900','MAL 1800','RZ','CRH','CRO','PT','LAYER','POWT 900','POWT 1800','POWL','TO','RXMIN (900)','RXMIN (1800)','FMSMAXOPCC (900)','FMSMAXOPCC(1800)','MAXTA','HRATESPT (Support Half Rate)','RLT','ACCMIN'])
            finalCell_df=finalCell_df.sort_values('Cell Name')
            finalCell_df['Cell ID']=finalCell_df['Cell ID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['LAC']=finalCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['BCCH900']=finalCell_df['BCCH900'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['BCCH1800']=finalCell_df['BCCH1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['HSN (900)']=finalCell_df['HSN (900)'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['HSN (1800)']=finalCell_df['HSN (1800)'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['MAL 900']=finalCell_df['MAL 900'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df['MAL 1800']=finalCell_df['MAL 1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCell_df=finalCell_df.drop_duplicates()
            finalCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* RED-LINES **********************************************#
            redLines_df=pd.DataFrame(columns=['Command'])
            for item in list(dict.fromkeys(list(gsmData_df.loc[(gsmData_df['gsmSiteName']==siteName),'CellName']))):
                tempRedLines_df=pd.DataFrame(columns=['Command'])
                tempRedLines_df.loc[0,'Command']='SET GCELLBASICPARA:IDTYPE=BYNAME,CELLNAME="{}",MAXTA=63,RXMIN=5;'.format(item)
                tempRedLines_df.loc[1,'Command']='SET GCELLCCBASIC:IDTYPE=BYNAME,CELLNAME="{}",SAMULFRM=28,AFRSAMULFRM=28,AHRSAMULFRM=28,AFRDSBLCNT=28_Times,AHRDSBLCNT=28_Times,RLT=28_Times;'.format(item)
                tempRedLines_df.loc[2,'Command']='SET GCELLCCAD:IDTYPE=BYNAME,CELLNAME="{}",MAXTADROPCALLTHRESHOLD=63;'.format(item)
                tempRedLines_df.loc[3,'Command']='SET GCELLHOEMG:IDTYPE=BYNAME,CELLNAME="{}",TALIMIT=62;'.format(item)
                tempRedLines_df.loc[4,'Command']='SET GCELLCCACCESS:IDTYPE=BYNAME,CELLNAME="{}",RACHACCLEV=-118;'.format(item)
                redLines_df=pd.concat([redLines_df,tempRedLines_df],axis=0)
            finalRedLines_df=redLines_df.reindex(columns=['Command'])
            finalRedLines_df=finalRedLines_df.drop_duplicates()
            finalRedLines_df.reset_index(inplace=True,drop=True)
            # ***************************************** GCELLPRIEUTRANSYS ******************************************#
            gCellPrieutransys_df=gsmData_df[gsmData_df['gsmSiteName']==siteName].copy()
            gCellPrieutransys_df[['GERANPRI','UTRANPRI','EUTRANPRI','SI2QUATEROPTFORLTESW']]=[1,3,5,'ON']
            gCellPrieutransys_df.rename(columns={'CellName':'CELLNAME'},inplace=True)
            if len(gCellPrieutransys_df['CELLNAME'])>0:gCellPrieutransys_df['Command']='SET GCELLPRIEUTRANSYS:IDTYPE=BYNAME,CELLNAME="'+gCellPrieutransys_df['CELLNAME']+'",GERANPRI='+gCellPrieutransys_df['GERANPRI'].apply(int).apply(str)+',UTRANPRI='+gCellPrieutransys_df['UTRANPRI'].apply(int).apply(str)+',EUTRANPRI='+gCellPrieutransys_df['EUTRANPRI'].apply(int).apply(str)+',SI2QUATEROPTFORLTESW='+gCellPrieutransys_df['SI2QUATEROPTFORLTESW']+';'
            finalgCellPrieutransys_df=gCellPrieutransys_df.reindex(columns=['BSC','CELLNAME','GERANPRI','UTRANPRI','EUTRANPRI','SI2QUATEROPTFORLTESW','Command'])
            finalgCellPrieutransys_df=finalgCellPrieutransys_df.sort_values('CELLNAME')
            finalgCellPrieutransys_df=finalgCellPrieutransys_df.drop_duplicates()
            finalgCellPrieutransys_df.reset_index(inplace=True,drop=True)
            # ******************************************* GCELLCCUTRANSYS ******************************************#
            gcellccutransys_df=finalgCellPrieutransys_df[['BSC','CELLNAME']].copy()
            gcellccutransys_df[['QI','QP','QC','FDDQMIN','FDDQMINOFFSET','FDDQOFF','FDDRSCPMIN']]=[7,7,7,4,0,0,4]
            gcellccutransys_df.rename(columns={'CELLNAME':'CELL'},inplace=True)
            if len(gcellccutransys_df['CELL'])>0:gcellccutransys_df['Command']='SET GCELLCCUTRANSYS:IDTYPE=BYNAME,CELLNAME="'+gcellccutransys_df['CELL']+'",QI='+gcellccutransys_df['QI'].apply(int).apply(str)+',FDDQOFF='+gcellccutransys_df['FDDQOFF'].apply(int).apply(str)+',FDDRSCPMIN="'+gcellccutransys_df['FDDRSCPMIN'].apply(int).apply(str)+'",FDDQMIN='+gcellccutransys_df['FDDQMIN'].apply(int).apply(str)+',FDDQMINOFFSET='+gcellccutransys_df['FDDQMINOFFSET'].apply(int).apply(str)+',QP='+gcellccutransys_df['QP'].apply(int).apply(str)+',QSEARCHC=15;'
            finalgcellccutransys_df=gcellccutransys_df.reindex(columns=['BSC','CELL','QI','QP','QC','FDDQMIN','FDDQMINOFFSET','FDDQOFF','FDDRSCPMIN','Command'])
            finalgcellccutransys_df=finalgcellccutransys_df.drop_duplicates()
            finalgcellccutransys_df.reset_index(inplace=True,drop=True)
            # ******************************************** GCELLHOBASIC ********************************************#
            gCellhoba_df=finalgCellPrieutransys_df[['BSC','CELLNAME']].copy()
            gCellhoba_df[['INTERRATINBSCHOEN','INTERRATCELLRESELEN','LTECELLRESELEN']]=['YES','YES','YES']
            if len(gCellhoba_df['CELLNAME'])>0:gCellhoba_df['Command']='SET GCELLHOBASIC:IDTYPE=BYNAME,CELLNAME="'+gCellhoba_df['CELLNAME']+'",INTERRATINBSCHOEN='+gCellhoba_df['INTERRATINBSCHOEN']+',INTERRATCELLRESELEN='+gCellhoba_df['INTERRATCELLRESELEN']+',LTECELLRESELEN='+gCellhoba_df['LTECELLRESELEN']+';'
            finalgCellhoba_df=gCellhoba_df.reindex(columns=['BSC','CELLNAME','INTERRATINBSCHOEN','INTERRATCELLRESELEN','LTECELLRESELEN','Command'])
            g2gNcell_df=neighbourData_df[['SourceCellName','DestinationCellName']].copy()
            finalgCellhoba_df=finalgCellhoba_df.drop_duplicates()
            finalgCellhoba_df.reset_index(inplace=True,drop=True)
            # ********************************************** G2GNCELL **********************************************#
            g2gNcell_df=neighbourData_df[['SourceCellName','DestinationCellName']].copy()
            g2gNcell_df.reset_index(inplace=True,drop=True)
            g2gNcell_df.rename(columns={'SourceCellName':'SRC2GNCELLNAME','DestinationCellName':'NBR2GNCELLNAME'},inplace=True)
            g2gNcell_df=g2gNcell_df.merge(gsmData_df[['CellName','BSC']].copy(),how='inner',left_on='SRC2GNCELLNAME',right_on='CellName')
            g2gNcell_df.rename(columns={'BSC':'SourceBSC'},inplace=True)
            g2gNcell_df=(g2gNcell_df[['SRC2GNCELLNAME','SourceBSC','NBR2GNCELLNAME']].copy()).merge(gsmData_df[['CellName','BSC']].copy(),how='inner',left_on='NBR2GNCELLNAME',right_on='CellName')
            g2gNcell_df.rename(columns={'BSC':'TargetBSC'},inplace=True)
            if len(g2gNcell_df['SRC2GNCELLNAME'])>0:g2gNcell_df['Command']='ADD G2GNCELL:IDTYPE=BYNAME,SRC2GNCELLNAME="'+g2gNcell_df['SRC2GNCELLNAME']+'",NBR2GNCELLNAME="'+g2gNcell_df['NBR2GNCELLNAME']+'",NCELLTYPE=HANDOVERNCELL,SRCHOCTRLSWITCH=HOALGORITHM1;'
            g2gNcell_df=g2gNcell_df[(g2gNcell_df['SourceBSC'].str[-1]=='H')].copy()
            finalG2gNcell_df=g2gNcell_df.reindex(columns=['SRC2GNCELLNAME','NBR2GNCELLNAME','Command'])
            finalG2gNcell_df=finalG2gNcell_df.sort_values('SRC2GNCELLNAME')            
            finalG2gNcell_df=finalG2gNcell_df.drop_duplicates()
            finalG2gNcell_df.reset_index(inplace=True,drop=True)
            # ********************************************** G3GNCELL **********************************************#
            g3gNcell_df=neighbourData_df.loc[((neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)),['SourceCellName','DestinationCellName']].copy()
            g3gNcell_df.reset_index(inplace=True,drop=True)
            for SourceItem in list(dict.fromkeys((list(g3gNcell_df['SourceCellName'])+list(g3gNcell_df['DestinationCellName'])))):
                for DestinationItem in list(dict.fromkeys((list(g3gNcell_df['SourceCellName'])+list(g3gNcell_df['DestinationCellName'])))):
                    if SourceItem==DestinationItem:g3gNcell_df.loc[len(g3gNcell_df['SourceCellName']),['SourceCellName','DestinationCellName']]=[SourceItem,DestinationItem]
            g3gNcell_df=g3gNcell_df.merge(umtsData_df[['CellName','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            g3gNcell_df.rename(columns={'SourceCellName':'SRC3GNCELLNAME','CellName':'NBR3GNCELLNAME'},inplace=True)
            if len(g3gNcell_df['SRC3GNCELLNAME'])>0:g3gNcell_df['Command']='ADD G3GNCELL:IDTYPE=BYNAME,SRC3GNCELLNAME="'+g3gNcell_df['SRC3GNCELLNAME']+'",NBR3GNCELLNAME="'+g3gNcell_df['NBR3GNCELLNAME']+'";'
            g3gNcell_df=g3gNcell_df[((g3gNcell_df['SRC3GNCELLNAME']).isin(list(gsmData_df['CellName'])))].copy() 
            finalG3gNcell_df=g3gNcell_df.reindex(columns=['SRC3GNCELLNAME','NBR3GNCELLNAME','Command'])
            finalG3gNcell_df=finalG3gNcell_df.sort_values('SRC3GNCELLNAME')
            finalG3gNcell_df=finalG3gNcell_df.drop_duplicates()
            finalG3gNcell_df.reset_index(inplace=True,drop=True)
            # ********************************************** GLTENCELL **********************************************#
            gLteNcell_df=neighbourData_df.loc[((neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)),['SourceCellName','DestinationCellName']].copy()
            gLteNcell_df.reset_index(inplace=True,drop=True)
            for SourceItem in list(dict.fromkeys((list(gLteNcell_df['SourceCellName'])+list(gLteNcell_df['DestinationCellName'])))):
                for DestinationItem in list(dict.fromkeys((list(gLteNcell_df['SourceCellName'])+list(gLteNcell_df['DestinationCellName'])))):
                    if SourceItem==DestinationItem:gLteNcell_df.loc[len(gLteNcell_df['SourceCellName']),['SourceCellName','DestinationCellName']]=[SourceItem,DestinationItem]
            gLteNcell_df=gLteNcell_df.merge(lteData_df[['CellName','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9])
            gLteNcell_df.rename(columns={'SourceCellName':'SRCLTENCELLNAME','CellName':'NBRLTENCELLNAME'},inplace=True)
            if len(gLteNcell_df['SRCLTENCELLNAME'])>0:gLteNcell_df['Command']='ADD GLTENCELL:IDTYPE=BYNAME,SRCLTENCELLNAME="'+gLteNcell_df['SRCLTENCELLNAME']+'",NBRLTENCELLNAME="'+gLteNcell_df['NBRLTENCELLNAME']+'",SPTRESEL=SUPPORT,SPTRAPIDSEL=SUPPORT;'
            gLteNcell_df=gLteNcell_df[(gLteNcell_df['SRCLTENCELLNAME']).isin(list(gsmData_df['CellName']))].copy() 
            finalGLteNcell_df=gLteNcell_df.reindex(columns=['SRCLTENCELLNAME','NBRLTENCELLNAME','Command'])
            finalGLteNcell_df=finalGLteNcell_df.sort_values('SRCLTENCELLNAME')
            finalGLteNcell_df=finalGLteNcell_df.drop_duplicates()
            finalGLteNcell_df.reset_index(inplace=True,drop=True)
            # ********************************************** GEXT2GCELL **********************************************#
            gExt2gcell_df=neighbourData_df[['SourceCellName','DestinationCellName']].copy()
            gExt2gcell_df.rename(columns={'SourceCellName':'SRC2GNCELLNAME','DestinationCellName':'EXT2GCELLNAME'},inplace=True)
            gExt2gcell_df=gExt2gcell_df.merge(gsmData_df[['CellName','BSC']].copy(),how='inner',left_on='SRC2GNCELLNAME',right_on='CellName')
            gExt2gcell_df.rename(columns={'BSC':'SourceBSC'},inplace=True)
            gExt2gcell_df=(gExt2gcell_df[['SRC2GNCELLNAME','SourceBSC','EXT2GCELLNAME']].copy()).merge(gsmData_df[['CellName','BSC','BSIC','LAC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on='EXT2GCELLNAME',right_on='CellName')
            gExt2gcell_df.rename(columns={'BSC':'TargetBSC','SourceBSC':'BSC','CellID':'CI'},inplace=True)
            gExt2gcell_df['BCCH']=gExt2gcell_df['BCCH900']
            gExt2gcell_df.loc[(gExt2gcell_df['BCCH']==''),'BCCH']=gExt2gcell_df['BCCH1800']
            gExt2gcell_df['NCC']=gExt2gcell_df['BSIC'].apply(int)//10
            gExt2gcell_df['BCC']=gExt2gcell_df['BSIC'].apply(int)%10
            gExt2gcell_df[['MCC','MNC']]=[432,11]
            gExt2gcell_df['NCC']=gExt2gcell_df['NCC'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
            gExt2gcell_df['BCC']=gExt2gcell_df['BCC'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
            if len(gExt2gcell_df['EXT2GCELLNAME'])>0:gExt2gcell_df['Command']='ADD GEXT2GCELL:EXT2GCELLNAME="'+gExt2gcell_df['EXT2GCELLNAME']+'",MCC="432",MNC="11",LAC='+gExt2gcell_df['LAC']+',CI='+gExt2gcell_df['CI']+',BCCH='+gExt2gcell_df['BCCH']+',NCC='+gExt2gcell_df['NCC']+',BCC='+gExt2gcell_df['BCC']+';'
            gExt2gcell_df=gExt2gcell_df[((gExt2gcell_df['BSC'].str[-1]=='H')&(gExt2gcell_df['BSC']!=gExt2gcell_df['TargetBSC']))].copy()
            finalgExt2Gcell_df=gExt2gcell_df.reindex(columns=['BSC','EXT2GCELLNAME','MCC','MNC','LAC','CI','BCCH','NCC','BCC','Command'])
            finalgExt2Gcell_df['LAC']=finalgExt2Gcell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt2Gcell_df['CI']=finalgExt2Gcell_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt2Gcell_df['BCCH']=finalgExt2Gcell_df['BCCH'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt2Gcell_df['NCC']=finalgExt2Gcell_df['NCC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt2Gcell_df['BCC']=finalgExt2Gcell_df['BCC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt2Gcell_df=finalgExt2Gcell_df.sort_values('EXT2GCELLNAME')            
            finalgExt2Gcell_df=finalgExt2Gcell_df.drop_duplicates()
            finalgExt2Gcell_df.reset_index(inplace=True,drop=True)
            # ********************************************* GEXT3GCELL *********************************************#
            gExt3Gcell_df=neighbourData_df.loc[((neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)),['SourceCellName','DestinationCellName']].copy()
            gExt3Gcell_df.reset_index(inplace=True,drop=True)
            gExt3Gcell_df=gExt3Gcell_df.merge(umtsData_df[['CellName','RNC','LAC','PSC','UarfcnDl','CellID']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            gExt3Gcell_df['RNCID']=gExt3Gcell_df['RNC'].str[1:-1].apply(int)
            gExt3Gcell_df[['MCC','MNC','DIVERSITY','UTRANCELLTYPE','RA']]=[432,11,'NO','FDD',50]
            gExt3Gcell_df.rename(columns={'CellName':'EXT3GCELLNAME','CellID':'CI','UarfcnDl':'DF','PSC':'SCRAMBLE'},inplace=True)
            if len(gExt3Gcell_df['EXT3GCELLNAME'])>0:gExt3Gcell_df['Command']='ADD GEXT3GCELL:EXT3GCELLNAME="'+gExt3Gcell_df['EXT3GCELLNAME']+'",MCC="432",MNC="11",LAC='+gExt3Gcell_df['LAC']+',CI='+gExt3Gcell_df['CI']+',RNCID='+gExt3Gcell_df['RNCID'].apply(int).apply(str)+',DF='+gExt3Gcell_df['DF']+',SCRAMBLE='+gExt3Gcell_df['SCRAMBLE']+',DIVERSITY=YES,UTRANCELLTYPE='+gExt3Gcell_df['UTRANCELLTYPE']+',RA=50;'
            gExt3Gcell_df=gExt3Gcell_df[(gExt3Gcell_df['RNC'].str[-1]=='H')].copy()
            finalgExt3Gcell_df=gExt3Gcell_df.reindex(columns=['EXT3GCELLNAME','MCC','MNC','LAC','CI','RNCID','DF','SCRAMBLE','DIVERSITY','UTRANCELLTYPE','RA','Command'])
            finalgExt3Gcell_df['LAC']=finalgExt3Gcell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt3Gcell_df['CI']=finalgExt3Gcell_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt3Gcell_df['RNCID']=finalgExt3Gcell_df['RNCID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt3Gcell_df['DF']=finalgExt3Gcell_df['DF'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt3Gcell_df['SCRAMBLE']=finalgExt3Gcell_df['SCRAMBLE'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExt3Gcell_df=finalgExt3Gcell_df.sort_values('EXT3GCELLNAME')            
            finalgExt3Gcell_df=finalgExt3Gcell_df.drop_duplicates()
            finalgExt3Gcell_df.reset_index(inplace=True,drop=True)
            # ******************************************** GEXTLTECELL *********************************************#
            gExtLteCell_df=neighbourData_df.loc[((neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)),['SourceCellName','DestinationCellName']].copy()
            gExtLteCell_df.reset_index(inplace=True,drop=True)
            gExtLteCell_df=gExtLteCell_df.merge(lteData_df[['CellName','eNBId','TAC','PCI','DivisionDuplex','EarfcnDl','CellID']].copy(),how='inner',left_on='SourceCellName',right_on=(lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]))
            gExtLteCell_df[['MCC','MNC','ENODEBTYPE','CI']]=[432,11,'MACRO','']
            gExtLteCell_df['CI']=256*gExtLteCell_df['eNBId'].apply(float)+gExtLteCell_df['CellID'].apply(float)
            gExtLteCell_df.rename(columns={'CellName':'EXTLTECELLNAME','DivisionDuplex':'EUTRANTYPE','EarfcnDl':'FREQ','PCI':'PCID'},inplace=True)
            gExtLteCell_df['CI']=gExtLteCell_df['CI'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
            if len(gExtLteCell_df['EXTLTECELLNAME'])>0:gExtLteCell_df['Command']='ADD GEXTLTECELL:EXTLTECELLNAME="'+gExtLteCell_df['EXTLTECELLNAME']+'",MCC="432",MNC="11",ENODEBTYPE=MACRO,CI='+gExtLteCell_df['CI']+',TAC='+gExtLteCell_df['TAC']+',FREQ='+gExtLteCell_df['FREQ']+',PCID='+gExtLteCell_df['PCID']+',EUTRANTYPE=FDD;'            
            finalgExtLteCell_df=gExtLteCell_df.reindex(columns=['EXTLTECELLNAME','MCC','MNC','ENODEBTYPE','CI','TAC','FREQ','PCID','EUTRANTYPE','Command'])
            finalgExtLteCell_df['TAC']=finalgExtLteCell_df['TAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExtLteCell_df['PCID']=finalgExtLteCell_df['PCID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExtLteCell_df['CI']=finalgExtLteCell_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExtLteCell_df['FREQ']=finalgExtLteCell_df['FREQ'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalgExtLteCell_df=finalgExtLteCell_df.sort_values('EXTLTECELLNAME')            
            finalgExtLteCell_df=finalgExtLteCell_df.drop_duplicates()
            finalgExtLteCell_df.reset_index(inplace=True,drop=True)
            # ************************************** UEXT2GCELL (RNC Huawei) ***************************************#
            uExt2Gcell_df=neighbourData_df.loc[(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            uExt2Gcell_df.reset_index(inplace=True,drop=True)
            uExt2Gcell_df=uExt2Gcell_df.merge(umtsData_df[['CellName','RNC']].copy(),how='inner',left_on='SourceCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            uExt2Gcell_df=uExt2Gcell_df[uExt2Gcell_df['RNC'].str[-1]=='H'].copy()
            uExt2Gcell_df=(uExt2Gcell_df[['SourceCellName','DestinationCellName','RNC']]).merge(gsmData_df[['CellName','LAC','BSIC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on='CellName')
            uExt2Gcell_df['BCCHARFCN']=uExt2Gcell_df['BCCH900']
            uExt2Gcell_df.loc[(uExt2Gcell_df['BCCHARFCN']==''),'BCCHARFCN']=uExt2Gcell_df['BCCH1800']
            uExt2Gcell_df['NCC']=uExt2Gcell_df['BSIC'].apply(int)//10
            uExt2Gcell_df['BCC']=uExt2Gcell_df['BSIC'].apply(int)%10
            uExt2Gcell_df[['MCC','MNC','CNOPGRPINDEX','CFGRACIND','RATCELLTYPE','USEOFHCS']]=[432,11,0,'NOT_REQUIRE','EDGE','NOT_USED']
            uExt2Gcell_df['GSMCELLINDEX']=uExt2Gcell_df['CellID']
            uExt2Gcell_df['LOGICRNCID']=uExt2Gcell_df['RNC'].str[1:-1].apply(int)
            uExt2Gcell_df.rename(columns={'DestinationCellName':'GSMCELLNAME','CellID':'CID'},inplace=True)
            if len(uExt2Gcell_df['GSMCELLINDEX'])>0:uExt2Gcell_df['Command']='ADD UEXT2GCELL:LOGICRNCID='+uExt2Gcell_df['LOGICRNCID'].apply(int).apply(str)+',GSMCELLINDEX='+uExt2Gcell_df['GSMCELLINDEX']+',GSMCELLNAME="'+uExt2Gcell_df['GSMCELLNAME']+'",MCC="432",MNC="11",CNOPGRPINDEX=0,LAC='+uExt2Gcell_df['LAC']+',CFGRACIND='+uExt2Gcell_df['CFGRACIND']+',CID='+uExt2Gcell_df['CID']+',NCC='+uExt2Gcell_df['NCC'].apply(int).apply(str)+',BCC='+uExt2Gcell_df['BCC'].apply(int).apply(str)+',BCCHARFCN='+uExt2Gcell_df['BCCHARFCN']+',RATCELLTYPE='+uExt2Gcell_df['RATCELLTYPE']+',USEOFHCS='+uExt2Gcell_df['USEOFHCS']+';'
            finaluExt2Gcell_df=uExt2Gcell_df.reindex(columns=['RNC','LOGICRNCID','GSMCELLINDEX','GSMCELLNAME','MCC','MNC','CNOPGRPINDEX','LAC','CFGRACIND','CID','NCC','BCC','BCCHARFCN','RATCELLTYPE','USEOFHCS','Command'])
            finaluExt2Gcell_df['GSMCELLINDEX']=finaluExt2Gcell_df['GSMCELLINDEX'].apply(lambda x:float(x) if isDecimal(x) else x)
            finaluExt2Gcell_df['CID']=finaluExt2Gcell_df['CID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finaluExt2Gcell_df['LAC']=finaluExt2Gcell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finaluExt2Gcell_df['BCCHARFCN']=finaluExt2Gcell_df['BCCHARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finaluExt2Gcell_df=finaluExt2Gcell_df.sort_values('GSMCELLNAME')            
            finaluExt2Gcell_df=finaluExt2Gcell_df.drop_duplicates()
            finaluExt2Gcell_df.reset_index(inplace=True,drop=True)
            # **************************************** U2GNCELL (RNC Huawei) ***************************************#
            u2gNcell_df=neighbourData_df.loc[(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            u2gNcell_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys(list(u2gNcell_df['DestinationCellName']))):u2gNcell_df.loc[len(u2gNcell_df['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            u2gNcell_df=u2gNcell_df.merge(gsmData_df[['CellName','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on='CellName')
            u2gNcell_df.rename(columns={'CellID':'GSMCELLINDEX'},inplace=True)
            u2gNcell_df=u2gNcell_df.merge(umtsData_df[['CellName','RNC','CellID']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            u2gNcell_df['RNCID']=u2gNcell_df['RNC'].str[1:-1].apply(int)
            u2gNcell_df.rename(columns={'CellID':'CELLID'},inplace=True)
            u2gNcell_df=u2gNcell_df[u2gNcell_df['RNC'].str[-1]=='H'].copy()
            if len(u2gNcell_df['GSMCELLINDEX'])>0:u2gNcell_df['Command']='ADD U2GNCELL:RNCID='+u2gNcell_df['RNCID'].apply(int).apply(str)+',CELLID='+u2gNcell_df['CELLID']+',GSMCELLINDEX='+u2gNcell_df['GSMCELLINDEX']+',BLINDHOFLAG=FALSE,NPRIOFLAG=FALSE;'
            finalu2gNcell_df=u2gNcell_df.reindex(columns=['RNCID','CELLID','GSMCELLINDEX','Command'])
            finalu2gNcell_df['RNCID']=finalu2gNcell_df['RNCID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalu2gNcell_df['CELLID']=finalu2gNcell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalu2gNcell_df['GSMCELLINDEX']=finalu2gNcell_df['GSMCELLINDEX'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalu2gNcell_df=finalu2gNcell_df.sort_values('GSMCELLINDEX')            
            finalu2gNcell_df=finalu2gNcell_df.drop_duplicates()
            finalu2gNcell_df.reset_index(inplace=True,drop=True)
            # *************************************** 2G to 2G (BSC Ericson) ***************************************#
            ericBSC2gto2g_df=neighbourData_df.loc[(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            ericBSC2gto2g_df.reset_index(inplace=True,drop=True)
            ericBSC2gto2g_df=ericBSC2gto2g_df.merge(gsmData_df[['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on='SourceCellName',right_on='CellName')
            ericBSC2gto2g_df.rename(columns={'BSC':'SourceBSC','LAC':'SourceLAC','CellID':'SourceCellID'},inplace=True)
            ericBSC2gto2g_df['SourceBCCH']=ericBSC2gto2g_df['BCCH900']
            ericBSC2gto2g_df.loc[(ericBSC2gto2g_df['SourceBCCH']==''),'SourceBCCH']=ericBSC2gto2g_df['BCCH1800']
            ericBSC2gto2g_df['NCC']=ericBSC2gto2g_df['BSIC'].apply(int)//10
            ericBSC2gto2g_df['BCC']=ericBSC2gto2g_df['BSIC'].apply(int)%10
            ericBSC2gto2g_df=(ericBSC2gto2g_df[['SourceCellName','DestinationCellName','SourceBSC','SourceLAC','SourceBCCH','SourceCellID','NCC','BCC']]).merge(gsmData_df[['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on='CellName')
            ericBSC2gto2g_df['DestinationBCCH']=ericBSC2gto2g_df['BCCH900']
            ericBSC2gto2g_df.loc[(ericBSC2gto2g_df['DestinationBCCH']==''),'DestinationBCCH']=ericBSC2gto2g_df['BCCH1800']
            ericBSC2gto2g_df['DestinationBCCHNCC']=ericBSC2gto2g_df['BSIC'].apply(int)//10
            ericBSC2gto2g_df['DestinationBCCHBCC']=ericBSC2gto2g_df['BSIC'].apply(int)%10
            ericBSC2gto2g_df.rename(columns={'BSC':'DestinationBSC','LAC':'DestinationLAC','CellID':'DestinationCellID','BSIC':'DestinationBSIC'},inplace=True)
            ericBSC2gto2g_df[['MCC','MNC','Target MCC','Target MNC','DIR','AWOFFSET','BQOFFSET','HIHYST','LOHYST','CS']]=[432,11,432,11,'MUTUAL',5,3,5,3,'Yes']
            ericBSC2gto2g_df['Target BSC Name']=ericBSC2gto2g_df['DestinationBSC']
            ericBSC2gto2g_df=ericBSC2gto2g_df[ericBSC2gto2g_df['SourceBSC'].str[-1]=='E'].copy()
            ericBSC2gto2g_df.rename(columns={'DestinationBSC':'BSC','SourceBSC':'BSC Name','SourceCellName':'Cell Name','SourceLAC':'LAC','SourceCellID':'CI','SourceBCCH':'BCCH','DestinationCellName':'Target Cell Name','DestinationLAC':'Target LAC','DestinationCellID':'Target CI','DestinationBCCHNCC':'Target NCC','DestinationBCCHBCC':'Target BCC','DestinationBCCH':'Target BCCH'},inplace=True)
            finalEricBSC2gto2g_df=ericBSC2gto2g_df.reindex(columns=['BSC','BSC Name','Cell Name','MCC','MNC','LAC','CI','NCC','BCC','BCCH','Target BSC Name','Target Cell Name','Target MCC','Target MNC','Target LAC','Target CI','Target NCC','Target BCC','Target BCCH','DIR','AWOFFSET','BQOFFSET','HIHYST','LOHYST','CS'])
            finalEricBSC2gto2g_df['LAC']=finalEricBSC2gto2g_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['CI']=finalEricBSC2gto2g_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['NCC']=finalEricBSC2gto2g_df['NCC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['BCC']=finalEricBSC2gto2g_df['BCC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['BCCH']=finalEricBSC2gto2g_df['BCCH'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['Target LAC']=finalEricBSC2gto2g_df['Target LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['Target CI']=finalEricBSC2gto2g_df['Target CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['Target NCC']=finalEricBSC2gto2g_df['Target NCC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['Target BCC']=finalEricBSC2gto2g_df['Target BCC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df['Target BCCH']=finalEricBSC2gto2g_df['Target BCCH'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gto2g_df=finalEricBSC2gto2g_df.sort_values('Cell Name')            
            finalEricBSC2gto2g_df=finalEricBSC2gto2g_df.drop_duplicates()
            finalEricBSC2gto2g_df.reset_index(inplace=True,drop=True)
            # ************************************* 2G External (BSC Ericson) **************************************#
            ericBSC2gExternal_df=ericBSC2gto2g_df[['Target BSC Name','Target Cell Name','Target LAC','Target CI','DestinationBSIC','Target BCCH']].copy()
            if len(ericBSC2gExternal_df['Target LAC'])>0:ericBSC2gExternal_df['CGI']='432-11-'+ericBSC2gExternal_df['Target LAC']+'-'+ericBSC2gExternal_df['Target CI']
            ericBSC2gExternal_df.rename(columns={'Target BSC Name':'BSC','Target Cell Name':'Name','Target LAC':'LAC','SourceLAC':'LAC','Target CI':'CELL ID','DestinationBSIC':'BSIC','Target BCCH':'BCCHNO'},inplace=True)
            finalEricBSC2gExternal_df=ericBSC2gExternal_df.reindex(columns=['BSC','Name','LAC','CELL ID','CGI','BSIC','BCCHNO'])
            finalEricBSC2gExternal_df['LAC']=finalEricBSC2gExternal_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gExternal_df['CELL ID']=finalEricBSC2gExternal_df['CELL ID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gExternal_df['BSIC']=finalEricBSC2gExternal_df['BSIC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gExternal_df['BCCHNO']=finalEricBSC2gExternal_df['BCCHNO'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricBSC2gExternal_df=finalEricBSC2gExternal_df.sort_values('Name')            
            finalEricBSC2gExternal_df=finalEricBSC2gExternal_df.drop_duplicates()
            finalEricBSC2gExternal_df.reset_index(inplace=True,drop=True)
            # ************************************** 3G to 2G (RNC Ericson) ***************************************#
            ericRNC3gto2g_df=neighbourData_df.loc[(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            ericRNC3gto2g_df.reset_index(inplace=True,drop=True)
            ericRNC3gto2g_df=ericRNC3gto2g_df.merge(umtsData_df[['CellName','RNC']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            ericRNC3gto2g_df.rename(columns={'CellName':'MO','DestinationCellName':'GsmRelationId','RNC':'RNC Name'},inplace=True)
            ericRNC3gto2g_df['RNC ID']=ericRNC3gto2g_df['RNC Name'].str[1:-1].apply(int)
            ericRNC3gto2g_df['RNC Location']=ericRNC3gto2g_df['RNC Name']
            ericRNC3gto2g_df[['mobilityRelationType','qOffset1sn','selectionPriority']]=['0 (HO_AND_CELL_RESEL)',7,1]
            ericRNC3gto2g_df=ericRNC3gto2g_df[(((ericRNC3gto2g_df['GsmRelationId']).isin(list(gsmData_df['CellName'])))&(ericRNC3gto2g_df['RNC Name'].str[-1]=='E'))].copy()
            finalEricRNC3gto2g_df=ericRNC3gto2g_df.reindex(columns=['MO','GsmRelationId','mobilityRelationType','qOffset1sn','selectionPriority','RNC Location','RNC Name','RNC ID'])
            finalEricRNC3gto2g_df=finalEricRNC3gto2g_df.sort_values('MO')            
            finalEricRNC3gto2g_df=finalEricRNC3gto2g_df.drop_duplicates()
            finalEricRNC3gto2g_df.reset_index(inplace=True,drop=True)
            # ************************************** 2G External(RNC Ericson) **************************************#
            ericRNC2gExternal_df=neighbourData_df.loc[(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            ericRNC2gExternal_df.reset_index(inplace=True,drop=True)
            ericRNC2gExternal_df=ericRNC2gExternal_df.merge(umtsData_df[['CellName','RNC']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            ericRNC2gExternal_df=(ericRNC2gExternal_df[['SourceCellName','DestinationCellName','RNC']]).merge(gsmData_df[['CellName','LAC','BSIC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on='CellName')
            ericRNC2gExternal_df['bcchFrequency']=ericRNC2gExternal_df['BCCH900']
            ericRNC2gExternal_df.loc[((pd.isnull(ericRNC2gExternal_df['bcchFrequency']))|(ericRNC2gExternal_df['bcchFrequency']=='')),'bcchFrequency']=ericRNC2gExternal_df['BCCH1800']
            ericRNC2gExternal_df['ncc']=ericRNC2gExternal_df['BSIC'].apply(int)//10
            ericRNC2gExternal_df['bcc']=ericRNC2gExternal_df['BSIC'].apply(int)%10
            ericRNC2gExternal_df['RNC ID']=ericRNC2gExternal_df['RNC'].str[1:-1].apply(int)
            ericRNC2gExternal_df['RNC Location']=ericRNC2gExternal_df['RNC']
            ericRNC2gExternal_df[['bandIndicator','individualOffset','maxTxPowerUl','qRxLevMin']]=['0 (DCS1800)',0,100,-101]
            if len(ericRNC2gExternal_df['DestinationCellName'])>0:ericRNC2gExternal_df['ExtCELL-RNC']=ericRNC2gExternal_df['DestinationCellName']+'-'+ericRNC2gExternal_df['RNC']
            ericRNC2gExternal_df=ericRNC2gExternal_df[ericRNC2gExternal_df['RNC'].str[-1]=='E'].copy()
            ericRNC2gExternal_df.rename(columns={'DestinationCellName':'ExternalGsmCellId','CellID':'cellIdentity','LAC':'lac','RNC':'RNC Name'},inplace=True)
            finalEricRNC2gExternal_df=ericRNC2gExternal_df.reindex(columns=['ExternalGsmCellId','bandIndicator','bcc','bcchFrequency','cellIdentity','individualOffset','lac','maxTxPowerUl','ncc','qRxLevMin','ExtCELL-RNC','RNC Location','RNC Name','RNC ID'])
            finalEricRNC2gExternal_df['bcchFrequency']=finalEricRNC2gExternal_df['bcchFrequency'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricRNC2gExternal_df['cellIdentity']=finalEricRNC2gExternal_df['cellIdentity'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricRNC2gExternal_df['lac']=finalEricRNC2gExternal_df['lac'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricRNC2gExternal_df=finalEricRNC2gExternal_df.sort_values('ExternalGsmCellId')            
            finalEricRNC2gExternal_df=finalEricRNC2gExternal_df.drop_duplicates()
            finalEricRNC2gExternal_df.reset_index(inplace=True,drop=True)
            # ******************************************************************************************************#
            # ******************************************************************************************************#
            with pd.ExcelWriter(gsmCddAddress,engine='xlsxwriter') as writer:
                finalCell_df.to_excel(writer,sheet_name='Cell',index=False) 
                finalRedLines_df.to_excel(writer,sheet_name='RED-LINES',index=False) 
                finalgCellPrieutransys_df.to_excel(writer,sheet_name='GCELLPRIEUTRANSYS',index=False) 
                finalgcellccutransys_df.to_excel(writer,sheet_name='GCELLCCUTRANSYS',index=False) 
                finalgCellhoba_df.to_excel(writer,sheet_name='GCELLHOBASIC',index=False) 
                finalG2gNcell_df.to_excel(writer,sheet_name='G2GNCELL',index=False) 
                finalG3gNcell_df.to_excel(writer,sheet_name='G3GNCELL',index=False) 
                finalGLteNcell_df.to_excel(writer,sheet_name='GLTENCELL',index=False)
                finalgExt2Gcell_df.to_excel(writer,sheet_name='GEXT2GCELL',index=False)
                finalgExt3Gcell_df.to_excel(writer,sheet_name='GEXT3GCELL',index=False)
                finalgExtLteCell_df.to_excel(writer,sheet_name='GEXTLTECELL',index=False)
                finaluExt2Gcell_df.to_excel(writer,sheet_name='UEXT2GCELL (RNC Huawei)',index=False)
                finalu2gNcell_df.to_excel(writer,sheet_name='U2GNCELL (RNC Huawei)',index=False)
                finalEricBSC2gto2g_df.to_excel(writer,sheet_name='2G to 2G (BSC Ericson)',index=False)
                finalEricBSC2gExternal_df.to_excel(writer,sheet_name='2G External (BSC Ericson)',index=False)
                finalEricRNC3gto2g_df.to_excel(writer,sheet_name='3G to 2G (RNC Ericson)',index=False)
                finalEricRNC2gExternal_df.to_excel(writer,sheet_name='2G External(RNC Ericson)',index=False)
            gsmMsg='ResponceOK.'
        else:gsmMsg=huaweiGsmCDDEmpty(siteName,gsmCddAddress)
        return(gsmMsg)
    # except:return('ValueError')
def huaweiUmtsCDD(siteName:str,umtsCddAddress:str,neighbourDataDict:list,siteDataDict:list,gsmDataDict:list,umtsDataDict:list,lteDataDict:list,umtsFreqDict:list,urfcnDlList:list,urfcnUlList:list,lteFreqDict:list,earfcnDlList:list,earfcnUlList:list):
    # try:
        umtsMsg=''
        rncLocation_df=pd.DataFrame({'RNC':['R261E','R262E','R263E','R265E','R267E'],'RNC Location':['Baghestan','Khosh Tinat','Baghestan','Khosh Tinat','Khosh Tinat']}) 
        umtsFreq_df=pd.DataFrame(umtsFreqDict)
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        lteFreq_df=pd.DataFrame(lteFreqDict)
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        neighbourData_df=pd.DataFrame(neighbourDataDict)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        if ((len(umtsData_df)>0)&(siteName in list(dict.fromkeys(list(umtsData_df['umtsSiteName']))))):
            # ****************************************** NodeB Parameters ******************************************#
            nodebParameters_df=umtsData_df[umtsData_df['umtsSiteName']==siteName].copy()
            nodebParameters_df.reset_index(inplace=True,drop=True)
            nodebParameters_df['SITE_ID_3G']=nodebParameters_df['CellName'].str[:8]
            nodebParameters_df[['Node Name','Region','Province','City','Scheduling Method','16QAM Switch','DynCodeSw','HSPAPLUSSWITCH','NE Type','UL CE  (Planed)','DL CE  (Planed)']]=[siteName,'Tehran','Tehran','Tehran',1,'Open','Open','Downlink Enhanced L2','BTS 3900',512,768]
            nodebParameters_df.rename(columns={'RNC':'RNC ID'},inplace=True)
            finalNodebParameters_df=nodebParameters_df.reindex(columns=['Region','Province','City','Node Name','SITE_ID_3G','Scheduling Method','16QAM Switch','DynCodeSw','HSPAPLUSSWITCH','RNC ID','NE Type','UL CE  (Planed)','DL CE  (Planed)'])
            finalNodebParameters_df=finalNodebParameters_df.sort_values('SITE_ID_3G')           
            finalNodebParameters_df=finalNodebParameters_df.drop_duplicates()
            finalNodebParameters_df.reset_index(inplace=True,drop=True)
            # ********************************************** RED-LINES *********************************************#
            redLines_df=pd.DataFrame(columns=['Command'])
            for item in list(dict.fromkeys(list(umtsData_df.loc[umtsData_df['umtsSiteName']==siteName,'CellID']))):
                redLines_df.loc[len(redLines_df['Command']),'Command']='MOD UCELLSELRESEL:CELLID={},QQUALMIN=-18,QRXLEVMIN=-58,MAXALLOWEDULTXPOWER=24;'.format(item)
                redLines_df.loc[len(redLines_df['Command']),'Command']='MOD UCELLFSTDRMTIMER:CELLID={},PSINACTTMRFORPREFSTDRM=1200;'.format(item)
            finalRedLines_df=redLines_df.reindex(columns=['Command'])
            finalRedLines_df=finalRedLines_df.drop_duplicates()
            finalRedLines_df.reset_index(inplace=True,drop=True)
            # ************************************* NODEBMULTICELLGRP (H NODE) *************************************#
            nodebMultiCellGRP_df=umtsData_df[umtsData_df['umtsSiteName']==siteName].copy()
            nodebMultiCellGRP_df.reset_index(inplace=True,drop=True)
            nodebMultiCellGRP_df['Sector']=nodebMultiCellGRP_df['CellName'].str[:-1]
            nodebMultiCellGRP_df['NodeB']=nodebMultiCellGRP_df['CellName'].str[:-2]
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='1U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='4U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='7U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='A')),'NODEBMULTICELLGRP']=1
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='1U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='4U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='7U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='B')),'NODEBMULTICELLGRP']=2
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='1U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='4U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='7U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='C')),'NODEBMULTICELLGRP']=3
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='1U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='4U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='7U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='D')),'NODEBMULTICELLGRP']=4
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='2U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='5U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='8U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='A')),'NODEBMULTICELLGRP']=5
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='2U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='5U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='8U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='B')),'NODEBMULTICELLGRP']=6
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='2U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='5U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='8U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='C')),'NODEBMULTICELLGRP']=7
            nodebMultiCellGRP_df.loc[(((nodebMultiCellGRP_df['Sector'].str[2:4]=='2U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='5U')|(nodebMultiCellGRP_df['Sector'].str[2:4]=='8U'))&(nodebMultiCellGRP_df['Sector'].str[-1]=='D')),'NODEBMULTICELLGRP']=8
            if len(nodebMultiCellGRP_df['NODEBMULTICELLGRP'])>0:nodebMultiCellGRP_df['Command']='ADD NODEBMULTICELLGRP:MULTICELLGRPID='+nodebMultiCellGRP_df['NODEBMULTICELLGRP'].apply(int).apply(str)+',MULTICELLGRPTYPE=HSDPA;'
            finalNodebMultiCellGRP_df=nodebMultiCellGRP_df.reindex(columns=['NodeB','Sector','NODEBMULTICELLGRP','Command'])           
            finalNodebMultiCellGRP_df=finalNodebMultiCellGRP_df.sort_values('Sector')           
            finalNodebMultiCellGRP_df=finalNodebMultiCellGRP_df.drop_duplicates()
            finalNodebMultiCellGRP_df.reset_index(inplace=True,drop=True)
            # *********************************** NODEBMULTICELLGRPITEM (H NODE) ***********************************#
            nodebMultiCellGRPItem_df=umtsData_df[umtsData_df['umtsSiteName']==siteName].copy()
            nodebMultiCellGRPItem_df.reset_index(inplace=True,drop=True)
            nodebMultiCellGRPItem_df.rename(columns={'CellName':'CELLNAME'},inplace=True)
            nodebMultiCellGRPItem_df['NodeB']=nodebMultiCellGRPItem_df['CELLNAME'].str[:-2]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='A1')),['ULOCELLID','MULTICELLGRPID']]=[1,5]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='B1')),['ULOCELLID','MULTICELLGRPID']]=[2,6]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='C1')),['ULOCELLID','MULTICELLGRPID']]=[3,7]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='D1')),['ULOCELLID','MULTICELLGRPID']]=[16,8]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='A2')),['ULOCELLID','MULTICELLGRPID']]=[4,5]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='B2')),['ULOCELLID','MULTICELLGRPID']]=[5,6]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='C2')),['ULOCELLID','MULTICELLGRPID']]=[6,7]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='2U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='5U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='8U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='D2')),['ULOCELLID','MULTICELLGRPID']]=[17,8]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='A1')),['ULOCELLID','MULTICELLGRPID']]=[7,1]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='B1')),['ULOCELLID','MULTICELLGRPID']]=[8,2]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='C1')),['ULOCELLID','MULTICELLGRPID']]=[9,3]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='D1')),['ULOCELLID','MULTICELLGRPID']]=[18,4]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='A2')),['ULOCELLID','MULTICELLGRPID']]=[10,1]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='B2')),['ULOCELLID','MULTICELLGRPID']]=[11,2]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='C2')),['ULOCELLID','MULTICELLGRPID']]=[12,3]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='D2')),['ULOCELLID','MULTICELLGRPID']]=[19,4] 
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='A3')),['ULOCELLID','MULTICELLGRPID']]=[13,1]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='B3')),['ULOCELLID','MULTICELLGRPID']]=[14,2]
            nodebMultiCellGRPItem_df.loc[(((nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='1U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='4U')|(nodebMultiCellGRPItem_df['CELLNAME'].str[2:4]=='7U'))&(nodebMultiCellGRPItem_df['CELLNAME'].str[-2:]=='C3')),['ULOCELLID','MULTICELLGRPID']]=[15,3]
            if len(nodebMultiCellGRPItem_df['MULTICELLGRPID'])>0:nodebMultiCellGRPItem_df['Command']='ADD NODEBMULTICELLGRPITEM:MULTICELLGRPID='+nodebMultiCellGRPItem_df['MULTICELLGRPID'].apply(int).apply(str)+',ULOCELLID='+nodebMultiCellGRPItem_df['ULOCELLID'].apply(int).apply(str)+';'
            finalNodebMultiCellGRPItem_df=nodebMultiCellGRPItem_df.reindex(columns=['NodeB','CELLNAME','MULTICELLGRPID','ULOCELLID','Command'])
            finalNodebMultiCellGRPItem_df=finalNodebMultiCellGRPItem_df.sort_values('CELLNAME')           
            finalNodebMultiCellGRPItem_df=finalNodebMultiCellGRPItem_df.drop_duplicates()
            finalNodebMultiCellGRPItem_df.reset_index(inplace=True,drop=True)
            # *************************************** UCELL Radio Parameters ***************************************#
            uCellRadioParameters_df=umtsData_df[umtsData_df['umtsSiteName']==siteName].copy()
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='A1')),'Locall cellID']=1
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='B1')),'Locall cellID']=2
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='C1')),'Locall cellID']=3
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='D1')),'Locall cellID']=16
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='A2')),'Locall cellID']=4
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='B2')),'Locall cellID']=5
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='C2')),'Locall cellID']=6
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='2U')|(uCellRadioParameters_df['CellName'].str[2:4]=='5U')|(uCellRadioParameters_df['CellName'].str[2:4]=='8U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='D2')),'Locall cellID']=17
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='A1')),'Locall cellID']=7
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='B1')),'Locall cellID']=8
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='C1')),'Locall cellID']=9
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='D1')),'Locall cellID']=18
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='A2')),'Locall cellID']=10
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='B2')),'Locall cellID']=11
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='C2')),'Locall cellID']=12
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='D2')),'Locall cellID']=19
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='A3')),'Locall cellID']=13
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='B3')),'Locall cellID']=14
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='C3')),'Locall cellID']=15
            uCellRadioParameters_df.loc[(((uCellRadioParameters_df['CellName'].str[2:4]=='1U')|(uCellRadioParameters_df['CellName'].str[2:4]=='4U')|(uCellRadioParameters_df['CellName'].str[2:4]=='7U'))&(uCellRadioParameters_df['CellName'].str[-2:]=='D3')),'Locall cellID']=21
            uCellRadioParameters_df.loc[uCellRadioParameters_df['CellName'].str[-2]=='A','TCELL']='CHIP0'
            uCellRadioParameters_df.loc[uCellRadioParameters_df['CellName'].str[-2]=='B','TCELL']='CHIP256'
            uCellRadioParameters_df.loc[uCellRadioParameters_df['CellName'].str[-2]=='C','TCELL']='CHIP512'
            uCellRadioParameters_df.loc[uCellRadioParameters_df['CellName'].str[-2]=='D','TCELL']='CHIP768'
            uCellRadioParameters_df['SAC']=uCellRadioParameters_df['CellID']
            uCellRadioParameters_df[['MCC','MNC','service priority group','URANUM','PCPICHPOWER','MAXTXPOWER','SSCHPOWER','PSCHPOWER','BCHPOWER','DLCONVAMRTHD','HSSCCHCODENUM','CONSTANTVALUE','POWEROFFSETPPM','CELLINDIVIDUALOFFSET(CIO)','QQUALMIN','QRXLEVMIN','MAXALLOWEDULTXPOWER','treselections','IDLESINTERSEARCH','IDLESINTRASEARCH','SSEARCHRAT','IDLEQHYST1S','IDLEQHYST2S','ALLOCCODEMODE','MAXHSUPAUSERNUM','MAXHSDPAUSERNUM','HSPDSCHMAXCODENUM','HSPDSCHMINCODENUM','InterRATCSThd2DEcN0','InterRATCSThd2FEcN0','InterRATR99PsThd2DEcN0','InterRATR99PsThd2FEcN0','InterRATHThd2DEcN0','InterRATHThd2FEcN0','InterRATCSThd2DRSCP','InterRATCSThd2FRSCP','InterRATR99PsThd2DRSCP','InterRATR99PsThd2FRSCP','InterRATHThd2DRSCP','InterRATHThd2FRSCP','TargetRatCsThd','TargetRatR99PsThd','E Tilt','RAC','RRU Type']]=[432,11,1,'D1',33,46,-50,-50,-20,80,2,-20,-4,0,-18,-58,24,1,3,4,0,2,1,'Automatic',60,64,15,5,-13,-10,-15,-13,-15,-13,-101,-97,-110,-107,-110,-107,16,16,7,50,'RUS02']
            uCellRadioParameters_df.rename(columns={'CellName':'Cell Name','CellID':'CI','PSC':'PSCRAMBCODE','UarfcnDl':'UARFCNDOWNLINK','UarfcnUl':'UARFCNUPLINK','URA':'URAID'},inplace=True)
            finalUCellRadioParameters_df=uCellRadioParameters_df.reindex(columns=['Cell Name','MCC','MNC','LAC','RAC','CI','PSCRAMBCODE','RRU Type','SAC','URAID','Locall cellID','service priority group','E Tilt','URANUM','PCPICHPOWER','MAXTXPOWER','SSCHPOWER','PSCHPOWER','BCHPOWER','TCELL','UARFCNDOWNLINK','UARFCNUPLINK','DLCONVAMRTHD','HSSCCHCODENUM','CONSTANTVALUE','POWEROFFSETPPM','CELLINDIVIDUALOFFSET(CIO)','QQUALMIN','QRXLEVMIN','MAXALLOWEDULTXPOWER','treselections','IDLESINTERSEARCH','IDLESINTRASEARCH','SSEARCHRAT','IDLEQHYST1S','IDLEQHYST2S','ALLOCCODEMODE','MAXHSUPAUSERNUM','MAXHSDPAUSERNUM','HSPDSCHMAXCODENUM','HSPDSCHMINCODENUM','InterRATCSThd2DEcN0','InterRATCSThd2FEcN0','InterRATR99PsThd2DEcN0','InterRATR99PsThd2FEcN0','InterRATHThd2DEcN0','InterRATHThd2FEcN0','InterRATCSThd2DRSCP','InterRATCSThd2FRSCP','InterRATR99PsThd2DRSCP','InterRATR99PsThd2FRSCP','InterRATHThd2DRSCP','InterRATHThd2FRSCP','TargetRatCsThd','TargetRatR99PsThd'])
            finalUCellRadioParameters_df['LAC']=finalUCellRadioParameters_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df['CI']=finalUCellRadioParameters_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df['PSCRAMBCODE']=finalUCellRadioParameters_df['PSCRAMBCODE'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df['UARFCNDOWNLINK']=finalUCellRadioParameters_df['UARFCNDOWNLINK'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df['UARFCNUPLINK']=finalUCellRadioParameters_df['UARFCNUPLINK'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df['URAID']=finalUCellRadioParameters_df['URAID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df['SAC']=finalUCellRadioParameters_df['SAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellRadioParameters_df=finalUCellRadioParameters_df.sort_values('Cell Name')
            finalUCellRadioParameters_df=finalUCellRadioParameters_df.drop_duplicates()
            finalUCellRadioParameters_df.reset_index(inplace=True,drop=True)
            # ******************************************* UINTERFREQNCELL ******************************************#
            freqNcell_df=neighbourData_df.copy()
            for item in list(dict.fromkeys((list(freqNcell_df.loc[freqNcell_df['SourceCellName'].str[:-1]==siteName,'SourceCellName'])))):freqNcell_df.loc[len(freqNcell_df['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            freqNcell_df=freqNcell_df.merge(umtsData_df[['CellName','RNC','CellID','UarfcnDl']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            freqNcell_df['RNCID']=freqNcell_df['RNC'].str[1:-1].apply(int)
            freqNcell_df['RNCName']=freqNcell_df['RNC']
            freqNcell_df.rename(columns={'CellName':'CELLNAME','CellID':'CELLID','UarfcnDl':'sourceUarfcnDl'},inplace=True)
            freqNcell_df=(freqNcell_df[['RNCID','RNCName','CELLNAME','CELLID','DestinationCellName','sourceUarfcnDl']].copy()).merge(umtsData_df[['CellName','RNC','CellID','UarfcnDl']].copy(),how='inner',left_on='DestinationCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            freqNcell_df['NCELLRNCID']=freqNcell_df['RNC'].str[1:-1].apply(int)
            freqNcell_df['NRNCName']=freqNcell_df['RNC']
            freqNcell_df.rename(columns={'CellName':'NCELLNAME','CellID':'NCELLID','UarfcnDl':'DestinationUarfcnDl'},inplace=True)
            freqNcell_df=freqNcell_df.reindex(columns=['RNCID','RNCName','CELLNAME','CELLID','sourceUarfcnDl','NCELLNAME','NCELLID','NCELLRNCID','NRNCName','DestinationUarfcnDl'])
            freqNcell_df=freqNcell_df.drop_duplicates()
            freqNcell_df.reset_index(inplace=True,drop=True)
            uInterFreqNcell_df=freqNcell_df.loc[(((freqNcell_df['CELLNAME'].str[0:2]+freqNcell_df['CELLNAME'].str[4:8])==siteName)&((freqNcell_df['NCELLNAME'].str[0:2]+freqNcell_df['NCELLNAME'].str[4:8])==siteName)&(freqNcell_df['CELLNAME'].str[-2]==freqNcell_df['NCELLNAME'].str[-2])&(freqNcell_df['CELLNAME']!=freqNcell_df['NCELLNAME'])),['RNCID','CELLNAME','CELLID','sourceUarfcnDl','NCELLNAME','NCELLID','NCELLRNCID','DestinationUarfcnDl']].copy()
            uInterFreqNcell_df.reset_index(inplace=True,drop=True)
            uInterFreqNcell_df.loc[uInterFreqNcell_df['CELLNAME'].str[2:4]==uInterFreqNcell_df['NCELLNAME'].str[2:4],'IDLEQOFFSET2SN']=0
            uInterFreqNcell_df.loc[(((uInterFreqNcell_df['CELLNAME'].str[2:4]=='1U')|(uInterFreqNcell_df['CELLNAME'].str[2:4]=='4U')|(uInterFreqNcell_df['CELLNAME'].str[2:4]=='7U'))&((uInterFreqNcell_df['NCELLNAME'].str[2:4]=='2U')|(uInterFreqNcell_df['NCELLNAME'].str[2:4]=='5U')|(uInterFreqNcell_df['NCELLNAME'].str[2:4]=='8U'))),'IDLEQOFFSET2SN']=7
            uInterFreqNcell_df.loc[(((uInterFreqNcell_df['CELLNAME'].str[2:4]=='2U')|(uInterFreqNcell_df['CELLNAME'].str[2:4]=='5U')|(uInterFreqNcell_df['CELLNAME'].str[2:4]=='8U'))&((uInterFreqNcell_df['NCELLNAME'].str[2:4]=='1U')|(uInterFreqNcell_df['NCELLNAME'].str[2:4]=='4U')|(uInterFreqNcell_df['NCELLNAME'].str[2:4]=='7U'))),'IDLEQOFFSET2SN']=-7
            if len(uInterFreqNcell_df['RNCID'])>0:uInterFreqNcell_df['Command']='ADD UINTERFREQNCELL:RNCID='+uInterFreqNcell_df['RNCID'].apply(int).apply(str)+',CELLID='+uInterFreqNcell_df['CELLID']+',NCELLRNCID='+uInterFreqNcell_df['NCELLRNCID'].apply(int).apply(str)+',NCELLID='+uInterFreqNcell_df['NCELLID']+',SIB11IND=TRUE,IDLEQOFFSET2SN='+uInterFreqNcell_df['IDLEQOFFSET2SN'].apply(int).apply(str)+',SIB12IND=FALSE,TPENALTYHCSRESELECT=D0,BLINDHOFLAG=FALSE,NPRIOFLAG=FALSE,INTERNCELLQUALREQFLAG=FALSE,CLBFLAG=FALSE;'
            finalUInterFreqNcell_df=uInterFreqNcell_df.reindex(columns=['RNCID','CELLNAME','CELLID','NCELLNAME','NCELLRNCID','NCELLID','IDLEQOFFSET2SN','Command'])
            finalUInterFreqNcell_df['CELLID']=finalUInterFreqNcell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUInterFreqNcell_df['RNCID']=finalUInterFreqNcell_df['RNCID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUInterFreqNcell_df['NCELLID']=finalUInterFreqNcell_df['NCELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUInterFreqNcell_df['IDLEQOFFSET2SN']=finalUInterFreqNcell_df['IDLEQOFFSET2SN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUInterFreqNcell_df=finalUInterFreqNcell_df.sort_values('CELLNAME')
            finalUInterFreqNcell_df=finalUInterFreqNcell_df.drop_duplicates()
            finalUInterFreqNcell_df.reset_index(inplace=True,drop=True)
            # ******************************************* UINTRAFREQNCELL ******************************************#
            uIntraFreqNcell_df=freqNcell_df.copy()
            uIntraFreqNcell_df=uIntraFreqNcell_df[((uIntraFreqNcell_df['sourceUarfcnDl']==uIntraFreqNcell_df['DestinationUarfcnDl'])&(uIntraFreqNcell_df['RNCName'].str[-1]=='H'))].copy()
            uIntraFreqNcell_df.reset_index(inplace=True,drop=True)
            if len(uIntraFreqNcell_df['RNCID'])>0:uIntraFreqNcell_df['Command']='ADD UINTRAFREQNCELL:RNCID='+uIntraFreqNcell_df['RNCID'].apply(int).apply(str)+',CELLID='+uIntraFreqNcell_df['CELLID']+',NCELLRNCID='+uIntraFreqNcell_df['NCELLRNCID'].apply(int).apply(str)+',NCELLID='+uIntraFreqNcell_df['NCELLID']+',SIB11IND=TRUE,SIB12IND=FALSE,TPENALTYHCSRESELECT=D0,NPRIOFLAG=FALSE;'
            uIntraFreqNcell_df=uIntraFreqNcell_df[(((uIntraFreqNcell_df['CELLNAME']).isin(list(umtsData_df['CellName'])))|((uIntraFreqNcell_df['NCELLNAME']).isin(list(umtsData_df['CellName']))))&(uIntraFreqNcell_df['CELLNAME']!=uIntraFreqNcell_df['NCELLNAME'])].copy()
            finalUIntraFreqNcell_df=uIntraFreqNcell_df.reindex(columns=['RNCID','CELLNAME','CELLID','NCELLNAME','NCELLRNCID','NCELLID','Command'])
            finalUIntraFreqNcell_df['CELLID']=finalUIntraFreqNcell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUIntraFreqNcell_df['NCELLID']=finalUIntraFreqNcell_df['NCELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUIntraFreqNcell_df=finalUIntraFreqNcell_df.sort_values('CELLNAME')
            finalUIntraFreqNcell_df=finalUIntraFreqNcell_df.drop_duplicates()
            finalUIntraFreqNcell_df.reset_index(inplace=True,drop=True)
            # ****************************************** UCELLFSTDRMTIMER ******************************************#
            uCellFstdrmtimet_df=umtsData_df.loc[(umtsData_df['umtsSiteName']==siteName),['CellName','RNC','CellID']].copy()
            uCellFstdrmtimet_df.rename(columns={'CellName':'CELLNAME','CellID':'CELLID'},inplace=True)
            uCellFstdrmtimet_df['LOGICRNCID']=uCellFstdrmtimet_df['RNC'].str[1:-1].apply(int)
            uCellFstdrmtimet_df['PSINACTTMRFORPREFSTDRM']=1200
            if len(uCellFstdrmtimet_df['LOGICRNCID'])>0:uCellFstdrmtimet_df['Command']='ADD UCELLFSTDRMTIMER:LOGICRNCID='+uCellFstdrmtimet_df['LOGICRNCID'].apply(int).apply(str)+',CELLID='+uCellFstdrmtimet_df['CELLID']+',PSINACTTMRFORPREFSTDRM='+uCellFstdrmtimet_df['PSINACTTMRFORPREFSTDRM'].apply(int).apply(str)+';'
            finalUCellFstdrmtimet_df=uCellFstdrmtimet_df.reindex(columns=['LOGICRNCID','CELLNAME','CELLID','PSINACTTMRFORPREFSTDRM','Command'])
            finalUCellFstdrmtimet_df['CELLID']=finalUCellFstdrmtimet_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUCellFstdrmtimet_df=finalUCellFstdrmtimet_df.sort_values('CELLNAME')            
            finalUCellFstdrmtimet_df=finalUCellFstdrmtimet_df.drop_duplicates()
            finalUCellFstdrmtimet_df.reset_index(inplace=True,drop=True)
            # ********************************************** U2GNCELL **********************************************#
            u2GNcell_df=neighbourData_df.loc[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            u2GNcell_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys((list(u2GNcell_df['SourceCellName'])))):u2GNcell_df.loc[len(u2GNcell_df['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            u2GNcell_df=u2GNcell_df.merge(umtsData_df[['CellName','RNC','CellID']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            u2GNcell_df.rename(columns={'CellName':'CELLNAME','CellID':'CELLID'},inplace=True)
            u2GNcell_df=(u2GNcell_df[['CELLNAME','DestinationCellName','RNC','CELLID']].copy()).merge(gsmData_df[['CellName','BSC','BSIC','LAC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on='CellName')
            u2GNcell_df.rename(columns={'CellName':'GSMCELLNAME','CellID':'GSMCELLINDEX'},inplace=True)
            u2GNcell_df['RNCID']=u2GNcell_df['RNC'].str[1:-1].apply(int)
            if len(u2GNcell_df['RNCID'])>0:u2GNcell_df['Command']='ADD U2GNCELL:RNCID='+u2GNcell_df['RNCID'].apply(int).apply(str)+',CELLID='+u2GNcell_df['CELLID']+',GSMCELLINDEX='+u2GNcell_df['GSMCELLINDEX']+',BLINDHOFLAG=FALSE,NPRIOFLAG=FALSE;'
            finalU2GNcell_df=u2GNcell_df.reindex(columns=['RNCID','CELLNAME','CELLID','BSC','GSMCELLNAME','GSMCELLINDEX','Command'])
            finalU2GNcell_df['CELLID']=finalU2GNcell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalU2GNcell_df['GSMCELLINDEX']=finalU2GNcell_df['GSMCELLINDEX'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalU2GNcell_df=finalU2GNcell_df.drop_duplicates()
            finalU2GNcell_df.reset_index(inplace=True,drop=True)
            # ********************************************* UEXT2GCELL *********************************************#
            uExt2GCell_df=u2GNcell_df[['RNC','RNCID','GSMCELLINDEX','GSMCELLNAME','LAC','BSIC','BCCH900','BCCH1800']].copy()
            uExt2GCell_df['BCCHARFCN']=uExt2GCell_df['BCCH900']
            uExt2GCell_df.loc[(uExt2GCell_df['BCCHARFCN']==''),'BCCHARFCN']=uExt2GCell_df['BCCH1800']
            uExt2GCell_df['NCC']=uExt2GCell_df['BSIC'].apply(int)//10
            uExt2GCell_df['BCC']=uExt2GCell_df['BSIC'].apply(int)%10
            uExt2GCell_df['CID']=uExt2GCell_df['GSMCELLINDEX']
            uExt2GCell_df['LOGICRNCID']=uExt2GCell_df['RNCID']
            uExt2GCell_df[['MCC','MNC','CNOPGRPINDEX','CFGRACIND','RATCELLTYPE','USEOFHCS']]=[432,11,0,'NOT_REQUIRE','EDGE','NOT_USED']           
            if len(uExt2GCell_df['LOGICRNCID'])>0:uExt2GCell_df['Command']='ADD UEXT2GCELL:LOGICRNCID='+uExt2GCell_df['LOGICRNCID'].apply(int).apply(str)+',GSMCELLINDEX='+uExt2GCell_df['GSMCELLINDEX']+',GSMCELLNAME="'+uExt2GCell_df['GSMCELLNAME']+'",MCC="432",MNC="11",CNOPGRPINDEX=0,LAC='+uExt2GCell_df['LAC']+',CFGRACIND=0,CID='+uExt2GCell_df['CID']+',NCC='+uExt2GCell_df['NCC'].apply(int).apply(str)+',BCC='+uExt2GCell_df['BCC'].apply(int).apply(str)+',BCCHARFCN='+uExt2GCell_df['BCCHARFCN']+',RATCELLTYPE=EDGE,USEOFHCS=NOT_USED;'
            finalUExt2GCell_df=uExt2GCell_df.reindex(columns=['RNC','LOGICRNCID','GSMCELLINDEX','GSMCELLNAME','MCC','MNC','CNOPGRPINDEX','LAC','CFGRACIND','CID','NCC','BCC','BCCHARFCN','RATCELLTYPE','USEOFHCS','Command'])
            finalUExt2GCell_df['GSMCELLINDEX']=finalUExt2GCell_df['GSMCELLINDEX'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUExt2GCell_df['LAC']=finalUExt2GCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUExt2GCell_df['CID']=finalUExt2GCell_df['CID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUExt2GCell_df['BCCHARFCN']=finalUExt2GCell_df['BCCHARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUExt2GCell_df=finalUExt2GCell_df.drop_duplicates()
            finalUExt2GCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* UEXT3GCELL *********************************************#
            uext3GCell_df=uIntraFreqNcell_df.loc[(((uIntraFreqNcell_df['CELLNAME'].str[0:2]+uIntraFreqNcell_df['CELLNAME'].str[4:8])==siteName)&(uIntraFreqNcell_df['RNCID']!=uIntraFreqNcell_df['NCELLRNCID'])),['RNCID','NCELLRNCID','NCELLNAME']].copy()
            uext3GCell_df=uext3GCell_df.merge(umtsData_df[['CellName','LAC','PSC','UarfcnDl','CellID']].copy(),how='inner',left_on='NCELLNAME',right_on='CellName')
            uext3GCell_df.rename(columns={'CellName':'CELLNAME','NCELLRNCID':'NRNCID','UarfcnDl':'UARFCNDOWNLINK','CellID':'CELLID','PSC':'PSCRAMBCODE'},inplace=True)
            uext3GCell_df['BANDIND']='Band1'
            uext3GCell_df.loc[uext3GCell_df['CELLNAME'].str[2:4]=='2U','BANDIND']='Band8'
            if len(uext3GCell_df['NRNCID'])>0:uext3GCell_df['Command']='ADD UEXT3GCELL:NRNCID='+uext3GCell_df['NRNCID'].apply(int).apply(str)+',CELLID='+uext3GCell_df['CELLID']+',CELLHOSTTYPE=SINGLE_HOST,CELLNAME="'+uext3GCell_df['CELLNAME']+'",CNOPGRPINDEX=0,PSCRAMBCODE='+uext3GCell_df['PSCRAMBCODE']+',BANDIND='+uext3GCell_df['BANDIND']+',UARFCNUPLINKIND=FALSE,UARFCNDOWNLINK='+uext3GCell_df['UARFCNDOWNLINK']+',TXDIVERSITYIND=TRUE,LAC='+uext3GCell_df['LAC']+',CFGRACIND=REQUIRE,RAC=50,QQUALMININD=FALSE,QRXLEVMININD=FALSE,MAXALLOWEDULTXPOWERIND=FALSE,USEOFHCS=NOT_USED,CP1SUPIND=CP1_not_Supported,CELLCAPCONTAINERFDD=EDCH_2SF2_AND_2SF4_SUPPORT-0&EDCH_2SF2_SUPPORT-0&EDCH_2SF4_SUPPORT-0&EDCH_SF4_SUPPORT-0&EDCH_SF8_SUPPORT-0&HSPAPLUS_MIMO_SUPPORT-0,EFACHSUPIND=FALSE;'
            finalUext3GCell_df=uext3GCell_df.reindex(columns=['RNCID','NRNCID','CELLID','CELLNAME','PSCRAMBCODE','BANDIND','UARFCNDOWNLINK','LAC','Command'])
            finalUext3GCell_df['CELLID']=finalUext3GCell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUext3GCell_df['PSCRAMBCODE']=finalUext3GCell_df['PSCRAMBCODE'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUext3GCell_df['UARFCNDOWNLINK']=finalUext3GCell_df['UARFCNDOWNLINK'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUext3GCell_df['LAC']=finalUext3GCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUext3GCell_df=finalUext3GCell_df.drop_duplicates()
            finalUext3GCell_df.reset_index(inplace=True,drop=True)
            # ***************************************** UCELLNFREQPRIOINFO *****************************************#
            ucellNfreqPrioinfo_df=pd.DataFrame()
            tempUcellNfreqPrioinfo_df=umtsData_df.loc[(umtsData_df['umtsSiteName']==siteName),['CellName','RNC','CellID']].copy()
            for item in earfcnDlList:
                tempUcellNfreqPrioinfo_df['EARFCN']=item
                ucellNfreqPrioinfo_df=pd.concat([ucellNfreqPrioinfo_df,tempUcellNfreqPrioinfo_df],axis=0)
            ucellNfreqPrioinfo_df.rename(columns={'CellName':'CELLNAME','CellID':'CELLID'},inplace=True)
            ucellNfreqPrioinfo_df['LOGICRNCID']=ucellNfreqPrioinfo_df['RNC'].str[1:-1].apply(int)
            ucellNfreqPrioinfo_df['EARFCN']=ucellNfreqPrioinfo_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else '')
            ucellNfreqPrioinfo_df=ucellNfreqPrioinfo_df[ucellNfreqPrioinfo_df['EARFCN']!=''].copy()
            ucellNfreqPrioinfo_df.reset_index(inplace=True,drop=True)
            ucellNfreqPrioinfo_df[['NPRIORITY','EMEASBW']]=[5,'D100']
            ucellNfreqPrioinfo_df.loc[ucellNfreqPrioinfo_df['EARFCN']>3000,'NPRIORITY']=6
            if len(ucellNfreqPrioinfo_df['LOGICRNCID'])>0:ucellNfreqPrioinfo_df['Command']='ADD UCELLNFREQPRIOINFO:LOGICRNCID='+ucellNfreqPrioinfo_df['LOGICRNCID'].apply(int).apply(str)+',CELLID='+ucellNfreqPrioinfo_df['CELLID']+',EARFCN='+ucellNfreqPrioinfo_df['EARFCN'].apply(int).apply(str)+',NPRIORITY='+ucellNfreqPrioinfo_df['NPRIORITY'].apply(int).apply(str)+',EMEASBW='+ucellNfreqPrioinfo_df['EMEASBW']+',SUPCNOPGRPINDEX=FALSE,BLACKLSTCELLNUMBER=D0,RSRQSWITCH=FALSE;'
            finalUcellNfreqPrioinfo_df=ucellNfreqPrioinfo_df.reindex(columns=['LOGICRNCID','CELLNAME','CELLID','EARFCN','NPRIORITY','EMEASBW','Command'])
            finalUcellNfreqPrioinfo_df['CELLID']=finalUcellNfreqPrioinfo_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUcellNfreqPrioinfo_df['EARFCN']=finalUcellNfreqPrioinfo_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUcellNfreqPrioinfo_df=finalUcellNfreqPrioinfo_df.sort_values('CELLNAME') 
            finalUcellNfreqPrioinfo_df=finalUcellNfreqPrioinfo_df.drop_duplicates()
            finalUcellNfreqPrioinfo_df.reset_index(inplace=True,drop=True)
            # ********************************************** ULTECELL **********************************************#
            lteCell_df=neighbourData_df.loc[(neighbourData_df['SourceSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            lteCell_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys((list(lteCell_df['SourceCellName'])))):lteCell_df.loc[len(lteCell_df['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            lteCell_df=lteCell_df.merge(umtsData_df[['CellName','RNC']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            lteCell_df=(lteCell_df[['SourceCellName','DestinationCellName','RNC']].copy()).merge(lteData_df[['CellName','TAC','PCI','EarfcnDl','eNBId','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=(lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]))
            lteCell_df['LTECELLINDEX']=lteCell_df['CellName'].str[4:8].apply(int)+lteCell_df['CellID'].apply(int)
            lteCell_df['EUTRANCELLID']=256*lteCell_df['eNBId'].apply(int)+lteCell_df['CellID'].apply(int)
            lteCell_df['EarfcnDl']=lteCell_df['EarfcnDl'].apply(lambda x:float(x) if isDecimal(x) else '')
            lteCell_df=lteCell_df[lteCell_df['EarfcnDl']!=''].copy()
            lteCell_df.reset_index(inplace=True,drop=True)
            lteCell_df[['MCC','MNC','LTEBAND']]=[432,11,3]
            lteCell_df.loc[lteCell_df['EarfcnDl'].astype(int)<1000,'LTEBAND']=5
            lteCell_df.loc[lteCell_df['EarfcnDl'].astype(int)>3000,'LTEBAND']=7
            lteCell_df.rename(columns={'CellName':'LTECELLNAME','EarfcnDl':'LTEARFCN','PCI':'CELLPHYID'},inplace=True)            
            lteCell_df=lteCell_df[((lteCell_df['LTECELLNAME']).isin(list(lteData_df['CellName'])))].copy()
            if len(lteCell_df['LTECELLINDEX'])>0:lteCell_df['Command']='ADD ULTECELL:LTECELLINDEX='+lteCell_df['LTECELLINDEX'].apply(int).apply(str)+',LTECELLNAME="'+lteCell_df['LTECELLNAME']+'",EUTRANCELLID='+lteCell_df['EUTRANCELLID'].apply(int).apply(str)+',MCC="432",MNC="11",TAC='+lteCell_df['TAC']+',CNOPGRPINDEX=0,CELLPHYID='+lteCell_df['CELLPHYID']+',LTEBAND='+lteCell_df['LTEBAND'].apply(int).apply(str)+',LTEARFCN='+lteCell_df['LTEARFCN'].apply(int).apply(str)+';'
            finalLteCell_df=lteCell_df.reindex(columns=['RNC','LTECELLINDEX','LTECELLNAME','EUTRANCELLID','MCC','MNC','TAC','CELLPHYID','LTEBAND','LTEARFCN','Command'])
            finalLteCell_df['LTECELLINDEX']=finalLteCell_df['LTECELLINDEX'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalLteCell_df['EUTRANCELLID']=finalLteCell_df['EUTRANCELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalLteCell_df['TAC']=finalLteCell_df['TAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalLteCell_df['CELLPHYID']=finalLteCell_df['CELLPHYID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalLteCell_df['LTEARFCN']=finalLteCell_df['LTEARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalLteCell_df=finalLteCell_df.sort_values('LTECELLNAME') 
            finalLteCell_df=finalLteCell_df.drop_duplicates()
            finalLteCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* ULTENCELL **********************************************#
            uLteNcell_df=lteCell_df.copy()
            uLteNcell_df=(uLteNcell_df[['SourceCellName','RNC','LTECELLNAME','LTECELLINDEX']].copy()).merge(umtsData_df[['CellName','CellID']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            uLteNcell_df.rename(columns={'CellName':'CELLNAME','CellID':'CELLID'},inplace=True)
            uLteNcell_df['RNCID']=uLteNcell_df['RNC'].str[1:-1].apply(int)
            # uLteNcell_df['RNCID']=uLteNcell_df['RNCID'].apply(lambda x:str(to_int(x)) if isDecimal(x) else x)
            # uLteNcell_df['CELLID']=uLteNcell_df['CELLID'].apply(lambda x:str(to_int(x)) if isDecimal(x) else x)
            # uLteNcell_df['LTECELLINDEX']=uLteNcell_df['LTECELLINDEX'].apply(lambda x:str(to_int(x)) if isDecimal(x) else x)
            uLteNcell_df=uLteNcell_df[((uLteNcell_df['LTECELLNAME']).isin(list(lteData_df['CellName']))&(uLteNcell_df['CELLNAME']).isin(list(umtsData_df['CellName'])))&(uLteNcell_df['CELLNAME'].str[0:2]+uLteNcell_df['CELLNAME'].str[4:8]==uLteNcell_df['LTECELLNAME'].str[0:2]+uLteNcell_df['LTECELLNAME'].str[4:8])].copy()
            if len(uLteNcell_df['RNCID'])>0:uLteNcell_df['Command']='ADD ULTENCELL:RNCID='+uLteNcell_df['RNCID'].apply(int).apply(str)+',CELLID='+uLteNcell_df['CELLID']+',LTECELLINDEX='+uLteNcell_df['LTECELLINDEX'].apply(int).apply(str)+';'
            finalULteNcell_df=uLteNcell_df.reindex(columns=['RNCID','CELLNAME','CELLID','LTECELLNAME','LTECELLINDEX','Command'])
            finalULteNcell_df['CELLID']=finalULteNcell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalULteNcell_df=finalULteNcell_df.sort_values('CELLNAME') 
            finalULteNcell_df=finalULteNcell_df.drop_duplicates()
            finalULteNcell_df.reset_index(inplace=True,drop=True)
            # ******************************************** UCELLHOCOMM *********************************************#
            uCellHocomm_df=finalULteNcell_df[['RNCID','CELLNAME','CELLID']].copy()
            uCellHocomm_df[['HO_UMTS_TO_LTE_FAST_RETURN_SWITCH','PERFENH_PS_FAST_RETURN_LTE_SWITCH']]=[1,1] 
            uCellHocomm_df['LOGICRNCID']=uCellHocomm_df['RNCID']
            if len(uCellHocomm_df['LOGICRNCID'])>0:uCellHocomm_df['Command']='ADD UCELLHOCOMM:LOGICRNCID='+uCellHocomm_df['LOGICRNCID'].apply(int).apply(str)+',CELLID='+uCellHocomm_df['CELLID'].apply(int).apply(str)+',CSSERVICEHOSWITCH=ON,FASTRETURNTOLTESWITCH=PERFENH_PS_FAST_RETURN_LTE_SWITCH-1&HO_UMTS_TO_LTE_FAST_RETURN_SWITCH-1&HO_SRVCC_FAST_RETURN_TO_LTE_SWITCH-0&HO_CSFB_BASED_MEAS_FAST_RETURN_SWITCH-0&HO_CSFB_BASED_RSCP_FAST_RETURN_SWITCH-0&HO_CSFB_BASED_GRID_FAST_RETURN_SWITCH-0;'
            finalUcellHocomm_df=uCellHocomm_df.reindex(columns=['LOGICRNCID','CELLNAME','CELLID','HO_UMTS_TO_LTE_FAST_RETURN_SWITCH','PERFENH_PS_FAST_RETURN_LTE_SWITCH','Command'])
            finalUcellHocomm_df=finalUcellHocomm_df.sort_values('CELLNAME') 
            finalUcellHocomm_df=finalUcellHocomm_df.drop_duplicates()
            finalUcellHocomm_df.reset_index(inplace=True,drop=True)
            # *************************************** GEXT3GCELL (Huawei BSC) **************************************#
            huaweiBscGext3Gcell_df=u2GNcell_df.loc[(((u2GNcell_df['CELLNAME'].str[0:2]+u2GNcell_df['CELLNAME'].str[4:8])==siteName)&(u2GNcell_df['BSC'].str[-1]=='H')),['BSC','CELLNAME','RNCID']].copy()
            huaweiBscGext3Gcell_df=huaweiBscGext3Gcell_df.drop_duplicates()
            huaweiBscGext3Gcell_df.reset_index(inplace=True,drop=True)
            huaweiBscGext3Gcell_df=huaweiBscGext3Gcell_df.merge(umtsData_df[['CellName','LAC','PSC','UarfcnDl','CellID']].copy(),how='inner',left_on='CELLNAME',right_on='CellName')
            huaweiBscGext3Gcell_df[['MCC','MNC','DIVERSITY','UTRANCELLTYPE']]=[432,11,'YES','FDD']
            huaweiBscGext3Gcell_df.rename(columns={'CELLNAME':'EXT3GCELLNAME','UarfcnDl':'DF','PSC':'SCRAMBLE','CellID':'CI'},inplace=True)
            if len(huaweiBscGext3Gcell_df['EXT3GCELLNAME'])>0:huaweiBscGext3Gcell_df['Command']='ADD GEXT3GCELL:EXT3GCELLNAME="'+huaweiBscGext3Gcell_df['EXT3GCELLNAME']+'",MCC="432",MNC="11",LAC='+huaweiBscGext3Gcell_df['LAC']+',CI='+huaweiBscGext3Gcell_df['CI']+',RNCID='+huaweiBscGext3Gcell_df['RNCID'].apply(int).apply(str)+',DF='+huaweiBscGext3Gcell_df['DF']+',SCRAMBLE='+huaweiBscGext3Gcell_df['SCRAMBLE']+',DIVERSITY='+huaweiBscGext3Gcell_df['DIVERSITY']+',UTRANCELLTYPE='+huaweiBscGext3Gcell_df['UTRANCELLTYPE']+';'
            finalHuaweiBscGext3Gcell_df=huaweiBscGext3Gcell_df.reindex(columns=['BSC','EXT3GCELLNAME','MCC','MNC','LAC','CI','RNCID','DF','SCRAMBLE','DIVERSITY','UTRANCELLTYPE','Command'])
            finalHuaweiBscGext3Gcell_df['LAC']=finalHuaweiBscGext3Gcell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalHuaweiBscGext3Gcell_df['CI']=finalHuaweiBscGext3Gcell_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalHuaweiBscGext3Gcell_df['DF']=finalHuaweiBscGext3Gcell_df['DF'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalHuaweiBscGext3Gcell_df['SCRAMBLE']=finalHuaweiBscGext3Gcell_df['SCRAMBLE'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalHuaweiBscGext3Gcell_df=finalHuaweiBscGext3Gcell_df.sort_values('EXT3GCELLNAME') 
            finalHuaweiBscGext3Gcell_df=finalHuaweiBscGext3Gcell_df.drop_duplicates()
            finalHuaweiBscGext3Gcell_df.reset_index(inplace=True,drop=True)
            # **************************************** G3GNCELL (Huawei BSC) ***************************************#
            huaweiBscG3Ncell_df=u2GNcell_df.loc[(((u2GNcell_df['CELLNAME'].str[0:2]+u2GNcell_df['CELLNAME'].str[4:8])==siteName)&(u2GNcell_df['BSC'].str[-1]=='H')),['BSC','GSMCELLNAME','CELLNAME']].copy()
            huaweiBscG3Ncell_df.rename(columns={'GSMCELLNAME':'SRC3GNCELLNAME','CELLNAME':'NBR3GNCELLNAME'},inplace=True)
            if len(huaweiBscG3Ncell_df['SRC3GNCELLNAME'])>0:huaweiBscG3Ncell_df['Command']='ADD G3GNCELL:IDTYPE=BYNAME,SRC3GNCELLNAME="'+huaweiBscG3Ncell_df['SRC3GNCELLNAME']+'",NBR3GNCELLNAME="'+huaweiBscG3Ncell_df['NBR3GNCELLNAME']+'";'
            finalHuaweiBscG3Ncell_df=huaweiBscG3Ncell_df.reindex(columns=['BSC','SRC3GNCELLNAME','NBR3GNCELLNAME','Command'])
            finalHuaweiBscG3Ncell_df=finalHuaweiBscG3Ncell_df.sort_values('NBR3GNCELLNAME') 
            finalHuaweiBscG3Ncell_df=finalHuaweiBscG3Ncell_df.drop_duplicates()
            finalHuaweiBscG3Ncell_df.reset_index(inplace=True,drop=True)
            # ************************************ GCELLCCUTRANSYS (Huawei BSC) ************************************#
            huaweiBscGcellCutranSys_df=huaweiBscG3Ncell_df[['BSC','SRC3GNCELLNAME']].copy()
            huaweiBscGcellCutranSys_df.rename(columns={'SRC3GNCELLNAME':'CELL'},inplace=True)
            huaweiBscGcellCutranSys_df[['QI','QP','QC','FDDQMIN','FDDQMINOFFSET','FDDQOFF','FDDRSCPMIN']]=['7','7','15','6','0','0','6']
            if len(huaweiBscGcellCutranSys_df['CELL'])>0:huaweiBscGcellCutranSys_df['Command']='SET GCELLCCUTRANSYS:IDTYPE=BYNAME,CELLNAME="'+huaweiBscGcellCutranSys_df['CELL']+'",QI='+huaweiBscGcellCutranSys_df['QI']+',FDDQOFF='+huaweiBscGcellCutranSys_df['FDDQOFF']+',FDDRSCPMIN='+huaweiBscGcellCutranSys_df['FDDRSCPMIN']+',FDDQMIN='+huaweiBscGcellCutranSys_df['FDDQMIN']+',FDDQMINOFFSET='+huaweiBscGcellCutranSys_df['FDDQMINOFFSET']+',QP='+huaweiBscGcellCutranSys_df['QP']+',QSEARCHC='+huaweiBscGcellCutranSys_df['QC']+';'
            finalHuaweiBscGcellCutranSys_df=huaweiBscGcellCutranSys_df.reindex(columns=['BSC','CELL','QI','QP','QC','FDDQMIN','FDDQMINOFFSET','FDDQOFF','FDDRSCPMIN','Command'])
            finalHuaweiBscGcellCutranSys_df=finalHuaweiBscGcellCutranSys_df.astype({'QI':'int','QP':'int','QC':'int','FDDQMIN':'int','FDDQMINOFFSET':'int','FDDQOFF':'int','FDDRSCPMIN':'int'})
            finalHuaweiBscGcellCutranSys_df=finalHuaweiBscGcellCutranSys_df.sort_values('CELL') 
            finalHuaweiBscGcellCutranSys_df=finalHuaweiBscGcellCutranSys_df.drop_duplicates()
            finalHuaweiBscGcellCutranSys_df.reset_index(inplace=True,drop=True)
            # ************************************ UtranRelation (Ericsson RNC) ************************************#
            ericssonRncUtranRelation_df=freqNcell_df.loc[((freqNcell_df['RNCName'].str[-1]=='E')&((freqNcell_df['NCELLNAME'].str[0:2]+freqNcell_df['NCELLNAME'].str[4:8])==siteName)&(freqNcell_df['sourceUarfcnDl']==freqNcell_df['DestinationUarfcnDl'])),['CELLNAME','NCELLNAME','RNCName','RNCID','NRNCName','sourceUarfcnDl','DestinationUarfcnDl']].copy()
            ericssonRncUtranRelation_df[['mobilityRelationType','qOffset1sn','selectionPriority','loadSharingCandidate','Relation Type','qOffset2sn']]=['0 (HO_AND_CELL_RESEL)',0,1,'0 (FALSE)','Inter RNC',0]
            ericssonRncUtranRelation_df['RNC Location']=ericssonRncUtranRelation_df['RNCName']
            ericssonRncUtranRelation_df.rename(columns={'CELLNAME':'Source','NCELLNAME':'UtranRelationId','RNCName':'Source RNC Name','NRNCName':'Target RNC Name','RNCID':'RNC ID'},inplace=True)
            finalEricssonRncUtranRelation_df=ericssonRncUtranRelation_df.reindex(columns=['Source','UtranRelationId','mobilityRelationType','qOffset1sn','qOffset2sn','selectionPriority','loadSharingCandidate','RNC Location','Source RNC Name','RNC ID','Target RNC Name','Relation Type'])
            finalEricssonRncUtranRelation_df=finalEricssonRncUtranRelation_df.sort_values('UtranRelationId') 
            finalEricssonRncUtranRelation_df=finalEricssonRncUtranRelation_df.drop_duplicates()
            finalEricssonRncUtranRelation_df.reset_index(inplace=True,drop=True)
            # ********************************** ExternalUtranCell(Ericsson RNC) ***********************************#
            ericssonRncExternalUtran_df=ericssonRncUtranRelation_df[['UtranRelationId','Target RNC Name','Source RNC Name','RNC Location','RNC ID']].copy()
            ericssonRncExternalUtran_df=ericssonRncExternalUtran_df.merge(umtsData_df[['CellName','LAC','PSC','UarfcnDl','UarfcnUl','CellID']].copy(),how='inner',left_on='UtranRelationId',right_on='CellName')
            ericssonRncExternalUtran_df.rename(columns={'UtranRelationId':'ExternalUtranCellId','CellID':'cId','UarfcnDl':'uarfcnDl','UarfcnUl':'uarfcnUl','LAC':'lac','Target RNC Name':'External RNC','Source RNC Name':'RNC Name','PSC':'primaryScramblingCode'},inplace=True)
            ericssonRncExternalUtran_df[['individualOffset','maxTxPowerUl','primaryCpichPower','qQualMin','qRxLevMin','rac']]=[0,24,340,-18,-109,50]
            ericssonRncExternalUtran_df['ExtCell-RNC']=ericssonRncExternalUtran_df['ExternalUtranCellId']+'-'+ericssonRncExternalUtran_df['External RNC']
            finalEricssonRncExternalUtran_df=ericssonRncExternalUtran_df.reindex(columns=['ExternalUtranCellId','cId','uarfcnDl','uarfcnUl','individualOffset','lac','rac','maxTxPowerUl','primaryCpichPower','primaryScramblingCode','qQualMin','qRxLevMin','External RNC','ExtCell-RNC','RNC Location','RNC Name','RNC ID'])
            finalEricssonRncExternalUtran_df['cId']=finalEricssonRncExternalUtran_df['cId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonRncExternalUtran_df['uarfcnDl']=finalEricssonRncExternalUtran_df['uarfcnDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonRncExternalUtran_df['uarfcnUl']=finalEricssonRncExternalUtran_df['uarfcnUl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonRncExternalUtran_df['lac']=finalEricssonRncExternalUtran_df['lac'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonRncExternalUtran_df['primaryScramblingCode']=finalEricssonRncExternalUtran_df['primaryScramblingCode'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonRncExternalUtran_df=finalEricssonRncExternalUtran_df.sort_values('ExternalUtranCellId') 
            finalEricssonRncExternalUtran_df=finalEricssonRncExternalUtran_df.drop_duplicates()
            finalEricssonRncExternalUtran_df.reset_index(inplace=True,drop=True)
            # *************************************** Relation (Ericsson BSC) **************************************#
            ericssonBscRelation_df=neighbourData_df.loc[(neighbourData_df['DestinationSite']==siteName),['SourceCellName','DestinationCellName']].copy()
            ericssonBscRelation_df=ericssonBscRelation_df.merge(gsmData_df[['CellName','BSC']].copy(),how='inner',left_on='SourceCellName',right_on='CellName')
            ericssonBscRelation_df=(ericssonBscRelation_df[['SourceCellName','DestinationCellName','BSC']].copy()).merge(umtsData_df[['CellName','RNC','LAC','PSC','UarfcnDl','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            ericssonBscRelation_df.rename(columns={'SourceCellName':'GSM_Cell','CellName':'UMTS_Cell','UarfcnDl':'FDDARFCN','PSC':'SCRCODE','CellID':'CI','RNC':'RNC ID','BSC':'BSC Name'},inplace=True)
            ericssonBscRelation_df.loc[(((ericssonBscRelation_df['UMTS_Cell'].str[2:4]=='2U')|(ericssonBscRelation_df['UMTS_Cell'].str[2:4]=='5U')|(ericssonBscRelation_df['UMTS_Cell'].str[2:4]=='8U'))&(ericssonBscRelation_df['UMTS_Cell'].str[-1]=='1')),'UMTS_Cell']=ericssonBscRelation_df['UMTS_Cell'].str[:-1]+'4'
            ericssonBscRelation_df.loc[(((ericssonBscRelation_df['UMTS_Cell'].str[2:4]=='2U')|(ericssonBscRelation_df['UMTS_Cell'].str[2:4]=='5U')|(ericssonBscRelation_df['UMTS_Cell'].str[2:4]=='8U'))&(ericssonBscRelation_df['UMTS_Cell'].str[-1]=='2')),'UMTS_Cell']=ericssonBscRelation_df['UMTS_Cell'].str[:-1]+'5'
            if len(ericssonBscRelation_df['FDDARFCN'])>0:ericssonBscRelation_df['UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)']=ericssonBscRelation_df['FDDARFCN']+'-'+ericssonBscRelation_df['SCRCODE']+'-NODIV'
            if len(ericssonBscRelation_df['LAC'])>0:ericssonBscRelation_df['UTRANID (MCC-MNC-LAC-CI-RNC)']='432-11-'+ericssonBscRelation_df['LAC']+'-'+ericssonBscRelation_df['CI']+'-'+ericssonBscRelation_df['RNC ID']
            ericssonBscRelation_df=ericssonBscRelation_df[ericssonBscRelation_df['BSC Name'].str[-1]=='E'].copy()
            finalEricssonBscRelation_df=ericssonBscRelation_df.reindex(columns=['GSM_Cell','UMTS_Cell','UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)','FDDARFCN','SCRCODE','UTRANID (MCC-MNC-LAC-CI-RNC)','LAC','CI','RNC ID','BSC Name','Comment'])
            finalEricssonBscRelation_df['FDDARFCN']=finalEricssonBscRelation_df['FDDARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonBscRelation_df['SCRCODE']=finalEricssonBscRelation_df['SCRCODE'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonBscRelation_df['LAC']=finalEricssonBscRelation_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonBscRelation_df['CI']=finalEricssonBscRelation_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEricssonBscRelation_df=finalEricssonBscRelation_df.sort_values('UMTS_Cell') 
            finalEricssonBscRelation_df=finalEricssonBscRelation_df.drop_duplicates()
            finalEricssonBscRelation_df.reset_index(inplace=True,drop=True)
            # ******************************************************************************************************#
            # ******************************************************************************************************#
            with pd.ExcelWriter(umtsCddAddress,engine='xlsxwriter') as writer:
                finalNodebParameters_df.to_excel(writer,sheet_name='NodeB Parameters',index=False) 
                finalRedLines_df.to_excel(writer,sheet_name='RED-LINES',index=False) 
                finalNodebMultiCellGRP_df.to_excel(writer,sheet_name='NODEBMULTICELLGRP (H NODE)',index=False) 
                finalNodebMultiCellGRPItem_df.to_excel(writer,sheet_name='NODEBMULTICELLGRPITEM (H NODE)',index=False) 
                finalUCellRadioParameters_df.to_excel(writer,sheet_name='UCELL Radio Parameters',index=False) 
                finalUInterFreqNcell_df.to_excel(writer,sheet_name='UINTERFREQNCELL',index=False) 
                finalUIntraFreqNcell_df.to_excel(writer,sheet_name='UINTRAFREQNCELL',index=False) 
                finalUCellFstdrmtimet_df.to_excel(writer,sheet_name='UCELLFSTDRMTIMER',index=False)
                finalU2GNcell_df.to_excel(writer,sheet_name='U2GNCELL',index=False)
                finalUExt2GCell_df.to_excel(writer,sheet_name='UEXT2GCELL',index=False)
                finalUext3GCell_df.to_excel(writer,sheet_name='UEXT3GCELL',index=False)
                finalUcellNfreqPrioinfo_df.to_excel(writer,sheet_name='UCELLNFREQPRIOINFO',index=False)
                finalLteCell_df.to_excel(writer,sheet_name='ULTECELL',index=False)
                finalULteNcell_df.to_excel(writer,sheet_name='ULTENCELL',index=False)
                finalUcellHocomm_df.to_excel(writer,sheet_name='UCELLHOCOMM',index=False)
                finalHuaweiBscGext3Gcell_df.to_excel(writer,sheet_name='GEXT3GCELL (Huawei BSC)',index=False)
                finalHuaweiBscG3Ncell_df.to_excel(writer,sheet_name='G3GNCELL (Huawei BSC)',index=False)
                finalHuaweiBscGcellCutranSys_df.to_excel(writer,sheet_name='GCELLCCUTRANSYS (Huawei BSC)',index=False)
                finalEricssonRncUtranRelation_df.to_excel(writer,sheet_name='UtranRelation (Ericsson RNC)',index=False)
                finalEricssonRncExternalUtran_df.to_excel(writer,sheet_name='ExternalUtranCell(Ericsson RNC)',index=False)
                finalEricssonBscRelation_df.to_excel(writer,sheet_name='Relation (Ericsson BSC)',index=False)
            umtsMsg='ResponceOK.'
        else:umtsMsg=huaweiUmtsCDDEmpty(siteName,umtsCddAddress)
        return(umtsMsg)
    # except:return('ValueError')
def huaweiLteCDD(siteName:str,lteCddAddress:str,neighbourDataDict:list,siteDataDict:list,gsmDataDict:list,umtsDataDict:list,lteDataDict:list,umtsFreqDict:list,urfcnDlList:list,urfcnUlList:list,lteFreqDict:list,earfcnDlList:list,earfcnUlList:list):
    # try:
        lteMsg=''
        geranFreqGroup900List=[32,33,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111]
        geranFreqGroup1800List=[512,513,514,515,516,517,518,519,520,521,522,523,524,525,526,527,528,529,530,531,532,533,534,535,536,537,538,539,540,541,542,543,544,545,546,547,548,549,550,551,552,553,712,760]
        umtsFreq_df=pd.DataFrame(umtsFreqDict)
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        lteFreq_df=pd.DataFrame(lteFreqDict)
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        neighbourData_df=pd.DataFrame(neighbourDataDict)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        if ((len(lteData_df)>0)&(siteName in list(dict.fromkeys(list(lteData_df['lteSiteName']))))):
            # ***************************************** E-NodeB Parameters *****************************************#
            enodeBParameters_df=lteData_df.loc[(lteData_df['lteSiteName']==siteName),['CellName','eNBId']].copy()
            enodeBParameters_df[['UtranCsfbSwitch','GeranCsfbSwitch','UtranServiceHoSwitch','GeranServiceHoSwitch','UtranPsHoSwitch','GeranPsHoSwitch','UtranRedirectSwitch','EUTRANVOIPSUPPORTSWITCH','INTRAFREQCOVERHOSWITCH','INTRARATANRAUTODELSWITCH','INTRARATEVENTANRSWITCH']]=[1,1,1,1,1,1,1,1,1,1,1]
            enodeBParameters_df.rename(columns={'eNBId':'eNodeB ID'},inplace=True)
            finalEnodeBParameters_df=enodeBParameters_df.reindex(columns=['eNodeB ID','UtranCsfbSwitch','GeranCsfbSwitch','UtranServiceHoSwitch','GeranServiceHoSwitch','UtranPsHoSwitch','GeranPsHoSwitch','UtranRedirectSwitch','EUTRANVOIPSUPPORTSWITCH','INTRAFREQCOVERHOSWITCH','INTRARATANRAUTODELSWITCH','INTRARATEVENTANRSWITCH'])
            finalEnodeBParameters_df['eNodeB ID']=finalEnodeBParameters_df['eNodeB ID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalEnodeBParameters_df=finalEnodeBParameters_df.sort_values('eNodeB ID')           
            finalEnodeBParameters_df=finalEnodeBParameters_df.drop_duplicates()
            finalEnodeBParameters_df.reset_index(inplace=True,drop=True)
            # ********************************************* RED-LINES **********************************************#
            redLines_df=pd.DataFrame(columns=['Command'])
            for item in list(dict.fromkeys(list(lteData_df.loc[(lteData_df['lteSiteName']==siteName),'CellID']))):
                redLines_df.loc[len(redLines_df['Command']),'Command']='MOD CELLSEL:LOCALCELLID={},QRXLEVMIN=-60,QQUALMIN=0;'.format(item)
                redLines_df.loc[len(redLines_df['Command']),'Command']='MOD RRCCONNSTATETIMER:UEINACTIVETIMER=10;'
            finalRedLines_df=redLines_df.reindex(columns=['Command'])
            finalRedLines_df=finalRedLines_df.sort_values('Command') 
            finalRedLines_df=finalRedLines_df.drop_duplicates()
            finalRedLines_df.reset_index(inplace=True,drop=True)
            # ********************************************* BASE-LINE **********************************************#
            baseLine_df=pd.DataFrame(columns=['Command'])
            tempBaseLine_df=lteData_df.loc[(lteData_df['lteSiteName']==siteName),['CellName','DivisionDuplex','CellID']].copy()
            tempBaseLine_df['tec']=tempBaseLine_df['CellName'].str[2:4]
            tempBaseLine_df.reset_index(inplace=True,drop=True)
            if 'TDD' not in list(dict.fromkeys(list(tempBaseLine_df['DivisionDuplex']))):
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=PdcchOverlapSrchSpcSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=PccAnchorSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:COMPATIBILITYCTRLSWITCH=ApCqiRptAbnormalCtrlSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=SccBlindCfgSwitch-1&FreqCfgSwitch-0&SccA2RmvSwitch-1&HoWithSccCfgSwitch-0&SccModA6Switch-0&EnhancedPccAnchorSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=CaTrafficTriggerSwitch-0;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=GbrAmbrJudgeSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD GLOBALPROCSWITCH:PROTOCOLCOMPATIBILITYSW=CaGapMeasPriOffSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD GLOBALPROCSWITCH:PROTOCOLCOMPATIBILITYSW=SCellModCaMeasRmvSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD GLOBALPROCSWITCH:PROTOCOLCOMPATIBILITYSW=CaHoReqWithR9ConfigSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:COMPATIBILITYCTRLSWITCH=CaCqiAndAckAbnCtrlSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:HOALGOSWITCH=IntraFreqCoverHoSwitch-1&InterFreqCoverHoSwitch-1&UtranCsfbSwitch-1&GeranCsfbSwitch-1&UtranServiceHoSwitch-0&GeranServiceHoSwitch-0&UlQualityInterRATHoSwitch-0&InterPlmnHoSwitch-0&ServiceBasedInterFreqHoSwitch-0&UlQualityInterFreqHoSwitch-0&CsfbAdaptiveBlindHoSwitch-0&UtranCsfbSteeringSwitch-0&GeranCsfbSteeringSwitch-0&CSFBLoadInfoSwitch-0&EmcBlindHoA1Switch-0&EmcInterFreqBlindHoSwitch-0&EPlmnSwitch-0&ServiceReqInterFreqHoSwitch-0&VoipHoControlSwitch-0&UtranUltraFlashCsfbSwitch-0&GeranUltraFlashCsfbSwitch-0&RatLayerSwitch-0,HOMODESWITCH=UtranVoipCapSwitch-1&UtranPsHoSwitch-0&GeranPsHoSwitch-0&GeranNaccSwitch-0&GeranCcoSwitch-0&UtranSrvccSwitch-1&GeranSrvccSwitch-1&UtranRedirectSwitch-1&GeranRedirectSwitch-1&BlindHoSwitch-1&LcsSrvccSwitch-0&AutoGapSwitch-0&UeVoipOnHspaCapSwitch-0&UtranFddB1CapSwitch-0,ANRSWITCH=IntraRatEventAnrSwitch-1&IntraRatFastAnrSwitch-0&IntraRatAnrAutoDelSwitch-1&UtranEventAnrSwitch-1&GeranEventAnrSwitch-1&UtranFastAnrSwitch-0&GeranFastAnrSwitch-1&UtranAutoNrtDeleteSwitch-1&GeranAutoNrtDeleteSwitch-1&MlbBasedEventAnrSwitch-0&IntraRatNoHoSetAnrSwitch-1&IntraRatDoubleThdAnrSwitch-0&ServiceBasedEventAnrSwitch-0&ServiceReqEventAnrSwitch-0&IntraRatEnhancedEventAnrSwitch-0&InterFreqAngcAnrSwitch-0&CaBasedEventAnrSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOCOMM:INTERRATHOUTRANB1MEASQUAN=RSCP,INTERRATHOUTRANRPRTINTERVAL=480ms,INTERRATHOA1A2TRIGQUAN=RSRP,INTERRATHOEVENTTYPE=EventB1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CSFALLBACKPOLICYCFG:CSFBHOPOLICYCFG=REDIRECTION-1&CCO_HO-0&PS_HO-0,IDLEMODECSFBHOPOLICYCFG=REDIRECTION-1&CCO_HO-0&PS_HO-0;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CSFALLBACKBLINDHOCFG:CNOPERATORID=0,INTERRATHIGHESTPRI=UTRAN;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD RRCCONNSTATETIMER:UEINACTIVETIMER=10;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATPOLICYCFGGROUP:INTERRATPOLICYCFGGROUPID=0,UTRANHOCFG=PS_HO-1&SRVCC-0&REDIRECTION-1,GERANGSMHOCFG=SRVCC-0,GERANGPRSEDGEHOCFG=PS_HO-1&CCO_HO-1&SRVCC-0&REDIRECTION-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATPOLICYCFGGROUP:INTERRATPOLICYCFGGROUPID=1,UTRANHOCFG=PS_HO-0&SRVCC-1&REDIRECTION-0,GERANGSMHOCFG=SRVCC-1,GERANGPRSEDGEHOCFG=PS_HO-0&CCO_HO-0&SRVCC-1&REDIRECTION-0;'
                for i in range(0,len(tempBaseLine_df['CellName']),1):
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLALGOSWITCH:LOCALCELLID={},ANRFUNCTIONSWITCH=INTRA_RAT_ANR_SW-1&INTER_RAT_ANR_SW-1,HOALLOWEDSWITCH=UtranCsfbSwitch-1&GeranCsfbSwitch-1&UtranFlashCsfbSwitch-0,ULSCHSWITCH=PreAllocationSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLULSCHALGO:LOCALCELLID={},PREALLOCATIONBANDWIDTHRATIO=25,PREALLOCATIONMINPERIOD=5,PREALLOCATIONSIZE=80;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLSEL:LOCALCELLID={},QRXLEVMIN=-60,QRXLEVMINOFFSET=0,QQUALMINOFFSETCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLRESEL:LOCALCELLID={},QHYST=DB4_Q_HYST,SNONINTRASEARCHCFGIND=CFG,SNONINTRASEARCH=5,THRSHSERVLOW=2,CELLRESELPRIORITY=6,QRXLEVMIN=-60,PMAXCFGIND=CFG,PMAX=23,SINTRASEARCHCFGIND=CFG,SINTRASEARCH=25,TRESELEUTRAN=1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOCOMMGROUP:LOCALCELLID={},INTERRATHOCOMMGROUPID=0,INTERRATHOA1A2HYST=2,INTERRATHOA1A2TIMETOTRIG=640ms,INTERRATHOA1THDRSRP=-124,INTERRATHOA1THDRSRQ=-20,INTERRATHOA2THDRSRP=-124,INTERRATHOA2THDRSRQ=-24;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOUTRANGROUP:LOCALCELLID={},INTERRATHOUTRANGROUPID=0,INTERRATHOUTRANB1THDRSCP=-106,INTERRATHOUTRANB1HYST=2,INTERRATHOUTRANB1TIMETOTRIG=640ms,LDSVBASEDHOUTRANB1THDRSCP=-103;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLHOPARACFG:LOCALCELLID={},HOMODESWITCH=BlindHoSwitch-1&UtranPsHoSwitch-1&UtranRedirectSwitch-1&GeranRedirectSwitch-1,CELLHOALGOSWITCH=InterFreqCoverHoSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLHOPARACFG:LOCALCELLID={},HOMODESWITCH=UtranPsHoSwitch-0;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELGERAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELUTRAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELL:LOCALCELLID={},UEPOWERMAXCFGIND=CFG,UEPOWERMAX=23;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLALGOSWITCH:LOCALCELLID={},ANRFUNCTIONSWITCH=INTRA_RAT_ANR_SW-1&INTER_RAT_ANR_SW-1,HOALLOWEDSWITCH=UtranCsfbSwitch-1&GeranCsfbSwitch-1&UtranFlashCsfbSwitch-0,ULSCHSWITCH=PreAllocationSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLULSCHALGO:LOCALCELLID={},PREALLOCATIONBANDWIDTHRATIO=25,PREALLOCATIONMINPERIOD=5,PREALLOCATIONSIZE=80;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLSEL:LOCALCELLID={},QRXLEVMIN=-60,QRXLEVMINOFFSET=0,QQUALMINOFFSETCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLRESEL:LOCALCELLID={},QHYST=DB4_Q_HYST,SNONINTRASEARCHCFGIND=CFG,SNONINTRASEARCH=5,THRSHSERVLOW=2,CELLRESELPRIORITY=5,QRXLEVMIN=-60,PMAXCFGIND=CFG,PMAX=23,SINTRASEARCHCFGIND=CFG,SINTRASEARCH=25,TRESELEUTRAN=1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOCOMMGROUP:LOCALCELLID={},INTERRATHOCOMMGROUPID=0,INTERRATHOA1A2HYST=2,INTERRATHOA1A2TIMETOTRIG=640ms,INTERRATHOA1THDRSRP=-124,INTERRATHOA1THDRSRQ=-20,INTERRATHOA2THDRSRP=-124,INTERRATHOA2THDRSRQ=-24;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOUTRANGROUP:LOCALCELLID={},INTERRATHOUTRANGROUPID=0,INTERRATHOUTRANB1THDRSCP=-106,INTERRATHOUTRANB1HYST=2,INTERRATHOUTRANB1TIMETOTRIG=640ms,LDSVBASEDHOUTRANB1THDRSCP=-103;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLHOPARACFG:LOCALCELLID={},HOMODESWITCH=BlindHoSwitch-1&UtranPsHoSwitch-1&UtranRedirectSwitch-1&GeranRedirectSwitch-1,CELLHOALGOSWITCH=InterFreqCoverHoSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELGERAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELUTRAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELL:LOCALCELLID='+ tempBaseLine_df.loc[i,'CellID']+',UEPOWERMAXCFGIND=CFG,UEPOWERMAX=23;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLDLSCHALGO:LOCALCELLID={},CASCHSTRATEGY=DIFF_SCHEDULE;'.format(tempBaseLine_df.loc[i,'CellID'])
            else:
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=PdcchOverlapSrchSpcSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=PccAnchorSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:COMPATIBILITYCTRLSWITCH=ApCqiRptAbnormalCtrlSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=SccBlindCfgSwitch-1&FreqCfgSwitch-0&SccA2RmvSwitch-1&HoWithSccCfgSwitch-0&SccModA6Switch-0&EnhancedPccAnchorSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=CaTrafficTriggerSwitch-0;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:CAALGOSWITCH=GbrAmbrJudgeSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD GLOBALPROCSWITCH:PROTOCOLCOMPATIBILITYSW=CaGapMeasPriOffSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD GLOBALPROCSWITCH:PROTOCOLCOMPATIBILITYSW=SCellModCaMeasRmvSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD GLOBALPROCSWITCH:PROTOCOLCOMPATIBILITYSW=CaHoReqWithR9ConfigSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:COMPATIBILITYCTRLSWITCH=CaCqiAndAckAbnCtrlSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:HOALGOSWITCH=IntraFreqCoverHoSwitch-1&InterFreqCoverHoSwitch-1&UtranCsfbSwitch-1&GeranCsfbSwitch-1&UtranServiceHoSwitch-0&GeranServiceHoSwitch-0&UlQualityInterRATHoSwitch-0&InterPlmnHoSwitch-0&ServiceBasedInterFreqHoSwitch-0&UlQualityInterFreqHoSwitch-0&CsfbAdaptiveBlindHoSwitch-0&UtranCsfbSteeringSwitch-0&GeranCsfbSteeringSwitch-0&CSFBLoadInfoSwitch-0&EmcBlindHoA1Switch-0&EmcInterFreqBlindHoSwitch-0&EPlmnSwitch-0&ServiceReqInterFreqHoSwitch-0&VoipHoControlSwitch-0&UtranUltraFlashCsfbSwitch-0&GeranUltraFlashCsfbSwitch-0&RatLayerSwitch-0,HOMODESWITCH=UtranVoipCapSwitch-1&UtranPsHoSwitch-0&GeranPsHoSwitch-0&GeranNaccSwitch-0&GeranCcoSwitch-0&UtranSrvccSwitch-1&GeranSrvccSwitch-1&UtranRedirectSwitch-1&GeranRedirectSwitch-1&BlindHoSwitch-1&LcsSrvccSwitch-0&AutoGapSwitch-0&UeVoipOnHspaCapSwitch-0&UtranFddB1CapSwitch-0,ANRSWITCH=IntraRatEventAnrSwitch-1&IntraRatFastAnrSwitch-0&IntraRatAnrAutoDelSwitch-1&UtranEventAnrSwitch-1&GeranEventAnrSwitch-1&UtranFastAnrSwitch-0&GeranFastAnrSwitch-1&UtranAutoNrtDeleteSwitch-1&GeranAutoNrtDeleteSwitch-1&MlbBasedEventAnrSwitch-0&IntraRatNoHoSetAnrSwitch-1&IntraRatDoubleThdAnrSwitch-0&ServiceBasedEventAnrSwitch-0&ServiceReqEventAnrSwitch-0&IntraRatEnhancedEventAnrSwitch-0&InterFreqAngcAnrSwitch-0&CaBasedEventAnrSwitch-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOCOMM:INTERRATHOUTRANB1MEASQUAN=RSCP,INTERRATHOUTRANRPRTINTERVAL=480ms,INTERRATHOA1A2TRIGQUAN=RSRP,INTERRATHOEVENTTYPE=EventB1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CSFALLBACKPOLICYCFG:CSFBHOPOLICYCFG=REDIRECTION-1&CCO_HO-0&PS_HO-0,IDLEMODECSFBHOPOLICYCFG=REDIRECTION-1&CCO_HO-0&PS_HO-0;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CSFALLBACKBLINDHOCFG:CNOPERATORID=0,INTERRATHIGHESTPRI=UTRAN;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD RRCCONNSTATETIMER:UEINACTIVETIMER=10;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATPOLICYCFGGROUP:INTERRATPOLICYCFGGROUPID=0,UTRANHOCFG=PS_HO-1&SRVCC-0&REDIRECTION-1,GERANGSMHOCFG=SRVCC-0,GERANGPRSEDGEHOCFG=PS_HO-1&CCO_HO-1&SRVCC-0&REDIRECTION-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATPOLICYCFGGROUP:INTERRATPOLICYCFGGROUPID=1,UTRANHOCFG=PS_HO-0&SRVCC-1&REDIRECTION-0,GERANGSMHOCFG=SRVCC-1,GERANGPRSEDGEHOCFG=PS_HO-0&CCO_HO-0&SRVCC-1&REDIRECTION-0;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD ENODEBALGOSWITCH:COMPATIBILITYCTRLSWITCH=FddTddCaPcellDuplexFdd-1;'
                baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTRARATHOCOMM:INTRAFREQHOA3TRIGQUAN=RSRQ,INTERFREQHOA1A2TRIGQUAN=BOTH,A3INTERFREQHOA1A2TRIGQUAN=BOTH;'
                for i in range(0,len(tempBaseLine_df['CellName']),1):
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLALGOSWITCH:LOCALCELLID={},ANRFUNCTIONSWITCH=INTRA_RAT_ANR_SW-1&INTER_RAT_ANR_SW-1,HOALLOWEDSWITCH=UtranCsfbSwitch-1&GeranCsfbSwitch-1&UtranFlashCsfbSwitch-0,ULSCHSWITCH=PreAllocationSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLULSCHALGO:LOCALCELLID={},PREALLOCATIONBANDWIDTHRATIO=25,PREALLOCATIONMINPERIOD=5,PREALLOCATIONSIZE=80;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLSEL:LOCALCELLID={},QRXLEVMIN=-60,QRXLEVMINOFFSET=0,QQUALMINOFFSETCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLRESEL:LOCALCELLID={},QHYST=DB4_Q_HYST,SNONINTRASEARCHCFGIND=CFG,SNONINTRASEARCH=4,THRSHSERVLOW=2,CELLRESELPRIORITY=6,QRXLEVMIN=-60,PMAXCFGIND=CFG,PMAX=23,SINTRASEARCHCFGIND=CFG,SINTRASEARCH=25,TRESELEUTRAN=1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOCOMMGROUP:LOCALCELLID={},INTERRATHOCOMMGROUPID=0,INTERRATHOA1A2HYST=2,INTERRATHOA1A2TIMETOTRIG=640ms,INTERRATHOA1THDRSRP=-124,INTERRATHOA1THDRSRQ=-20,INTERRATHOA2THDRSRP=-124,INTERRATHOA2THDRSRQ=-24;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOUTRANGROUP:LOCALCELLID={},INTERRATHOUTRANGROUPID=0,INTERRATHOUTRANB1THDRSCP=-106,INTERRATHOUTRANB1HYST=2,INTERRATHOUTRANB1TIMETOTRIG=640ms,LDSVBASEDHOUTRANB1THDRSCP=-103;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLHOPARACFG:LOCALCELLID={},BLINDHOA1A2THDRSRP=-124,HOMODESWITCH=BlindHoSwitch-1&UtranPsHoSwitch-0&UtranRedirectSwitch-1&GeranRedirectSwitch-1,CELLHOALGOSWITCH=InterFreqCoverHoSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLHOPARACFG:LOCALCELLID={},HOMODESWITCH=UtranPsHoSwitch-0;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELGERAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELUTRAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELL:LOCALCELLID={},UEPOWERMAXCFGIND=CFG,UEPOWERMAX=23;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLALGOSWITCH:LOCALCELLID={},ANRFUNCTIONSWITCH=INTRA_RAT_ANR_SW-1&INTER_RAT_ANR_SW-1,HOALLOWEDSWITCH=UtranCsfbSwitch-1&GeranCsfbSwitch-1&UtranFlashCsfbSwitch-0,ULSCHSWITCH=PreAllocationSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLULSCHALGO:LOCALCELLID={},PREALLOCATIONBANDWIDTHRATIO=25,PREALLOCATIONMINPERIOD=5,PREALLOCATIONSIZE=80;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLSEL:LOCALCELLID={},QRXLEVMIN=-60,QRXLEVMINOFFSET=0,QQUALMINOFFSETCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLRESEL:LOCALCELLID={},QHYST=DB4_Q_HYST,SNONINTRASEARCHCFGIND=CFG,SNONINTRASEARCH=4,THRSHSERVLOW=2,CELLRESELPRIORITY=6,QRXLEVMIN=-60,PMAXCFGIND=CFG,PMAX=23,SINTRASEARCHCFGIND=CFG,SINTRASEARCH=25,TRESELEUTRAN=1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOCOMMGROUP:LOCALCELLID={},INTERRATHOCOMMGROUPID=0,INTERRATHOA1A2HYST=2,INTERRATHOA1A2TIMETOTRIG=640ms,INTERRATHOA1THDRSRP=-124,INTERRATHOA1THDRSRQ=-20,INTERRATHOA2THDRSRP=-124,INTERRATHOA2THDRSRQ=-24;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERRATHOUTRANGROUP:LOCALCELLID={},INTERRATHOUTRANGROUPID=0,INTERRATHOUTRANB1THDRSCP=-106,INTERRATHOUTRANB1HYST=2,INTERRATHOUTRANB1TIMETOTRIG=640ms,LDSVBASEDHOUTRANB1THDRSCP=-103;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLHOPARACFG:LOCALCELLID={},BLINDHOA1A2THDRSRP=-124,HOMODESWITCH=BlindHoSwitch-1&UtranPsHoSwitch-0&UtranRedirectSwitch-1&GeranRedirectSwitch-1,CELLHOALGOSWITCH=InterFreqCoverHoSwitch-1;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELGERAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='ADD CELLRESELUTRAN:LOCALCELLID={},SPEEDSTATESFCFGIND=NOT_CFG;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELL:LOCALCELLID={},UEPOWERMAXCFGIND=CFG,UEPOWERMAX=23;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD CELLDLSCHALGO:LOCALCELLID={},CASCHSTRATEGY=DIFF_SCHEDULE;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERFREQHOGROUP:LOCALCELLID={},INTERFREQHOGROUPID=0,INTERFREQHOA3OFFSET=4,A3INTERFREQHOA1THDRSRP=-121,A3INTERFREQHOA2THDRSRP=-121,A3INTERFREQHOA1THDRSRQ=-34,A3INTERFREQHOA2THDRSRQ=-34;'.format(tempBaseLine_df.loc[i,'CellID'])
                    baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD INTERFREQHOGROUP:LOCALCELLID={},INTERFREQHOGROUPID=1,INTERFREQHOA3OFFSET=4,A3INTERFREQHOA1THDRSRP=-100,A3INTERFREQHOA2THDRSRP=-103,A3INTERFREQHOA1THDRSRQ=-24,A3INTERFREQHOA2THDRSRQ=-26;'.format(tempBaseLine_df.loc[i,'CellID'])
                    if (tempBaseLine_df.loc[i,'DivisionDuplex']=='TDD'):
                        for item in ['3300','3102','1500','1329','425','450','500']:baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD EUTRANINTERNFREQ:LOCALCELLID={},DLEARFCN={},CELLRESELPRIORITYCFGIND=CFG,CELLRESELPRIORITY=6,INTERFREQHOEVENTTYPE=EventA3,QOFFSETFREQCONN=dB2;'.format(tempBaseLine_df.loc[i,'CellID'],item)
                    else:
                        for item in ['38750','38752','38950','39525']:baseLine_df.loc[len(baseLine_df['Command']),'Command']='MOD EUTRANINTERNFREQ:LOCALCELLID={},DLEARFCN={},CELLRESELPRIORITYCFGIND=CFG,CELLRESELPRIORITY=6,INTERFREQHOEVENTTYPE=EventA3,QOFFSETFREQCONN=dB-2;'.format(tempBaseLine_df.loc[i,'CellID'],item)
            finalBaseLine_df=baseLine_df.reindex(columns=['Command'])
            finalBaseLine_df=finalBaseLine_df.sort_values('Command') 
            finalBaseLine_df=finalBaseLine_df.drop_duplicates()
            finalBaseLine_df.reset_index(inplace=True,drop=True)
            # ***************************************** RRCCONNSTATETIMER ******************************************#
            rrcConnStateTimer_df=lteData_df.loc[(lteData_df['lteSiteName']==siteName),['CellName','DivisionDuplex']].copy()
            rrcConnStateTimer_df['NODE']=rrcConnStateTimer_df['CellName'].str[0:8]
            rrcConnStateTimer_df[['UEINACTIVETIMER','Command']]=[10,'MOD RRCCONNSTATETIMER:UEINACTIVETIMER=10;']
            finalRrcConnStateTimer_df=rrcConnStateTimer_df.reindex(columns=['NODE','UEINACTIVETIMER','Command'])
            finalRrcConnStateTimer_df=finalRrcConnStateTimer_df.sort_values('NODE') 
            finalRrcConnStateTimer_df=finalRrcConnStateTimer_df.drop_duplicates()
            finalRrcConnStateTimer_df.reset_index(inplace=True,drop=True)
            # *************************************** CELL Radio Parameters ****************************************# 
            cellRadioParameters_df=lteData_df[(lteData_df['lteSiteName']==siteName)].copy()
            cellRadioParameters_df['4G Transmitter ID']=cellRadioParameters_df['CellName'].str[:-1]
            cellRadioParameters_df[['CSFBHOUTRANTIMETOTRIG','CSFBHOGERANTIMETOTRIG','CSFBHOUTRANB1THDRSCP','CSFBHOUTRANB1THDECN0','CSFBHOGERANB1THD','QRXLEVMIN(ADD CELLSEL)','QRXLEVMIN(ADD CELLRESEL)','SNONINTRASEARCHCFGIND','SNONINTRASEARCH','THRSHSERVLOW','CELLRESELPRIORITY (MOD CELLRESEL)','PMAXCFGIND','SINTRASEARCHCFGIND','SINTRASEARCH','CELLRESELPRIORITYCFGIND','CELLRESELPRIORITY(ADD UTRANNFREQ)','QRxLevMin (ADD UTRANNFREQ)','THRESHXLOW','SPEEDSTATESFCFGIND','INTERRATHOCOMMGROUPID','INTERRATHOA1THDRSRP','INTERRATHOA2THDRSRP','INTERRATHOUTRANGROUPID','INTERRATHOUTRANB1THDRSCP','INTERRATHOUTRANB1HYST','INTERRATHOUTRANB1TIMETOTRIG','CellReselPriority (ADD GERANNFREQGROUP)','QRxLevMin (ADD GERANNFREQGROUP)','power','Cell Radius','TxRxMode','Subframe assignment','Special subframe patterns']]=['40ms','40ms',-106,-13,-103,-64,-64,'CFG',10,3,6,'NOT_CFG','CFG',25,'CFG',4,-58,6,'NOT_CFG',0,-111,-115,0,-103,2,'640ms',2,0,212,10000,'4T4R','','']
            cellRadioParameters_df['LTE BAND']=cellRadioParameters_df['Bandwidth'].str[:-3]+'MHz'
            cellRadioParameters_df.loc[((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L')),'LTE BAND']='E-UTRA Band 7 - '+cellRadioParameters_df['LTE BAND']
            cellRadioParameters_df.loc[(lteData_df['CellName'].str[2:4]=='2L'),'LTE BAND']='E-UTRA Band 3 - '+cellRadioParameters_df['LTE BAND']
            cellRadioParameters_df.loc[((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L')),'LTE BAND']='E-UTRA Band 1 - '+cellRadioParameters_df['LTE BAND']
            cellRadioParameters_df.loc[(lteData_df['CellName'].str[2:4]=='5L'),'LTE BAND']='E-UTRA Band 40 - '+cellRadioParameters_df['LTE BAND']
            cellRadioParameters_df.loc[(lteData_df['CellName'].str[2:4]=='5L'),['TxRxMode','Subframe assignment','Special subframe patterns']]=['8T8R','SA2','SSP7']
            cellRadioParameters_df.rename(columns={'eNBId':'4G Site ID','CellName':'Cell Name','CellID':'4G Local Cell ID','EarfcnDl':'downlink EARFCN','PRACH':'Root sequence','DivisionDuplex':'Cell FDD TDD indication'},inplace=True)
            finalCellRadioParameters_df=cellRadioParameters_df.reindex(columns=['4G Site ID','4G Transmitter ID','Cell Name','4G Local Cell ID','LTE BAND','TxRxMode','downlink EARFCN','PCI','Root sequence','TAC','Cell Radius','Subframe assignment','Special subframe patterns','Cell FDD TDD indication','power','CSFBHOUTRANTIMETOTRIG','CSFBHOGERANTIMETOTRIG','CSFBHOUTRANB1THDRSCP','CSFBHOUTRANB1THDECN0','CSFBHOGERANB1THD','QRXLEVMIN(ADD CELLSEL)','QRXLEVMIN(ADD CELLRESEL)','SNONINTRASEARCHCFGIND','SNONINTRASEARCH','THRSHSERVLOW','CELLRESELPRIORITY (MOD CELLRESEL)','PMAXCFGIND','SINTRASEARCHCFGIND','SINTRASEARCH','CELLRESELPRIORITYCFGIND','CELLRESELPRIORITY(ADD UTRANNFREQ)','QRxLevMin (ADD UTRANNFREQ)','THRESHXLOW','SPEEDSTATESFCFGIND','INTERRATHOCOMMGROUPID','INTERRATHOA1THDRSRP','INTERRATHOA2THDRSRP','INTERRATHOUTRANGROUPID','INTERRATHOUTRANB1THDRSCP','INTERRATHOUTRANB1HYST','INTERRATHOUTRANB1TIMETOTRIG','CellReselPriority (ADD GERANNFREQGROUP)','QRxLevMin (ADD GERANNFREQGROUP)'])
            finalCellRadioParameters_df['4G Site ID']=finalCellRadioParameters_df['4G Site ID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalCellRadioParameters_df['4G Local Cell ID']=finalCellRadioParameters_df['4G Local Cell ID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalCellRadioParameters_df['downlink EARFCN']=finalCellRadioParameters_df['downlink EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalCellRadioParameters_df['PCI']=finalCellRadioParameters_df['PCI'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalCellRadioParameters_df['Root sequence']=finalCellRadioParameters_df['Root sequence'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalCellRadioParameters_df['TAC']=finalCellRadioParameters_df['TAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCellRadioParameters_df=finalCellRadioParameters_df.sort_values('Cell Name') 
            finalCellRadioParameters_df=finalCellRadioParameters_df.drop_duplicates()
            finalCellRadioParameters_df.reset_index(inplace=True,drop=True)
            # ******************************************* CELLALGOSWITCH *******************************************#
            cellAlgoSwitch_df=finalCellRadioParameters_df[['4G Site ID','4G Transmitter ID','Cell Name','4G Local Cell ID']].copy()
            cellAlgoSwitch_df[['CQIADJALGOSWITCH','FREQPRIORIFBLINDHOSWITCH','FREQSELSWITCH','HORASWITCH','INNERLOOPPUCCHSWITCH','INNERLOOPPUSCHSWITCH','MRCIRCADPTSWITCH','PDCCHPCSWITCH','PUCCHSWITCH','SINRADJUSTSWITCH','SMARTPREALLOCATIONSWITCH','SRSALGOSWITCH','UlJointReceptionSwitch','UNSYNCRASWITCH',' RACH algorithm switch']]=[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
            finalCellAlgoSwitch_df=cellAlgoSwitch_df.reindex(columns=['4G Site ID','4G Transmitter ID','Cell Name','4G Local Cell ID','CQIADJALGOSWITCH','FREQPRIORIFBLINDHOSWITCH','FREQSELSWITCH','HORASWITCH','INNERLOOPPUCCHSWITCH','INNERLOOPPUSCHSWITCH','MRCIRCADPTSWITCH','PDCCHPCSWITCH','PUCCHSWITCH','SINRADJUSTSWITCH','SMARTPREALLOCATIONSWITCH','SRSALGOSWITCH','UlJointReceptionSwitch','UNSYNCRASWITCH',' RACH algorithm switch'])
            finalCellAlgoSwitch_df=finalCellAlgoSwitch_df.sort_values('Cell Name') 
            finalCellAlgoSwitch_df=finalCellAlgoSwitch_df.drop_duplicates()
            finalCellAlgoSwitch_df.reset_index(inplace=True,drop=True)
            # ******************************************** CELLHOPARACFG *******************************************#
            cellHoparacfg_df=finalCellRadioParameters_df[['4G Transmitter ID','Cell Name']].copy()
            cellHoparacfg_df.rename(columns={'Cell Name':'4G cell Name'},inplace=True)
            cellHoparacfg_df['4G Site Name']=cellHoparacfg_df['4G Transmitter ID'].str[:-1]
            cellHoparacfg_df[['BlindHoSwitch','UtranPsHoSwitch','UtranSrvccSwitch','GeranSrvccSwitch','UtranRedirectSwitch','GeranRedirectSwitch','InterFreqCoverHoSwitch']]=[1,1,1,1,1,1,1]
            finalCellHoparacfg_df=cellHoparacfg_df.reindex(columns=['4G Site Name','4G cell Name','BlindHoSwitch','UtranPsHoSwitch','UtranSrvccSwitch','GeranSrvccSwitch','UtranRedirectSwitch','GeranRedirectSwitch','InterFreqCoverHoSwitch'])
            finalCellHoparacfg_df=finalCellHoparacfg_df.sort_values('4G cell Name') 
            finalCellHoparacfg_df=finalCellHoparacfg_df.drop_duplicates()
            finalCellHoparacfg_df.reset_index(inplace=True,drop=True)
            # ************************************************ ANR *************************************************#
            anr_df=finalCellHoparacfg_df[['4G Site Name','4G cell Name']].copy()
            anr_df[['IntraRatEventAnrSwitch','IntraRatFastAnrSwitch','IntraRatAnrAutoDelSwitch','UtranEventAnrSwitch','GeranEventAnrSwitch','UtranFastAnrSwitch','GeranFastAnrSwitch','CdmaFastAnrSwitch','UtranAutoNrtDeleteSwitch','GeranAutoNrtDeleteSwitch','CdmaAutoNrtDeleteSwitch','ExtendIntraRatAnrSwitch','CdmaEventAnrSwitch','MlbBasedEventAnrSwitch','IntraRatNoHoSetAnrSwitch','IntraRatDoubleThdAnrSwitch','ServiceBasedEventAnrSwitch','ServiceReqEventAnrSwitch','IntraRatEnhancedEventAnrSwitch']]=['on','off','on','on','on','off','off','off','on','on','on','off','off','off','off','off','off','off','off']
            finalAnr_df=anr_df.reindex(columns=['4G Site Name','4G cell Name','IntraRatEventAnrSwitch','IntraRatFastAnrSwitch','IntraRatAnrAutoDelSwitch','UtranEventAnrSwitch','GeranEventAnrSwitch','UtranFastAnrSwitch','GeranFastAnrSwitch','CdmaFastAnrSwitch','UtranAutoNrtDeleteSwitch','GeranAutoNrtDeleteSwitch','CdmaAutoNrtDeleteSwitch','ExtendIntraRatAnrSwitch','CdmaEventAnrSwitch','MlbBasedEventAnrSwitch','IntraRatNoHoSetAnrSwitch','IntraRatDoubleThdAnrSwitch','ServiceBasedEventAnrSwitch','ServiceReqEventAnrSwitch','IntraRatEnhancedEventAnrSwitch'])
            finalAnr_df=finalAnr_df.sort_values('4G cell Name')
            finalAnr_df=finalAnr_df.drop_duplicates()
            finalAnr_df.reset_index(inplace=True,drop=True)
            # ********************************************* CELLRESEL **********************************************#
            cellResel_df=finalCellAlgoSwitch_df[['4G Transmitter ID','4G Local Cell ID']].copy()
            cellResel_df.rename(columns={'4G Local Cell ID':'LOCALCELLID'},inplace=True)
            cellResel_df['eNodeB Name']=cellResel_df['4G Transmitter ID'].str[0:8]    
            cellResel_df[['QHYST','SPEEDDEPRESELCFGIND','TEVALUATION','THYSTNORMAL','NCELLCHANGEMEDIUM','NCELLCHANGEHIGH','QHYSTSFMEDIUM','QHYSTSFHIGH','SNONINTRASEARCHCFGIND','SNONINTRASEARCH','THRSHSERVLOW','CELLRESELPRIORITY','QRXLEVMIN','PMAXCFGIND','SINTRASEARCHCFGIND','SINTRASEARCH','MEASBANDWIDTHCFGIND','TRESELEUTRAN','SPEEDSTATESFCFGIND','TRESELEUTRANSFMEDIUM','TRESELEUTRANSFHIGH','NEIGHCELLCONFIG','PRESENCEANTENNAPORT1','SINTRASEARCHQ','SNONINTRASEARCHQ','THRSHSERVLOWQCFGIND','QQUALMINCFGIND','QQUALMIN']]=['DB4_Q_HYST','CFG','S60_T_EVALULATION','S30_T_HYST_NORMAL',4,8,'DB0_Q_HYST_SF_MEDIUM','DB0_Q_HYST_SF_HIGH','CFG',5,2,6,-60,'NOT_CFG','CFG',25,'NOT_CFG',1,'CFG','T_RESEL_SF_1DOT0','T_RESEL_SF_0DOT75','BitString01','BOOLEAN_FALSE',5,4,'NOT_CFG','CFG','-18;']
            finalCellResel_df=cellResel_df.reindex(columns=['eNodeB Name','LOCALCELLID','QHYST','SPEEDDEPRESELCFGIND','TEVALUATION','THYSTNORMAL','NCELLCHANGEMEDIUM','NCELLCHANGEHIGH','QHYSTSFMEDIUM','QHYSTSFHIGH','SNONINTRASEARCHCFGIND','SNONINTRASEARCH','THRSHSERVLOW','CELLRESELPRIORITY','QRXLEVMIN','PMAXCFGIND','SINTRASEARCHCFGIND','SINTRASEARCH','MEASBANDWIDTHCFGIND','TRESELEUTRAN','SPEEDSTATESFCFGIND','TRESELEUTRANSFMEDIUM','TRESELEUTRANSFHIGH','NEIGHCELLCONFIG','PRESENCEANTENNAPORT1','SINTRASEARCHQ','SNONINTRASEARCHQ','THRSHSERVLOWQCFGIND','QQUALMINCFGIND','QQUALMIN'])
            finalCellResel_df=finalCellResel_df.sort_values('LOCALCELLID')
            finalCellResel_df=finalCellResel_df.drop_duplicates()
            finalCellResel_df.reset_index(inplace=True,drop=True)
            # ********************************************** PDSCHCFG **********************************************#
            pdschcfg_df=finalCellRadioParameters_df[['Cell Name','4G Local Cell ID']].copy()
            pdschcfg_df.rename(columns={'Cell Name':'CELLNAME','4G Local Cell ID':'LOCALCELLID'},inplace=True)
            pdschcfg_df['NODE']=pdschcfg_df['CELLNAME'].str[:-2]
            pdschcfg_df[['REFERENCESIGNALPWR','PB','REFERENCESIGNALPWRMARGIN']]=['212','1','0']
            if len(pdschcfg_df['LOCALCELLID'])>0:pdschcfg_df['Command']='MOD PDSCHCFG:LOCALCELLID='+pdschcfg_df['LOCALCELLID'].apply(int).apply(str)+',REFERENCESIGNALPWR='+pdschcfg_df['REFERENCESIGNALPWR']+',PB='+pdschcfg_df['PB']+',REFERENCESIGNALPWRMARGIN='+pdschcfg_df['REFERENCESIGNALPWRMARGIN']+';'
            finalPdschcfg_df=pdschcfg_df.reindex(columns=['NODE','CELLNAME','LOCALCELLID','REFERENCESIGNALPWR','PB','REFERENCESIGNALPWRMARGIN','Command'])
            finalPdschcfg_df['LOCALCELLID']=finalPdschcfg_df['LOCALCELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalPdschcfg_df=finalPdschcfg_df.astype({'REFERENCESIGNALPWR':'float','PB':'int','REFERENCESIGNALPWRMARGIN':'int'})
            finalPdschcfg_df=finalPdschcfg_df.sort_values('CELLNAME')
            finalPdschcfg_df=finalPdschcfg_df.drop_duplicates()
            finalPdschcfg_df.reset_index(inplace=True,drop=True)
            # ******************************************* GERANNFREQGROUP ******************************************#
            geRannFreqGroup_df=pd.DataFrame()
            tempGeRannFreqGroup_df=finalPdschcfg_df[['NODE','CELLNAME','LOCALCELLID']].copy()
            tempGeRannFreqGroup_df[['GERANVERSION','QRXLEVMIN','THRESHXHIGH','THRESHXLOW']]=['EDGE','6','6','6']
            tempGeRannFreqGroup_df=tempGeRannFreqGroup_df.copy()
            tempGeRannFreqGroup_df[['BCCHGROUPID','STARTINGARFCN']]=['0','86']
            geRannFreqGroup_df=pd.concat([tempGeRannFreqGroup_df,geRannFreqGroup_df],axis=0)
            tempGeRannFreqGroup_df[['BCCHGROUPID','STARTINGARFCN']]=['1','673']
            geRannFreqGroup_df=pd.concat([tempGeRannFreqGroup_df,geRannFreqGroup_df],axis=0)
            if len(geRannFreqGroup_df['LOCALCELLID'])>0:geRannFreqGroup_df['Command']='ADD GERANNFREQGROUP:LOCALCELLID='+geRannFreqGroup_df['LOCALCELLID'].apply(int).apply(str)+',BCCHGROUPID='+geRannFreqGroup_df['BCCHGROUPID']+',GERANVERSION='+geRannFreqGroup_df['GERANVERSION']+',STARTINGARFCN='+geRannFreqGroup_df['STARTINGARFCN']+',BANDINDICATOR=GSM_dcs1800,CELLRESELPRIORITYCFGIND=CFG,CELLRESELPRIORITY=1,PMAXGERANCFGIND=NOT_CFG,QRXLEVMIN='+geRannFreqGroup_df['QRXLEVMIN']+',THRESHXHIGH='+geRannFreqGroup_df['THRESHXHIGH']+',THRESHXLOW='+geRannFreqGroup_df['THRESHXLOW']+';'
            finalGeRannFreqGroup_df=geRannFreqGroup_df.reindex(columns=['NODE','CELLNAME','LOCALCELLID','BCCHGROUPID','STARTINGARFCN','GERANVERSION','QRXLEVMIN','THRESHXHIGH','THRESHXLOW','Command'])
            finalGeRannFreqGroup_df=finalGeRannFreqGroup_df.astype({'BCCHGROUPID':'int','STARTINGARFCN':'int','QRXLEVMIN':'int','THRESHXHIGH':'int','THRESHXLOW':'int'})
            finalGeRannFreqGroup_df['LOCALCELLID']=finalGeRannFreqGroup_df['LOCALCELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRannFreqGroup_df=finalGeRannFreqGroup_df.sort_values('CELLNAME')
            finalGeRannFreqGroup_df=finalGeRannFreqGroup_df.drop_duplicates()
            finalGeRannFreqGroup_df.reset_index(inplace=True,drop=True)
            # **************************************** GERANNFREQGROUPARFCN ****************************************#
            geRannFreqGroupArfcn_df=pd.DataFrame()
            tempGeRannFreqGroupArfcn_df=finalPdschcfg_df[['NODE','CELLNAME','LOCALCELLID']].copy()
            geRannFreqGroup_df=pd.DataFrame(geranFreqGroup900List+geranFreqGroup1800List,columns=['GERANARFCN'])
            for i in range(0,len(tempGeRannFreqGroupArfcn_df['CELLNAME']),1):
                geRannFreqGroup_df['NODE']=tempGeRannFreqGroupArfcn_df.loc[i,'NODE']
                geRannFreqGroup_df['CELLNAME']=tempGeRannFreqGroupArfcn_df.loc[i,'CELLNAME']
                geRannFreqGroup_df['LOCALCELLID']=tempGeRannFreqGroupArfcn_df.loc[i,'LOCALCELLID']
                geRannFreqGroupArfcn_df=pd.concat([geRannFreqGroupArfcn_df,geRannFreqGroup_df],axis=0)
            geRannFreqGroupArfcn_df.loc[(geRannFreqGroupArfcn_df['GERANARFCN']>200),'BCCHGROUPID']='1'
            geRannFreqGroupArfcn_df.loc[(geRannFreqGroupArfcn_df['GERANARFCN']<200),'BCCHGROUPID']='0'
            if len(geRannFreqGroupArfcn_df['LOCALCELLID'])>0:geRannFreqGroupArfcn_df['Command']='ADD GERANNFREQGROUPARFCN:LOCALCELLID='+geRannFreqGroupArfcn_df['LOCALCELLID'].apply(int).apply(str)+',BCCHGROUPID='+geRannFreqGroupArfcn_df['BCCHGROUPID']+',GERANARFCN='+geRannFreqGroupArfcn_df['GERANARFCN'].apply(int).apply(str)+';'
            finalGeRannFreqGroupArfcn_df=geRannFreqGroupArfcn_df.reindex(columns=['NODE','CELLNAME','LOCALCELLID','BCCHGROUPID','GERANARFCN','Command'])
            finalGeRannFreqGroupArfcn_df=finalGeRannFreqGroupArfcn_df.astype({'BCCHGROUPID':'int','GERANARFCN':'int'})
            finalGeRannFreqGroupArfcn_df['LOCALCELLID']=finalGeRannFreqGroupArfcn_df['LOCALCELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRannFreqGroupArfcn_df=finalGeRannFreqGroupArfcn_df.sort_values('GERANARFCN')
            finalGeRannFreqGroupArfcn_df=finalGeRannFreqGroupArfcn_df.drop_duplicates()
            finalGeRannFreqGroupArfcn_df.reset_index(inplace=True,drop=True)
            # **************************************** GERANEXTERNALCELL ****************************************#
            geRanCell_df=finalPdschcfg_df[['NODE','CELLNAME','LOCALCELLID']].copy()
            geRanCell_df=geRanCell_df.merge(gsmData_df[['CellName','LAC','BSIC','BCCH900','BCCH1800','CellID']].copy(),how='inner',left_on=(geRanCell_df['CELLNAME'].str[0:2]+geRanCell_df['CELLNAME'].str[4:9]),right_on='CellName')
            geRanCell_df['BCCH']=geRanCell_df['BCCH900']
            geRanCell_df.loc[(geRanCell_df['BCCH']==''),'BCCH']=geRanCell_df['BCCH1800']
            geRanExternalCell_df=geRanCell_df[['NODE','CellName','CellID','LAC','BCCH','BSIC']].copy()
            geRanExternalCell_df['NETWORKCOLOURCODE']=geRanExternalCell_df['BSIC'].apply(int)//10
            geRanExternalCell_df['BASESTATIONCOLOURCODE']=geRanExternalCell_df['BSIC'].apply(int)%10
            geRanExternalCell_df.rename(columns={'CellName':'CELLNAME','CellID':'GERANCELLID','BCCH':'GERANARFCN'},inplace=True)
            if len(geRanExternalCell_df['GERANCELLID'])>0:geRanExternalCell_df['Command']='ADD GERanExternalCell:MCC="432",MNC="11",GERANCELLID='+geRanExternalCell_df['GERANCELLID']+',LAC='+geRanExternalCell_df['LAC']+',RACCFGIND=CFG,RAC=1,BANDINDICATOR=GSM_dcs1800,GERANARFCN='+geRanExternalCell_df['GERANARFCN']+',NETWORKCOLOURCODE='+geRanExternalCell_df['NETWORKCOLOURCODE'].apply(int).apply(str)+',BASESTATIONCOLOURCODE='+geRanExternalCell_df['BASESTATIONCOLOURCODE'].apply(int).apply(str)+',CELLNAME="'+geRanExternalCell_df['CELLNAME']+'";'
            finalGeRanExternalCell_df=geRanExternalCell_df.reindex(columns=['NODE','CELLNAME','GERANCELLID','LAC','GERANARFCN','NETWORKCOLOURCODE','BASESTATIONCOLOURCODE','Command'])
            finalGeRanExternalCell_df['GERANCELLID']=finalGeRanExternalCell_df['GERANCELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRanExternalCell_df['LAC']=finalGeRanExternalCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRanExternalCell_df['GERANARFCN']=finalGeRanExternalCell_df['GERANARFCN'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRanExternalCell_df=finalGeRanExternalCell_df.sort_values('CELLNAME')
            finalGeRanExternalCell_df=finalGeRanExternalCell_df.drop_duplicates()
            finalGeRanExternalCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* GERANNCELL *********************************************#
            geRannCell_df=geRanCell_df[['NODE','CELLNAME','LOCALCELLID','LAC','CellName','CellID']].copy()
            geRannCell_df.rename(columns={'CELLNAME':'LOCALCELLNAME','CellName':'NEIGHBOURCELLNAME','CellID':'GERANCELLID'},inplace=True)
            geRannCell_df[['NORMVFLAG','BLINDHOPRIORITY','OVERLAPIND']]=['FORBID_RMV_ENUM',20,'YES']
            if len(geRannCell_df['LOCALCELLID'])>0:geRannCell_df['Command']='ADD GERANNCELL:LOCALCELLID='+geRannCell_df['LOCALCELLID'].apply(int).apply(str)+',MCC="432",MNC="11",LAC='+geRannCell_df['LAC']+',GERANCELLID='+geRannCell_df['GERANCELLID']+',NORMVFLAG='+geRannCell_df['NORMVFLAG']+',BLINDHOPRIORITY='+geRannCell_df['BLINDHOPRIORITY'].apply(int).apply(str)+',LOCALCELLNAME="'+geRannCell_df['LOCALCELLNAME']+'",NEIGHBOURCELLNAME="'+geRannCell_df['NEIGHBOURCELLNAME']+'",OVERLAPIND='+geRannCell_df['OVERLAPIND']+';'
            finalGeRannCell_df=geRannCell_df.reindex(columns=['NODE','LOCALCELLNAME','LOCALCELLID','LAC','NEIGHBOURCELLNAME','GERANCELLID','NORMVFLAG','BLINDHOPRIORITY','OVERLAPIND','Command'])
            finalGeRannCell_df['LAC']=finalGeRannCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRannCell_df['GERANCELLID']=finalGeRannCell_df['GERANCELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRannCell_df['BLINDHOPRIORITY']=finalGeRannCell_df['BLINDHOPRIORITY'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalGeRannCell_df=finalGeRannCell_df.sort_values('LOCALCELLNAME')
            finalGeRannCell_df=finalGeRannCell_df.drop_duplicates()
            finalGeRannCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* UTRANNFREQ *********************************************#
            utRanFreq_df=pd.DataFrame()
            tempUtRanFreq_df=finalPdschcfg_df[['NODE','CELLNAME','LOCALCELLID']].copy()
            for item in urfcnDlList:
                tempUtRanFreq_df['UTRANDLARFCN']=item
                utRanFreq_df=pd.concat([utRanFreq_df,tempUtRanFreq_df],axis=0)
            utRanFreq_df.reset_index(inplace=True,drop=True)
            utRanFreq_df[['CELLRESELPRIORITY','SRVCCPRIORITY','QQUALMIN','THRESHXLOW']]=[2,'Priority_2',-18,5]
            utRanFreq_df['UTRANDLARFCN']=utRanFreq_df['UTRANDLARFCN'].apply(lambda x:float(x) if isDecimal(x) else '')
            utRanFreq_df=utRanFreq_df[utRanFreq_df['UTRANDLARFCN']!=''].copy()
            utRanFreq_df.loc[utRanFreq_df['UTRANDLARFCN']>10000,['CELLRESELPRIORITY','SRVCCPRIORITY']]=[3,'Priority_3']
            if len(utRanFreq_df['LOCALCELLID'])>0:utRanFreq_df['Command']='ADD UTRANNFREQ:LOCALCELLID='+utRanFreq_df['LOCALCELLID'].apply(int).apply(str)+',UTRANDLARFCN='+utRanFreq_df['UTRANDLARFCN'].apply(int).apply(str)+',UTRANVERSION=HSPA,UTRANFDDTDDTYPE=UTRAN_FDD,UTRANULARFCNCFGIND=NOT_CFG,CELLRESELPRIORITYCFGIND=CFG,CELLRESELPRIORITY='+utRanFreq_df['CELLRESELPRIORITY'].apply(int).apply(str)+',QQUALMIN=-18,QRXLEVMIN=-58,PmaxUtran=24,THRESHXLOW=5,SRVCCPRIORITY='+utRanFreq_df['SRVCCPRIORITY']+';'
            finalUtRanFreq_df=utRanFreq_df.reindex(columns=['NODE','CELLNAME','LOCALCELLID','UTRANDLARFCN','CELLRESELPRIORITY','QQUALMIN','SRVCCPRIORITY','THRESHXLOW','Command'])
            finalUtRanFreq_df['LOCALCELLID']=finalUtRanFreq_df['LOCALCELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanFreq_df['UTRANDLARFCN']=finalUtRanFreq_df['UTRANDLARFCN'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanFreq_df['CELLRESELPRIORITY']=finalUtRanFreq_df['CELLRESELPRIORITY'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanFreq_df=finalUtRanFreq_df.sort_values('CELLNAME')
            finalUtRanFreq_df=finalUtRanFreq_df.drop_duplicates()
            finalUtRanFreq_df.reset_index(inplace=True,drop=True)
            # ***************************************** UTRANEXTERNALCELL ******************************************#
            utRanCell_df=finalPdschcfg_df[['NODE','CELLNAME','LOCALCELLID']].copy()
            utRanCell_df=utRanCell_df.merge(umtsData_df[['CellName','RNC','LAC','PSC','UarfcnDl','CellID']].copy(),how='inner',left_on=(utRanCell_df['CELLNAME'].str[0:2]+utRanCell_df['CELLNAME'].str[4:9]),right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            utRanCell_df.rename(columns={'CELLNAME':'LOCALCELLNAME','CellName':'NEIGHBOURCELLNAME','PSC':'PSCRAMBCODE','CellID':'CELLID','UarfcnDl':'UTRANDLARFCN'},inplace=True)
            utRanCell_df['RNCID']=utRanCell_df['RNC'].str[1:-1].apply(int)
            utRanExternalCell_df=utRanCell_df[['NODE','RNCID','NEIGHBOURCELLNAME','CELLID','UTRANDLARFCN','PSCRAMBCODE','LAC']].copy()
            utRanExternalCell_df['CSPSHOIND']='BOOLEAN_TRUE'
            utRanExternalCell_df.rename(columns={'NEIGHBOURCELLNAME':'CELLNAME'},inplace=True)
            if len(utRanExternalCell_df['RNCID'])>0:utRanExternalCell_df['Command']='ADD UTRANEXTERNALCELL:MCC="432",MNC="11",RNCID='+utRanExternalCell_df['RNCID'].apply(int).apply(str)+',CELLID='+utRanExternalCell_df['CELLID']+',UTRANDLARFCN='+utRanExternalCell_df['UTRANDLARFCN']+',UTRANULARFCNCFGIND=NOT_CFG,UTRANFDDTDDTYPE=UTRAN_FDD,RACCFGIND=CFG,RAC=50,PSCRAMBCODE='+utRanExternalCell_df['PSCRAMBCODE']+',LAC='+utRanExternalCell_df['LAC']+',CELLNAME="'+utRanExternalCell_df['CELLNAME']+'",CSPSHOIND=BOOLEAN_TRUE;'
            finalUtRanExternalCell_df=utRanExternalCell_df.reindex(columns=['NODE','RNCID','CELLNAME','CELLID','UTRANDLARFCN','PSCRAMBCODE','LAC','CSPSHOIND','Command'])
            finalUtRanExternalCell_df['CELLID']=finalUtRanExternalCell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanExternalCell_df['UTRANDLARFCN']=finalUtRanExternalCell_df['UTRANDLARFCN'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanExternalCell_df['PSCRAMBCODE']=finalUtRanExternalCell_df['PSCRAMBCODE'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanExternalCell_df['LAC']=finalUtRanExternalCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRanExternalCell_df=finalUtRanExternalCell_df.sort_values('CELLNAME')
            finalUtRanExternalCell_df=finalUtRanExternalCell_df.drop_duplicates()
            finalUtRanExternalCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* UTRANNCELL *********************************************#
            utRannCell_df=utRanCell_df[['NODE','LOCALCELLNAME','LOCALCELLID','RNCID','NEIGHBOURCELLNAME','CELLID']].copy()
            utRannCell_df[['OVERLAPIND','BLINDHOPRIORITY']]=['YES',32]
            utRannCell_df.loc[((utRannCell_df['NEIGHBOURCELLNAME'].str[2:4]=='2U')|(utRannCell_df['NEIGHBOURCELLNAME'].str[2:4]=='5U')|(utRannCell_df['NEIGHBOURCELLNAME'].str[2:4]=='8U')),'BLINDHOPRIORITY']=30
            if len(utRannCell_df['LOCALCELLID'])>0:utRannCell_df['Command']='ADD UTRANNCELL:LOCALCELLID='+utRannCell_df['LOCALCELLID'].apply(int).apply(str)+',MCC="432",MNC="11",RNCID='+utRannCell_df['RNCID'].apply(int).apply(str)+',CELLID='+utRannCell_df['CELLID']+',NORMVFLAG=FORBID_RMV_ENUM,BLINDHOPRIORITY='+utRannCell_df['BLINDHOPRIORITY'].apply(int).apply(str)+',OVERLAPIND='+utRannCell_df['OVERLAPIND']+',LOCALCELLNAME="'+utRannCell_df['LOCALCELLNAME']+'",NEIGHBOURCELLNAME="'+utRannCell_df['NEIGHBOURCELLNAME']+'";'
            utRannCell_df=utRannCell_df[utRannCell_df['LOCALCELLNAME'].str[-2]==utRannCell_df['NEIGHBOURCELLNAME'].str[-2]]
            finalUtRannCell_df=utRannCell_df.reindex(columns=['NODE','LOCALCELLNAME','LOCALCELLID','RNCID','NEIGHBOURCELLNAME','CELLID','BLINDHOPRIORITY','OVERLAPIND','Command'])
            finalUtRannCell_df['BLINDHOPRIORITY']=finalUtRannCell_df['BLINDHOPRIORITY'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalUtRannCell_df=finalUtRannCell_df.sort_values('LOCALCELLNAME')
            finalUtRannCell_df=finalUtRannCell_df.drop_duplicates()
            finalUtRannCell_df.reset_index(inplace=True,drop=True)
            # ************************************** GEXTLTECELL (Huawei BSC) **************************************#
            huaweiBscGextLteCell_df=neighbourData_df[(neighbourData_df['DestinationSite']==siteName)].copy()
            huaweiBscGextLteCell_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys((list(huaweiBscGextLteCell_df['DestinationCellName'])))):huaweiBscGextLteCell_df.loc[len(huaweiBscGextLteCell_df['SourceCellName']),['SourceSite','SourceCellName','DestinationCellName','DestinationSite']]=[siteName,item,item,siteName]
            huaweiBscGextLteCell_df.reset_index(inplace=True,drop=True)
            huaweiBscGextLteCell_df=huaweiBscGextLteCell_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='inner',left_on='SourceSite',right_on='gsmSiteName')
            huaweiBscGextLteCell_df=huaweiBscGextLteCell_df[huaweiBscGextLteCell_df['BSC'].str[-1]=='H'].copy()
            huaweiBscGextLteCell_df=huaweiBscGextLteCell_df.merge(siteData_df[['Site','SiteType']].copy(),how='inner',left_on='DestinationSite',right_on='Site')
            huaweiBscGextLteCell_df=huaweiBscGextLteCell_df.merge(lteData_df[['CellName','TAC','PCI','DivisionDuplex','EarfcnDl','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=(lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]))
            huaweiBscGextLteCell_df[['MCC','MNC']]=[432,11]
            huaweiBscGextLteCell_df.rename(columns={'CellName':'EXTLTECELLNAME','SiteType':'ENODEBTYPE','CellID':'CI','EarfcnDl':'FREQ','DivisionDuplex':'EUTRANTYPE','PCI':'PCID'},inplace=True)
            if len(huaweiBscGextLteCell_df['EXTLTECELLNAME'])>0:huaweiBscGextLteCell_df['Command']='ADD GEXTLTECELL:EXTLTECELLNAME='+huaweiBscGextLteCell_df['EXTLTECELLNAME']+',MCC="432",MNC="11",ENODEBTYPE='+huaweiBscGextLteCell_df['ENODEBTYPE']+',CI='+huaweiBscGextLteCell_df['CI']+',TAC='+huaweiBscGextLteCell_df['TAC']+',FREQ='+huaweiBscGextLteCell_df['FREQ']+',PCID='+huaweiBscGextLteCell_df['PCID']+',EUTRANTYPE='+huaweiBscGextLteCell_df['EUTRANTYPE']+';' 
            finalHuaweiBscGextLteCell_df=huaweiBscGextLteCell_df.reindex(columns=['BSC','EXTLTECELLNAME','MCC','MNC','ENODEBTYPE','CI','TAC','FREQ','PCID','EUTRANTYPE','Command'])
            finalHuaweiBscGextLteCell_df['CI']=finalHuaweiBscGextLteCell_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiBscGextLteCell_df['TAC']=finalHuaweiBscGextLteCell_df['TAC'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiBscGextLteCell_df['FREQ']=finalHuaweiBscGextLteCell_df['FREQ'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiBscGextLteCell_df['PCID']=finalHuaweiBscGextLteCell_df['PCID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalHuaweiBscGextLteCell_df=finalHuaweiBscGextLteCell_df.sort_values('EXTLTECELLNAME')
            finalHuaweiBscGextLteCell_df=finalHuaweiBscGextLteCell_df.drop_duplicates()
            finalHuaweiBscGextLteCell_df.reset_index(inplace=True,drop=True)
            # *************************************** GLTENCELL (Huawei BSC) ***************************************#
            huaweiBscGLteNCell_df=huaweiBscGextLteCell_df[['BSC','SourceCellName','EXTLTECELLNAME']].copy()
            huaweiBscGLteNCell_df.rename(columns={'SourceCellName':'SRCLTENCELLNAME','EXTLTECELLNAME':'NBRLTENCELLNAME'},inplace=True)
            if len(huaweiBscGLteNCell_df['SRCLTENCELLNAME'])>0:huaweiBscGLteNCell_df['Command']='ADD GLTENCELL:IDTYPE=BYNAME,SRCLTENCELLNAME="'+huaweiBscGLteNCell_df['SRCLTENCELLNAME']+'",NBRLTENCELLNAME="'+huaweiBscGLteNCell_df['NBRLTENCELLNAME']+'",SPTRESEL=SUPPORT;'
            finalHuaweiBscGLteNCell_df=huaweiBscGLteNCell_df.reindex(columns=['BSC','SRCLTENCELLNAME','NBRLTENCELLNAME','Command'])
            finalHuaweiBscGLteNCell_df=finalHuaweiBscGLteNCell_df.sort_values('NBRLTENCELLNAME')
            finalHuaweiBscGLteNCell_df=finalHuaweiBscGLteNCell_df.drop_duplicates()
            finalHuaweiBscGLteNCell_df.reset_index(inplace=True,drop=True)
            # **************************************** ULTECELL (Huawei RNC) ***************************************#
            huaweiRncULteCell_df=neighbourData_df[(neighbourData_df['DestinationSite']==siteName)].copy()
            huaweiRncULteCell_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys((list(huaweiRncULteCell_df['DestinationCellName'])))):huaweiRncULteCell_df.loc[len(huaweiRncULteCell_df['SourceCellName']),['SourceSite','SourceCellName','DestinationCellName','DestinationSite']]=[siteName,item,item,siteName]
            huaweiRncULteCell_df.reset_index(inplace=True,drop=True)
            huaweiRncULteCell_df=huaweiRncULteCell_df.merge(umtsData_df[['CellName','RNC','CellID']].copy(),how='inner',left_on='SourceCellName',right_on=(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9]))
            huaweiRncULteCell_df.rename(columns={'CellName':'CELLNAME','CellID':'CELLID'},inplace=True)
            huaweiRncULteCell_df=(huaweiRncULteCell_df[['RNC','CELLNAME','CELLID','SourceCellName','DestinationCellName']].copy()).merge(lteData_df[['CellName','eNBId','TAC','PCI','DivisionDuplex','EarfcnDl','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=(lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9]))
            huaweiRncULteCell_df['LTECELLINDEX']=huaweiRncULteCell_df['CellName'].str[4:8].apply(int)+huaweiRncULteCell_df['CellID'].apply(int)
            huaweiRncULteCell_df['EUTRANCELLID']=256*huaweiRncULteCell_df['eNBId'].apply(int)+huaweiRncULteCell_df['CellID'].apply(int)
            huaweiRncULteCell_df[['MCC','MNC','LTEBAND']]=[432,11,3]
            huaweiRncULteCell_df.loc[huaweiRncULteCell_df['EarfcnDl'].apply(int)<1000,'LTEBAND']=5
            huaweiRncULteCell_df.loc[huaweiRncULteCell_df['EarfcnDl'].apply(int)>3000,'LTEBAND']=7
            huaweiRncULteCell_df.rename(columns={'CellName':'LTECELLNAME','EarfcnDl':'LTEARFCN','PCI':'CELLPHYID'},inplace=True)
            huaweiRncULteCell_df=huaweiRncULteCell_df[huaweiRncULteCell_df['RNC'].str[-1]=='H'].copy()
            if len(huaweiRncULteCell_df['LTECELLINDEX'])>0:huaweiRncULteCell_df['Command']='ADD ULTECELL:LTECELLINDEX='+huaweiRncULteCell_df['LTECELLINDEX'].apply(int).apply(str)+',LTECELLNAME="'+huaweiRncULteCell_df['LTECELLNAME']+'",EUTRANCELLID='+huaweiRncULteCell_df['EUTRANCELLID'].apply(int).apply(str)+',MCC="432",MNC="11",TAC='+huaweiRncULteCell_df['TAC']+',CNOPGRPINDEX=0,CELLPHYID='+huaweiRncULteCell_df['CELLPHYID']+',LTEBAND='+huaweiRncULteCell_df['LTEBAND'].apply(int).apply(str)+',LTEARFCN='+huaweiRncULteCell_df['LTEARFCN']+';'
            finalHuaweiRncULteCell_df=huaweiRncULteCell_df.reindex(columns=['RNC','LTECELLINDEX','LTECELLNAME','EUTRANCELLID','MCC','MNC','TAC','CELLPHYID','LTEBAND','LTEARFCN','Command'])
            finalHuaweiRncULteCell_df['LTECELLINDEX']=finalHuaweiRncULteCell_df['LTECELLINDEX'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiRncULteCell_df['TAC']=finalHuaweiRncULteCell_df['TAC'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiRncULteCell_df['CELLPHYID']=finalHuaweiRncULteCell_df['CELLPHYID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiRncULteCell_df['LTEARFCN']=finalHuaweiRncULteCell_df['LTEARFCN'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiRncULteCell_df=finalHuaweiRncULteCell_df.sort_values('LTECELLNAME')
            finalHuaweiRncULteCell_df=finalHuaweiRncULteCell_df.drop_duplicates()
            finalHuaweiRncULteCell_df.reset_index(inplace=True,drop=True)
            # *************************************** ULTENCELL (Huawei RNC) ***************************************#
            huaweiRncULteNCell_df=huaweiRncULteCell_df[['RNC','CELLNAME','CELLID','LTECELLNAME','EUTRANCELLID']].copy()
            huaweiRncULteNCell_df.rename(columns={'EUTRANCELLID':'LTECELLINDEX'},inplace=True)
            huaweiRncULteNCell_df['RNCID']=huaweiRncULteNCell_df['RNC'].str[1:-1].apply(int)
            if len(huaweiRncULteNCell_df['RNCID'])>0:huaweiRncULteNCell_df['Command']='ADD ULTENCELL:RNCID='+huaweiRncULteNCell_df['RNCID'].apply(int).apply(str)+',CELLID='+huaweiRncULteNCell_df['CELLID']+',LTECELLINDEX='+huaweiRncULteNCell_df['LTECELLINDEX'].apply(int).apply(str)+';'
            huaweiRncULteNCell_df['CELLID']=huaweiRncULteNCell_df['CELLID'].apply(lambda x:float(x) if isDecimal(x) else x) 
            finalHuaweiRncULteNCell_df=huaweiRncULteNCell_df.reindex(columns=['RNCID','CELLNAME','CELLID','LTECELLNAME','LTECELLINDEX','Command'])
            finalHuaweiRncULteNCell_df=finalHuaweiRncULteNCell_df.sort_values('LTECELLNAME')
            finalHuaweiRncULteNCell_df=finalHuaweiRncULteNCell_df.drop_duplicates()
            finalHuaweiRncULteNCell_df.reset_index(inplace=True,drop=True)
            # ***************************************** Carrier Aggrigate ******************************************#
            carrierAggrigate_df=pd.DataFrame(columns=['Node','Command'])
            tempCarrierAggrigate_df=lteData_df.loc[(lteData_df['lteSiteName']==siteName),['CellName','eNBId','CellID']].copy()
            tempCarrierAggrigate_df=tempCarrierAggrigate_df.drop_duplicates()
            tempCarrierAggrigate_df.reset_index(inplace=True,drop=True)
            for i in range(0,len(tempCarrierAggrigate_df['CellName']),1):
                carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD CAMGTCFG:LOCALCELLID={},MeasCycleSCell=320ms,ActiveBufferLenThd=6,ActiveBufferDelayThd=10,DeactiveBufferLenThd=3,CELLCAALGOSWITCH=CaInstantlyJudgeSwitch-1,SCCDEACTCQITHD=2,CarrAggrA6Offset=6,CarrierMgtSwitch=ON,SccCfgInterval=30&CELLCAALGOSWITCH=CaDl3CCSwitch-1&CaDl4CCSwitch-1&2CCDlCaEnhanceSwitch-1&CaDl2CCExtSwitch-1&CaDl3CCExtSwitch-1&CELLCAALGOSWITCH=CaDl3CCSwitch-1&CaDl4CCSwitch-1&2CCDlCaEnhanceSwitch-1&CaDl2CCExtSwitch-1&CaDl3CCExtSwitch-1&CellCaAlgoSwitch=InterFddTddCaSwitch-1&CELLCAALGOSWITCH=MultiCarrierFlexCaSwitch-1;'.format(tempCarrierAggrigate_df.loc[i,'CellID'])]
                for j in range(0,len(tempCarrierAggrigate_df['CellName']),1):
                    if (tempCarrierAggrigate_df.loc[i,'CellName'][2:4]!=tempCarrierAggrigate_df.loc[j,'CellName'][2:4]):carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'ADD CAGROUPSCELLCFG:LOCALCELLID={},SCELLENODEBID={},SCELLLOCALCELLID={},SCELLBLINDCFGFLAG=TRUE,SCELLPRIORITY=1,SCELLA4OFFSET=0,SCELLA2OFFSET=0;'.format(tempCarrierAggrigate_df.loc[i,'CellID'],tempCarrierAggrigate_df.loc[i,'eNBId'],tempCarrierAggrigate_df.loc[j,'CellID'])]
            for i in range(0,len(earfcnDlList),1):
                if ((i==2)|(i==3)):carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD PCCFREQCFG:PccDlEarfcn={},PreferredPccPriority=1;'.format(earfcnDlList[i])]
                else:carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD PCCFREQCFG:PccDlEarfcn={},PreferredPccPriority=2;'.format(earfcnDlList[i])]
                for j in range(0,len(earfcnDlList),1):
                    if (i!=j):
                        if (((i==0)&(j!=0)&(j!=1))|((i==1)&(j!=0)&(j!=1))):carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD SCCFREQCFG:PccDlEarfcn={},SccDlEarfcn={},SccPriority=1;'.format(earfcnDlList[i],earfcnDlList[j])]
                        elif(i==2):carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD SCCFREQCFG:PccDlEarfcn={},SccDlEarfcn={},SccPriority=2;'.format(earfcnDlList[i],earfcnDlList[j])]
                        elif(i==3):
                            if(j==2):carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD SCCFREQCFG:PccDlEarfcn={},SccDlEarfcn={},SccPriority=1;'.format(earfcnDlList[i],earfcnDlList[j])]
                            else:carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD SCCFREQCFG:PccDlEarfcn={},SccDlEarfcn={},SccPriority=2;'.format(earfcnDlList[i],earfcnDlList[j])]
                        elif(((i==4)&(j!=4)&(j!=5))|((i==5)&(j!=4)&(j!=5))):
                            if((j==0)|(j==1)):carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD SCCFREQCFG:PccDlEarfcn={}z,SccDlEarfcn={},SccPriority=2;'.format(earfcnDlList[i],earfcnDlList[j])]
                            else:carrierAggrigate_df.loc[len(carrierAggrigate_df['Node']),['Node','Command']]=[siteName,'MOD SCCFREQCFG:PccDlEarfcn={},SccDlEarfcn={},SccPriority=1;'.format(earfcnDlList[i],earfcnDlList[j])]
            finalCarrierAggrigate_df=carrierAggrigate_df.reindex(columns=['Node','Command'])
            finalCarrierAggrigate_df=finalCarrierAggrigate_df.drop_duplicates()
            finalCarrierAggrigate_df.reset_index(inplace=True,drop=True)
            # ******************************************************************************************************#
            # ******************************************************************************************************#
            with pd.ExcelWriter(lteCddAddress,engine='xlsxwriter') as writer:
                finalEnodeBParameters_df.to_excel(writer,sheet_name='E-NodeB Parameters',index=False)
                finalRedLines_df.to_excel(writer,sheet_name='RED-LINES',index=False)
                finalBaseLine_df.to_excel(writer,sheet_name='BASE-LINE',index=False)
                finalRrcConnStateTimer_df.to_excel(writer,sheet_name='RRCCONNSTATETIMER',index=False)
                finalCellRadioParameters_df.to_excel(writer,sheet_name='CELL Radio Parameters',index=False)
                finalCellAlgoSwitch_df.to_excel(writer,sheet_name='CELLALGOSWITCH',index=False)
                finalCellHoparacfg_df.to_excel(writer,sheet_name='CELLHOPARACFG',index=False)
                finalAnr_df.to_excel(writer,sheet_name='ANR',index=False)
                finalCellResel_df.to_excel(writer,sheet_name='CELLRESEL',index=False)
                finalPdschcfg_df.to_excel(writer,sheet_name='PDSCHCFG',index=False)
                finalGeRannFreqGroup_df.to_excel(writer,sheet_name='GERANNFREQGROUP',index=False)
                finalGeRannFreqGroupArfcn_df.to_excel(writer,sheet_name='GERANNFREQGROUPARFCN',index=False)
                finalGeRanExternalCell_df.to_excel(writer,sheet_name='GERANEXTERNALCELL',index=False)
                finalGeRannCell_df.to_excel(writer,sheet_name='GERANNCELL',index=False)
                finalUtRanFreq_df.to_excel(writer,sheet_name='UTRANNFREQ',index=False)
                finalUtRanExternalCell_df.to_excel(writer,sheet_name='UTRANEXTERNALCELL',index=False)
                finalUtRannCell_df.to_excel(writer,sheet_name='UTRANNCELL',index=False)
                finalHuaweiBscGextLteCell_df.to_excel(writer,sheet_name='GEXTLTECELL (Huawei BSC)',index=False)
                finalHuaweiBscGLteNCell_df.to_excel(writer,sheet_name='GLTENCELL (Huawei BSC)',index=False)
                finalHuaweiRncULteCell_df.to_excel(writer,sheet_name='ULTECELL (Huawei RNC)',index=False)
                finalHuaweiRncULteNCell_df.to_excel(writer,sheet_name='ULTENCELL (Huawei RNC)',index=False)
                finalCarrierAggrigate_df.to_excel(writer,sheet_name='Carrier Aggrigate',index=False)
            lteMsg='ResponceOK.'
        else:lteMsg=huaweiLteCDDEmpty(siteName,lteCddAddress)
        return(lteMsg)
    # except:return('ValueError')
def huaweiGsmCGI(siteName:str,gsmCgiAddress:str,siteDataDict:list,gsmDataDict:list):
    try:
        coreBSC_df=pd.DataFrame(list(zip(['B021E','B026E','B027E','B028E','B029E','B035E','B038N','B039E','B040E','B044H','B045E','B049E','B054H','B055H','B056E','B064H','B065H','B069E','B078E','B079E','B081E'],["H'0024B0","H'002504","H'0024B1","H'0024FB","H'002502","H'00271C","H'002712","H'0024F4","H'0024E3","H'00241C","H'00271B","H'00250B","H'002426","H'002427","H'002514","H'00273B","H'002431","H'002513","H'0024F7","H'002505","H'00271D"])),columns=['BSC','Home BSC DPC 1'])
        siteData_df=pd.DataFrame(siteDataDict)
        gsmData_df=pd.DataFrame(gsmDataDict)
        site_df=siteData_df[siteData_df['Site']==siteName].copy()
        site_df=site_df.drop_duplicates()
        site_df.reset_index(inplace=True,drop=True)
        gsm_df=gsmData_df[gsmData_df['gsmSiteName']==siteName].copy()
        gsm_df=gsm_df.drop_duplicates()
        gsm_df.reset_index(inplace=True,drop=True)
        if len(gsm_df)>0:
            gsmCgi_df=site_df.merge(gsm_df,how='inner',left_on='Site',right_on='gsmSiteName')
            gsmCgi_df=gsmCgi_df.merge(coreBSC_df,how='inner',on='BSC')
            gsmCgi_df.rename(columns={'BSC':'BSC Name','CellName':'LA cell name','CellID':'CID','Latitude':'Lat.','Longitude':'Long.','CallSource':'Call source name'},inplace=True)
            finalGsmCgi_df=gsmCgi_df.reindex(columns=['LAC','CID','BSC Name','Home BSC DPC 1','Call source name','LA cell name','Lat.','Long.'])
            finalGsmCgi_df['LAC']=finalGsmCgi_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalGsmCgi_df['CID']=finalGsmCgi_df['CID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalGsmCgi_df['Lat.']=finalGsmCgi_df['Lat.'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalGsmCgi_df['Long.']=finalGsmCgi_df['Long.'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalGsmCgi_df=finalGsmCgi_df.sort_values('LA cell name')
            finalGsmCgi_df=finalGsmCgi_df.drop_duplicates()
            finalGsmCgi_df.reset_index(inplace=True,drop=True)
            finalGsmCgi_df.to_excel(gsmCgiAddress,sheet_name='2G CGI',index=False)
        else:
            finalGsmCgi_df=pd.DataFrame(columns=['LAC','CID','BSC Name','Home BSC DPC 1','Call source name','LA cell name','Lat.','Long.'])
            finalGsmCgi_df.to_excel(gsmCgiAddress,sheet_name='2G CGI',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def huaweiUmtsCGI(siteName:str,umtsCgiAddress:str,siteDataDict:list,umtsDataDict:list):
    try:
        coreRNC_df=pd.DataFrame(list(zip(['R022E','R031E','R071E','R023E','R025E','R064H','R065H','R041E','R033E','R042E','R054H','R044H','R072E','R021E','R055H','R081E','R024E','R043E','R051E','R061E','R32N','R062E','R063E','R052E'],['22','31','71','23','25','64','65','41','33','42','54','44','72','21','55','81','24','43','51','61','32','62','63','52'])),columns=['RNC','RNC ID'])
        siteData_df=pd.DataFrame(siteDataDict)
        umtsData_df=pd.DataFrame(umtsDataDict)
        site_df=siteData_df[siteData_df['Site']==siteName].copy()
        site_df=site_df.drop_duplicates()
        site_df.reset_index(inplace=True,drop=True)
        umts_df=umtsData_df[umtsData_df['umtsSiteName']==siteName].copy()
        umts_df=umts_df.drop_duplicates()
        umts_df.reset_index(inplace=True,drop=True)
        if len(umts_df)>0:
            umtsCgi_df=site_df.merge(umts_df,how='inner',left_on='Site',right_on='umtsSiteName')
            umtsCgi_df=umtsCgi_df.merge(coreRNC_df,how='inner',on='RNC')
            umtsCgi_df.rename(columns={'RNC':'RNC_Name','CellName':'UtranCell_NAME','CellID':'Utran CELL_ID(SAI)','Latitude':'Lat.','Longitude':'Long.','CallSource':'Call Source'},inplace=True)
            finalUmtsCgi_df=umtsCgi_df.reindex(columns=['RNC_Name','RNC ID','Utran CELL_ID(SAI)','Call Source','UtranCell_NAME','LAC','Lat.','Long.'])
            finalUmtsCgi_df['RNC ID']=finalUmtsCgi_df['RNC ID'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUmtsCgi_df['Utran CELL_ID(SAI)']=finalUmtsCgi_df['Utran CELL_ID(SAI)'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUmtsCgi_df['LAC']=finalUmtsCgi_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUmtsCgi_df['Lat.']=finalUmtsCgi_df['Lat.'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUmtsCgi_df['Long.']=finalUmtsCgi_df['Long.'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUmtsCgi_df=finalUmtsCgi_df.sort_values('UtranCell_NAME')
            finalUmtsCgi_df=finalUmtsCgi_df.drop_duplicates()
            finalUmtsCgi_df.reset_index(inplace=True,drop=True)
            finalUmtsCgi_df.to_excel(umtsCgiAddress,sheet_name='3G CGI',index=False)
        else:
            finalUmtsCgi_df=pd.DataFrame(columns=['RNC_Name','RNC ID','Utran CELL_ID(SAI)','Call Source','UtranCell_NAME','LAC','Lat.','Long.'])
            finalUmtsCgi_df.to_excel(umtsCgiAddress,sheet_name='3G CGI',index=False)
        return('ResponceOK.')
    except:return('ValueError')

@offload
def tehranHuaweiCDD(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,cddTypeList:list,siteName:list):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        otherProvinceDbNameList=['AL_Planning']
        dbName=dbNameExport(provinceName)
        gsmCddList,umtsCddList,lteCddList,gsmCgiList,umtsCgiList=[],[],[],[],[]
        siteNameList=[]
        for element in siteName:
            element=str(element).upper()
            if ((len(element)==6)&(element not in siteNameList)&(len(siteNameList)<10)):siteNameList.append(element)
        siteNameList=siteNameList[0:min(10,len(siteNameList))]
        # if (len(siteNameList)<10):siteNameList=siteNameList[:10]
        if (len(siteNameList)>1):folderName='CDD({})'.format(','.join(map(str,siteNameList)))
        else:folderName='CDD({})'.format(str(siteNameList[0]))
        if not os.path.exists('{}/{}'.format(folderAddress,folderName)):os.makedirs('{}/{}'.format(folderAddress,folderName))
        umtsFreq_df=pd.DataFrame({'BandKey':['2U','2U','1U','1U','1U','1U'],'UarfcnDl':['3021','3046','10813','10838','10700','10725'],'UarfcnUl':['2796','2821','9863','9888','9750','9775']})
        umtsFreq_df=umtsFreq_df.reindex(columns=['BandKey','UarfcnDl','UarfcnUl'])
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        urfcnDlList=list(dict.fromkeys(list(umtsFreq_df['UarfcnDl'])))
        urfcnUlList=list(dict.fromkeys(list(umtsFreq_df['UarfcnUl'])))
        umtsFreqDict=umtsFreq_df.to_dict(orient='records')
        lteFreq_df=pd.DataFrame({'BandKey':['1L','1L','2L','2L','3L','3L','3L','4L','5L','5L','5L','5L'],'EarfcnDl':['3102','3300','1500','1329','425','450','500','3667','38750','38752','38950','39525'],'EarfcnUl':['21102','21300','19500','19329','18425','18450','18500','21667','','','','']})
        lteFreq_df=lteFreq_df.reindex(columns=['BandKey','EarfcnDl','EarfcnUl'])
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        earfcnDlList=list(dict.fromkeys(list(lteFreq_df['EarfcnDl'])))
        earfcnUlList=list(dict.fromkeys(list(lteFreq_df['EarfcnUl'])))
        lteFreqDict=lteFreq_df.to_dict(orient='records')
        if len(siteNameList)<0:raise('NoData')
        for item in siteNameList:
            item=str(item)
            backupExcelAddress='{}/{}/SiteData({}).xlsx'.format(folderAddress,folderName,item)
            gsmCddAddress='{}/{}/gsmCDD({}).xlsx'.format(folderAddress,folderName,item)
            gsmCddFileName='gsmCDD({}).xlsx'.format(item)
            umtsCddAddress='{}/{}/umtsCDD({}).xlsx'.format(folderAddress,folderName,item)
            umtsCddFileName='umtsCDD({}).xlsx'.format(item)
            lteCddAddress='{}/{}/lteCDD({}).xlsx'.format(folderAddress,folderName,item)
            lteCddFileName='lteCDD({}).xlsx'.format(item)
            gsmCGIAddress='{}/{}/gsmCGI({}).xlsx'.format(folderAddress,folderName,item)
            gsmCGIFileName='gsmCGI({}).xlsx'.format(item)
            umtsCGIAddress='{}/{}/umtsCGI({}).xlsx'.format(folderAddress,folderName,item)
            umtsCGIAFileName='umtsCGI({}).xlsx'.format(item)
            neighbourData_df=pd.DataFrame(list(myclient[dbName]['Neighbour'].find({'$or':[{'SourceSite':item},{'DestinationSite':item}]},{'_id':False,'SourceSite':True,'SourceCellName':True,'DestinationCellName':True,'DestinationSite':True})))
            neighbourData_df=neighbourData_df.reindex(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
            neighbourData_df=neighbourData_df.drop_duplicates()
            neighbourData_df.reset_index(inplace=True,drop=True)
            if not neighbourData_df.empty:
                temp_df=neighbourData_df.loc[neighbourData_df['SourceSite']==item,['SourceCellName']].copy()
                temp_df=temp_df.drop_duplicates()
                temp_df.reset_index(inplace=True,drop=True)
                tempCross_df=temp_df[['SourceCellName']].merge(temp_df[['SourceCellName']],how='cross',suffixes=('_left','_right'))
                tempCross_df=tempCross_df[tempCross_df['SourceCellName_left']!=tempCross_df['SourceCellName_right']].copy()
                tempCross_df=tempCross_df.drop_duplicates()
                tempCross_df.reset_index(inplace=True,drop=True)
                tempCross_df.rename(columns={'SourceCellName_left':'SourceCellName','SourceCellName_right':'DestinationCellName'},inplace=True)
                tempCross_df[['SourceSite','DestinationSite']]=[item,item]
                neighbourData_df=pd.concat([neighbourData_df,tempCross_df],axis=0)
                neighbourData_df=neighbourData_df.drop_duplicates()
                neighbourData_df.reset_index(inplace=True,drop=True)
            if not neighbourData_df.empty:
                cowSectorList=list(dict.fromkeys(list(neighbourData_df.loc[neighbourData_df['SourceSite']==item,'SourceCellName'])))
                for elementSourceSectorName in cowSectorList:
                    for elementDestinationSectorName in cowSectorList:
                        if elementSourceSectorName!=elementDestinationSectorName:neighbourData_df.loc[len(neighbourData_df['SourceCellName']),['SourceSite','SourceCellName','DestinationCellName','DestinationSite']]=[elementSourceSectorName[:-1],elementSourceSectorName,elementDestinationSectorName,elementDestinationSectorName[:-1]]
                neighbourData_df=neighbourData_df.drop_duplicates()
                neighbourData_df.reset_index(inplace=True,drop=True)
                neighbourSiteList=list(dict.fromkeys(list(neighbourData_df['SourceSite'])+list(neighbourData_df['DestinationSite'])))
                tehranSiteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':{"$in":neighbourSiteList}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'Region':True,'Province':True,'City':True,'SiteName':True,'SiteType':True})))
                otherProvinceSiteData_df=pd.DataFrame(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
                for itemOfotherProvinceDbNameList in otherProvinceDbNameList:
                    tempSiteData_df=pd.DataFrame()
                    tempSiteData_df=pd.DataFrame(list(myclient[itemOfotherProvinceDbNameList]['Site'].find({'Site':{"$in":neighbourSiteList}},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'Region':True,'Province':True,'City':True,'SiteName':True,'SiteType':True})))
                    if len(tempSiteData_df)>0:
                        otherProvinceSiteData_df=pd.concat([otherProvinceSiteData_df,tempSiteData_df],axis=0)
                        otherProvinceSiteData_df.reset_index(inplace=True,drop=True)
                siteData_df=pd.concat([tehranSiteData_df,otherProvinceSiteData_df],axis=0)
                siteData_df=siteData_df.drop_duplicates()
                siteData_df.reset_index(inplace=True,drop=True)
                siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
                if len(siteData_df)>0:
                    siteData_df=siteData_df[(siteData_df['Site'].str.len()==6)&(siteData_df['Longitude']!='')&(siteData_df['Latitude']!='')].copy()
                    siteData_df.reset_index(inplace=True,drop=True)
                if ((len(siteData_df)>0)&(item in list(dict.fromkeys(list(siteData_df['Site']))))):
                    itemSiteNameList=list(dict.fromkeys(list(siteData_df['Site'])))
                    # Gsm Data Load
                    tehranGsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'gsmSiteName':{"$in":itemSiteNameList}},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'HSN900':True,'HSN1800':True,'CallSource':True,'PlanStatus':True})))
                    tehranGsmData_df=tehranGsmData_df.reindex(columns=['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CallSource','PlanStatus','gsmSiteName'])
                    otherProvinceGsmData_df=pd.DataFrame(columns=['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CallSource','PlanStatus','gsmSiteName'])
                    for itemOfotherProvinceDbNameList in otherProvinceDbNameList:
                        tempGsmData_df=pd.DataFrame()
                        tempGsmData_df=pd.DataFrame(list(myclient[itemOfotherProvinceDbNameList]['Gsm'].find({'gsmSiteName':{"$in":itemSiteNameList}},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'HSN900':True,'HSN1800':True,'CallSource':True,'PlanStatus':True})))
                        if len(tempGsmData_df)>0:
                            otherProvinceGsmData_df=pd.concat([otherProvinceGsmData_df,tempGsmData_df],axis=0)
                            otherProvinceGsmData_df.reset_index(inplace=True,drop=True)
                    gsmData_df=pd.concat([tehranGsmData_df,otherProvinceGsmData_df],axis=0)
                    gsmData_df=gsmData_df.drop_duplicates()
                    gsmData_df.reset_index(inplace=True,drop=True)
                    # gsmData_df=pd.DataFrame()
                    gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CallSource','PlanStatus','gsmSiteName'])
                    if ((len(gsmData_df)>0)&(item in list(dict.fromkeys(list(gsmData_df['gsmSiteName']))))):
                        gsmSourceCell_df=gsmData_df.loc[gsmData_df['gsmSiteName']==item,['gsmSiteName','CellName']].copy()
                        gsmSourceCell_df.reset_index(inplace=True,drop=True)
                        tehranGsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({},{'_id':False,'SiteName':True,'CellName':True,'CellID':True})))
                        usedGsmCellID=list(dict.fromkeys(list(tehranGsmCellID_df['CellID'])))
                        if item in list(dict.fromkeys(list(tehranGsmCellID_df['SiteName']))):
                            gsmSourceCell_df=gsmSourceCell_df.merge(tehranGsmCellID_df,how='left',on='CellName')
                            gsmSourceCell_df['SiteName']=gsmSourceCell_df['gsmSiteName']
                            gsmSourceCell_df['CellID'].fillna('',inplace=True)
                            baseCellID=-1
                            for itemOfCellID in list(dict.fromkeys(list(gsmSourceCell_df['CellID']))):
                                if itemOfCellID!='':
                                    baseCellID=int(itemOfCellID[1:])
                                    break
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='A')|(gsmSourceCell_df['CellName'].str[-1]=='Z'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+10000) not in usedGsmCellID)),'CellID']=str(baseCellID+10000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='B')|(gsmSourceCell_df['CellName'].str[-1]=='Y'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+20000) not in usedGsmCellID)),'CellID']=str(baseCellID+20000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='C')|(gsmSourceCell_df['CellName'].str[-1]=='X'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+30000) not in usedGsmCellID)),'CellID']=str(baseCellID+30000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='D')|(gsmSourceCell_df['CellName'].str[-1]=='W'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+40000) not in usedGsmCellID)),'CellID']=str(baseCellID+40000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='E')|(gsmSourceCell_df['CellName'].str[-1]=='V'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+50000) not in usedGsmCellID)),'CellID']=str(baseCellID+50000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='F')|(gsmSourceCell_df['CellName'].str[-1]=='U'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+60000) not in usedGsmCellID)&((baseCellID+60000)<65536)),'CellID']=str(baseCellID+60000)
                            gsmSourceCell_df=gsmSourceCell_df[(~(gsmSourceCell_df['CellName']).isin(tehranGsmCellID_df['CellName']))&(gsmSourceCell_df['CellID']!='')].copy()
                            gsmSourceCell_df=gsmSourceCell_df.reindex(columns=['SiteName','CellName','CellID'])
                            gsmSourceCell_df.reset_index(inplace=True,drop=True)
                            if len(gsmSourceCell_df)>0:
                                myclient[dbName]['GsmCellID'].insert_many(gsmSourceCell_df.to_dict(orient='records'))
                                tehranGsmCellID_df=pd.concat([tehranGsmCellID_df,gsmSourceCell_df],axis=0)
                                tehranGsmCellID_df=tehranGsmCellID_df.drop_duplicates()
                                tehranGsmCellID_df.reset_index(inplace=True,drop=True)
                        else:
                            selectedBaseCellID=int(item[2:])
                            while True:
                                gsmSourceCell_df['CellID']=''
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='A')|(gsmSourceCell_df['CellName'].str[-1]=='Z'))&(str(selectedBaseCellID+10000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+10000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='B')|(gsmSourceCell_df['CellName'].str[-1]=='Y'))&(str(selectedBaseCellID+20000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+20000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='C')|(gsmSourceCell_df['CellName'].str[-1]=='X'))&(str(selectedBaseCellID+30000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+30000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='D')|(gsmSourceCell_df['CellName'].str[-1]=='W'))&(str(selectedBaseCellID+40000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+40000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='E')|(gsmSourceCell_df['CellName'].str[-1]=='V'))&(str(selectedBaseCellID+50000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+50000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='F')|(gsmSourceCell_df['CellName'].str[-1]=='U'))&(str(selectedBaseCellID+60000) not in usedGsmCellID)&((selectedBaseCellID+60000)<65536)),'CellID']=str(selectedBaseCellID+60000)
                                if '' not in list(gsmSourceCell_df['CellID']):break
                                else:selectedBaseCellID=random.randint(1000,9999)
                            gsmSourceCell_df.rename(columns={'gsmSiteName':'SiteName'},inplace=True)
                            gsmSourceCell_df=gsmSourceCell_df.reindex(columns=['SiteName','CellName','CellID'])
                            gsmSourceCell_df.reset_index(inplace=True,drop=True)
                            if len(gsmSourceCell_df)>0:
                                myclient[dbName]['GsmCellID'].insert_many(gsmSourceCell_df.to_dict(orient='records'))
                                tehranGsmCellID_df=pd.concat([tehranGsmCellID_df,gsmSourceCell_df],axis=0)
                                tehranGsmCellID_df=tehranGsmCellID_df.drop_duplicates()
                                tehranGsmCellID_df.reset_index(inplace=True,drop=True)
                        tehranGsmCellID_df=tehranGsmCellID_df.reindex(columns=['CellName','CellID'])
                        otherProvinceGsmCellID_df=pd.DataFrame(columns=['CellName','CellID'])
                        for itemOfotherProvinceDbNameList in otherProvinceDbNameList:
                            tempGsmCellID_df=pd.DataFrame()
                            tempGsmCellID_df=pd.DataFrame(list(myclient[itemOfotherProvinceDbNameList]['GsmCellID'].find({'gsmSiteName':{"$in":itemSiteNameList}},{'_id':False,'CellName':True,'CellID':True})))
                            if len(tempGsmCellID_df)>0:
                                otherProvinceGsmCellID_df=pd.concat([otherProvinceGsmCellID_df,tempGsmCellID_df],axis=0)
                                otherProvinceGsmCellID_df.reset_index(inplace=True,drop=True)
                        gsmCellID_df=pd.concat([tehranGsmCellID_df,otherProvinceGsmCellID_df],axis=0)
                        gsmCellID_df=gsmCellID_df.drop_duplicates()
                        gsmCellID_df.reset_index(inplace=True,drop=True)
                        gsmCellID_df=gsmCellID_df.reindex(columns=['CellName','CellID'])
                        gsmData_df=gsmData_df.merge(gsmCellID_df,how='left',on='CellName')
                        # gsmData_df['CellID'].fillna('',inplace=True)    
                        gsmData_df.fillna('',inplace=True)    
                        if (('GSM' in cddTypeList)|('UMTS' in cddTypeList)|('LTE' in cddTypeList)):
                            # gsmData_df=gsmData_df[((gsmData_df['CellID']!='')|(gsmData_df['gsmSiteName']==item))&(gsmData_df['LAC']!='')&(gsmData_df['BSIC']!='')&((gsmData_df['BCCH900']!='')|(gsmData_df['BCCH1800']!=''))&((gsmData_df['MAL900']!='')|(gsmData_df['MAL1800']!=''))&(gsmData_df['CallSource']!='')&(gsmData_df['PlanStatus']==True)].copy()
                            gsmData_df=gsmData_df[(gsmData_df['BSC']!='')&(gsmData_df['CellID']!='')&(gsmData_df['LAC']!='')&(gsmData_df['BSIC']!='')&((gsmData_df['BCCH900']!='')|(gsmData_df['BCCH1800']!=''))&(gsmData_df['CallSource']!='')&(gsmData_df['PlanStatus']==True)].copy()
                        else:gsmData_df=gsmData_df[(gsmData_df['BSC']!='')&(gsmData_df['CellID']!='')&(gsmData_df['LAC']!='')&(gsmData_df['CallSource']!='')&(gsmData_df['PlanStatus']==True)].copy()
                        gsmData_df.reset_index(inplace=True,drop=True)
                        gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                    else:gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                    # Umts Data Load
                    tehranUmtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':{"$in":itemSiteNameList}},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'CallSource':True,'PlanStatus':True})))
                    tehranUmtsData_df=tehranUmtsData_df.reindex(columns=['CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CallSource','PlanStatus','umtsSiteName'])
                    otherProvinceUmtsData_df=pd.DataFrame(columns=['CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CallSource','PlanStatus','umtsSiteName'])
                    for itemOfotherProvinceDbNameList in otherProvinceDbNameList:
                        tempUmtsData_df=pd.DataFrame()
                        tempUmtsData_df=pd.DataFrame(list(myclient[itemOfotherProvinceDbNameList]['Umts'].find({'umtsSiteName':{"$in":itemSiteNameList}},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'CallSource':True,'PlanStatus':True})))
                        if len(tempUmtsData_df)>0:
                            otherProvinceUmtsData_df=pd.concat([otherProvinceUmtsData_df,tempUmtsData_df],axis=0)
                            otherProvinceUmtsData_df.reset_index(inplace=True,drop=True)
                    umtsData_df=pd.concat([tehranUmtsData_df,otherProvinceUmtsData_df],axis=0)
                    umtsData_df=umtsData_df.drop_duplicates()
                    umtsData_df.reset_index(inplace=True,drop=True)
                    if ((len(umtsData_df)>0)&(item in list(dict.fromkeys(list(umtsData_df['umtsSiteName']))))):
                        umtsSourceCell_df=umtsData_df.loc[umtsData_df['umtsSiteName']==item,['umtsSiteName','CellName']].copy()
                        umtsSourceCell_df.reset_index(inplace=True,drop=True)
                        tehranUmtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({},{'_id':False,'SiteName':True,'CellName':True,'CellID':True})))
                        usedUmtsCellID=list(dict.fromkeys(list(tehranUmtsCellID_df['CellID'])))
                        umtsSourceCell_df=umtsSourceCell_df.merge(tehranUmtsCellID_df,how='left',on='CellName')
                        umtsSourceCell_df['SiteName']=umtsSourceCell_df['umtsSiteName']
                        umtsSourceCell_df['CellID'].fillna('',inplace=True) 
                        if '' in list(umtsSourceCell_df['CellID']):
                            umtsCellIDLessCellName=list(dict.fromkeys(list(umtsSourceCell_df.loc[umtsSourceCell_df['CellID']=='','CellName'])))
                            # print(umtsSourceCell_df)
                            for umtsSourceCellName in umtsCellIDLessCellName:
                                while True:
                                    selectedCellID=str(int(random.randint(10000,65535)))
                                    if selectedCellID not in usedUmtsCellID:
                                        umtsSourceCell_df.loc[umtsSourceCell_df['CellName']==umtsSourceCellName,'CellID']=selectedCellID
                                        break
                            umtsNewCellID_df=umtsSourceCell_df.loc[(umtsSourceCell_df['CellName']).isin(umtsCellIDLessCellName),['SiteName','CellName','CellID']].copy()
                            umtsNewCellID_df.reset_index(inplace=True,drop=True)
                            if len(umtsNewCellID_df)>0:
                                myclient[dbName]['UmtsCellID'].insert_many(umtsNewCellID_df.to_dict(orient='records'))
                                tehranUmtsCellID_df=pd.concat([tehranUmtsCellID_df,umtsNewCellID_df],axis=0)
                                tehranUmtsCellID_df=tehranUmtsCellID_df.drop_duplicates()
                                tehranUmtsCellID_df.reset_index(inplace=True,drop=True)
                        tehranUmtsCellID_df=tehranUmtsCellID_df.reindex(columns=['CellName','CellID'])
                        otherProvinceUmtsCellID_df=pd.DataFrame(columns=['CellName','CellID'])
                        for itemOfotherProvinceDbNameList in otherProvinceDbNameList:
                            tempUmtsCellID_df=pd.DataFrame()
                            tempUmtsCellID_df=pd.DataFrame(list(myclient[itemOfotherProvinceDbNameList]['UmtsCellID'].find({'gsmSiteName':{"$in":itemSiteNameList}},{'_id':False,'CellName':True,'CellID':True})))
                            if len(tempUmtsCellID_df)>0:
                                otherProvinceUmtsCellID_df=pd.concat([otherProvinceUmtsCellID_df,tempUmtsCellID_df],axis=0)
                                otherProvinceUmtsCellID_df.reset_index(inplace=True,drop=True)
                        umtsCellID_df=pd.concat([tehranUmtsCellID_df,otherProvinceUmtsCellID_df],axis=0)
                        umtsCellID_df=umtsCellID_df.drop_duplicates()
                        umtsCellID_df.reset_index(inplace=True,drop=True)
                        umtsCellID_df=umtsCellID_df.reindex(columns=['CellName','CellID'])
                        umtsData_df=umtsData_df.merge(umtsCellID_df,how='left',on='CellName')
                        # umtsData_df['CellID'].fillna('',inplace=True) 
                        umtsData_df.fillna('',inplace=True) 
                        if (('GSM' in cddTypeList)|('UMTS' in cddTypeList)|('LTE' in cddTypeList)):
                            # umtsData_df=umtsData_df[((umtsData_df['CellID']!='')|(umtsData_df['gsmSiteName']==item))&(umtsData_df['LAC']!='')&(umtsData_df['BSIC']!='')&((umtsData_df['BCCH900']!='')|(umtsData_df['BCCH1800']!=''))&((umtsData_df['MAL900']!='')|(umtsData_df['MAL1800']!=''))&(umtsData_df['CallSource']!='')&(umtsData_df['PlanStatus']==True)].copy()
                            umtsData_df=umtsData_df[(umtsData_df['RNC']!='')&(umtsData_df['CellID']!='')&(umtsData_df['LAC']!='')&(umtsData_df['PSC']!='')&(umtsData_df['URA']!='')&(umtsData_df['UarfcnDl']!='')&(umtsData_df['UarfcnUl']!='')&(umtsData_df['CallSource']!='')&(umtsData_df['PlanStatus']==True)].copy()
                        else:umtsData_df=umtsData_df[(umtsData_df['RNC']!='')&(umtsData_df['CellID']!='')&(umtsData_df['LAC']!='')&(umtsData_df['CallSource']!='')&(umtsData_df['PlanStatus']==True)].copy()
                        umtsData_df.reset_index(inplace=True,drop=True)
                        umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                    else:umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                    # Lte Data Load
                    tehranLteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':{"$in":itemSiteNameList}},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Vendor':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'CellRange':True,'CellID':True,'PlanStatus':True})))
                    tehranLteData_df=tehranLteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    otherProvinceLteData_df=pd.DataFrame(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    for itemOfotherProvinceDbNameList in otherProvinceDbNameList:
                        tempLteData_df=pd.DataFrame()
                        tempLteData_df=pd.DataFrame(list(myclient[itemOfotherProvinceDbNameList]['Lte'].find({'lteSiteName':{"$in":itemSiteNameList}},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Vendor':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'CellRange':True,'CellID':True,'PlanStatus':True})))
                        if len(tempLteData_df)>0:
                            otherProvinceLteData_df=pd.concat([otherProvinceLteData_df,tempLteData_df],axis=0)
                            otherProvinceLteData_df.reset_index(inplace=True,drop=True)
                    lteData_df=pd.concat([tehranLteData_df,otherProvinceLteData_df],axis=0)
                    lteData_df=lteData_df.drop_duplicates()
                    if len(lteData_df)>0:
                        lteData_df['CellID']=''
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))),['CellID','EarfcnDl','EarfcnUl']]=['1','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))),['CellID','EarfcnDl','EarfcnUl']]=['2','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))),['CellID','EarfcnDl','EarfcnUl']]=['3','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))),['CellID','EarfcnDl','EarfcnUl']]=['4','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))),['CellID','EarfcnDl','EarfcnUl']]=['5','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))),['CellID','EarfcnDl','EarfcnUl']]=['6','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))),['CellID','EarfcnDl','EarfcnUl']]=['7','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))),['CellID','EarfcnDl','EarfcnUl']]=['8','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))),['CellID','EarfcnDl','EarfcnUl']]=['9','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='A2')|(lteData_df['CellName'].str[-2:]=='Z2'))),['CellID','EarfcnDl','EarfcnUl']]=['51','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='B2')|(lteData_df['CellName'].str[-2:]=='Y2'))),['CellID','EarfcnDl','EarfcnUl']]=['52','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='C2')|(lteData_df['CellName'].str[-2:]=='X2'))),['CellID','EarfcnDl','EarfcnUl']]=['53','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='D2')|(lteData_df['CellName'].str[-2:]=='W2'))),['CellID','EarfcnDl','EarfcnUl']]=['54','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='E2')|(lteData_df['CellName'].str[-2:]=='V2'))),['CellID','EarfcnDl','EarfcnUl']]=['55','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='F2')|(lteData_df['CellName'].str[-2:]=='U2'))),['CellID','EarfcnDl','EarfcnUl']]=['56','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='G2')|(lteData_df['CellName'].str[-2:]=='T2'))),['CellID','EarfcnDl','EarfcnUl']]=['57','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='H2')|(lteData_df['CellName'].str[-2:]=='S2'))),['CellID','EarfcnDl','EarfcnUl']]=['58','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='I2')|(lteData_df['CellName'].str[-2:]=='R2'))),['CellID','EarfcnDl','EarfcnUl']]=['59','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))),['CellID','EarfcnDl','EarfcnUl']]=['11','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))),['CellID','EarfcnDl','EarfcnUl']]=['12','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))),['CellID','EarfcnDl','EarfcnUl']]=['13','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))),['CellID','EarfcnDl','EarfcnUl']]=['14','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))),['CellID','EarfcnDl','EarfcnUl']]=['15','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))),['CellID','EarfcnDl','EarfcnUl']]=['16','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))),['CellID','EarfcnDl','EarfcnUl']]=['17','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))),['CellID','EarfcnDl','EarfcnUl']]=['18','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))),['CellID','EarfcnDl','EarfcnUl']]=['19','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='A2')|(lteData_df['CellName'].str[-2:]=='Z2'))),['CellID','EarfcnDl','EarfcnUl']]=['61','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='B2')|(lteData_df['CellName'].str[-2:]=='Y2'))),['CellID','EarfcnDl','EarfcnUl']]=['62','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='C2')|(lteData_df['CellName'].str[-2:]=='X2'))),['CellID','EarfcnDl','EarfcnUl']]=['63','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='D2')|(lteData_df['CellName'].str[-2:]=='W2'))),['CellID','EarfcnDl','EarfcnUl']]=['64','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='E2')|(lteData_df['CellName'].str[-2:]=='V2'))),['CellID','EarfcnDl','EarfcnUl']]=['65','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='F2')|(lteData_df['CellName'].str[-2:]=='U2'))),['CellID','EarfcnDl','EarfcnUl']]=['66','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='G2')|(lteData_df['CellName'].str[-2:]=='T2'))),['CellID','EarfcnDl','EarfcnUl']]=['67','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='H2')|(lteData_df['CellName'].str[-2:]=='S2'))),['CellID','EarfcnDl','EarfcnUl']]=['68','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='I2')|(lteData_df['CellName'].str[-2:]=='R2'))),['CellID','EarfcnDl','EarfcnUl']]=['69','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['21','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['22','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['22','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['23','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['24','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['25','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['26','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['27','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['28','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['29','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['21','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['22','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['22','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['23','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['24','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['25','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['26','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['27','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['28','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['29','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['21','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['22','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['22','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['23','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['24','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['25','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['26','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['27','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['28','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['29','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))),['CellID','EarfcnDl','EarfcnUl']]=['41','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))),['CellID','EarfcnDl','EarfcnUl']]=['42','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))),['CellID','EarfcnDl','EarfcnUl']]=['43','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))),['CellID','EarfcnDl','EarfcnUl']]=['44','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))),['CellID','EarfcnDl','EarfcnUl']]=['45','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))),['CellID','EarfcnDl','EarfcnUl']]=['46','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))),['CellID','EarfcnDl','EarfcnUl']]=['47','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))),['CellID','EarfcnDl','EarfcnUl']]=['48','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))),['CellID','EarfcnDl','EarfcnUl']]=['49','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='A2')|(lteData_df['CellName'].str[-2:]=='Z2'))),['CellID','EarfcnDl','EarfcnUl']]=['91','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='B2')|(lteData_df['CellName'].str[-2:]=='Y2'))),['CellID','EarfcnDl','EarfcnUl']]=['92','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='C2')|(lteData_df['CellName'].str[-2:]=='X2'))),['CellID','EarfcnDl','EarfcnUl']]=['93','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='D2')|(lteData_df['CellName'].str[-2:]=='W2'))),['CellID','EarfcnDl','EarfcnUl']]=['94','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='E2')|(lteData_df['CellName'].str[-2:]=='V2'))),['CellID','EarfcnDl','EarfcnUl']]=['95','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='F2')|(lteData_df['CellName'].str[-2:]=='U2'))),['CellID','EarfcnDl','EarfcnUl']]=['96','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='G2')|(lteData_df['CellName'].str[-2:]=='T2'))),['CellID','EarfcnDl','EarfcnUl']]=['97','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='H2')|(lteData_df['CellName'].str[-2:]=='S2'))),['CellID','EarfcnDl','EarfcnUl']]=['98','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='I2')|(lteData_df['CellName'].str[-2:]=='R2'))),['CellID','EarfcnDl','EarfcnUl']]=['99','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='A3')|(lteData_df['CellName'].str[-2:]=='Z3'))),['CellID','EarfcnDl','EarfcnUl']]=['141','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='B3')|(lteData_df['CellName'].str[-2:]=='Y3'))),['CellID','EarfcnDl','EarfcnUl']]=['142','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='C3')|(lteData_df['CellName'].str[-2:]=='X3'))),['CellID','EarfcnDl','EarfcnUl']]=['143','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='D3')|(lteData_df['CellName'].str[-2:]=='W3'))),['CellID','EarfcnDl','EarfcnUl']]=['144','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='E3')|(lteData_df['CellName'].str[-2:]=='V3'))),['CellID','EarfcnDl','EarfcnUl']]=['145','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='F3')|(lteData_df['CellName'].str[-2:]=='U3'))),['CellID','EarfcnDl','EarfcnUl']]=['146','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='G3')|(lteData_df['CellName'].str[-2:]=='T3'))),['CellID','EarfcnDl','EarfcnUl']]=['147','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='H3')|(lteData_df['CellName'].str[-2:]=='S3'))),['CellID','EarfcnDl','EarfcnUl']]=['148','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='I3')|(lteData_df['CellName'].str[-2:]=='R3'))),['CellID','EarfcnDl','EarfcnUl']]=['149','39525','']
                    lteData_df.reset_index(inplace=True,drop=True)
                    if ((len(lteData_df)>0)&(item in list(dict.fromkeys(list(lteData_df['lteSiteName']))))):
                        lteData_df.fillna('',inplace=True)
                        if (('GSM' in cddTypeList)|('UMTS' in cddTypeList)|('LTE' in cddTypeList)):lteData_df=lteData_df[(lteData_df['eNBId']!='')&(lteData_df['CellID']!='')&(lteData_df['Vendor']!='')&(lteData_df['TAC']!='')&(lteData_df['PCI']!='')&(lteData_df['EarfcnDl']!='')&((lteData_df['EarfcnUl']!='')|(lteData_df['DivisionDuplex']=='TDD'))&((lteData_df['Bandwidth']!='')|(lteData_df['lteSiteName']!=item))&(lteData_df['DivisionDuplex']!='')&((lteData_df['CellRange']!='')|(lteData_df['lteSiteName']!=item))&(lteData_df['PlanStatus']==True)].copy()
                        lteData_df.reset_index(inplace=True,drop=True)
                        lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    else:lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                else:
                    siteData_df=pd.DataFrame(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
                    gsmData_df=pd.DataFrame(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                    umtsData_df=pd.DataFrame(columns=['umtsSiteName','CellName','RNC','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                    lteData_df=pd.DataFrame(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
            else:
                siteData_df=pd.DataFrame(list(myclient[dbName]['Site'].find({'Site':item},{'_id':False,'Site':True,'Longitude':True,'Latitude':True,'Region':True,'Province':True,'City':True,'SiteName':True,'SiteType':True})))
                siteData_df=siteData_df.drop_duplicates()
                siteData_df.reset_index(inplace=True,drop=True)
                siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
                if len(siteData_df)>0:
                    siteData_df=siteData_df[(siteData_df['Site'].str.len()==6)&(siteData_df['Longitude']!='')&(siteData_df['Latitude']!='')].copy()
                    siteData_df.reset_index(inplace=True,drop=True)
                if ((len(siteData_df)>0)&(item in list(dict.fromkeys(list(siteData_df['Site']))))):
                    # Gsm Data Load
                    gsmData_df=pd.DataFrame(list(myclient[dbName]['Gsm'].find({'gsmSiteName':item},{'_id':False,'gsmSiteName':True,'CellName':True,'BSC':True,'LAC':True,'BSIC':True,'BCCH900':True,'BCCH1800':True,'MAL900':True,'MAL1800':True,'HSN900':True,'HSN1800':True,'CallSource':True,'PlanStatus':True})))
                    gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CallSource','PlanStatus','gsmSiteName'])
                    gsmData_df=gsmData_df.drop_duplicates()
                    gsmData_df.reset_index(inplace=True,drop=True)
                    gsmData_df=gsmData_df.reindex(columns=['CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CallSource','PlanStatus','gsmSiteName'])
                    if ((len(gsmData_df)>0)&(item in list(dict.fromkeys(list(gsmData_df['gsmSiteName']))))):
                        gsmSourceCell_df=gsmData_df.loc[gsmData_df['gsmSiteName']==item,['gsmSiteName','CellName']].copy()
                        gsmSourceCell_df.reset_index(inplace=True,drop=True)
                        tehranGsmCellID_df=pd.DataFrame(list(myclient[dbName]['GsmCellID'].find({},{'_id':False,'SiteName':True,'CellName':True,'CellID':True})))
                        usedGsmCellID=list(dict.fromkeys(list(tehranGsmCellID_df['CellID'])))
                        if item in list(dict.fromkeys(list(tehranGsmCellID_df['SiteName']))):
                            gsmSourceCell_df=gsmSourceCell_df.merge(tehranGsmCellID_df,how='left',on='CellName')
                            gsmSourceCell_df['SiteName']=gsmSourceCell_df['gsmSiteName']
                            gsmSourceCell_df['CellID'].fillna('',inplace=True)
                            baseCellID=-1
                            for itemOfCellID in list(dict.fromkeys(list(gsmSourceCell_df['CellID']))):
                                if itemOfCellID!='':
                                    baseCellID=int(itemOfCellID[1:])
                                    break
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='A')|(gsmSourceCell_df['CellName'].str[-1]=='Z'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+10000) not in usedGsmCellID)),'CellID']=str(baseCellID+10000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='B')|(gsmSourceCell_df['CellName'].str[-1]=='Y'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+20000) not in usedGsmCellID)),'CellID']=str(baseCellID+20000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='C')|(gsmSourceCell_df['CellName'].str[-1]=='X'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+30000) not in usedGsmCellID)),'CellID']=str(baseCellID+30000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='D')|(gsmSourceCell_df['CellName'].str[-1]=='W'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+40000) not in usedGsmCellID)),'CellID']=str(baseCellID+40000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='E')|(gsmSourceCell_df['CellName'].str[-1]=='V'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+50000) not in usedGsmCellID)),'CellID']=str(baseCellID+50000)
                            gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='F')|(gsmSourceCell_df['CellName'].str[-1]=='U'))&(gsmSourceCell_df['CellID']=='')&(str(baseCellID+60000) not in usedGsmCellID)&((baseCellID+60000)<65536)),'CellID']=str(baseCellID+60000)
                            gsmSourceCell_df=gsmSourceCell_df[(~(gsmSourceCell_df['CellName']).isin(tehranGsmCellID_df['CellName']))&(gsmSourceCell_df['CellID']!='')].copy()
                            gsmSourceCell_df=gsmSourceCell_df.reindex(columns=['SiteName','CellName','CellID'])
                            gsmSourceCell_df.reset_index(inplace=True,drop=True)
                            if len(gsmSourceCell_df)>0:
                                myclient[dbName]['GsmCellID'].insert_many(gsmSourceCell_df.to_dict(orient='records'))
                                tehranGsmCellID_df=pd.concat([tehranGsmCellID_df,gsmSourceCell_df],axis=0)
                                tehranGsmCellID_df=tehranGsmCellID_df.drop_duplicates()
                                tehranGsmCellID_df.reset_index(inplace=True,drop=True)
                        else:
                            selectedBaseCellID=int(item[2:])
                            while True:
                                gsmSourceCell_df['CellID']=''
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='A')|(gsmSourceCell_df['CellName'].str[-1]=='Z'))&(str(selectedBaseCellID+10000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+10000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='B')|(gsmSourceCell_df['CellName'].str[-1]=='Y'))&(str(selectedBaseCellID+20000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+20000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='C')|(gsmSourceCell_df['CellName'].str[-1]=='X'))&(str(selectedBaseCellID+30000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+30000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='D')|(gsmSourceCell_df['CellName'].str[-1]=='W'))&(str(selectedBaseCellID+40000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+40000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='E')|(gsmSourceCell_df['CellName'].str[-1]=='V'))&(str(selectedBaseCellID+50000) not in usedGsmCellID)),'CellID']=str(selectedBaseCellID+50000)
                                gsmSourceCell_df.loc[(((gsmSourceCell_df['CellName'].str[-1]=='F')|(gsmSourceCell_df['CellName'].str[-1]=='U'))&(str(selectedBaseCellID+60000) not in usedGsmCellID)&((selectedBaseCellID+60000)<65536)),'CellID']=str(selectedBaseCellID+60000)
                                if '' not in list(gsmSourceCell_df['CellID']):break
                                else:selectedBaseCellID=random.randint(1000,9999)
                            gsmSourceCell_df.rename(columns={'gsmSiteName':'SiteName'},inplace=True)
                            gsmSourceCell_df=gsmSourceCell_df.reindex(columns=['SiteName','CellName','CellID'])
                            gsmSourceCell_df.reset_index(inplace=True,drop=True)
                            if len(gsmSourceCell_df)>0:
                                myclient[dbName]['GsmCellID'].insert_many(gsmSourceCell_df.to_dict(orient='records'))
                                tehranGsmCellID_df=pd.concat([tehranGsmCellID_df,gsmSourceCell_df],axis=0)
                                tehranGsmCellID_df=tehranGsmCellID_df.drop_duplicates()
                                tehranGsmCellID_df.reset_index(inplace=True,drop=True)
                        tehranGsmCellID_df=tehranGsmCellID_df.reindex(columns=['CellName','CellID'])
                        gsmCellID_df=tehranGsmCellID_df.copy()
                        gsmCellID_df=gsmCellID_df.drop_duplicates()
                        gsmCellID_df.reset_index(inplace=True,drop=True)
                        gsmCellID_df=gsmCellID_df.reindex(columns=['CellName','CellID'])
                        gsmData_df=gsmData_df.merge(gsmCellID_df,how='left',on='CellName')
                        gsmData_df.fillna('',inplace=True)    
                        if (('GSM' in cddTypeList)|('UMTS' in cddTypeList)|('LTE' in cddTypeList)):gsmData_df=gsmData_df[(gsmData_df['BSC']!='')&(gsmData_df['CellID']!='')&(gsmData_df['LAC']!='')&(gsmData_df['BSIC']!='')&((gsmData_df['BCCH900']!='')|(gsmData_df['BCCH1800']!=''))&(gsmData_df['CallSource']!='')&(gsmData_df['PlanStatus']==True)].copy()
                        else:gsmData_df=gsmData_df[(gsmData_df['BSC']!='')&(gsmData_df['CellID']!='')&(gsmData_df['LAC']!='')&(gsmData_df['CallSource']!='')&(gsmData_df['PlanStatus']==True)].copy()
                        gsmData_df.reset_index(inplace=True,drop=True)
                        gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                    else:gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                    # Umts Data Load
                    umtsData_df=pd.DataFrame(list(myclient[dbName]['Umts'].find({'umtsSiteName':item},{'_id':False,'umtsSiteName':True,'CellName':True,'RNC':True,'Azimuth':True,'LAC':True,'PSC':True,'URA':True,'UarfcnDl':True,'UarfcnUl':True,'CallSource':True,'PlanStatus':True})))
                    umtsData_df=umtsData_df.reindex(columns=['CellName','RNC','LAC','PSC','URA','UarfcnDl','UarfcnUl','CallSource','PlanStatus','umtsSiteName'])
                    umtsData_df=umtsData_df.drop_duplicates()
                    umtsData_df.reset_index(inplace=True,drop=True)
                    if ((len(umtsData_df)>0)&(item in list(dict.fromkeys(list(umtsData_df['umtsSiteName']))))):
                        umtsSourceCell_df=umtsData_df.loc[umtsData_df['umtsSiteName']==item,['umtsSiteName','CellName']].copy()
                        umtsSourceCell_df.reset_index(inplace=True,drop=True)
                        tehranUmtsCellID_df=pd.DataFrame(list(myclient[dbName]['UmtsCellID'].find({},{'_id':False,'SiteName':True,'CellName':True,'CellID':True})))
                        usedUmtsCellID=list(dict.fromkeys(list(tehranUmtsCellID_df['CellID'])))
                        umtsSourceCell_df=umtsSourceCell_df.merge(tehranUmtsCellID_df,how='left',on='CellName')
                        umtsSourceCell_df['SiteName']=umtsSourceCell_df['umtsSiteName']
                        umtsSourceCell_df['CellID'].fillna('',inplace=True) 
                        if '' in list(umtsSourceCell_df['CellID']):
                            umtsCellIDLessCellName=list(dict.fromkeys(list(umtsSourceCell_df.loc[umtsSourceCell_df['CellID']=='','CellName'])))
                            for umtsSourceCellName in umtsCellIDLessCellName:
                                while True:
                                    selectedCellID=str(int(random.randint(10000,65535)))
                                    if selectedCellID not in usedUmtsCellID:
                                        umtsSourceCell_df.loc[umtsSourceCell_df['CellName']==umtsSourceCellName,'CellID']=selectedCellID
                                        break
                            umtsNewCellID_df=umtsSourceCell_df.loc[(umtsSourceCell_df['CellName']).isin(umtsCellIDLessCellName),['SiteName','CellName','CellID']].copy()
                            umtsNewCellID_df.reset_index(inplace=True,drop=True)
                            if len(umtsNewCellID_df)>0:
                                myclient[dbName]['UmtsCellID'].insert_many(umtsNewCellID_df.to_dict(orient='records'))
                                tehranUmtsCellID_df=pd.concat([tehranUmtsCellID_df,umtsNewCellID_df],axis=0)
                                tehranUmtsCellID_df=tehranUmtsCellID_df.drop_duplicates()
                                tehranUmtsCellID_df.reset_index(inplace=True,drop=True)
                        tehranUmtsCellID_df=tehranUmtsCellID_df.reindex(columns=['CellName','CellID'])
                        umtsCellID_df=tehranUmtsCellID_df.copy()
                        umtsCellID_df=umtsCellID_df.drop_duplicates()
                        umtsCellID_df.reset_index(inplace=True,drop=True)
                        umtsCellID_df=umtsCellID_df.reindex(columns=['CellName','CellID'])
                        umtsData_df=umtsData_df.merge(umtsCellID_df,how='left',on='CellName')
                        umtsData_df.fillna('',inplace=True) 
                        if (('GSM' in cddTypeList)|('UMTS' in cddTypeList)|('LTE' in cddTypeList)):umtsData_df=umtsData_df[(umtsData_df['RNC']!='')&(umtsData_df['CellID']!='')&(umtsData_df['LAC']!='')&(umtsData_df['PSC']!='')&(umtsData_df['URA']!='')&(umtsData_df['UarfcnDl']!='')&(umtsData_df['UarfcnUl']!='')&(umtsData_df['CallSource']!='')&(umtsData_df['PlanStatus']==True)].copy()
                        else:umtsData_df=umtsData_df[(umtsData_df['RNC']!='')&(umtsData_df['CellID']!='')&(umtsData_df['LAC']!='')&(umtsData_df['CallSource']!='')&(umtsData_df['PlanStatus']==True)].copy()
                        umtsData_df.reset_index(inplace=True,drop=True)
                        umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                    else:umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                    lteData_df=pd.DataFrame(list(myclient[dbName]['Lte'].find({'lteSiteName':item},{'_id':False,'lteSiteName':True,'CellName':True,'eNBId':True,'Vendor':True,'TAC':True,'PRACH':True,'PCI':True,'EarfcnDl':True,'EarfcnUl':True,'Bandwidth':True,'DivisionDuplex':True,'CellRange':True,'CellID':True,'PlanStatus':True})))
                    lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    lteData_df=lteData_df.drop_duplicates()
                    if len(lteData_df)>0:
                        lteData_df['CellID']=''
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))),['CellID','EarfcnDl','EarfcnUl']]=['1','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))),['CellID','EarfcnDl','EarfcnUl']]=['2','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))),['CellID','EarfcnDl','EarfcnUl']]=['3','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))),['CellID','EarfcnDl','EarfcnUl']]=['4','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))),['CellID','EarfcnDl','EarfcnUl']]=['5','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))),['CellID','EarfcnDl','EarfcnUl']]=['6','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))),['CellID','EarfcnDl','EarfcnUl']]=['7','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))),['CellID','EarfcnDl','EarfcnUl']]=['8','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))),['CellID','EarfcnDl','EarfcnUl']]=['9','3300','21300']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='A2')|(lteData_df['CellName'].str[-2:]=='Z2'))),['CellID','EarfcnDl','EarfcnUl']]=['51','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='B2')|(lteData_df['CellName'].str[-2:]=='Y2'))),['CellID','EarfcnDl','EarfcnUl']]=['52','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='C2')|(lteData_df['CellName'].str[-2:]=='X2'))),['CellID','EarfcnDl','EarfcnUl']]=['53','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='D2')|(lteData_df['CellName'].str[-2:]=='W2'))),['CellID','EarfcnDl','EarfcnUl']]=['54','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='E2')|(lteData_df['CellName'].str[-2:]=='V2'))),['CellID','EarfcnDl','EarfcnUl']]=['55','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='F2')|(lteData_df['CellName'].str[-2:]=='U2'))),['CellID','EarfcnDl','EarfcnUl']]=['56','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='G2')|(lteData_df['CellName'].str[-2:]=='T2'))),['CellID','EarfcnDl','EarfcnUl']]=['57','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='H2')|(lteData_df['CellName'].str[-2:]=='S2'))),['CellID','EarfcnDl','EarfcnUl']]=['58','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='1L')|(lteData_df['CellName'].str[2:4]=='7L'))&((lteData_df['CellName'].str[-2:]=='I2')|(lteData_df['CellName'].str[-2:]=='R2'))),['CellID','EarfcnDl','EarfcnUl']]=['59','3102','21102']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))),['CellID','EarfcnDl','EarfcnUl']]=['11','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))),['CellID','EarfcnDl','EarfcnUl']]=['12','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))),['CellID','EarfcnDl','EarfcnUl']]=['13','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))),['CellID','EarfcnDl','EarfcnUl']]=['14','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))),['CellID','EarfcnDl','EarfcnUl']]=['15','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))),['CellID','EarfcnDl','EarfcnUl']]=['16','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))),['CellID','EarfcnDl','EarfcnUl']]=['17','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))),['CellID','EarfcnDl','EarfcnUl']]=['18','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))),['CellID','EarfcnDl','EarfcnUl']]=['19','1500','19500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='A2')|(lteData_df['CellName'].str[-2:]=='Z2'))),['CellID','EarfcnDl','EarfcnUl']]=['61','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='B2')|(lteData_df['CellName'].str[-2:]=='Y2'))),['CellID','EarfcnDl','EarfcnUl']]=['62','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='C2')|(lteData_df['CellName'].str[-2:]=='X2'))),['CellID','EarfcnDl','EarfcnUl']]=['63','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='D2')|(lteData_df['CellName'].str[-2:]=='W2'))),['CellID','EarfcnDl','EarfcnUl']]=['64','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='E2')|(lteData_df['CellName'].str[-2:]=='V2'))),['CellID','EarfcnDl','EarfcnUl']]=['65','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='F2')|(lteData_df['CellName'].str[-2:]=='U2'))),['CellID','EarfcnDl','EarfcnUl']]=['66','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='G2')|(lteData_df['CellName'].str[-2:]=='T2'))),['CellID','EarfcnDl','EarfcnUl']]=['67','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='H2')|(lteData_df['CellName'].str[-2:]=='S2'))),['CellID','EarfcnDl','EarfcnUl']]=['68','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='2L')|(lteData_df['CellName'].str[2:4]=='8L'))&((lteData_df['CellName'].str[-2:]=='I2')|(lteData_df['CellName'].str[-2:]=='R2'))),['CellID','EarfcnDl','EarfcnUl']]=['69','1329','19329']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['21','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['22','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['22','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['23','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['24','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['25','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['26','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['27','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['28','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))&(lteData_df['Bandwidth']=='10000')),['CellID','EarfcnDl','EarfcnUl']]=['29','450','18450']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['21','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['22','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['22','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['23','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['24','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['25','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['26','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['27','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['28','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))&(lteData_df['Bandwidth']=='15000')),['CellID','EarfcnDl','EarfcnUl']]=['29','425','18425']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['21','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['22','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['22','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['23','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['24','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['25','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['26','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['27','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['28','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='3L')|(lteData_df['CellName'].str[2:4]=='6L')|(lteData_df['CellName'].str[2:4]=='9L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))&(lteData_df['Bandwidth']=='20000')),['CellID','EarfcnDl','EarfcnUl']]=['29','500','18500']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='A1')|(lteData_df['CellName'].str[-2:]=='Z1'))),['CellID','EarfcnDl','EarfcnUl']]=['41','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='B1')|(lteData_df['CellName'].str[-2:]=='Y1'))),['CellID','EarfcnDl','EarfcnUl']]=['42','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='C1')|(lteData_df['CellName'].str[-2:]=='X1'))),['CellID','EarfcnDl','EarfcnUl']]=['43','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='D1')|(lteData_df['CellName'].str[-2:]=='W1'))),['CellID','EarfcnDl','EarfcnUl']]=['44','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='E1')|(lteData_df['CellName'].str[-2:]=='V1'))),['CellID','EarfcnDl','EarfcnUl']]=['45','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='F1')|(lteData_df['CellName'].str[-2:]=='U1'))),['CellID','EarfcnDl','EarfcnUl']]=['46','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='G1')|(lteData_df['CellName'].str[-2:]=='T1'))),['CellID','EarfcnDl','EarfcnUl']]=['47','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='H1')|(lteData_df['CellName'].str[-2:]=='S1'))),['CellID','EarfcnDl','EarfcnUl']]=['48','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='I1')|(lteData_df['CellName'].str[-2:]=='R1'))),['CellID','EarfcnDl','EarfcnUl']]=['49','38750','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='A2')|(lteData_df['CellName'].str[-2:]=='Z2'))),['CellID','EarfcnDl','EarfcnUl']]=['91','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='B2')|(lteData_df['CellName'].str[-2:]=='Y2'))),['CellID','EarfcnDl','EarfcnUl']]=['92','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='C2')|(lteData_df['CellName'].str[-2:]=='X2'))),['CellID','EarfcnDl','EarfcnUl']]=['93','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='D2')|(lteData_df['CellName'].str[-2:]=='W2'))),['CellID','EarfcnDl','EarfcnUl']]=['94','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='E2')|(lteData_df['CellName'].str[-2:]=='V2'))),['CellID','EarfcnDl','EarfcnUl']]=['95','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='F2')|(lteData_df['CellName'].str[-2:]=='U2'))),['CellID','EarfcnDl','EarfcnUl']]=['96','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='G2')|(lteData_df['CellName'].str[-2:]=='T2'))),['CellID','EarfcnDl','EarfcnUl']]=['97','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='H2')|(lteData_df['CellName'].str[-2:]=='S2'))),['CellID','EarfcnDl','EarfcnUl']]=['98','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='I2')|(lteData_df['CellName'].str[-2:]=='R2'))),['CellID','EarfcnDl','EarfcnUl']]=['99','38950','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='A3')|(lteData_df['CellName'].str[-2:]=='Z3'))),['CellID','EarfcnDl','EarfcnUl']]=['141','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='B3')|(lteData_df['CellName'].str[-2:]=='Y3'))),['CellID','EarfcnDl','EarfcnUl']]=['142','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='C3')|(lteData_df['CellName'].str[-2:]=='X3'))),['CellID','EarfcnDl','EarfcnUl']]=['143','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='D3')|(lteData_df['CellName'].str[-2:]=='W3'))),['CellID','EarfcnDl','EarfcnUl']]=['144','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='E3')|(lteData_df['CellName'].str[-2:]=='V3'))),['CellID','EarfcnDl','EarfcnUl']]=['145','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='F3')|(lteData_df['CellName'].str[-2:]=='U3'))),['CellID','EarfcnDl','EarfcnUl']]=['146','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='G3')|(lteData_df['CellName'].str[-2:]=='T3'))),['CellID','EarfcnDl','EarfcnUl']]=['147','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='H3')|(lteData_df['CellName'].str[-2:]=='S3'))),['CellID','EarfcnDl','EarfcnUl']]=['148','39525','']
                        lteData_df.loc[(((lteData_df['CellName'].str[2:4]=='5L'))&((lteData_df['CellName'].str[-2:]=='I3')|(lteData_df['CellName'].str[-2:]=='R3'))),['CellID','EarfcnDl','EarfcnUl']]=['149','39525','']
                    lteData_df.reset_index(inplace=True,drop=True)
                    if ((len(lteData_df)>0)&(item in list(dict.fromkeys(list(lteData_df['lteSiteName']))))):
                        lteData_df.fillna('',inplace=True)
                        if (('GSM' in cddTypeList)|('UMTS' in cddTypeList)|('LTE' in cddTypeList)):lteData_df=lteData_df[(lteData_df['eNBId']!='')&(lteData_df['CellID']!='')&(lteData_df['Vendor']!='')&(lteData_df['TAC']!='')&(lteData_df['PCI']!='')&(lteData_df['EarfcnDl']!='')&((lteData_df['EarfcnUl']!='')|(lteData_df['DivisionDuplex']=='TDD'))&((lteData_df['Bandwidth']!='')|(lteData_df['lteSiteName']!=item))&(lteData_df['DivisionDuplex']!='')&((lteData_df['CellRange']!='')|(lteData_df['lteSiteName']!=item))&(lteData_df['PlanStatus']==True)].copy()
                        lteData_df.reset_index(inplace=True,drop=True)
                        lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    else:lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    sectorList=list(dict.fromkeys(gsmData_df['CellName'].values.tolist()+list(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])+list(lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9])))
                    if len(sectorList)>0:
                        temp_df=pd.DataFrame({'CellName':sectorList})
                        tempCross_df=temp_df[['CellName']].merge(temp_df[['CellName']],how='cross',suffixes=('_left','_right'))
                        tempCross_df=tempCross_df[tempCross_df['CellName_left']!=tempCross_df['CellName_right']].copy()
                        tempCross_df=tempCross_df.drop_duplicates()
                        tempCross_df.reset_index(inplace=True,drop=True)
                        tempCross_df.rename(columns={'CellName_left':'SourceCellName','CellName_right':'DestinationCellName'},inplace=True)
                        tempCross_df[['SourceSite','DestinationSite']]=[item,item]
                        neighbourData_df=tempCross_df[['SourceSite','SourceCellName','DestinationCellName','DestinationSite']].copy()
                else:
                    siteData_df=pd.DataFrame(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
                    gsmData_df=pd.DataFrame(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                    umtsData_df=pd.DataFrame(columns=['umtsSiteName','CellName','RNC','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                    lteData_df=pd.DataFrame(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                    neighbourData_df=pd.DataFrame(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
                # siteData_df=pd.DataFrame(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
                # gsmData_df=pd.DataFrame(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
                # umtsData_df=pd.DataFrame(columns=['umtsSiteName','CellName','RNC','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
                # lteData_df=pd.DataFrame(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
                # neighbourData_df=pd.DataFrame(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
            neighbourDataDict=neighbourData_df.to_dict(orient='records')
            siteDataDict=siteData_df.to_dict(orient='records')
            gsmDataDict=gsmData_df.to_dict(orient='records')
            umtsDataDict=umtsData_df.to_dict(orient='records')
            lteDataDict=lteData_df.to_dict(orient='records')
            neighbourDataBackup_df=neighbourData_df.copy()
            siteDataBackup_df=siteData_df.copy()
            siteDataBackup_df['Longitude']=siteDataBackup_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            siteDataBackup_df['Latitude']=siteDataBackup_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df=gsmData_df.copy()
            gsmDataBackup_df['LAC']=gsmDataBackup_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['BSIC']=gsmDataBackup_df['BSIC'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['BCCH900']=gsmDataBackup_df['BCCH900'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['BCCH1800']=gsmDataBackup_df['BCCH1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['MAL900']=gsmDataBackup_df['MAL900'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['MAL1800']=gsmDataBackup_df['MAL1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['HSN900']=gsmDataBackup_df['HSN900'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['HSN1800']=gsmDataBackup_df['HSN1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            gsmDataBackup_df['CellID']=gsmDataBackup_df['CellID'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df=umtsData_df.copy()
            umtsDataBackup_df['Azimuth']=umtsDataBackup_df['Azimuth'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df['LAC']=umtsDataBackup_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df['PSC']=umtsDataBackup_df['PSC'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df['URA']=umtsDataBackup_df['URA'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df['UarfcnDl']=umtsDataBackup_df['UarfcnDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df['UarfcnUl']=umtsDataBackup_df['UarfcnUl'].apply(lambda x:float(x) if isDecimal(x) else x)
            umtsDataBackup_df['CellID']=umtsDataBackup_df['CellID'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df=lteData_df.copy()
            lteDataBackup_df['eNBId']=lteDataBackup_df['eNBId'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['TAC']=lteDataBackup_df['TAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['PRACH']=lteDataBackup_df['PRACH'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['PCI']=lteDataBackup_df['PCI'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['EarfcnDl']=lteDataBackup_df['EarfcnDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['EarfcnUl']=lteDataBackup_df['EarfcnUl'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['Bandwidth']=lteDataBackup_df['Bandwidth'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['CellRange']=lteDataBackup_df['CellRange'].apply(lambda x:float(x) if isDecimal(x) else x)
            lteDataBackup_df['CellID']=lteDataBackup_df['CellID'].apply(lambda x:float(x) if isDecimal(x) else x)
            with pd.ExcelWriter(backupExcelAddress,engine='xlsxwriter') as writer:
                siteDataBackup_df.to_excel(writer,sheet_name='Site',index=False)
                gsmDataBackup_df.to_excel(writer,sheet_name='2G',index=False)
                umtsDataBackup_df.to_excel(writer,sheet_name='3G',index=False)
                lteDataBackup_df.to_excel(writer,sheet_name='4G',index=False)
                neighbourDataBackup_df.to_excel(writer,sheet_name='Neighbour',index=False)
            if 'GSM' in cddTypeList:
                if len(gsmData_df)>0:
                    gsmVendorName_df=gsmData_df[((gsmData_df['gsmSiteName']==str(item))&(gsmData_df['BSC'].str[-1]=='H')&(gsmData_df['PlanStatus']==True))].copy()
                    gsmVendorName_df.reset_index(inplace=True,drop=True)
                    if len(gsmVendorName_df)>0:huaweiGsmCDD(item,gsmCddAddress,neighbourDataDict,siteDataDict,gsmDataDict,umtsDataDict,lteDataDict,umtsFreqDict,urfcnDlList,urfcnUlList,lteFreqDict,earfcnDlList,earfcnUlList)
                    else:huaweiGsmCDDEmpty(item,gsmCddAddress)
                else:huaweiGsmCDDEmpty(item,gsmCddAddress)
                gsmCddList.append(gsmCddFileName)
            if 'UMTS' in cddTypeList:
                if len(umtsData_df)>0:
                    umtsVendorName_df=umtsData_df[((umtsData_df['umtsSiteName']==str(item))&(umtsData_df['RNC'].str[-1]=='H')&(umtsData_df['PlanStatus']==True))].copy()
                    umtsVendorName_df.reset_index(inplace=True,drop=True)
                    if len(umtsVendorName_df)>0:huaweiUmtsCDD(item,umtsCddAddress,neighbourDataDict,siteDataDict,gsmDataDict,umtsDataDict,lteDataDict,umtsFreqDict,urfcnDlList,urfcnUlList,lteFreqDict,earfcnDlList,earfcnUlList)
                    else:huaweiUmtsCDDEmpty(item,umtsCddAddress)
                else:huaweiUmtsCDDEmpty(item,umtsCddAddress)
                umtsCddList.append(umtsCddFileName)
            if 'LTE' in cddTypeList:
                if len(lteData_df)>0:
                    lteVendorName_df=lteData_df[((lteData_df['lteSiteName']==str(item))&(lteData_df['Vendor']=='Huawei')&(lteData_df['PlanStatus']==True))].copy()
                    lteVendorName_df.reset_index(inplace=True,drop=True)
                    if len(lteVendorName_df)>0:huaweiLteCDD(item,lteCddAddress,neighbourDataDict,siteDataDict,gsmDataDict,umtsDataDict,lteDataDict,umtsFreqDict,urfcnDlList,urfcnUlList,lteFreqDict,earfcnDlList,earfcnUlList)
                    else:huaweiLteCDDEmpty(item,lteCddAddress)
                else:huaweiLteCDDEmpty(item,lteCddAddress)
                lteCddList.append(lteCddFileName)
            if 'CGI2G' in cddTypeList:
                if len(gsmData_df)>0:huaweiGsmCGI(item,gsmCGIAddress,siteDataDict,gsmDataDict)
                else:huaweiGsmCGIEmpty(item,gsmCGIAddress)
                gsmCgiList.append(gsmCGIFileName)
            if 'CGI3G' in cddTypeList:
                if len(umtsData_df)>0:huaweiUmtsCGI(item,umtsCGIAddress,siteDataDict,umtsDataDict)
                else:huaweiUmtsCGIEmpty(item,umtsCGIAddress)
                umtsCgiList.append(umtsCGIAFileName)
        # shutil.make_archive('{}/{}'.format(folderAddress,folderName),'zip','{}/{}'.format(folderAddress,folderName))
        return('ResponceOK')
    # except:return('ValueError')
# st = time.time()
# x=tehranHuaweiCDD('Export/CDD','mongodb://localhost:27017/','Tehran',['GSM','UMTS','LTE','CGI2G','CGI3G'],['th1857'])
# # x=tehranHuaweiCDD('testFolder/1053','mongodb://172.27.131.98:27017/','TehranPlanningDB',['GSM','UMTS','LTE','GSMCGI','UMTSCGI'],['th8484'])
# # x=tehranHuaweiCDD('testFolder','mongodb://172.27.131.98:27017/','Tehran',['GSM','UMTS','LTE','GSMCGI','UMTSCGI'],['th1053','th1053','th0001','th0002','th0003','th0004','th0005','th0006','th0007','th0008','th0009','th0010','th1053','th1053'])
# print(x)
# print(time.time()-st)
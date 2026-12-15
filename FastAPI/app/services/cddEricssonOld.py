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

def ericssonGsmCDDEmpty(siteName:str,gsmCddAddress:str):
    try:
        # ******************************************* Configuration ********************************************#
        finalConfiguration_df=pd.DataFrame(columns=['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH'])
        # **************************************** cell level parameter ****************************************#
        finalCellLevelParameter_df=pd.DataFrame(columns=['CELL','MCC','MNC','LAC','Cell ID','BSIC','BCCH900','BCCH1800','HSN (900)','HSN (1800)','MAL 900','MAL 1800','CRH','CRO','TO','PT','LAYER','LAYERTHR','LAYERHYS','FPDCH','SPDCH','FLEXHIGHGPRS(Required)','BSPWRB (900)','BSPWRT (900)','BSPWR (900)','BSTXPWR (900)','BSPWRB (1800)','BSPWRT (1800)','BSPWR (1800)','BSTXPWR (1800)','ActiveList MBCCH','IdleList MBCCH','CHAP','MAXTA','TALIM','RLINKUP','RLINKUPAFR','RLINKT','RLINKTAFR','RLINKTAHR','ACCMIN'])
        # ********************************************** Neighbor **********************************************#
        finalNeighbor_df=pd.DataFrame(columns=['BSC Name','Cell Name','MCC','MNC','LAC','CI','NCC','BCC','BCCH','Target BSC Name','Target Cell Name','Target MCC','Target MNC','Target LAC','Target CI','Target NCC','Target BCC','Target BCCH','DIR','AWOFFSET','BQOFFSET','HIHYST','LOHYST','CS'])
        # ************************************************ UMFI ************************************************#
        finalUmfi_df=pd.DataFrame(columns=['GSM_Cell','UMTS_Cell','UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)','FDDARFCN','SCRCODE','UTRANID (MCC-MNC-LAC-CI-RNC)','LAC','CI','RNC ID','BSC Name'])
        # ********************************************* RLSRC-GSM **********************************************#
        finalRlsrcGsm_df=pd.DataFrame(columns=['BSC','Cell','RATPRIO','MEASTHR','PRIOTHR','HPRIO','TRES'])
        # ******************************************** RLSRC-WCDMA *********************************************#
        finalRlsrcWcdma_df=pd.DataFrame(columns=['BSC','Cell','FDDARFCN','RATPRIO','HPRIOTHR','LPRIOTHR','QRXLEVMINU'])
        # ********************************************* RLSRC-LTE **********************************************#
        finalRlsrcLte_df=pd.DataFrame(columns=['BSC','Cell','EARFCN','RATPRIO','HPRIOTHR','LPRIOTHR','QRXLEVMINE','MINCHBW','FASTRETLTE','COVERAGEE'])
        # **************************************** 2G-->3G Parameters ******************************************#
        final2gto3gParameters_df=pd.DataFrame(columns=['COMMAND','PARAMETER','VALUE','Level'])
        # ********************************************** TRM Info **********************************************#
        finalTrmInfo_df=pd.DataFrame(columns=['Site','ID','RBLT_1','RBLT_2','RBLT_3','Comments','F64K'])
        # ********************************** Default Parameters(SWAP SITES) ************************************#
        finalDefaultParameters_df=pd.DataFrame(columns=['COMMAND','PAR','VAL'])
        # ******************************************************************************************************#
        # ******************************************************************************************************#
        with pd.ExcelWriter(gsmCddAddress,engine='xlsxwriter') as writer:
            finalConfiguration_df.to_excel(writer,sheet_name='Configuration',index=False) 
            finalCellLevelParameter_df.to_excel(writer,sheet_name='Cell level parameter',index=False) 
            finalNeighbor_df.to_excel(writer,sheet_name='Neighbor',index=False) 
            finalUmfi_df.to_excel(writer,sheet_name='UMFI',index=False) 
            finalRlsrcGsm_df.to_excel(writer,sheet_name='RLSRC-GSM',index=False) 
            finalRlsrcWcdma_df.to_excel(writer,sheet_name='RLSRC-WCDMA',index=False) 
            finalRlsrcLte_df.to_excel(writer,sheet_name='RLSRC-LTE',index=False) 
            final2gto3gParameters_df.to_excel(writer,sheet_name='2G-->3G Parameters',index=False)
            finalTrmInfo_df.to_excel(writer,sheet_name='TRM Info',index=False)
            finalDefaultParameters_df.to_excel(writer,sheet_name='Default Parameters(SWAP SITES)',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def ericssonUmtsCDDEmpty(siteName:str,umtsCddAddress:str):
    try:
        # ********************************************** Carrier ***********************************************#
        finalCarrier_df=pd.DataFrame(columns=['NodeB','hsPowerMargin','hsScchMaxCodePower','queueSelectAlgorithm','dlBandwidth','ulBandwidth'])
        # ****************************************** IubDataStreams ********************************************#
        finalIubDataStreams_df=pd.DataFrame(columns=['NodeB','maxHsRate'])
        # ******************************************* NodeBFunction ********************************************#
        finalNodeBFunction_df=pd.DataFrame(columns=['NodeB','eulMaxAllowedSchRate','eulNonServHwRate','eulTargetRate','featureState16Qam','featureState64Qam','featureStateEul2msTti','featureStateGrake','featureStateHsdpaFlexibleScheduler','featureStateStandardizedRet','featureStateInterferenceSuppression','featureStateUlFcc','featureStateCeExtForEul','featureStatePerHarqProcessGrant','featureStateCeCapEul','featureStateEulForLargeRbsConfig','featureStateMixedMode','licenseStateConfigurableCarrierBandwidth','featureStateHsdpaMcInterDuSched'])
        # ******************************************** rbsLocalCell ********************************************#
        finalrbsLocalCell_df=pd.DataFrame(columns=['NodeB','cqiAdjustmentOn','eulMaxOwnUuLoad','eulNoERgchGroups','eulSlidingWindowTime','featureStateEnhancedLayer2','featureStateHsdpaDynamicCodeAllocation','maxEAgchPowerDl','maxNumEulUsers','maxNumHsPdschCodes','maxNumHsdpaUsers','maxUserEHichERgchPowerDl','maxUserEHichPowerDlTti2','maxEAgchPowerDlTti2','featureStateHsdpaMc','featureStateHsdpaMcInactCtrl','featureStateEulTdScheduling','featureStateMimo','hsCodeResourceId','featureStateHsdpaDbMc'])
        # ********************************************* TpaDevice **********************************************#
        finalTpaDevice_df=pd.DataFrame(columns=['NodeB','maxTotalOutputPower'])
        # ******************************************** TxDeviceGroup *******************************************#
        finalTxDeviceGroup_df=pd.DataFrame(columns=['NodeB','numEulResources','numHsCodeResources'])
        # *********************************************** Sector ***********************************************#
        finalSector_df=pd.DataFrame(columns=['NodeB','SectorId','beamDirection','geoDatum','latHemisphere','latitude','longitude'])
        # # ************************************************* Eul ************************************************#
        finalEul_df=pd.DataFrame(columns=['Cell Name','numEhichErgchCodes','pathlossThresholdEulTti2','threshEulTti2Ecno','eulLoadTriggeredSoftCong','numEagchCodes','RNC Location','RNC Name','RNC ID'])
        # ******************************************* ExternalGsmCell ******************************************#
        finalExternalGsmCell_df=pd.DataFrame(columns=['ExternalGsmCellId','bandIndicator','bcc','bcchFrequency','cellIdentity','individualOffset','lac','maxTxPowerUl','ncc','qRxLevMin','ExtCELL-RNC','RNC Location','RNC Name','RNC ID'])
        # ******************************************** GsmRelation *********************************************#
        finalTempGsmrelation_df=pd.DataFrame(columns=['MO','GsmRelationId','mobilityRelationType','qOffset1sn','selectionPriority','RNC Location','RNC Name','RNC ID'])
        # ********************************************** Hsdsch ************************************************#
        finalHsdsch_df=pd.DataFrame(columns=['Cell','codeThresholdPdu656','deltaAck1','deltaAck2','deltaCqi1','deltaCqi2','deltaNack1','deltaNack2','numHsPdschCodes','numHsScchCodes','RNC Location','RNC Name','RNC ID'])
        # ********************************************** Rach **************************************************#
        finalRach_df=pd.DataFrame(columns=['Cell','maxPreambleCycle','powerOffsetP0','powerOffsetPpm','preambleRetransMax','constantValueCprach','RNC Location','RNC Name','RNC ID'])
        # ********************************************* UtranCell **********************************************#
        finalUtranCell_df=pd.DataFrame(columns=['CellName','UtranCellId','Site Type','antennaPosition_latitudeSign','antennaPosition_latitude','antennaPosition_longitude','aseDlAdm','aseUlAdm','cId','eulServingCellUsersAdm','fachMeasOccaCycLenCoeff','hsdpaUsersAdm','hsdschInactivityTimer','hsdschInactivityTimerCpc','localCellId','maxTxPowerUl','maximumTransmissionPower','primaryCpichPower','primarySchPower','primaryScramblingCode','pwrAdm','pwrOffset','qRxLevMin','sHcsRat','LAC','SAC','RAC','sf16AdmUl','sf8AdmUl','sib1PlmnScopeValueTag','tCell','uarfcnDl','uarfcnUl','usedFreqThresh2dEcno','usedFreqThresh2dRscp','ctchOccasionPeriod','sIntraSearch','sf4AdmUl','sf8Adm','secondarySchPower','hotype','interPwrMax','InterRate','maxPwrMax','minPwrRl','sf16Adm','sf16gAdm','sf32Adm','sf8gAdmUl','eulServingCellUsersAdmTti2','eulNonServingCellUsersAdm','iFCong','individualOffset','qQualMin','qualMeasQuantity','rlFailureT','treSelection','sRatsearch','standAloneSrbSelector','sInterSearch','nOutSyncInd','dlCodeAdm','pathlossThreshold','hsIflsSpeechMultiRabTrigg','hsIflsThreshUsers','hsIflsMarginUsers','hsIflsPowerLoadThresh','dchIflsThreshPower','dchIflsMarginPower','dchIflsThreshCode','dchIflsMarginCode','loadSharingMargin','hsIflsHighLoadThresh','hsIflsTrigger.fromFach','hsIflsTrigger.fromUra','loadBasedHoSupport','loadBasedHoType','loadSharingGsmFraction','loadSharingGsmThreshold','directedRetryTarget','qHyst2','interFreqFddMeasIndicator','absPrioCellRes.cellReselectionPriority','absPrioCellRes.sPrioritySearch1','absPrioCellRes.sPrioritySearch2','absPrioCellRes.threshServingLow','releaseRedirect','releaseRedirectEutraTriggers.csFallbackCsRelease','releaseRedirectEutraTriggers.csFallbackDchToFach','releaseRedirectEutraTriggers.dchToFach','releaseRedirectEutraTriggers.fachToUra','releaseRedirectEutraTriggers.fastDormancy','releaseRedirectEutraTriggers.normalRelease','dmcrEnabled','minimumRate','minPwrMax','maxRate','uraRef','sf64AdmUl','sf128Adm','RNC Location','RNC Name','RNC ID'])
        # ******************************************* UtranRelation ********************************************#
        finalUtranRelation_df=pd.DataFrame(columns=['Source','UtranRelationId','mobilityRelationType','qOffset1sn','qOffset2sn','selectionPriority','loadSharingCandidate','RNC Location','Source RNC Name','RNC ID','Target RNC Name','Relation Type'])           
        # # ****************************************** ExternalUtranCell *****************************************#
        finalExternalUtranCell_df=pd.DataFrame(columns=['ExternalUtranCellId','cId','uarfcnDl','uarfcnUl','individualOffset','lac','rac','maxTxPowerUl','primaryCpichPower','primaryScramblingCode','qQualMin','qRxLevMin','External RNC','ExtCell-RNC','RNC Location','RNC Name','RNC ID'])
        # ****************************************** CoverageRelation ******************************************#
        finalCoveragerelation_df=pd.DataFrame(columns=['UtranCell','CoverageRelation','coverageIndicator','hsPathlossThreshold','relationCapability.dchLoadSharing','relationCapability.hsCellSelection','relationCapability.hsLoadSharing','RNC Location','RNC Name','RNC ID'])
        # ***************************************** EutranFreqRelation *****************************************#
        finalEutranFreqrelation_df=pd.DataFrame(columns=['UtranCell','EutranFreqRelationId','qRxLevMin','cellReselectionPriority','threshHigh','threshLow','redirectionOrder','RNC Location','RNC Name','RNC ID'])
        # ********************************************** IubLink ***********************************************#
        finalIubLink_df=pd.DataFrame(columns=['IubLinkId','dlHwAdm','ulHwAdm','RNC Location','RNC Name','RNC ID'])
        # ************************************************ BSC *************************************************#
        finalBSC_df=pd.DataFrame(columns=['SUPCOEXUMTS','COEXUMTS','COEXUMTSLSH','FASTRET3GNC2','SBHOACTIVE','COEXUMTSTINT'])
        # ********************************************** GSM_Cell **********************************************#
        finalGSM_Cell_df=pd.DataFrame(columns=['GSM_Cell','BSC Name','FDDQMIN','FDDQMINOFF','FDDQOFF','FDDRSCPMIN','QSI','NCPROF','MRSL','ISHOLEV','FDDREPTHR2','FDDMRR','QSC','QSCI','MAXISHO','SPRIO'])
        # ********************************************** Relation **********************************************#
        finalRelation_df=pd.DataFrame(columns=['GSM_Cell','UMTS_Cell','UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)','FDDARFCN','SCRCODE','UTRANID (MCC-MNC-LAC-CI-RNC)','LAC','CI','RNC ID','BSC Name','Comment'])
        # ******************************************************************************************************#
        # ******************************************************************************************************#
        with pd.ExcelWriter(umtsCddAddress,engine='xlsxwriter') as writer:
            finalCarrier_df.to_excel(writer,sheet_name='Carrier',index=False) 
            finalIubDataStreams_df.to_excel(writer,sheet_name='IubDataStreams',index=False) 
            finalNodeBFunction_df.to_excel(writer,sheet_name='NodeBFunction',index=False) 
            finalrbsLocalCell_df.to_excel(writer,sheet_name='RbsLocalCell',index=False) 
            finalTpaDevice_df.to_excel(writer,sheet_name='TpaDevice',index=False) 
            finalTxDeviceGroup_df.to_excel(writer,sheet_name='TxDeviceGroup',index=False) 
            finalSector_df.to_excel(writer,sheet_name='Sector',index=False) 
            finalEul_df.to_excel(writer,sheet_name='Eul',index=False)
            finalExternalGsmCell_df.to_excel(writer,sheet_name='ExternalGsmCell',index=False)
            finalTempGsmrelation_df.to_excel(writer,sheet_name='GsmRelation',index=False)
            finalHsdsch_df.to_excel(writer,sheet_name='Hsdsch',index=False)
            finalRach_df.to_excel(writer,sheet_name='Rach',index=False)
            finalUtranCell_df.to_excel(writer,sheet_name='UtranCell',index=False)
            finalUtranRelation_df.to_excel(writer,sheet_name='UtranRelation',index=False)
            finalExternalUtranCell_df.to_excel(writer,sheet_name='ExternalUtranCell',index=False)
            finalCoveragerelation_df.to_excel(writer,sheet_name='CoverageRelation',index=False)
            finalEutranFreqrelation_df.to_excel(writer,sheet_name='EutranFreqRelation',index=False)
            finalIubLink_df.to_excel(writer,sheet_name='IubLink',index=False)
            finalBSC_df.to_excel(writer,sheet_name='BSC',index=False)
            finalGSM_Cell_df.to_excel(writer,sheet_name='GSM_Cell',index=False)
            finalRelation_df.to_excel(writer,sheet_name='Relation',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def ericssonLteCDDEmpty(siteName:str,lteCddAddress:str):
    try:
        # ******************************************* EUtranCellFDD ********************************************#
        finalEutranCellFDD_df=pd.DataFrame(columns=['eNodeB','MO','EUtranCellFDDId','earfcnDl','earfcnUl','dlChannelBandwidth','ulChannelBandwidth','cellRange','cellId','physicalLayerCellIdGroup','physicalLayerSubCellId','rachRootSequence','tac','Subframe assignment','Special subframe patterns','Cell FDD TDD indication','partOfSectorPower','latitudeDir','latitude','longitude','qRxLevMin','qRxLevMinOffset','qQualMin','qQualMinOffset','covTriggerdBlindHoAllowed','drxActive','systemInformationBlock3.sIntraSearch','systemInformationBlock3.sNonIntraSearch','mappingInfo.mappingInfoSIB3','mappingInfo.mappingInfoSIB4','mappingInfo.mappingInfoSIB5','mappingInfo.mappingInfoSIB6','mappingInfo.mappingInfoSIB7','mappingInfo.mappingInfoSIB10','mappingInfo.mappingInfoSIB12','systemInformationBlock6.tReselectionUtra','systemInformationBlock7.tReselectionGeran','threshServingLow'])
        # ************************************* ReportConfigEUtraBestCell **************************************#
        finalReportConfigEUtraBestCell_df=pd.DataFrame(columns=['eNodeB','MO','ReportConfigEUtraBestCellId','a3offset','hysteresisA3','timeToTriggerA3','triggerQuantityA3'])
        # ******************************************* UeMeasControl ********************************************#
        finalUeMeasControl_df=pd.DataFrame(columns=['eNodeB','MO','UeMeasControlId','sMeasure','filterCoefficientEUtraRsrp','filterCoefficientEUtraRsrq','ueMeasurementsActive','maxMeasGeran','maxMeasUtraFdd','measQuantityUtraFDD','maxUtranCellsToMeasure','a5B2MobilityTimer','csfbHoTargetSearchTimer','searchEffortTime','maxMeasInterFreqEUtra','maxMeasEUtraOther','ueMeasurementsActiveIF','ueMeasurementsActiveUTRAN','ueMeasurementsActiveGERAN'])
        # ******************************************* ENodeBFunction ********************************************#
        finalENodeBFunction_df=pd.DataFrame(columns=['MO','ENodeBFunctionId','eNBId','eNodeBPlmnId.mcc','eNodeBPlmnId.mnc','alarmSuppressed','ulSchedulerDynamicBWAllocationEnabled','rrcConnReestActive'])
        # ****************************************** SectorCarrier *********************************************#
        finalSectorCarrier_df=pd.DataFrame(columns=['MO','Site Type','SectorCarrierId','partOfSectorPower','maximumTransmissionPower','prsEnabled','noOfRxAntennas','noOfTxAntennas'])
        # ************************************* SectorEquipmentFunction ****************************************#
        finalSectorEquipmentFunction_df=pd.DataFrame(columns=['MO','SectorEquipmentFunctionId','configuredOutputPower'])
        # **************************************** DualAntDlPerfPkg ********************************************#
        finalDualAntDlPerfPkg_df=pd.DataFrame(columns=['MO','featureStateDualAntDlPerfPkg'])
        # ***************************************** WcdmaHandover **********************************************#
        finalWcdmaHandover_df=pd.DataFrame(columns=['MO','WcdmaHandoverId','featureStateWcdmaHandover'])
        # ************************************ WcdmaSessionContinuity ******************************************#
        finalWcdmaSessionContinuity_df=pd.DataFrame(columns=['MO','WcdmaSessionContinuityId','featureStateWcdmaSessionContinuity'])
        # ************************************ GsmSessionContinuity ******************************************#
        finalGsmSessionContinuity_df=pd.DataFrame(columns=['MO','GsmSessionContinuityId','featureStateGsmSessionContinuity'])
        # *********************************** DynamicQoSModification *****************************************#
        finalDynamicQoSModification_df=pd.DataFrame(columns=['MO','DynamicQoSModificationId','featureStateDynamicQoSModification'])
        # **************************************** EUtranFrequency *********************************************#
        finalEutranFrequency_df=pd.DataFrame(columns=['MO','EUtranFrequencyId','arfcnValueEUtranDl'])
        # ***************************************** EUtranFreqRelation *****************************************#
        finalEUtranFreqRelation_df=pd.DataFrame(columns=['eNodeB','MO','EUtranFreqRelationId','qRxLevMin','qQualMin','pMax','tReselectionEutra','tReselectionEutraSfHigh','tReselectionEutraSfMedium','cellReselectionPriority','connectedModeMobilityPrio','allowedMeasBandwidth','threshXHigh','threshXLow','qOffsetFreq','mobilityAction','interFreqMeasType','lbBnrPolicy','anrMeasOn','lbActivationThreshold'])
        # ************************************** EUtranCellRelation ********************************************#          
        finalEutranCellRelation_df=pd.DataFrame(columns=['Source_eNodeB','Source','EUtranCellRelationId','cellIndividualOffsetEUtran','isHoAllowed','qOffsetCellEUtran','isRemoveAllowed','includeInSystemInformation','coverageIndicator','loadBalancing','sCellCandidate','lbBnrAllowed'])
        # **************************************** UtranFrequency **********************************************#
        finalUtranFrequency_df=pd.DataFrame(columns=['eNodeB','MO','UtranFrequencyId','arfcnValueUtranDl'])
        # *************************************** UtranFreqRelation ********************************************#
        finalUtranFreqRelation_df=pd.DataFrame(columns=['Source_eNodeB','MO','UtranFreqRelationId','anrMeasOn','cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC','mobilityAction','mobilityActionCsfb','pMaxUtra','maxNrUtranCellRelations','qOffsetFreq','qQualMin','qRxLevMin'])
        # *************************************** GeranFreqGroup ********************************************#
        finalGeranFreqGroup_df=pd.DataFrame(columns=['MO','GeranFreqGroupId','frequencyGroupId'])
        # ***************************************** GeranFrequency *********************************************#
        finalGeranFrequency_df=pd.DataFrame(columns=['eNodeB','MO','GeranFrequencyId','bandIndicator','arfcnValueGeranDl'])
        # *************************************** GeranFreqGroupRelation ********************************************#
        finalGeranFreqGroupRelation_df=pd.DataFrame(columns=['eNodeB','MO','GeranFreqGroupRelationId','anrMeasOn','cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC','qRxLevMin','pMaxGeran','nccPermitted','qOffsetFreq','mobilityAction','mobilityActionCsfb'])
        # **************************************** ALL ANR BASELINE ********************************************#
        allAnrBaselineMoClassList=['AnrFunctionEUtran','AnrFunctionEUtran','AnrFunction','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran']
        allAnrBaselineParameterList=['cellAddRsrqThresholdEutran','hoAllowedEutranPolicy','removeNcellTime','removeNenbTime','removeNrelTime','anrUesEUtraIntraFMax','anrUesEUtraIntraFMin','anrUesEUtraIntraFDecr','anrUesEUtraIntraFIncrHo','anrUesEUtraIntraFIncrAnr','prioTime','prioHoSuccRate','prioHoRate','maxNoPciReportsInact','maxTimeEventBasedPciConf','maxNoPciReportsEvent','nrHoNeededToAddCellRelation','anrUesThreshInterFMax','anrUesThreshInterFMin','anrUesThreshInterFDecr','anrUesThreshInterFIncrHo','anrUesThreshInterFIncrAnr','anrInterFreqState','anrIntraFreqState','anrUesEUtraIntraFDecr','cellAddRsrpThresholdEutran','anrUesEUtraIntraFIncrHo','cellAddRsrqThresholdEutran','anrUesEUtraIntraFMin','anrUesEUtraIntraFMax','hoAllowedEutranPolicy','anrUesEUtraIntraFIncrAnr','lbCellOffloadCapacityPolicy','anrStateUtran','anrUtranMeasReportMax','anrUtranMeasReportMin','anrUtranMeasReportDecr','anrUtranMeasReportIncr','hoAllowedUtranPolicy','anrUtranMeasReportAcIncr','anrUtranAcMeasOn','rimIntegrationEnabled','cellAddRscpThresholdUtranDelta','cellAddEcNoThresholdUtranDelta','srvccPolicy','anrStateGsm','anrGeranMeasReportMax','anrGeranMeasReportMin','anrGeranMeasReportDecr','anrGeranMeasReportIncr','rimIntegrationEnabled','anrGeranMeasReportRacIncr','anrGeranRacMeasOn']
        allAnrBaselineProposedValueList=[-1920,'true',30,7,30,20,1,10,100,20,100,100,100,30,30,15,0,20,1,10,100,20,'1 (ACTIVATED)','1 (ACTIVATED)',10,-1160,100,-1920,1,20,'true',20,1000,'0 (DEACTIVATED)',100,5,1,10,'true',20,'true','true',-1,-10,'1 (CS_ONLY_SUPPORTED)','0 (DEACTIVATED)',100,5,1,10,'true',20,'true']
        allAnrBaseline_df=pd.DataFrame([allAnrBaselineMoClassList,allAnrBaselineParameterList,allAnrBaselineProposedValueList])
        finalAllAnrBaseline_df=allAnrBaseline_df.transpose()
        finalAllAnrBaseline_df.columns=['MO Class','Parameter','Proposed Value']
        # ********************************** ReportConfigEUtraBadCovPrim ***************************************#
        finalReportConfigEUtraBadCovPrim_df=pd.DataFrame(columns=['MO','a2ThresholdRsrpPrim','a2ThresholdRsrqSec','triggerQuantityA2Prim','triggerQuantityA2Sec','hysteresisA2Prim','hysteresisA2Sec','timeToTriggerA2Prim','timeToTriggerA2Sec','filterCoefficientEUtraRsrp','sMeasure'])
        # ************************************** ReportConfigA1Prim ********************************************#
        finalReportConfigA1Prim_df=pd.DataFrame(columns=['MO','a1ThresholdRsrpPrim','a1ThresholdRsrqPrim','hysteresisA1Prim','timeToTriggerA1Prim'])
        # *************************************** ReportConfigA1Sec ********************************************#
        finalReportConfigA1Sec_df=pd.DataFrame(columns=['MO','a1ThresholdRsrpSec','a1ThresholdRsrqSec','hysteresisA1Sec','timeToTriggerA1Sec'])
        # ********************************** ReportConfigEUtraIFBestCell ***************************************#
        finalReportConfigEUtraIFBestCell_df=pd.DataFrame(columns=['MO','a3offset','hysteresisA3','timeToTriggerA3','triggerQuantityA3'])
        # **************************************** ReportConfigA5 **********************************************#
        finalReportConfigA5_df=pd.DataFrame(columns=['MO','a5Threshold1Rsrp','a5Threshold2Rsrp','hysteresisA5','timeToTriggerA5','triggerQuantityA5'])
        # ************************************** ReportConfigB2Utra ********************************************#
        finalReportConfigB2Utra_df=pd.DataFrame(columns=['MO','b2Threshold1Rsrp','b2Threshold1Rsrq','b2Threshold2EcNoUtra','b2Threshold2RscpUtra'])
        # ************************************** ReportConfigB2Geran ********************************************#
        finalReportConfigB2Geran_df=pd.DataFrame(columns=['MO','b2Threshold1Rsrp','b2Threshold1Rsrq','b2Threshold2Geran'])
        # **************************************** Feature Baseline ********************************************#
        featureBaselineMoClassList=['CsfbToGeranUtran','Drx','IntraLTEHODataFwd','IntraLTEHODataFwd','MultiErabsPerUser','PmInitiatedUeMeasurements','InterFrequencyLTEHandover','CsfbToGeranUtran','MaximumCellRange','UlFss','WcdmaSessionContinuity','GsmSessionContinuity','EnhCellIdInTraces','QosAwareScheduler','Aisgv2FwDownload','TmaSupport','DlFss','Irc','AdvCellSup','Anr','PmInitiatedUeMeasurements','IntraLTEHODataFwd','DualAntDlPerfPkg','InterFrequencySessionContinuity','RetSupport','VswrSupervision','Drx','MultiErabsPerUser','Pfs','RetCascading','CsfbForLimitedDualRadioUE','RetConfigurationMgt','EventStreaming','Ailg','PtpFreq','PtpTime','DynamicQoSModification','DualAntDlPerfPkg','WcdmaHandover','WcdmaHandover','InterFrequencySessionContinuity','InterFrequencySessionContinuity','WcdmaSessionContinuity','WcdmaSessionContinuity','GsmSessionContinuity','GsmSessionContinuity','DynamicQoSModification','DynamicQoSModification']
        featureBaselineParameterList=['featureStateCsfbToGeranUtran','featureStateDrx','featureStateIntraLTEHODataFwd','featureStateIntraLTEHODataFwd','featureStateMultiErabsPerUser','featureStatePmInitiatedUeMeasurements','featureStateInterFrequencyLTEHandover','featureStateCsfbToGeranUtran','featureStateMaximumCellRange','featureStateUlFss','featureStateWcdmaSessionContinuity','featureStateGsmSessionContinuity','featureStateEnhCellIdInTraces','featureStateQosAwareScheduler','featureStateAisgv2FwDownload','featureStateTmaSupport','featureStateDlFss','featureStateIrc','featureStateAdvCellSup','featureStateAnr','featureStatePmInitiatedUeMeasurements','featureStateIntraLTEHODataFwd','featureStateDualAntDlPerfPkg','featureStateInterFrequencySessionContinuity','featureStateRetSupport','featureStateVswrSupervision','featureStateDrx','featureStateMultiErabsPerUser','featureStatePfs','featureStateRetCascading','featureStateCsfbForLimitedDualRadioUE','featureStateRetConfigurationMgt','featureStateEventStreaming','featureStateAilg','featureStatePtpFreq','featureStatePtpTime','featureStateDynamicQoSModification','featureStateDualAntDlPerfPkg','WcdmaHandoverId','featureStateWcdmaHandover','InterFrequencySessionContinuityId','featureStateInterFrequencySessionContinuity','WcdmaSessionContinuityId','featureStateWcdmaSessionContinuity','GsmSessionContinuityId','featureStateGsmSessionContinuity','DynamicQoSModificationId','featureStateDynamicQoSModification']
        featureBaselineProposedValueList=['1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)',0,1,0,0,1,1,0,1,0,0,0,0,0,0,1,1,1,0,1,0,1,1,0,0,0,1,1,0,1,0,1,'1 (ACTIVATED)',1,'0 (DEACTIVATED)',1,'1 (ACTIVATED)',1,'1 (ACTIVATED)',1,'1 (ACTIVATED)',1,'1 (ACTIVATED)']
        finalFeatureBaseline_df=pd.DataFrame([featureBaselineMoClassList,featureBaselineParameterList,featureBaselineProposedValueList])
        finalFeatureBaseline_df=finalFeatureBaseline_df.transpose()
        finalFeatureBaseline_df.columns=['MO Class','Parameter','Proposed Value']
        # ******************************************* BSC-AXEPARS **********************************************#
        finalBscAxepars_df=pd.DataFrame(columns=['CRESLTE','FASTRETURNLTE','LTEGSMNACC'])
        # ******************************************* First-RLEFP **********************************************#
        finalFirstRlefp_df=pd.DataFrame(columns=['BSC','Cell','EARFCN','SCRIPT'])
        # ******************************************* Second-RLRLP **********************************************#
        finalSecondRlefp_df=pd.DataFrame(columns=['BSC','Cell','FASTRETLTE','EARFCN','COVERAGEE','1. SCRIPT','2. SCRIPT'])
        # ******************************************* Third-RLRLP **********************************************#
        finalThirdRlefp_df=pd.DataFrame(columns=['BSC','Cell','EARFCN','MINCHBW','SCRIPT'])
        # ******************************************* Fourth-RLRLP **********************************************#
        finalFourthRlefp_df=pd.DataFrame(columns=['BSC','Cell','PRIOCR','FINAL SCRIPT','RATPRIO','MEASTHR','PRIOTHR','HPRIO','TRES','1. SCRIPT','EARFCN','RATPRIO2','HPRIOTHR','LPRIOTHR','QRXLEVMINE','2. SCRIPT'])
        # ******************************************************************************************************#
        # ******************************************************************************************************#
        with pd.ExcelWriter(lteCddAddress,engine='xlsxwriter') as writer:
            finalEutranCellFDD_df.to_excel(writer,sheet_name='EUtranCellFDD',index=False)
            finalReportConfigEUtraBestCell_df.to_excel(writer,sheet_name='ReportConfigEUtraBestCell',index=False)
            finalUeMeasControl_df.to_excel(writer,sheet_name='UeMeasControl',index=False)
            finalENodeBFunction_df.to_excel(writer,sheet_name='ENodeBFunction',index=False)
            finalSectorCarrier_df.to_excel(writer,sheet_name='SectorCarrier',index=False)
            finalSectorEquipmentFunction_df.to_excel(writer,sheet_name='SectorEquipmentFunction',index=False)
            finalDualAntDlPerfPkg_df.to_excel(writer,sheet_name='DualAntDlPerfPkg',index=False)
            finalWcdmaHandover_df.to_excel(writer,sheet_name='WcdmaHandover',index=False)
            finalWcdmaSessionContinuity_df.to_excel(writer,sheet_name='WcdmaSessionContinuity',index=False)
            finalGsmSessionContinuity_df.to_excel(writer,sheet_name='GsmSessionContinuity',index=False)
            finalDynamicQoSModification_df.to_excel(writer,sheet_name='DynamicQoSModification',index=False)
            finalEutranFrequency_df.to_excel(writer,sheet_name='EUtranFrequency',index=False)
            finalEUtranFreqRelation_df.to_excel(writer,sheet_name='EUtranFreqRelation',index=False)
            finalEutranCellRelation_df.to_excel(writer,sheet_name='EUtranCellRelation',index=False)
            finalUtranFrequency_df.to_excel(writer,sheet_name='UtranFrequency',index=False)
            finalUtranFreqRelation_df.to_excel(writer,sheet_name='UtranFreqRelation',index=False)
            finalGeranFreqGroup_df.to_excel(writer,sheet_name='GeranFreqGroup',index=False)
            finalGeranFrequency_df.to_excel(writer,sheet_name='GeranFrequency',index=False)
            finalGeranFreqGroupRelation_df.to_excel(writer,sheet_name='GeranFreqGroupRelation',index=False)
            finalAllAnrBaseline_df.to_excel(writer,sheet_name='ALL ANR BASELINE',index=False)
            finalReportConfigEUtraBadCovPrim_df.to_excel(writer,sheet_name='ReportConfigEUtraBadCovPrim',index=False)
            finalReportConfigA1Prim_df.to_excel(writer,sheet_name='ReportConfigA1Prim',index=False)
            finalReportConfigA1Sec_df.to_excel(writer,sheet_name='ReportConfigA1Sec',index=False)
            finalReportConfigEUtraIFBestCell_df.to_excel(writer,sheet_name='ReportConfigEUtraIFBestCell',index=False)
            finalReportConfigA5_df.to_excel(writer,sheet_name='ReportConfigA5',index=False)
            finalReportConfigB2Utra_df.to_excel(writer,sheet_name='ReportConfigB2Utra',index=False)
            finalReportConfigB2Geran_df.to_excel(writer,sheet_name='ReportConfigB2Geran',index=False)
            finalFeatureBaseline_df.to_excel(writer,sheet_name='Feature Baseline',index=False)
            finalBscAxepars_df.to_excel(writer,sheet_name='BSC-AXEPARS',index=False)
            finalFirstRlefp_df.to_excel(writer,sheet_name='First-RLEFP',index=False)
            finalSecondRlefp_df.to_excel(writer,sheet_name='Second-RLEFP',index=False)
            finalThirdRlefp_df.to_excel(writer,sheet_name='Third-RLEFP',index=False)
            finalFourthRlefp_df.to_excel(writer,sheet_name='Fourth-RLEFP',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def ericssonGsmCGIEmpty(siteName:str,gsmCgiAddress:str):
    try:
        finalGsmCgi_df=pd.DataFrame(columns=['LAC','CID','BSC Name','Home BSC DPC 1','Call source name','LA cell name','Lat.','Long.'])
        finalGsmCgi_df.to_excel(gsmCgiAddress,sheet_name='2G CGI',index=False)
        return('ResponceOK.')
    except:return('ValueError')
def ericssonUmtsCGIEmpty(siteName:str,umtsCgiAddress:str):
    try:
        finalUmtsCgi_df=pd.DataFrame(columns=['RNC_Name','RNC ID','Utran CELL_ID(SAI)','Call Source','UtranCell_NAME','LAC','Lat.','Long.'])
        finalUmtsCgi_df.to_excel(umtsCgiAddress,sheet_name='3G CGI',index=False)
        return('ResponceOK.')
    except:return('ValueError')

def ericssonGsmCDD(siteName:str,gsmCddAddress:str,neighbourDataDict:list,siteDataDict:list,gsmDataDict:list,umtsDataDict:list,lteDataDict:list,umtsFreqDict:list,urfcnDlList:list,urfcnUlList:list,lteFreqDict:list,earfcnDlList:list,earfcnUlList:list):
    try:
        gsmMsg=''
        umtsFreq_df=pd.DataFrame(umtsFreqDict)
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        umtsFreq_df=umtsFreq_df.reindex(columns=['BandKey','UarfcnDl','UarfcnUl'])
        lteFreq_df=pd.DataFrame(lteFreqDict)
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        lteFreq_df=lteFreq_df.reindex(columns=['BandKey','EarfcnDl','EarfcnUl'])
        neighbourData_df=pd.DataFrame(neighbourDataDict)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        neighbourData_df=neighbourData_df.reindex(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
        if ((len(gsmData_df)>0)&(siteName in list(dict.fromkeys(list(gsmData_df['gsmSiteName']))))):
            # ******************************************* Configuration ********************************************#
            finalConfiguration_df=pd.DataFrame(columns=['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH'])
            Configuration_df=gsmData_df.loc[(gsmData_df['gsmSiteName']==siteName),['gsmSiteName','CellName','BCCH900','BCCH1800','MAL900','MAL1800']].copy()
            Configuration_df['Site']=Configuration_df['gsmSiteName']
            Configuration_df.reset_index(inplace=True,drop=True)
            for i in range(0,len(Configuration_df['CellName']),1):
                tempConfiguration_df=pd.DataFrame(columns=['Site','SECTOR','BAND','TRX','TRX Type','MAIO'])
                x=0
                if(Configuration_df.loc[i,'BCCH900']!=''):
                    tempConfiguration_df.loc[len(tempConfiguration_df['Site']),['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH']]=[Configuration_df.loc[i,'Site'],Configuration_df.loc[i,'CellName'],900,x,'BCCH','(--)','YES',4,3]
                    x+=1
                if(Configuration_df.loc[i,'BCCH1800']!=''):
                    tempConfiguration_df.loc[len(tempConfiguration_df['Site']),['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH']]=[Configuration_df.loc[i,'Site'],Configuration_df.loc[i,'CellName'],1800,x,'BCCH','(--)','YES',4,3]
                    x+=1
                y=0
                for item in str(Configuration_df.loc[i,'MAL900']).split('-'):
                    tempConfiguration_df.loc[len(tempConfiguration_df['Site']),['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH']]=[Configuration_df.loc[i,'Site'],Configuration_df.loc[i,'CellName']+'_CHGR_1',900,y+1,'TCH',y,'YES',0,0]
                    y+=1
                y=0
                for item in str(Configuration_df.loc[i,'MAL1800']).split('-'):
                    tempConfiguration_df.loc[len(tempConfiguration_df['Site']),['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH']]=[Configuration_df.loc[i,'Site'],Configuration_df.loc[i,'CellName']+'_CHGR_2',1800,y+1,'TCH',y,'YES',0,0]
                    y+=1
                finalConfiguration_df=pd.concat([finalConfiguration_df,tempConfiguration_df],axis=0)
                finalConfiguration_df.reset_index(inplace=True,drop=True)
            finalConfiguration_df=finalConfiguration_df.sort_values('SECTOR')
            finalConfiguration_df.reset_index(inplace=True,drop=True)
            finalConfiguration_df=finalConfiguration_df.reindex(columns=['Site','SECTOR','BAND','TRX','TRX Type','MAIO','EGPRS','NUMREQEGPRS BPC','No of SDCCH'])
            # **************************************** cell level parameter ****************************************#
            cellLevelParameter_df=pd.DataFrame()
            cellLevelParameter_df=gsmData_df.loc[(gsmData_df['CellName'].str[:-1]==siteName),['CellName','BSIC','LAC','CellID','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800']].copy()
            cellLevelParameter_df.loc[(cellLevelParameter_df['BCCH900']==''),'BCCH900']=-1
            cellLevelParameter_df.loc[(cellLevelParameter_df['BCCH1800']==''),'BCCH1800']=-1
            cellLevelParameter_df.loc[(cellLevelParameter_df['HSN900']==''),'HSN900']=-1
            cellLevelParameter_df.loc[(cellLevelParameter_df['HSN1800']==''),'HSN1800']=-1
            cellLevelParameter_df[['MCC','MNC','CRH','CRO','TO','PT','LAYER','LAYERTHR','LAYERHYS','FPDCH','SPDCH','FLEXHIGHGPRS(Required)','BSPWRB (900)','BSPWRT (900)','BSPWR (900)','BSTXPWR (900)','BSPWRB (1800)','BSPWRT (1800)','BSPWR (1800)','BSTXPWR (1800)','ActiveList MBCCH','IdleList MBCCH','CHAP','MAXTA','TALIM','RLINKUP','RLINKUPAFR','RLINKT','RLINKTAFR','RLINKTAHR','ACCMIN']]=[432,11,6,0,0,0,6,95,3,1,0,0,43,43,43,43,43,43,43,43,'','',10,63,62,28,28,28,28,28,105]
            cellLevelParameter_df.rename(columns={'CellName':'CELL','CellID':'Cell ID','MAL900':'MAL 900','MAL1800':'MAL 1800','HSN900':'HSN (900)','HSN1800':'HSN (1800)'},inplace=True)
            cellLevelParameter_df=cellLevelParameter_df.sort_values('CELL')
            cellLevelParameter_df.reset_index(inplace=True,drop=True)
            cellLevelParameter_df['LAC']=cellLevelParameter_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['Cell ID']=cellLevelParameter_df['Cell ID'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['BSIC']=cellLevelParameter_df['BSIC'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['BCCH900']=cellLevelParameter_df['BCCH900'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['BCCH1800']=cellLevelParameter_df['BCCH1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['HSN (900)']=cellLevelParameter_df['HSN (900)'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['HSN (1800)']=cellLevelParameter_df['HSN (1800)'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['MAL 900']=cellLevelParameter_df['MAL 900'].apply(lambda x:float(x) if isDecimal(x) else x)
            cellLevelParameter_df['MAL 1800']=cellLevelParameter_df['MAL 1800'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalCellLevelParameter_df=cellLevelParameter_df.reindex(columns=['CELL','MCC','MNC','LAC','Cell ID','BSIC','BCCH900','BCCH1800','HSN (900)','HSN (1800)','MAL 900','MAL 1800','CRH','CRO','TO','PT','LAYER','LAYERTHR','LAYERHYS','FPDCH','SPDCH','FLEXHIGHGPRS(Required)','BSPWRB (900)','BSPWRT (900)','BSPWR (900)','BSTXPWR (900)','BSPWRB (1800)','BSPWRT (1800)','BSPWR (1800)','BSTXPWR (1800)','ActiveList MBCCH','IdleList MBCCH','CHAP','MAXTA','TALIM','RLINKUP','RLINKUPAFR','RLINKT','RLINKTAFR','RLINKTAHR','ACCMIN'])
            # ********************************************** Neighbor **********************************************#
            Neighbor_df=neighbourData_df.copy()
            NeighborGsm_df=gsmData_df.copy()
            NeighborGsm_df['BCCH']=NeighborGsm_df['BCCH900']
            NeighborGsm_df.loc[(NeighborGsm_df['BCCH900']==''),'BCCH']=NeighborGsm_df['BCCH1800']
            NeighborGsm_df['NCC']=NeighborGsm_df['BSIC'].apply(int)//10
            NeighborGsm_df['BCC']=NeighborGsm_df['BSIC'].apply(int)%10
            Neighbor_df=Neighbor_df.merge(NeighborGsm_df[['CellName','BSC','LAC','CellID','BCCH','NCC','BCC']].copy(),how='inner',left_on='SourceCellName',right_on='CellName')
            Neighbor_df.rename(columns={'CellID':'CI','CellName':'Cell Name','BSC':'BSC Name'},inplace=True)
            NeighborGsm_df.rename(columns={'CellID':'Target CI','LAC':'Target LAC','NCC':'Target NCC','BCC':'Target BCC','CellName':'Target Cell Name','BSC':'Target BSC Name','BCCH':'Target BCCH'},inplace=True)
            Neighbor_df=Neighbor_df.merge(NeighborGsm_df[['Target Cell Name','Target BSC Name','Target LAC','Target CI','Target BCCH','Target NCC','Target BCC']].copy(),how='inner',left_on='DestinationCellName',right_on='Target Cell Name')
            Neighbor_df[['MCC','MNC','Target MCC','Target MNC','DIR','AWOFFSET','BQOFFSET','HIHYST','LOHYST','CS']]=[432,11,432,11,'SINGLE',5,3,5,3,'No']
            Neighbor_df.loc[(Neighbor_df['BSC Name']==Neighbor_df['Target BSC Name']),'DIR']='MUTUAL'
            Neighbor_df.loc[Neighbor_df['SourceSite']==Neighbor_df['DestinationSite'],'CS']='Yes'
            Neighbor_df=Neighbor_df[((Neighbor_df['BSC Name'].str[-1]=='E')&(Neighbor_df['Cell Name']!=Neighbor_df['Target Cell Name']))].copy()
            Neighbor_df=Neighbor_df.sort_values('Cell Name')
            Neighbor_df=Neighbor_df.drop_duplicates()
            Neighbor_df.reset_index(inplace=True,drop=True)
            Neighbor_df['LAC']=Neighbor_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['CI']=Neighbor_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['BCCH']=Neighbor_df['BCCH'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['CI']=Neighbor_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['Target LAC']=Neighbor_df['Target LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['Target CI']=Neighbor_df['Target CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['Target BCCH']=Neighbor_df['Target BCCH'].apply(lambda x:float(x) if isDecimal(x) else x)
            Neighbor_df['Target CI']=Neighbor_df['Target CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalNeighbor_df=Neighbor_df.reindex(columns=['BSC Name','Cell Name','MCC','MNC','LAC','CI','NCC','BCC','BCCH','Target BSC Name','Target Cell Name','Target MCC','Target MNC','Target LAC','Target CI','Target NCC','Target BCC','Target BCCH','DIR','AWOFFSET','BQOFFSET','HIHYST','LOHYST','CS'])
            # ************************************************ UMFI ************************************************#
            umfi_df=neighbourData_df.loc[neighbourData_df['SourceSite']==siteName,['SourceCellName','DestinationCellName','SourceSite','DestinationSite']].copy()
            umfi_df.reset_index(inplace=True,drop=True)
            umfiSourceCellName=list(dict.fromkeys((list(umfi_df.loc[umfi_df['SourceSite']==siteName,'SourceCellName']))))
            for itemOfUmfiSourceCellName in umfiSourceCellName:umfi_df.loc[len(umfi_df['SourceCellName']),['SourceCellName','DestinationCellName','SourceSite','DestinationSite']]=[itemOfUmfiSourceCellName,itemOfUmfiSourceCellName,siteName,siteName]
            umfi_df=umfi_df.drop_duplicates()
            umfi_df.reset_index(inplace=True,drop=True)
            umfi_df=umfi_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='inner',left_on='SourceSite',right_on='gsmSiteName')
            umfi_df=umfi_df.merge(umtsData_df[['CellName','RNC','PSC','LAC','UarfcnDl','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            umfi_df.rename(columns={'SourceCellName':'GSM_Cell','CellName':'UMTS_Cell','UarfcnDl':'FDDARFCN','PSC':'SCRCODE','CellID':'CI','RNC':'RNC ID','BSC':'BSC Name'},inplace=True)
            if len(umfi_df['UMTS_Cell'])>0:umfi_df['UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)']=umfi_df['FDDARFCN']+'-'+umfi_df['SCRCODE']+'-NODIV'
            else:umfi_df['UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)']=''
            if len(umfi_df['UMTS_Cell'])>0:umfi_df['UTRANID (MCC-MNC-LAC-CI-RNC)']='432-11-'+umfi_df['LAC']+'-'+umfi_df['CI']+'-'+umfi_df['RNC ID']
            else:umfi_df['UTRANID (MCC-MNC-LAC-CI-RNC)']=''
            # umfi_df=umfi_df[((umfi_df['UMTS_Cell'].str[-1]=='1')|((umfi_df['UMTS_Cell'].str[2:4]=='1U')&(umfi_df['UMTS_Cell'].str[-1]=='2')))].copy()
            # umfi_df=umfi_df[((umfi_df['UMTS_Cell'].str[-1]=='1')|((umfi_df['UMTS_Cell'].str[2:4]=='1U')&(umfi_df['UMTS_Cell'].str[-1]=='2')))].copy()
            umfi_df.reset_index(inplace=True,drop=True)
            umfi_df.loc[(((umfi_df['UMTS_Cell'].str[2:4]=='2U')|(umfi_df['UMTS_Cell'].str[2:4]=='5U')|(umfi_df['UMTS_Cell'].str[2:4]=='8U'))&(umfi_df['UMTS_Cell'].str[-1]=='1')),'UMTS_Cell']=umfi_df['UMTS_Cell'].str[:-1]+'4'
            umfi_df.loc[(((umfi_df['UMTS_Cell'].str[2:4]=='2U')|(umfi_df['UMTS_Cell'].str[2:4]=='5U')|(umfi_df['UMTS_Cell'].str[2:4]=='8U'))&(umfi_df['UMTS_Cell'].str[-1]=='2')),'UMTS_Cell']=umfi_df['UMTS_Cell'].str[:-1]+'5'
            umfi_df['UMTS_Cell']='H'+umfi_df['UMTS_Cell'].str[4:]
            umfi_df=umfi_df[umfi_df['GSM_Cell'].str[2:-1]==umfi_df['UMTS_Cell'].str[1:-2]].copy()
            umfi_df=umfi_df.sort_values('GSM_Cell')
            umfi_df=umfi_df.drop_duplicates()
            umfi_df.reset_index(inplace=True,drop=True)
            umfi_df['FDDARFCN']=umfi_df['FDDARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            umfi_df['SCRCODE']=umfi_df['SCRCODE'].apply(lambda x:float(x) if isDecimal(x) else x)
            umfi_df['LAC']=umfi_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            umfi_df['CI']=umfi_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUmfi_df=umfi_df.reindex(columns=['GSM_Cell','UMTS_Cell','UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)','FDDARFCN','SCRCODE','UTRANID (MCC-MNC-LAC-CI-RNC)','LAC','CI','RNC ID','BSC Name'])
            # ********************************************* RLSRC-GSM **********************************************#
            rlsrcGsm_df=gsmData_df.loc[(gsmData_df['gsmSiteName']==siteName),['gsmSiteName','CellName','BSC']].copy()
            rlsrcGsm_df[['RATPRIO','MEASTHR','PRIOTHR','HPRIO','TRES']]=[1,15,0,0,0]
            rlsrcGsm_df.rename(columns={'CellName':'Cell'},inplace=True)
            rlsrcGsm_df=rlsrcGsm_df.sort_values('Cell')
            rlsrcGsm_df=rlsrcGsm_df.drop_duplicates()
            rlsrcGsm_df.reset_index(inplace=True,drop=True)
            finalRlsrcGsm_df=rlsrcGsm_df.reindex(columns=['BSC','Cell','RATPRIO','MEASTHR','PRIOTHR','HPRIO','TRES'])
            # ******************************************** RLSRC-WCDMA *********************************************#
            rlsrcWcdma_df=pd.DataFrame()
            tempRlsrcWcdma_df=gsmData_df.loc[(gsmData_df['gsmSiteName']==siteName),['gsmSiteName','CellName','BSC']].copy()
            for i in range(0,len(umtsFreq_df['BandKey']),1):
                BandKey,UarfcnDl=umtsFreq_df.loc[i,'BandKey'],umtsFreq_df.loc[i,'UarfcnDl']
                tempRlsrcWcdma_df['BandKey']=BandKey
                tempRlsrcWcdma_df['FDDARFCN']=str(UarfcnDl)
                rlsrcWcdma_df=pd.concat([rlsrcWcdma_df,tempRlsrcWcdma_df],axis=0)
                rlsrcWcdma_df.reset_index(inplace=True,drop=True)
            rlsrcWcdma_df.rename(columns={'CellName':'Cell'},inplace=True)
            rlsrcWcdma_df[['HPRIOTHR','LPRIOTHR','QRXLEVMINU','RATPRIO']]=[5,9,2,2]
            rlsrcWcdma_df.loc[rlsrcWcdma_df['BandKey']=='1U','RATPRIO']=3
            finalRlsrcWcdma_df=rlsrcWcdma_df.reindex(columns=['BSC','Cell','FDDARFCN','RATPRIO','HPRIOTHR','LPRIOTHR','QRXLEVMINU'])
            finalRlsrcWcdma_df['FDDARFCN']=finalRlsrcWcdma_df['FDDARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalRlsrcWcdma_df=finalRlsrcWcdma_df.sort_values('Cell')
            finalRlsrcWcdma_df=finalRlsrcWcdma_df.drop_duplicates()
            finalRlsrcWcdma_df.reset_index(inplace=True,drop=True)
            # ********************************************* RLSRC-LTE **********************************************#
            rlsrcLte_df=pd.DataFrame()
            tempRlsrcLte_df=gsmData_df.loc[(gsmData_df['gsmSiteName']==siteName),['gsmSiteName','CellName','BSC']].copy()
            for i in range(0,len(lteFreq_df['BandKey']),1):
                BandKey,EarfcnDl=lteFreq_df.loc[i,'BandKey'],lteFreq_df.loc[i,'EarfcnDl']
                tempRlsrcLte_df['BandKey']=BandKey
                tempRlsrcLte_df['EARFCN']=str(EarfcnDl)
                rlsrcLte_df=pd.concat([rlsrcLte_df,tempRlsrcLte_df],axis=0)
                rlsrcLte_df.reset_index(inplace=True,drop=True)
            rlsrcLte_df[['HPRIOTHR','LPRIOTHR','QRXLEVMINE','FASTRETLTE','COVERAGEE','RATPRIO','MINCHBW']]=[4,10,10,'ACTIVE','GOOD',6,5]
            rlsrcLte_df.loc[((rlsrcLte_df['BandKey']=='2L')|(rlsrcLte_df['BandKey']=='3L')),['RATPRIO','MINCHBW']]=[5,4]
            rlsrcLte_df.rename(columns={'CellName':'Cell','EarfcnDl':'EARFCN'},inplace=True)
            finalRlsrcLte_df=rlsrcLte_df.reindex(columns=['BSC','Cell','EARFCN','RATPRIO','HPRIOTHR','LPRIOTHR','QRXLEVMINE','MINCHBW','FASTRETLTE','COVERAGEE'])
            finalRlsrcLte_df['EARFCN']=finalRlsrcLte_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalRlsrcLte_df=finalRlsrcLte_df.sort_values('Cell')
            finalRlsrcLte_df=finalRlsrcLte_df.drop_duplicates()
            finalRlsrcLte_df.reset_index(inplace=True,drop=True)
            # **************************************** 2G-->3G Parameters ******************************************#
            final2gto3gParameters_df=pd.DataFrame(columns=['COMMAND','PARAMETER','VALUE','Level'])
            # ********************************************** TRM Info **********************************************#
            finalTrmInfo_df=pd.DataFrame(columns=['Site','ID','RBLT_1','RBLT_2','RBLT_3','Comments','F64K'])
            # ********************************** Default Parameters(SWAP SITES) ************************************#
            finalDefaultParameters_df=pd.DataFrame(columns=['COMMAND','PAR','VAL'])
            # ******************************************************************************************************#
            # ******************************************************************************************************#
            with pd.ExcelWriter(gsmCddAddress,engine='xlsxwriter') as writer:
                finalConfiguration_df.to_excel(writer,sheet_name='Configuration',index=False) 
                finalCellLevelParameter_df.to_excel(writer,sheet_name='Cell level parameter',index=False) 
                finalNeighbor_df.to_excel(writer,sheet_name='Neighbor',index=False) 
                finalUmfi_df.to_excel(writer,sheet_name='UMFI',index=False) 
                finalRlsrcGsm_df.to_excel(writer,sheet_name='RLSRC-GSM',index=False) 
                finalRlsrcWcdma_df.to_excel(writer,sheet_name='RLSRC-WCDMA',index=False) 
                finalRlsrcLte_df.to_excel(writer,sheet_name='RLSRC-LTE',index=False) 
                final2gto3gParameters_df.to_excel(writer,sheet_name='2G-->3G Parameters',index=False)
                finalTrmInfo_df.to_excel(writer,sheet_name='TRM Info',index=False)
                finalDefaultParameters_df.to_excel(writer,sheet_name='Default Parameters(SWAP SITES)',index=False)
            gsmMsg='ResponceOK.'
        else:gsmMsg=ericssonGsmCDDEmpty(siteName,gsmCddAddress)
        return(gsmMsg)
    except:return('ValueError')
def ericssonUmtsCDD(siteName:str,umtsCddAddress:str,neighbourDataDict:list,siteDataDict:list,gsmDataDict:list,umtsDataDict:list,lteDataDict:list,umtsFreqDict:list,urfcnDlList:list,urfcnUlList:list,lteFreqDict:list,earfcnDlList:list,earfcnUlList:list):
    try:
        umtsMsg=''
        rncLocation_df=pd.DataFrame({'RNC':['R021E','R022E','R023E','R024E','R025E','R031E','R033E','R041E','R042E','R043E','R051E','R052E','R061E','R062E','R063E','R071E','R072E','R081E','R044H','R045H','R054H','R055H','R064H','R065H','R032N'],'RNC Location':['Rahahan','Rahahan','Rahahan','Rahahan','Rahahan','Beheshti','Beheshti','Kazemiyan','Kazemiyan','Kazemiyan','Babaei','Babaei','Dastgheib','Dastgheib','Dastgheib','Tohid','Tohid','Dehvin','Kazemiyan','Kazemiyan','Babaei','Babaei','Dastgheib','Dastgheib','Metro Tehran(Beheshti)']}) 
        umtsFreq_df=pd.DataFrame(umtsFreqDict)
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        umtsFreq_df=umtsFreq_df.reindex(columns=['BandKey','UarfcnDl','UarfcnUl'])
        lteFreq_df=pd.DataFrame(lteFreqDict)
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        lteFreq_df=lteFreq_df.reindex(columns=['BandKey','EarfcnDl','EarfcnUl'])
        neighbourData_df=pd.DataFrame(neighbourDataDict)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        neighbourData_df=neighbourData_df.reindex(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','Azimuth','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
        if ((len(umtsData_df)>0)&(siteName in list(dict.fromkeys(list(umtsData_df['umtsSiteName']))))):
            # ********************************************** Carrier ***********************************************#
            carrier_df=umtsData_df[(umtsData_df['umtsSiteName']==siteName)].copy()
            carrier_df.reset_index(inplace=True,drop=True)
            carrier_df['NodeB']=carrier_df['CellName'].str[:-2] 
            carrier_df[['hsPowerMargin','hsScchMaxCodePower','queueSelectAlgorithm','dlBandwidth','ulBandwidth']]=[0,-20,'1 (PROPORTIONAL_FAIR_MEDIUM)','For U900 sector carrier-->50,For U2100 sector carrier-->42','For U900 sector carrier-->50,For U2100 sector carrier-->42']
            finalCarrier_df=carrier_df.reindex(columns=['NodeB','hsPowerMargin','hsScchMaxCodePower','queueSelectAlgorithm','dlBandwidth','ulBandwidth'])
            finalCarrier_df=finalCarrier_df.sort_values('NodeB')
            finalCarrier_df=finalCarrier_df.drop_duplicates()
            finalCarrier_df.reset_index(inplace=True,drop=True)
            # ****************************************** IubDataStreams ********************************************#
            iubDataStreams_df=finalCarrier_df[['NodeB']].copy()
            iubDataStreams_df['maxHsRate']=1000            
            finalIubDataStreams_df=iubDataStreams_df.reindex(columns=['NodeB','maxHsRate'])
            finalIubDataStreams_df=finalIubDataStreams_df.sort_values('NodeB')
            finalIubDataStreams_df=finalIubDataStreams_df.drop_duplicates()
            finalIubDataStreams_df.reset_index(inplace=True,drop=True)
            # ******************************************* NodeBFunction ********************************************#
            nodeBFunction_df=finalCarrier_df[['NodeB']].copy()
            nodeBFunction_df[['eulMaxAllowedSchRate','eulNonServHwRate','eulTargetRate','featureState16Qam','featureState64Qam','featureStateEul2msTti','featureStateGrake','featureStateHsdpaFlexibleScheduler','featureStateStandardizedRet','featureStateInterferenceSuppression','featureStateUlFcc','featureStateCeExtForEul','featureStatePerHarqProcessGrant','featureStateCeCapEul','featureStateEulForLargeRbsConfig','featureStateMixedMode','licenseStateConfigurableCarrierBandwidth','featureStateHsdpaMcInterDuSched']]=[5120,128,128,'1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','0 (DEACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','For U900&4th sector (2nd carrier site)-->1 (ACTIVATED),For U2100-->0 (DEACTIVATED)','For U900 site-->1 (ACTIVATED),For only U2100-->0 (DEACTIVATED)','For U900 site-->1 (ENABLED),For only U2100-->0 (DISABLED)','For U900 site-->1 (ACTIVATED),For only U2100-->0 (DEACTIVATED)']
            finalNodeBFunction_df=nodeBFunction_df.reindex(columns=['NodeB','eulMaxAllowedSchRate','eulNonServHwRate','eulTargetRate','featureState16Qam','featureState64Qam','featureStateEul2msTti','featureStateGrake','featureStateHsdpaFlexibleScheduler','featureStateStandardizedRet','featureStateInterferenceSuppression','featureStateUlFcc','featureStateCeExtForEul','featureStatePerHarqProcessGrant','featureStateCeCapEul','featureStateEulForLargeRbsConfig','featureStateMixedMode','licenseStateConfigurableCarrierBandwidth','featureStateHsdpaMcInterDuSched'])
            finalNodeBFunction_df=finalNodeBFunction_df.sort_values('NodeB')
            finalNodeBFunction_df=finalNodeBFunction_df.drop_duplicates()
            finalNodeBFunction_df.reset_index(inplace=True,drop=True)
            # ******************************************** rbsLocalCell ********************************************#
            rbsLocalCell_df=finalCarrier_df[['NodeB']].copy()
            rbsLocalCell_df[['cqiAdjustmentOn','eulMaxOwnUuLoad','eulNoERgchGroups','eulSlidingWindowTime','featureStateEnhancedLayer2','featureStateHsdpaDynamicCodeAllocation','maxEAgchPowerDl','maxNumEulUsers','maxNumHsPdschCodes','maxNumHsdpaUsers','maxUserEHichERgchPowerDl','maxUserEHichPowerDlTti2','maxEAgchPowerDlTti2','featureStateHsdpaMc','featureStateHsdpaMcInactCtrl','featureStateEulTdScheduling','featureStateMimo','hsCodeResourceId','featureStateHsdpaDbMc']]=['TRUE',100,8,72000,'1 (ACTIVATED)','1 (ACTIVATED)',-140,96,15,128,-140,-80,-80,'1 (ACTIVATED)','1 (ACTIVATED)','0 (DEACTIVATED)','0 (DEACTIVATED)',1,'For U900 site-->1 (ACTIVATED),For only U2100-->0 (DEACTIVATED)']
            finalrbsLocalCell_df=rbsLocalCell_df.reindex(columns=['NodeB','cqiAdjustmentOn','eulMaxOwnUuLoad','eulNoERgchGroups','eulSlidingWindowTime','featureStateEnhancedLayer2','featureStateHsdpaDynamicCodeAllocation','maxEAgchPowerDl','maxNumEulUsers','maxNumHsPdschCodes','maxNumHsdpaUsers','maxUserEHichERgchPowerDl','maxUserEHichPowerDlTti2','maxEAgchPowerDlTti2','featureStateHsdpaMc','featureStateHsdpaMcInactCtrl','featureStateEulTdScheduling','featureStateMimo','hsCodeResourceId','featureStateHsdpaDbMc'])
            finalrbsLocalCell_df=finalrbsLocalCell_df.sort_values('NodeB')
            finalrbsLocalCell_df=finalrbsLocalCell_df.drop_duplicates()
            finalrbsLocalCell_df.reset_index(inplace=True,drop=True)
            # ********************************************* TpaDevice **********************************************#
            tpaDevice_df=finalCarrier_df[['NodeB']].copy() 
            tpaDevice_df['maxTotalOutputPower']='If RRUS=RRUS01 80 else RRUS12 40'
            finalTpaDevice_df=tpaDevice_df.reindex(columns=['NodeB','maxTotalOutputPower'])
            finalTpaDevice_df=finalTpaDevice_df.sort_values('NodeB')
            finalTpaDevice_df=finalTpaDevice_df.drop_duplicates()
            finalTpaDevice_df.reset_index(inplace=True,drop=True)
            # ******************************************** TxDeviceGroup *******************************************#
            tpaDevice_df=finalCarrier_df[['NodeB']].copy() 
            tpaDevice_df[['numEulResources','numHsCodeResources']]=[1,3]
            finalTxDeviceGroup_df=tpaDevice_df.reindex(columns=['NodeB','numEulResources','numHsCodeResources'])
            finalTxDeviceGroup_df=finalTxDeviceGroup_df.sort_values('NodeB')
            finalTxDeviceGroup_df=finalTxDeviceGroup_df.drop_duplicates()
            finalTxDeviceGroup_df.reset_index(inplace=True,drop=True)
            # *********************************************** Sector ***********************************************#
            sector_df=umtsData_df[(umtsData_df['umtsSiteName']==siteName)].copy()
            sector_df.reset_index(inplace=True,drop=True)
            sector_df['NodeB']=sector_df['CellName'].str[:-2]
            sector_df['SectorId']=sector_df['CellName'].str[-2]   
            sector_df=sector_df.merge(siteData_df[['Site','Longitude','Latitude']].copy(),how='inner',left_on='umtsSiteName',right_on='Site')
            sector_df.loc[sector_df['SectorId']=='A','SectorId']=1
            sector_df.loc[sector_df['SectorId']=='B','SectorId']=2
            sector_df.loc[sector_df['SectorId']=='C','SectorId']=3
            sector_df.loc[sector_df['SectorId']=='D','SectorId']=4
            sector_df.loc[sector_df['SectorId']=='E','SectorId']=5
            sector_df.loc[sector_df['SectorId']=='F','SectorId']=6
            sector_df[['geoDatum','latHemisphere']]=['WGS84','0 (NORTH)']
            sector_df.rename(columns={'Azimuth':'beamDirection','Latitude':'latitude','Longitude':'longitude'},inplace=True)
            finalSector_df=sector_df.reindex(columns=['NodeB','SectorId','beamDirection','geoDatum','latHemisphere','latitude','longitude'])
            finalSector_df['longitude']=finalSector_df['longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalSector_df['latitude']=finalSector_df['latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalSector_df['beamDirection']=finalSector_df['beamDirection'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalSector_df['latitude']=math.pow(2,23)*finalSector_df['latitude']/90
            finalSector_df['latitude']=finalSector_df['latitude'].round(decimals=0)
            finalSector_df['longitude']=math.pow(2,24)*finalSector_df['longitude']/360
            finalSector_df['longitude']=finalSector_df['longitude'].round(decimals=0)
            finalSector_df=finalSector_df.drop_duplicates()
            finalSector_df.reset_index(inplace=True,drop=True)
            # # ************************************************* Eul ************************************************#
            eul_df=umtsData_df[(umtsData_df['umtsSiteName']==siteName)].copy()
            eul_df.reset_index(inplace=True,drop=True)
            eul_df[['numEhichErgchCodes','pathlossThresholdEulTti2','threshEulTti2Ecno','eulLoadTriggeredSoftCong','numEagchCodes']]=[3,100,-24,'1 (ON)',2]
            eul_df.loc[eul_df['CellName'].str[2:4]=='1U','pathlossThresholdEulTti2']=120
            eul_df['RNC ID']=eul_df['RNC'].str[1:-1].apply(int)
            eul_df=eul_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            eul_df.rename(columns={'CellName':'Cell Name','RNC':'RNC Name'},inplace=True)
            finalEul_df=eul_df.reindex(columns=['Cell Name','numEhichErgchCodes','pathlossThresholdEulTti2','threshEulTti2Ecno','eulLoadTriggeredSoftCong','numEagchCodes','RNC Location','RNC Name','RNC ID'])
            finalEul_df=finalEul_df.sort_values('Cell Name')
            finalEul_df=finalEul_df.drop_duplicates()
            finalEul_df.reset_index(inplace=True,drop=True)
            # ******************************************* ExternalGsmCell ******************************************#
            externalGsmCell_df=neighbourData_df[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)].copy()
            externalGsmCell_df.reset_index(inplace=True,drop=True)
            externalGsmCell_df['ExternalGsmCellId']=externalGsmCell_df['DestinationCellName']
            externalGsmCell_df=externalGsmCell_df.merge(umtsData_df[['umtsSiteName','RNC']].copy(),how='inner',left_on='SourceSite',right_on='umtsSiteName')
            externalGsmCell_df=externalGsmCell_df.merge(gsmData_df[['gsmSiteName','CellName','BSIC','BCCH900','BCCH1800','LAC','CellID']].copy(),how='inner',left_on='ExternalGsmCellId',right_on='CellName')
            externalGsmCell_df['bcchFrequency']=externalGsmCell_df['BCCH900']
            externalGsmCell_df.loc[(externalGsmCell_df['BCCH900']==''),'bcchFrequency']=externalGsmCell_df['BCCH1800']
            externalGsmCell_df['ncc']=externalGsmCell_df['BSIC'].apply(int)//10
            externalGsmCell_df['bcc']=externalGsmCell_df['BSIC'].apply(int)%10
            externalGsmCell_df[['bandIndicator','individualOffset','maxTxPowerUl','qRxLevMin']]=['0 (DCS1800)',0,100,-101]
            if len(externalGsmCell_df['ExternalGsmCellId'])>0:externalGsmCell_df['ExtCELL-RNC']=externalGsmCell_df['ExternalGsmCellId']+'-'+externalGsmCell_df['RNC']
            externalGsmCell_df['RNC ID']=externalGsmCell_df['RNC'].str[1:-1].apply(int)
            externalGsmCell_df=externalGsmCell_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            externalGsmCell_df=externalGsmCell_df.drop_duplicates()   
            externalGsmCell_df.reset_index(inplace=True,drop=True)
            externalGsmCell_df.rename(columns={'CellID':'cellIdentity','LAC':'lac','RNC':'RNC Name'},inplace=True)
            finalExternalGsmCell_df=externalGsmCell_df.reindex(columns=['ExternalGsmCellId','bandIndicator','bcc','bcchFrequency','cellIdentity','individualOffset','lac','maxTxPowerUl','ncc','qRxLevMin','ExtCELL-RNC','RNC Location','RNC Name','RNC ID'])
            finalExternalGsmCell_df['bcchFrequency']=finalExternalGsmCell_df['bcchFrequency'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalGsmCell_df['cellIdentity']=finalExternalGsmCell_df['cellIdentity'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalGsmCell_df['lac']=finalExternalGsmCell_df['lac'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalGsmCell_df=finalExternalGsmCell_df.sort_values('ExternalGsmCellId')
            finalExternalGsmCell_df=finalExternalGsmCell_df.drop_duplicates()
            finalExternalGsmCell_df.reset_index(inplace=True,drop=True)
            # ******************************************** GsmRelation *********************************************#
            gsmrelation_df=neighbourData_df[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)].copy()
            gsmrelation_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys(list(gsmrelation_df.loc[gsmrelation_df['SourceCellName'].str[:-1]==siteName,'SourceCellName']))):gsmrelation_df.loc[len(gsmrelation_df ['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            gsmrelation_df.reset_index(inplace=True,drop=True)
            tempGsmrelation_df=pd.DataFrame()
            for i in range(0,len(gsmrelation_df['SourceCellName']),1):
                firstTempGsmrelation_df=umtsData_df.loc[((umtsData_df['CellName'].str[:2]+umtsData_df['CellName'].str[4:9])==gsmrelation_df.loc[i,'SourceCellName']),['umtsSiteName','CellName','RNC']].copy()
                firstTempGsmrelation_df['GsmRelationId']=gsmrelation_df.loc[i,'DestinationCellName']
                tempGsmrelation_df=pd.concat([tempGsmrelation_df,firstTempGsmrelation_df],axis=0) 
            if not tempGsmrelation_df.empty:tempGsmrelation_df.reset_index(inplace=True,drop=True)
            else:tempGsmrelation_df=pd.DataFrame(columns=['umtsSiteName', 'CellName', 'RNC', 'GsmRelationId'])
            # print(list(tempGsmrelation_df.columns))
            # print(tempGsmrelation_df)
            tempGsmrelation_df=tempGsmrelation_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            tempGsmrelation_df[['mobilityRelationType','qOffset1sn','selectionPriority']]=['0 (HO_AND_CELL_RESEL)',7,1]
            tempGsmrelation_df.rename(columns={'CellName':'MO','RNC':'RNC Name'},inplace=True)
            tempGsmrelation_df['RNC ID']=tempGsmrelation_df['RNC Name'].str[1:-1].apply(int)
            finalTempGsmrelation_df=tempGsmrelation_df.reindex(columns=['MO','GsmRelationId','mobilityRelationType','qOffset1sn','selectionPriority','RNC Location','RNC Name','RNC ID'])
            finalTempGsmrelation_df=finalTempGsmrelation_df.sort_values('MO')
            finalTempGsmrelation_df=finalTempGsmrelation_df.drop_duplicates()
            finalTempGsmrelation_df.reset_index(inplace=True,drop=True)
            # ********************************************** Hsdsch ************************************************#            
            hsdsch_df=umtsData_df[(umtsData_df['umtsSiteName']==siteName)].copy()
            hsdsch_df.reset_index(inplace=True,drop=True)
            hsdsch_df['RNC ID']=hsdsch_df['RNC'].str[1:-1].apply(int)
            hsdsch_df=hsdsch_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            hsdsch_df.rename(columns={'CellName':'Cell','RNC':'RNC Name'},inplace=True)
            hsdsch_df[['codeThresholdPdu656','deltaAck1','deltaAck2','deltaCqi1','deltaCqi2','deltaNack1','deltaNack2','numHsPdschCodes','numHsScchCodes']]=[0,5,7,4,6,5,7,1,2]
            finalHsdsch_df=hsdsch_df.reindex(columns=['Cell','codeThresholdPdu656','deltaAck1','deltaAck2','deltaCqi1','deltaCqi2','deltaNack1','deltaNack2','numHsPdschCodes','numHsScchCodes','RNC Location','RNC Name','RNC ID'])
            finalHsdsch_df=finalHsdsch_df.sort_values('Cell')
            finalHsdsch_df=finalHsdsch_df.drop_duplicates()
            finalHsdsch_df.reset_index(inplace=True,drop=True)
            # ********************************************** Rach **************************************************#
            rach_df=finalHsdsch_df[['Cell','RNC Location','RNC Name','RNC ID']].copy()
            rach_df[['maxPreambleCycle','powerOffsetP0','powerOffsetPpm','preambleRetransMax','constantValueCprach']]=[3,3,0,15,-27]
            finalRach_df=rach_df.reindex(columns=['Cell','maxPreambleCycle','powerOffsetP0','powerOffsetPpm','preambleRetransMax','constantValueCprach','RNC Location','RNC Name','RNC ID'])
            finalRach_df=finalRach_df.sort_values('Cell')
            finalRach_df=finalRach_df.drop_duplicates()
            finalRach_df.reset_index(inplace=True,drop=True)
            # ********************************************* UtranCell **********************************************#
            utranCell_df=umtsData_df[(umtsData_df['umtsSiteName']==siteName)].copy()
            utranCell_df.reset_index(inplace=True,drop=True)
            utranCell_df['UtranCellId']=utranCell_df['cId']=utranCell_df['SAC']=utranCell_df['localCellId']=utranCell_df['CellID']
            utranCell_df=utranCell_df.merge(siteData_df[['Site','Longitude','Latitude','SiteType']].copy(),how='inner',left_on='umtsSiteName',right_on='Site')
            utranCell_df.reset_index(inplace=True,drop=True)
            utranCell_df['RNC ID']=utranCell_df['RNC'].str[1:-1].apply(int)
            utranCell_df=utranCell_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            utranCell_df.loc[utranCell_df['CellName'].str[2:4]=='1U',['eulServingCellUsersAdmTti2','hotype','absPrioCellRes.cellReselectionPriority']]=[32,3,3]
            utranCell_df.loc[utranCell_df['CellName'].str[2:4]=='2U',['eulServingCellUsersAdmTti2','hotype','absPrioCellRes.cellReselectionPriority']]=[4,1,2] 
            utranCell_df.loc[utranCell_df['CellName'].str[-2]=='A','tCell']=0
            utranCell_df.loc[utranCell_df['CellName'].str[-2]=='B','tCell']=2
            utranCell_df.loc[utranCell_df['CellName'].str[-2]=='C','tCell']=6
            utranCell_df.loc[utranCell_df['CellName'].str[-2]=='D','tCell']=8
            utranCell_df.loc[utranCell_df['CellName'].str[-2]=='E','tCell']=9
            utranCell_df.loc[utranCell_df['CellName'].str[-2]=='F','tCell']=10
            utranCell_df['Longitude']=utranCell_df['Longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            utranCell_df['Latitude']=utranCell_df['Latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            utranCell_df['Latitude']=math.pow(2,23)*utranCell_df['Latitude']/90
            utranCell_df['Latitude']=utranCell_df['Latitude'].round(decimals=0)
            utranCell_df['Longitude']=math.pow(2,24)*utranCell_df['Longitude']/360
            utranCell_df['Longitude']=utranCell_df['Longitude'].round(decimals=0)
            utranCell_df.rename(columns={'Latitude':'antennaPosition_latitude','Longitude':'antennaPosition_longitude','SiteType':'Site Type','RNC':'RNC Name','UarfcnDl':'uarfcnDl','UarfcnUl':'uarfcnUl','PSC':'primaryScramblingCode','URA':'uraRef'},inplace=True)            
            utranCell_df[['antennaPosition_latitudeSign','aseDlAdm','aseUlAdm','eulServingCellUsersAdm','fachMeasOccaCycLenCoeff','hsdpaUsersAdm','hsdschInactivityTimer','hsdschInactivityTimerCpc','maxTxPowerUl','maximumTransmissionPower','primaryCpichPower','primarySchPower','pwrAdm','pwrOffset','qRxLevMin','sHcsRat','RAC','sf16AdmUl','sf8AdmUl','sib1PlmnScopeValueTag','usedFreqThresh2dEcno','usedFreqThresh2dRscp','ctchOccasionPeriod','sIntraSearch','sf4AdmUl','sf8Adm','secondarySchPower','interPwrMax','InterRate','maxPwrMax','minPwrRl','sf16Adm','sf16gAdm','sf32Adm','sf8gAdmUl','eulNonServingCellUsersAdm','iFCong','individualOffset','qQualMin','qualMeasQuantity','rlFailureT','treSelection','sRatsearch','standAloneSrbSelector','sInterSearch','nOutSyncInd','dlCodeAdm','pathlossThreshold','hsIflsSpeechMultiRabTrigg','hsIflsThreshUsers','hsIflsMarginUsers','hsIflsPowerLoadThresh','dchIflsThreshPower','dchIflsMarginPower','dchIflsThreshCode','dchIflsMarginCode','loadSharingMargin','hsIflsHighLoadThresh','hsIflsTrigger.fromFach','hsIflsTrigger.fromUra','loadBasedHoSupport','loadBasedHoType','loadSharingGsmFraction','loadSharingGsmThreshold','directedRetryTarget','qHyst2','interFreqFddMeasIndicator','absPrioCellRes.sPrioritySearch1','absPrioCellRes.sPrioritySearch2','absPrioCellRes.threshServingLow','releaseRedirect','releaseRedirectEutraTriggers.csFallbackCsRelease','releaseRedirectEutraTriggers.csFallbackDchToFach','releaseRedirectEutraTriggers.dchToFach','releaseRedirectEutraTriggers.fachToUra','releaseRedirectEutraTriggers.fastDormancy','releaseRedirectEutraTriggers.normalRelease','dmcrEnabled','minimumRate','minPwrMax','maxRate','sf64AdmUl','sf128Adm']]=['0 (NORTH)',500,500,94,4,126,-1,-1,24,458,330,-18,95,5,-115,3,50,10,0,1,-24,-110,255,0,0,0,-35,30,845,30,-120,0,0,0,1,100,621,0,-20,'2 (CPICH_EC_NO)',20,1,0,'1 (SRB136)',21,50,95,130,'0 (OFF)',17,0,0,0,0,0,0,20,95,'0 (OFF)','0 (OFF)','1 (TRUE)','0 (LBHO_GSM)',100,50,'GSM cells of the site',2,'0 (FALSE)',62,0,0,'1 (EUTRA)','1 (ON)','1 (ON)','1 (ON)','0 (OFF)','1 (ON)','1 (ON)','1 (TRUE)',370,-15,40690,100,128]
            finalUtranCell_df=utranCell_df.reindex(columns=['CellName','UtranCellId','Site Type','antennaPosition_latitudeSign','antennaPosition_latitude','antennaPosition_longitude','aseDlAdm','aseUlAdm','cId','eulServingCellUsersAdm','fachMeasOccaCycLenCoeff','hsdpaUsersAdm','hsdschInactivityTimer','hsdschInactivityTimerCpc','localCellId','maxTxPowerUl','maximumTransmissionPower','primaryCpichPower','primarySchPower','primaryScramblingCode','pwrAdm','pwrOffset','qRxLevMin','sHcsRat','LAC','SAC','RAC','sf16AdmUl','sf8AdmUl','sib1PlmnScopeValueTag','tCell','uarfcnDl','uarfcnUl','usedFreqThresh2dEcno','usedFreqThresh2dRscp','ctchOccasionPeriod','sIntraSearch','sf4AdmUl','sf8Adm','secondarySchPower','hotype','interPwrMax','InterRate','maxPwrMax','minPwrRl','sf16Adm','sf16gAdm','sf32Adm','sf8gAdmUl','eulServingCellUsersAdmTti2','eulNonServingCellUsersAdm','iFCong','individualOffset','qQualMin','qualMeasQuantity','rlFailureT','treSelection','sRatsearch','standAloneSrbSelector','sInterSearch','nOutSyncInd','dlCodeAdm','pathlossThreshold','hsIflsSpeechMultiRabTrigg','hsIflsThreshUsers','hsIflsMarginUsers','hsIflsPowerLoadThresh','dchIflsThreshPower','dchIflsMarginPower','dchIflsThreshCode','dchIflsMarginCode','loadSharingMargin','hsIflsHighLoadThresh','hsIflsTrigger.fromFach','hsIflsTrigger.fromUra','loadBasedHoSupport','loadBasedHoType','loadSharingGsmFraction','loadSharingGsmThreshold','directedRetryTarget','qHyst2','interFreqFddMeasIndicator','absPrioCellRes.cellReselectionPriority','absPrioCellRes.sPrioritySearch1','absPrioCellRes.sPrioritySearch2','absPrioCellRes.threshServingLow','releaseRedirect','releaseRedirectEutraTriggers.csFallbackCsRelease','releaseRedirectEutraTriggers.csFallbackDchToFach','releaseRedirectEutraTriggers.dchToFach','releaseRedirectEutraTriggers.fachToUra','releaseRedirectEutraTriggers.fastDormancy','releaseRedirectEutraTriggers.normalRelease','dmcrEnabled','minimumRate','minPwrMax','maxRate','uraRef','sf64AdmUl','sf128Adm','RNC Location','RNC Name','RNC ID'])
            finalUtranCell_df['LAC']=finalUtranCell_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['primaryScramblingCode']=finalUtranCell_df['primaryScramblingCode'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['uarfcnDl']=finalUtranCell_df['uarfcnDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['uarfcnUl']=finalUtranCell_df['uarfcnUl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['uraRef']=finalUtranCell_df['uraRef'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['UtranCellId']=finalUtranCell_df['UtranCellId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['cId']=finalUtranCell_df['cId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['localCellId']=finalUtranCell_df['localCellId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df['SAC']=finalUtranCell_df['SAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranCell_df=finalUtranCell_df.sort_values('CellName')
            finalUtranCell_df=finalUtranCell_df.drop_duplicates()
            finalUtranCell_df.reset_index(inplace=True,drop=True)
            # ******************************************* UtranRelation ********************************************#
            utran_df=neighbourData_df.copy()
            utran_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys(list(utran_df.loc[(((utran_df['SourceCellName'].str[:-1]==siteName))&((utran_df['DestinationCellName'].str[:-1]!=siteName))),'SourceCellName']))):utran_df.loc[len(utran_df ['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            utran_df=utran_df.drop_duplicates()
            utran_df.reset_index(inplace=True,drop=True)
            utran_df=utran_df.merge(umtsData_df[['CellName','RNC','UarfcnDl']].copy(),how='inner',left_on='SourceCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            utran_df.rename(columns={'RNC':'Source RNC Name','CellName':'Source','UarfcnDl':'SourceUarfcnDl'},inplace=True)
            utran_df=utran_df.merge(umtsData_df[['CellName','RNC','LAC','PSC','UarfcnDl','UarfcnUl','CellID']].copy(),how='inner',left_on='DestinationCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            utran_df=utran_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            utran_df.rename(columns={'RNC':'Target RNC Name','CellName':'UtranRelationId','UarfcnDl':'UtranRelationIdUarfcnDl'},inplace=True)
            utran_df['RNC ID']=utran_df['Source RNC Name'].str[1:-1].apply(int)
            utranRelation_df=utran_df[((utran_df['Source'].str[4:9]!=utran_df['UtranRelationId'].str[4:9])&(utran_df['Source'].str[-1]==utran_df['UtranRelationId'].str[-1])&(((utran_df['Source'].str[2]=='1')&((utran_df['UtranRelationId'].str[2]=='1')|(utran_df['UtranRelationId'].str[2]=='4')|(utran_df['UtranRelationId'].str[2]=='7')))|((utran_df['Source'].str[2]=='4')&((utran_df['UtranRelationId'].str[2]=='1')|(utran_df['UtranRelationId'].str[2]=='4')|(utran_df['UtranRelationId'].str[2]=='7')))|((utran_df['Source'].str[2]=='7')&((utran_df['UtranRelationId'].str[2]=='1')|(utran_df['UtranRelationId'].str[2]=='4')|(utran_df['UtranRelationId'].str[2]=='7')))|((utran_df['Source'].str[2]=='2')&((utran_df['UtranRelationId'].str[2]=='2')|(utran_df['UtranRelationId'].str[2]=='5')|(utran_df['UtranRelationId'].str[2]=='8')))|((utran_df['Source'].str[2]=='5')&((utran_df['UtranRelationId'].str[2]=='2')|(utran_df['UtranRelationId'].str[2]=='5')|(utran_df['UtranRelationId'].str[2]=='8')))|((utran_df['Source'].str[2]=='8')&((utran_df['UtranRelationId'].str[2]=='2')|(utran_df['UtranRelationId'].str[2]=='5')|(utran_df['UtranRelationId'].str[2]=='8')))))|((utran_df['Source'].str[4:9]==utran_df['UtranRelationId'].str[4:9])&(utran_df['Source'].str[2:4]+utran_df['Source'].str[-1]!=utran_df['UtranRelationId'].str[2:4]+utran_df['UtranRelationId'].str[-1]))].copy()
            # utranRelation_df=utran_df[(((utran_df['SourceUarfcnDl']!=utran_df['UtranRelationIdUarfcnDl'])&(utran_df['Source'].str[0:2]+utran_df['Source'].str[4:]==utran_df['UtranRelationId'].str[0:2]+utran_df['UtranRelationId'].str[4:]))|((utran_df['SourceUarfcnDl']==utran_df['UtranRelationIdUarfcnDl'])&(utran_df['Source'].str[0:2]+utran_df['Source'].str[4:]!=utran_df['UtranRelationId'].str[0:2]+utran_df['UtranRelationId'].str[4:])))&(utran_df['Source RNC Name'].str[-1]=='E')].copy()
            utranRelation_df[['mobilityRelationType','qOffset1sn','qOffset2sn','selectionPriority','loadSharingCandidate']]=['0 (HO_AND_CELL_RESEL)',0,0,1,'0 (FALSE)']
            utranRelation_df['Relation Type']='Intra RNC'
            utranRelation_df.loc[(utranRelation_df['Source RNC Name']!=utranRelation_df['Target RNC Name']),'Relation Type']='Inter RNC'
            finalUtranRelation_df=utranRelation_df.reindex(columns=['Source','UtranRelationId','mobilityRelationType','qOffset1sn','qOffset2sn','selectionPriority','loadSharingCandidate','RNC Location','Source RNC Name','RNC ID','Target RNC Name','Relation Type'])
            finalUtranRelation_df=finalUtranRelation_df.drop_duplicates()
            finalUtranRelation_df.reset_index(inplace=True,drop=True)            
            # # ****************************************** ExternalUtranCell *****************************************#
            externalUtranCell_df=utranRelation_df[utranRelation_df['Relation Type']=='Inter RNC'].copy()
            externalUtranCell_df.reset_index(inplace=True,drop=True)
            externalUtranCell_df[['individualOffset','rac','maxTxPowerUl','primaryCpichPower','qQualMin','qRxLevMin']]=[0,50,24,340,-18,-109]
            if len(externalUtranCell_df['UtranRelationId'])>0:externalUtranCell_df['ExtCell-RNC']=externalUtranCell_df['UtranRelationId']+'-'+externalUtranCell_df['Target RNC Name']
            else:externalUtranCell_df['ExtCell-RNC']=''
            externalUtranCell_df.rename(columns={'UtranRelationId':'ExternalUtranCellId','Target RNC Name':'External RNC','Source RNC Name':'RNC Name','PSC':'primaryScramblingCode','CellID':'cId','UtranRelationIdUarfcnDl':'uarfcnDl','UarfcnUl':'uarfcnUl','LAC':'lac'},inplace=True)
            finalExternalUtranCell_df=externalUtranCell_df.reindex(columns=['ExternalUtranCellId','cId','uarfcnDl','uarfcnUl','individualOffset','lac','rac','maxTxPowerUl','primaryCpichPower','primaryScramblingCode','qQualMin','qRxLevMin','External RNC','ExtCell-RNC','RNC Location','RNC Name','RNC ID'])
            finalExternalUtranCell_df['cId']=finalExternalUtranCell_df['cId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalUtranCell_df['uarfcnDl']=finalExternalUtranCell_df['uarfcnDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalUtranCell_df['uarfcnUl']=finalExternalUtranCell_df['uarfcnUl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalUtranCell_df['lac']=finalExternalUtranCell_df['lac'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalUtranCell_df['primaryScramblingCode']=finalExternalUtranCell_df['primaryScramblingCode'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalExternalUtranCell_df=finalExternalUtranCell_df.drop_duplicates()
            finalExternalUtranCell_df.reset_index(inplace=True,drop=True)
            # ****************************************** CoverageRelation ******************************************#
            coveragerelation_df=neighbourData_df.loc[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)].copy()
            coveragerelation_df .reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys(list(coveragerelation_df['SourceCellName']))):coveragerelation_df.loc[len(coveragerelation_df ['SourceCellName']),['SourceSite','SourceCellName','DestinationCellName','DestinationSite']]=[siteName,item,item,siteName]
            coveragerelation_df=coveragerelation_df.loc[coveragerelation_df['SourceCellName']==coveragerelation_df['DestinationCellName'],:]
            coveragerelation_df=coveragerelation_df.drop_duplicates()
            coveragerelation_df .reset_index(inplace=True,drop=True)
            coveragerelation_df=coveragerelation_df.merge(umtsData_df[['umtsSiteName','CellName','RNC']].copy(),how='inner',left_on='SourceCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            coveragerelation_df.rename(columns={'CellName':'UtranCell'},inplace=True)
            coveragerelation_df=coveragerelation_df.merge(umtsData_df[['umtsSiteName','CellName']].copy(),how='inner',left_on='DestinationCellName',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            coveragerelation_df['RNC ID']=coveragerelation_df['RNC'].str[1:-1].apply(int)
            coveragerelation_df=coveragerelation_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            coveragerelation_df.rename(columns={'CellName':'CoverageRelation','RNC':'RNC Name'},inplace=True)
            coveragerelation_df[['coverageIndicator','hsPathlossThreshold','relationCapability.dchLoadSharing','relationCapability.hsCellSelection','relationCapability.hsLoadSharing']]=[1,100,'1 (ON)','0 (OFF)','1 (ON)']
            coveragerelation_df.loc[((coveragerelation_df['UtranCell'].str[2:4]=='1U')|(coveragerelation_df['UtranCell'].str[2:4]=='4U')|(coveragerelation_df['UtranCell'].str[2:4]=='7U')),'hsPathlossThreshold']=110
            coveragerelation_df=coveragerelation_df.loc[((coveragerelation_df['UtranCell']!=coveragerelation_df['CoverageRelation'])),:].copy()
            finalCoveragerelation_df=coveragerelation_df.reindex(columns=['UtranCell','CoverageRelation','coverageIndicator','hsPathlossThreshold','relationCapability.dchLoadSharing','relationCapability.hsCellSelection','relationCapability.hsLoadSharing','RNC Location','RNC Name','RNC ID'])
            finalCoveragerelation_df=finalCoveragerelation_df.sort_values('UtranCell')
            finalCoveragerelation_df=finalCoveragerelation_df.drop_duplicates()
            finalCoveragerelation_df.reset_index(inplace=True,drop=True)
            # ***************************************** EutranFreqRelation *****************************************#
            eutranFreqrelation_df=umtsData_df.loc[(umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:8])==siteName,['CellName','RNC']].copy()
            eutranFreqrelation_df.rename(columns={'CellName':'UtranCell'},inplace=True)
            eutranFreqrelation_df['RNC ID']=eutranFreqrelation_df['RNC'].str[1:-1].apply(int)
            eutranFreqrelation_df=eutranFreqrelation_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            eutranFreqrelation_df.rename(columns={'RNC':'RNC Name'},inplace=True)
            eutranFreqrelation_df[['qRxLevMin','cellReselectionPriority','threshHigh','threshLow','redirectionOrder']]=[-120,6,10,8,1]
            l1800c1EutranFreqrelation_df=eutranFreqrelation_df.copy()
            l1800c1EutranFreqrelation_df['EutranFreqRelationId']='L1800_F1'
            l1800c2EutranFreqrelation_df=eutranFreqrelation_df.copy()
            l1800c2EutranFreqrelation_df['EutranFreqRelationId']='L1800_F2'
            l2100c1EutranFreqrelation_df=eutranFreqrelation_df.copy()
            l2100c1EutranFreqrelation_df['EutranFreqRelationId']='L2100_1'
            l2100c2EutranFreqrelation_df=eutranFreqrelation_df.copy()
            l2100c2EutranFreqrelation_df['EutranFreqRelationId']='L2100_20MHZ'
            l2600EutranFreqrelation_df=eutranFreqrelation_df.copy()
            l2600EutranFreqrelation_df['EutranFreqRelationId']='LTE2600'
            l2300c2EutranFreqrelation_df=eutranFreqrelation_df.copy()
            l2300c2EutranFreqrelation_df['EutranFreqRelationId']='L2300_2'
            finalEutranFreqrelation_df=pd.concat([l1800c1EutranFreqrelation_df,l1800c2EutranFreqrelation_df,l2100c1EutranFreqrelation_df,l2100c2EutranFreqrelation_df,l2600EutranFreqrelation_df,l2300c2EutranFreqrelation_df],axis=0)
            # finalEutranFreqrelation_df=pd.concat([l900EutranFreqrelation_df,l1800c1EutranFreqrelation_df,l1800c2EutranFreqrelation_df,l2100EutranFreqrelation_df,l2600c1EutranFreqrelation_df,l2600c2EutranFreqrelation_df,l2300c1EutranFreqrelation_df,l2300c2EutranFreqrelation_df,l2300c3EutranFreqrelation_df],axis=0)
            finalEutranFreqrelation_df.reset_index(inplace=True,drop=True)
            finalEutranFreqrelation_df.loc[(finalEutranFreqrelation_df['EutranFreqRelationId']=='LTE1800'),'cellReselectionPriority']=6
            finalEutranFreqrelation_df=finalEutranFreqrelation_df.reindex(columns=['UtranCell','EutranFreqRelationId','qRxLevMin','cellReselectionPriority','threshHigh','threshLow','redirectionOrder','RNC Location','RNC Name','RNC ID'])
            finalEutranFreqrelation_df=finalEutranFreqrelation_df.drop_duplicates()
            finalEutranFreqrelation_df.reset_index(inplace=True,drop=True)
            # ********************************************** IubLink ***********************************************#
            iubLink_df=umtsData_df.loc[umtsData_df['umtsSiteName']==siteName,['CellName','RNC']].copy()
            iubLink_df['IubLinkId']='Iub_'+iubLink_df['CellName'].str[:-2]
            iubLink_df[['dlHwAdm','ulHwAdm']]=[98,98]
            iubLink_df['RNC ID']=iubLink_df['RNC'].str[1:-1].apply(int)
            iubLink_df['RNC Name']=iubLink_df['RNC']
            iubLink_df=iubLink_df.merge((rncLocation_df[['RNC','RNC Location']].copy()),how='inner',on='RNC')
            finalIubLink_df=iubLink_df.reindex(columns=['IubLinkId','dlHwAdm','ulHwAdm','RNC Location','RNC Name','RNC ID'])
            finalIubLink_df=finalIubLink_df.sort_values('IubLinkId')
            finalIubLink_df=finalIubLink_df.drop_duplicates()
            finalIubLink_df.reset_index(inplace=True,drop=True)
            # ************************************************ BSC *************************************************#
            BSC_df=pd.DataFrame(columns=['SUPCOEXUMTS','COEXUMTS','COEXUMTSLSH','FASTRET3GNC2','SBHOACTIVE','COEXUMTSTINT'])
            BSC_df.loc[0,['SUPCOEXUMTS','COEXUMTS','COEXUMTSLSH','FASTRET3GNC2','SBHOACTIVE','COEXUMTSTINT']]=[1,4,0,0,0,1000]
            finalBSC_df=BSC_df.reindex(columns=['SUPCOEXUMTS','COEXUMTS','COEXUMTSLSH','FASTRET3GNC2','SBHOACTIVE','COEXUMTSTINT'])
            finalBSC_df=finalBSC_df.drop_duplicates()
            finalBSC_df.reset_index(inplace=True,drop=True)
            # ********************************************** GSM_Cell **********************************************#
            GSM_Cell_df=neighbourData_df[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)].copy()
            GSM_Cell_df.reset_index(inplace=True,drop=True)
            GSM_Cell_df=GSM_Cell_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='inner',left_on='DestinationSite',right_on='gsmSiteName')
            GSM_Cell_df[['FDDQMIN','FDDQMINOFF','FDDQOFF','FDDRSCPMIN','QSI','NCPROF','MRSL','ISHOLEV','FDDREPTHR2','FDDMRR','QSC','QSCI','MAXISHO','SPRIO']]=['-16 dB(6)',0,0,6,7,1,49,0,63,0,15,0,2,'YES']
            GSM_Cell_df.rename(columns={'DestinationCellName':'GSM_Cell','BSC':'BSC Name'},inplace=True)
            GSM_Cell_df=GSM_Cell_df[GSM_Cell_df['BSC Name'].str[-1]=='E'].copy()
            finalGSM_Cell_df=GSM_Cell_df.reindex(columns=['GSM_Cell','BSC Name','FDDQMIN','FDDQMINOFF','FDDQOFF','FDDRSCPMIN','QSI','NCPROF','MRSL','ISHOLEV','FDDREPTHR2','FDDMRR','QSC','QSCI','MAXISHO','SPRIO'])
            finalGSM_Cell_df=finalGSM_Cell_df.sort_values('GSM_Cell')
            finalGSM_Cell_df=finalGSM_Cell_df.drop_duplicates()
            finalGSM_Cell_df.reset_index(inplace=True,drop=True)
            # ********************************************** Relation **********************************************#
            relation_df=neighbourData_df[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)].copy()
            relation_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys(list(relation_df['DestinationCellName']))):relation_df.loc[len(relation_df ['DestinationCellName']),['SourceSite','SourceCellName','DestinationCellName','DestinationSite']]=[siteName,item,item,siteName]
            relation_df.rename(columns={'SourceCellName':'GSM_Cell','DestinationCellName':'UMTS'},inplace=True)
            relation_df=relation_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='inner',left_on='SourceSite',right_on='gsmSiteName')
            relation_df=relation_df.merge(umtsData_df,how='inner',left_on='UMTS',right_on=umtsData_df['CellName'].str[0:2]+umtsData_df['CellName'].str[4:9])
            relation_df.loc[relation_df['CellName'].str[2:4]=='1U','UMTS_Cell']='H'+relation_df['CellName'].str[4:]
            relation_df.loc[((relation_df['CellName'].str[2:4]=='2U')&(relation_df['CellName'].str[-1]=='1')),'UMTS_Cell']='H'+relation_df['CellName'].str[4:-1]+'4'
            relation_df.loc[((relation_df['CellName'].str[2:4]=='2U')&(relation_df['CellName'].str[-1]=='2')),'UMTS_Cell']='H'+relation_df['CellName'].str[4:-1]+'5' 
            if len(relation_df['UMTS_Cell'])>0:
                relation_df['UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)']=relation_df['UarfcnDl']+'-'+relation_df['PSC']+'-NODIV'
                relation_df['UTRANID (MCC-MNC-LAC-CI-RNC)']='432-11-'+relation_df['LAC']+'-'+relation_df['CellID']+'-'+relation_df['RNC']
            relation_df.rename(columns={'UarfcnDl':'FDDARFCN','PSC':'SCRCODE','CellID':'CI','RNC':'RNC ID','BSC':'BSC Name'},inplace=True)
            relation_df=relation_df[relation_df['BSC Name'].str[-1]=='E'].copy()
            finalRelation_df=relation_df.reindex(columns=['GSM_Cell','UMTS_Cell','UMFI (MFDDARFCN- MSCRCODE- DIVERSITY)','FDDARFCN','SCRCODE','UTRANID (MCC-MNC-LAC-CI-RNC)','LAC','CI','RNC ID','BSC Name','Comment'])
            finalRelation_df['FDDARFCN']=finalRelation_df['FDDARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalRelation_df['SCRCODE']=finalRelation_df['SCRCODE'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalRelation_df['LAC']=finalRelation_df['LAC'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalRelation_df['CI']=finalRelation_df['CI'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalRelation_df=finalRelation_df.sort_values('UMTS_Cell')
            finalRelation_df=finalRelation_df.drop_duplicates()
            finalRelation_df.reset_index(inplace=True,drop=True)
            # ******************************************************************************************************#
            # ******************************************************************************************************#
            with pd.ExcelWriter(umtsCddAddress,engine='xlsxwriter') as writer:
                finalCarrier_df.to_excel(writer,sheet_name='Carrier',index=False) 
                finalIubDataStreams_df.to_excel(writer,sheet_name='IubDataStreams',index=False) 
                finalNodeBFunction_df.to_excel(writer,sheet_name='NodeBFunction',index=False) 
                finalrbsLocalCell_df.to_excel(writer,sheet_name='RbsLocalCell',index=False) 
                finalTpaDevice_df.to_excel(writer,sheet_name='TpaDevice',index=False) 
                finalTxDeviceGroup_df.to_excel(writer,sheet_name='TxDeviceGroup',index=False) 
                finalSector_df.to_excel(writer,sheet_name='Sector',index=False) 
                finalEul_df.to_excel(writer,sheet_name='Eul',index=False)
                finalExternalGsmCell_df.to_excel(writer,sheet_name='ExternalGsmCell',index=False)
                finalTempGsmrelation_df.to_excel(writer,sheet_name='GsmRelation',index=False)
                finalHsdsch_df.to_excel(writer,sheet_name='Hsdsch',index=False)
                finalRach_df.to_excel(writer,sheet_name='Rach',index=False)
                finalUtranCell_df.to_excel(writer,sheet_name='UtranCell',index=False)
                finalUtranRelation_df.to_excel(writer,sheet_name='UtranRelation',index=False)
                finalExternalUtranCell_df.to_excel(writer,sheet_name='ExternalUtranCell',index=False)
                finalCoveragerelation_df.to_excel(writer,sheet_name='CoverageRelation',index=False)
                finalEutranFreqrelation_df.to_excel(writer,sheet_name='EutranFreqRelation',index=False)
                finalIubLink_df.to_excel(writer,sheet_name='IubLink',index=False)
                finalBSC_df.to_excel(writer,sheet_name='BSC',index=False)
                finalGSM_Cell_df.to_excel(writer,sheet_name='GSM_Cell',index=False)
                finalRelation_df.to_excel(writer,sheet_name='Relation',index=False)
            umtsMsg='ResponceOK.'
        else:umtsMsg=ericssonUmtsCDDEmpty(siteName,umtsCddAddress)
        return(umtsMsg)
    except:return('ValueError')
def ericssonLteCDD(siteName:str,lteCddAddress:str,neighbourDataDict:list,siteDataDict:list,gsmDataDict:list,umtsDataDict:list,lteDataDict:list,umtsFreqDict:list,urfcnDlList:list,urfcnUlList:list,lteFreqDict:list,earfcnDlList:list,earfcnUlList:list,lteFddTxtAddress:str,lteTddTxtAddress:str):
    try:
        lteMsg=''
        geranFreqGroup900List=['32','33','84','85','86','87','88','89','90','91','92','93','94','95','96','97','98','99','100','101','102','103','104','105','106','107','108','109','110','111']
        geranFreqGroup1800List=['512','513','514','515','516','517','518','519','520','521','522','523','524','525','526','527','528','529','530','531','532','533','534','535','536','537','538','539','540','541','542','543','544','545','546','547','548','549','550','551','552','553','712','760']
        # geranFreqGroup900List=['32','33','84','85','86','87','88','89','90','91','92','93','94','95','96','97','98','99','100','101','102','103','104','105','106','107','108','109','110','111']
        # geranFreqGroup1800List=['674','675','676','677','678','679','680','681','682','683','684','685','686','687','688','689','690','691','692','693','694','695','696','697','698','699','700','701','702','703','704','705','706','707','708','709','710']
        umtsFreq_df=pd.DataFrame(umtsFreqDict)
        umtsFreq_df=umtsFreq_df.drop_duplicates()
        umtsFreq_df.reset_index(inplace=True,drop=True)
        umtsFreq_df=umtsFreq_df.reindex(columns=['BandKey','UarfcnDl','UarfcnUl'])
        lteFreq_df=pd.DataFrame(lteFreqDict)
        lteFreq_df=lteFreq_df.drop_duplicates()
        lteFreq_df.reset_index(inplace=True,drop=True)
        lteFreq_df=lteFreq_df.reindex(columns=['BandKey','EarfcnDl','EarfcnUl'])
        neighbourData_df=pd.DataFrame(neighbourDataDict)
        neighbourData_df=neighbourData_df.drop_duplicates()
        neighbourData_df.reset_index(inplace=True,drop=True)
        neighbourData_df=neighbourData_df.reindex(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
        siteData_df=pd.DataFrame(siteDataDict)
        siteData_df=siteData_df.drop_duplicates()
        siteData_df.reset_index(inplace=True,drop=True)
        siteData_df=siteData_df.reindex(columns=['Site','Longitude','Latitude','Region','Province','City','SiteType','SiteName'])
        gsmData_df=pd.DataFrame(gsmDataDict)
        gsmData_df=gsmData_df.drop_duplicates()
        gsmData_df.reset_index(inplace=True,drop=True)
        gsmData_df=gsmData_df.reindex(columns=['gsmSiteName','CellName','BSC','LAC','BSIC','BCCH900','BCCH1800','MAL900','MAL1800','HSN900','HSN1800','CellID','CallSource','PlanStatus'])
        umtsData_df=pd.DataFrame(umtsDataDict)
        umtsData_df=umtsData_df.drop_duplicates()
        umtsData_df.reset_index(inplace=True,drop=True)
        umtsData_df=umtsData_df.reindex(columns=['umtsSiteName','CellName','RNC','LAC','PSC','URA','UarfcnDl','UarfcnUl','CellID','CallSource','PlanStatus'])
        lteData_df=pd.DataFrame(lteDataDict)
        lteData_df=lteData_df.drop_duplicates()
        lteData_df.reset_index(inplace=True,drop=True)
        lteData_df=lteData_df.reindex(columns=['lteSiteName','CellName','eNBId','Vendor','TAC','PRACH','PCI','EarfcnDl','EarfcnUl','Bandwidth','DivisionDuplex','CellRange','CellID','PlanStatus'])
        # print(lteData_df)
        if ((len(lteData_df)>0)&(siteName in list(dict.fromkeys(list(lteData_df['lteSiteName']))))):
            lteData_df['PCI']=lteData_df['PCI'].apply(float)
            lteData_df['SSS']=lteData_df['PCI']//3
            lteData_df['PSS']=lteData_df['PCI']%3
            lteData_df['PCI']=lteData_df['PCI'].apply(lambda x:str(float(x)) if isDecimal(x) else x)
            # ******************************************* EUtranCellFDD ********************************************#
            eutranCellFDD_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            eutranCellFDD_df.rename(columns={'CellName':'MO','PRACH':'rachRootSequence','PSS':'physicalLayerSubCellId','SSS':'physicalLayerCellIdGroup','EarfcnDl':'earfcnDl','EarfcnUl':'earfcnUl','CellID':'cellId'},inplace=True)
            eutranCellFDD_df=eutranCellFDD_df.merge(siteData_df[['Site','Latitude','Longitude']].copy(),how='inner',left_on='lteSiteName',right_on='Site')
            eutranCellFDD_df['dlChannelBandwidth']=eutranCellFDD_df['Bandwidth']
            eutranCellFDD_df['ulChannelBandwidth']=eutranCellFDD_df['Bandwidth']
            eutranCellFDD_df['eNodeB']=eutranCellFDD_df['MO'].str[:2]+'D'+eutranCellFDD_df['MO'].str[3:-2]
            eutranCellFDD_df.loc[(eutranCellFDD_df['DivisionDuplex']=='TDD'),'eNodeB']=eutranCellFDD_df['MO'].str[:2]+'5'+eutranCellFDD_df['MO'].str[3:-2]
            eutranCellFDD_df[['Subframe assignment','Special subframe patterns']]=['','']
            eutranCellFDD_df.loc[(eutranCellFDD_df['DivisionDuplex']=='TDD'),['Subframe assignment','Special subframe patterns']]=['SA2','SSP7']
            eutranCellFDD_df['EUtranCellFDDId']=eutranCellFDD_df['MO']
            eutranCellFDD_df.rename(columns={'Latitude':'latitude','Longitude':'longitude','DivisionDuplex':'Cell FDD TDD indication','TAC':'tac'},inplace=True)
            eutranCellFDD_df[['cellRange','partOfSectorPower','latitudeDir','qRxLevMin','qRxLevMinOffset','qQualMin','qQualMinOffset','covTriggerdBlindHoAllowed','drxActive','systemInformationBlock3.sIntraSearch','systemInformationBlock3.sNonIntraSearch','mappingInfo.mappingInfoSIB3','mappingInfo.mappingInfoSIB4','mappingInfo.mappingInfoSIB5','mappingInfo.mappingInfoSIB6','mappingInfo.mappingInfoSIB7','mappingInfo.mappingInfoSIB10','mappingInfo.mappingInfoSIB12','systemInformationBlock6.tReselectionUtra','systemInformationBlock7.tReselectionGeran','threshServingLow']]=[15000,100,'NORTH',-120,1000,-34,0,'false','TRUE',1000,18,'1 (MAPPED_SI_1)','2 (MAPPED_SI_2)','3 (MAPPED_SI_3)','4 (MAPPED_SI_4)','5 (MAPPED_SI_5)','1 (MAPPED_SI_1)','7 (MAPPED_SI_5)',1,1,14]
            finalEutranCellFDD_df=eutranCellFDD_df.reindex(columns=['eNodeB','MO','EUtranCellFDDId','earfcnDl','earfcnUl','dlChannelBandwidth','ulChannelBandwidth','cellRange','cellId','physicalLayerCellIdGroup','physicalLayerSubCellId','rachRootSequence','tac','Subframe assignment','Special subframe patterns','Cell FDD TDD indication','partOfSectorPower','latitudeDir','latitude','longitude','qRxLevMin','qRxLevMinOffset','qQualMin','qQualMinOffset','covTriggerdBlindHoAllowed','drxActive','systemInformationBlock3.sIntraSearch','systemInformationBlock3.sNonIntraSearch','mappingInfo.mappingInfoSIB3','mappingInfo.mappingInfoSIB4','mappingInfo.mappingInfoSIB5','mappingInfo.mappingInfoSIB6','mappingInfo.mappingInfoSIB7','mappingInfo.mappingInfoSIB10','mappingInfo.mappingInfoSIB12','systemInformationBlock6.tReselectionUtra','systemInformationBlock7.tReselectionGeran','threshServingLow'])
            finalEutranCellFDD_df['earfcnDl']=finalEutranCellFDD_df['earfcnDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['earfcnUl']=finalEutranCellFDD_df['earfcnUl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['cellId']=finalEutranCellFDD_df['cellId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['physicalLayerCellIdGroup']=finalEutranCellFDD_df['physicalLayerCellIdGroup'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['physicalLayerSubCellId']=finalEutranCellFDD_df['physicalLayerSubCellId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['rachRootSequence']=finalEutranCellFDD_df['rachRootSequence'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['tac']=finalEutranCellFDD_df['tac'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['latitude']=finalEutranCellFDD_df['latitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['longitude']=finalEutranCellFDD_df['longitude'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['dlChannelBandwidth']=finalEutranCellFDD_df['dlChannelBandwidth'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalEutranCellFDD_df['ulChannelBandwidth']=finalEutranCellFDD_df['ulChannelBandwidth'].apply(lambda x:float(x) if isDecimal(x) else x)          
            finalEutranCellFDD_df.sort_values('MO',inplace=True)
            finalEutranCellFDD_df=finalEutranCellFDD_df.drop_duplicates()
            finalEutranCellFDD_df.reset_index(inplace=True,drop=True)
            # **************************************** NotepadFileGenerator ****************************************#
            txtEutranCellFDD_df=finalEutranCellFDD_df.copy()
            if not txtEutranCellFDD_df.empty:
                txtEutranCellFDD_df['earfcnDl']=txtEutranCellFDD_df['earfcnDl'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
                txtEutranCellFDD_df['cellId']=txtEutranCellFDD_df['cellId'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
                txtEutranCellFDD_df['physicalLayerCellIdGroup']=txtEutranCellFDD_df['physicalLayerCellIdGroup'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
                txtEutranCellFDD_df['physicalLayerSubCellId']=txtEutranCellFDD_df['physicalLayerSubCellId'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
                txtEutranCellFDD_df['tac']=txtEutranCellFDD_df['tac'].apply(lambda x:str(int(float(x))) if isDecimal(x) else x)
                tddString='lt ^ExternalEutranCell.DD|^EutranCellRelation|^AnrFunctionEUtran\nset . anrInterFreqState 0\nset . anrIntraFreqState 0\nrdel ^ExternalEutrancell.DD=.*{}\nlt ^ExternalEutranCell.DD'.format(siteName[2:])
                fddString='lt ^ExternalEutranCell.DD|^EutranCellRelation|^AnrFunctionEUtran\nset . anrInterFreqState 0\nset . anrIntraFreqState 0\nrdel ^ExternalEutrancell.DD=.*{}\nlt ^ExternalEutranCell.DD'.format(siteName[2:])
                for i in range(0,len(txtEutranCellFDD_df['MO']),1):
                    if txtEutranCellFDD_df.loc[i,'MO'][2:4]=='5L':tddString+='crn ENodeBFunction=1,EUtraNetwork=1,ExternalENodeBFunction={},ExternalEutranCellTDD={}\neutranFrequencyRef ENodeBFunction=1,EUtraNetwork=1,EUtranFrequency={}\nlocalCellId {}\nphysicalLayerCellIdGroup {}\nphysicalLayerSubCellId {}\ntac {}\nend\n'.format(txtEutranCellFDD_df.loc[i,'eNodeB'],txtEutranCellFDD_df.loc[i,'MO'],txtEutranCellFDD_df.loc[i,'earfcnDl'],txtEutranCellFDD_df.loc[i,'cellId'],txtEutranCellFDD_df.loc[i,'physicalLayerCellIdGroup'],txtEutranCellFDD_df.loc[i,'physicalLayerSubCellId'],txtEutranCellFDD_df.loc[i,'tac'])
                    else:fddString+='crn ENodeBFunction=1,EUtraNetwork=1,ExternalENodeBFunction={},ExternalEutranCellTDD={}\neutranFrequencyRef ENodeBFunction=1,EUtraNetwork=1,EUtranFrequency={}\nlocalCellId {}\nphysicalLayerCellIdGroup {}\nphysicalLayerSubCellId {}\ntac {}\nend\n'.format(txtEutranCellFDD_df.loc[i,'eNodeB'],txtEutranCellFDD_df.loc[i,'MO'],txtEutranCellFDD_df.loc[i,'earfcnDl'],txtEutranCellFDD_df.loc[i,'cellId'],txtEutranCellFDD_df.loc[i,'physicalLayerCellIdGroup'],txtEutranCellFDD_df.loc[i,'physicalLayerSubCellId'],txtEutranCellFDD_df.loc[i,'tac'])
                with open(lteFddTxtAddress,'w',encoding='utf-8') as file:file.write(fddString)
                with open(lteTddTxtAddress,'w',encoding='utf-8') as file:file.write(tddString)
            # ************************************* ReportConfigEUtraBestCell **************************************#
            reportConfigEUtraBestCell_df=finalEutranCellFDD_df[['eNodeB','MO']].copy()
            reportConfigEUtraBestCell_df[['ReportConfigEUtraBestCellId','a3offset','hysteresisA3','timeToTriggerA3','triggerQuantityA3']]=[1,30,10,320,'0 (RSRP)']
            finalReportConfigEUtraBestCell_df=reportConfigEUtraBestCell_df.reindex(columns=['eNodeB','MO','ReportConfigEUtraBestCellId','a3offset','hysteresisA3','timeToTriggerA3','triggerQuantityA3'])
            # ******************************************* UeMeasControl ********************************************#
            ueMeasControl_df=finalEutranCellFDD_df[['eNodeB','MO']].copy()
            ueMeasControl_df[['UeMeasControlId','sMeasure','filterCoefficientEUtraRsrp','filterCoefficientEUtraRsrq','ueMeasurementsActive','maxMeasGeran','maxMeasUtraFdd','measQuantityUtraFDD','maxUtranCellsToMeasure','a5B2MobilityTimer','csfbHoTargetSearchTimer','searchEffortTime','maxMeasInterFreqEUtra','maxMeasEUtraOther','ueMeasurementsActiveIF','ueMeasurementsActiveUTRAN','ueMeasurementsActiveGERAN']]=[1,0,9,11,'true',5,5,'0 (RSCP)',32,5000,500,40,7,5,'true','true','true']
            finalUeMeasControl_df=ueMeasControl_df.reindex(columns=['eNodeB','MO','UeMeasControlId','sMeasure','filterCoefficientEUtraRsrp','filterCoefficientEUtraRsrq','ueMeasurementsActive','maxMeasGeran','maxMeasUtraFdd','measQuantityUtraFDD','maxUtranCellsToMeasure','a5B2MobilityTimer','csfbHoTargetSearchTimer','searchEffortTime','maxMeasInterFreqEUtra','maxMeasEUtraOther','ueMeasurementsActiveIF','ueMeasurementsActiveUTRAN','ueMeasurementsActiveGERAN'])
            # ******************************************* ENodeBFunction ********************************************#
            eNodeBFunction_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            eNodeBFunction_df['ENodeBFunctionId']=eNodeBFunction_df['CellName'].str[:2]+'D'+eNodeBFunction_df['CellName'].str[3:-2]
            eNodeBFunction_df.loc[(eNodeBFunction_df['DivisionDuplex']=='TDD'),'ENodeBFunctionId']=eNodeBFunction_df['CellName'].str[:2]+'5'+eNodeBFunction_df['CellName'].str[3:-2]
            eNodeBFunction_df['MO']=eNodeBFunction_df['CellName'].str[:-2]
            eNodeBFunction_df.loc[eNodeBFunction_df['ENodeBFunctionId'].str[2]=='5','eNBId']='9'+eNodeBFunction_df['eNBId']
            eNodeBFunction_df[['eNodeBPlmnId.mcc','eNodeBPlmnId.mnc','alarmSuppressed','ulSchedulerDynamicBWAllocationEnabled','rrcConnReestActive']]=[432,11,'false','true','true']
            finalENodeBFunction_df=eNodeBFunction_df.reindex(columns=['MO','ENodeBFunctionId','eNBId','eNodeBPlmnId.mcc','eNodeBPlmnId.mnc','alarmSuppressed','ulSchedulerDynamicBWAllocationEnabled','rrcConnReestActive'])
            finalENodeBFunction_df['eNBId']=finalENodeBFunction_df['eNBId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalENodeBFunction_df=finalENodeBFunction_df.drop_duplicates()
            finalENodeBFunction_df.reset_index(inplace=True,drop=True)
            # ****************************************** SectorCarrier *********************************************#
            sectorCarrier_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            sectorCarrier_df.reset_index(inplace=True,drop=True)
            sectorCarrier_df.rename(columns={'CellName':'MO','CellID':'SectorCarrierId'},inplace=True)
            sectorCarrier_df=sectorCarrier_df.merge(siteData_df[['Site','SiteType']].copy(),how='inner',left_on='lteSiteName',right_on='Site')
            sectorCarrier_df.rename(columns={'SiteType':'Site Type'},inplace=True)
            sectorCarrier_df[['partOfSectorPower','maximumTransmissionPower','prsEnabled','noOfRxAntennas','noOfTxAntennas']]=[100,460,'true',2,2]
            sectorCarrier_df.loc[(sectorCarrier_df['DivisionDuplex']=='TDD')&(sectorCarrier_df['MO'].str[-1]=='2'),['noOfRxAntennas','noOfTxAntennas']]=[4,4]
            finalSectorCarrier_df=sectorCarrier_df.reindex(columns=['MO','Site Type','SectorCarrierId','partOfSectorPower','maximumTransmissionPower','prsEnabled','noOfRxAntennas','noOfTxAntennas'])
            finalSectorCarrier_df['SectorCarrierId']=finalSectorCarrier_df['SectorCarrierId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalSectorCarrier_df=finalSectorCarrier_df.drop_duplicates()
            finalSectorCarrier_df.reset_index(inplace=True,drop=True)
            # ************************************* SectorEquipmentFunction ****************************************#
            sectorEquipmentFunction_df=finalSectorCarrier_df[['MO','SectorCarrierId']].copy()
            sectorEquipmentFunction_df.rename(columns={'SectorCarrierId':'SectorEquipmentFunctionId'},inplace=True)
            sectorEquipmentFunction_df['configuredOutputPower']=40000
            finalSectorEquipmentFunction_df=sectorEquipmentFunction_df.reindex(columns=['MO','SectorEquipmentFunctionId','configuredOutputPower'])
            finalSectorEquipmentFunction_df=finalSectorEquipmentFunction_df.drop_duplicates()
            finalSectorEquipmentFunction_df.reset_index(inplace=True,drop=True)
            # **************************************** DualAntDlPerfPkg ********************************************#
            dualAntDlPerfPkg_df=finalSectorCarrier_df[['MO','SectorCarrierId']].copy()
            dualAntDlPerfPkg_df['featureStateDualAntDlPerfPkg']='1 (ACTIVATED)'
            finalDualAntDlPerfPkg_df=dualAntDlPerfPkg_df.reindex(columns=['MO','featureStateDualAntDlPerfPkg'])
            finalDualAntDlPerfPkg_df=finalDualAntDlPerfPkg_df.drop_duplicates()
            finalDualAntDlPerfPkg_df.reset_index(inplace=True,drop=True)
            # ***************************************** WcdmaHandover **********************************************#
            wcdmaHandover_df=finalSectorCarrier_df[['MO','SectorCarrierId']].copy()
            wcdmaHandover_df[['WcdmaHandoverId','featureStateWcdmaHandover']]=[1,'1 (ACTIVATED)']
            finalWcdmaHandover_df=wcdmaHandover_df.reindex(columns=['MO','WcdmaHandoverId','featureStateWcdmaHandover'])
            finalWcdmaHandover_df=finalWcdmaHandover_df.drop_duplicates()
            finalWcdmaHandover_df.reset_index(inplace=True,drop=True)
            # ************************************ WcdmaSessionContinuity ******************************************#
            wcdmaSessionContinuity_df=finalSectorCarrier_df[['MO','SectorCarrierId']].copy()
            wcdmaSessionContinuity_df[['WcdmaSessionContinuityId','featureStateWcdmaSessionContinuity']]=[1,'1 (ACTIVATED)']
            finalWcdmaSessionContinuity_df=wcdmaSessionContinuity_df.reindex(columns=['MO','WcdmaSessionContinuityId','featureStateWcdmaSessionContinuity'])
            finalWcdmaSessionContinuity_df=finalWcdmaSessionContinuity_df.drop_duplicates()
            finalWcdmaSessionContinuity_df.reset_index(inplace=True,drop=True)
            # ************************************ GsmSessionContinuity ******************************************#
            gsmSessionContinuity_df=finalSectorCarrier_df[['MO','SectorCarrierId']].copy()
            gsmSessionContinuity_df[['GsmSessionContinuityId','featureStateGsmSessionContinuity']]=[1,'1 (ACTIVATED)']
            finalGsmSessionContinuity_df=gsmSessionContinuity_df.reindex(columns=['MO','GsmSessionContinuityId','featureStateGsmSessionContinuity'])
            finalGsmSessionContinuity_df=finalGsmSessionContinuity_df.drop_duplicates()
            finalGsmSessionContinuity_df.reset_index(inplace=True,drop=True)
            # *********************************** DynamicQoSModification *****************************************#
            dynamicQoSModification_df=finalSectorCarrier_df[['MO','SectorCarrierId']].copy()
            dynamicQoSModification_df[['DynamicQoSModificationId','featureStateDynamicQoSModification']]=[1,'1 (ACTIVATED)']
            finalDynamicQoSModification_df=dynamicQoSModification_df.reindex(columns=['MO','DynamicQoSModificationId','featureStateDynamicQoSModification'])
            finalDynamicQoSModification_df=finalDynamicQoSModification_df.drop_duplicates()
            finalDynamicQoSModification_df.reset_index(inplace=True,drop=True)
            # **************************************** EUtranFrequency *********************************************#
            eutranFrequency_df=pd.DataFrame()
            tempEutranFrequency_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            tempEutranFrequency_df['MO']=tempEutranFrequency_df['CellName']
            # for item in earfcnDlList:
            for item in list(lteFreq_df['EarfcnDl']):
                tempEutranFrequency_df[['EUtranFrequencyId','arfcnValueEUtranDl']]=[int(item),int(item)]
                eutranFrequency_df=pd.concat([eutranFrequency_df,tempEutranFrequency_df],axis=0)
            finalEutranFrequency_df=eutranFrequency_df.reindex(columns=['MO','EUtranFrequencyId','arfcnValueEUtranDl'])
            finalEutranFrequency_df.sort_values('MO',inplace=True)           
            finalEutranFrequency_df=finalEutranFrequency_df.drop_duplicates()
            finalEutranFrequency_df.reset_index(inplace=True,drop=True)
            # ***************************************** EUtranFreqRelation *****************************************#
            eutranFreqRelation_df=pd.DataFrame()
            tempEutranFreqRelation_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            tempEutranFreqRelation_df.rename(columns={'CellName':'MO'},inplace=True)
            tempEutranFreqRelation_df['eNodeB']=tempEutranFreqRelation_df['MO'].str[:2]+'D'+tempEutranFreqRelation_df['MO'].str[3:-2]
            tempEutranFreqRelation_df.loc[(tempEutranFreqRelation_df['DivisionDuplex']=='TDD'),'eNodeB']=tempEutranFreqRelation_df['MO'].str[:2]+'5'+tempEutranFreqRelation_df['MO'].str[3:-2]
            tempEutranFreqRelation_df.reset_index(inplace=True,drop=True)
            # for item in earfcnDlList:
            for item in list(lteFreq_df['EarfcnDl']):
                tempEutranFreqRelation_df['EUtranFreqRelationId']=int(item)
                eutranFreqRelation_df=pd.concat([eutranFreqRelation_df,tempEutranFreqRelation_df],axis=0)
            eutranFreqRelation_df.reset_index(inplace=True,drop=True)
            eutranFreqRelation_df[['qRxLevMin','qQualMin','pMax','tReselectionEutra','tReselectionEutraSfHigh','tReselectionEutraSfMedium','connectedModeMobilityPrio','threshXHigh','threshXLow','qOffsetFreq','mobilityAction','interFreqMeasType','lbBnrPolicy','anrMeasOn','lbActivationThreshold','allowedMeasBandwidth','cellReselectionPriority']]=[-120,-34,1000,2,100,100,6,0,0,0,'1 (HANDOVER)','0 (EVENT_A5)','1 (AUTO)','true',0,50,5]
            eutranFreqRelation_df.loc[((eutranFreqRelation_df['MO'].str[2:4]=='1L')|(eutranFreqRelation_df['MO'].str[2:4]=='4L')|(eutranFreqRelation_df['MO'].str[2:4]=='7L')),'allowedMeasBandwidth']=100
            eutranFreqRelation_df.loc[eutranFreqRelation_df['DivisionDuplex']=='TDD',['qRxLevMin','allowedMeasBandwidth']]=[-126,100]
            eutranFreqRelation_df.loc[eutranFreqRelation_df['EUtranFreqRelationId']>3000,'cellReselectionPriority']=6
            finalEUtranFreqRelation_df=eutranFreqRelation_df.reindex(columns=['eNodeB','MO','EUtranFreqRelationId','qRxLevMin','qQualMin','pMax','tReselectionEutra','tReselectionEutraSfHigh','tReselectionEutraSfMedium','cellReselectionPriority','connectedModeMobilityPrio','allowedMeasBandwidth','threshXHigh','threshXLow','qOffsetFreq','mobilityAction','interFreqMeasType','lbBnrPolicy','anrMeasOn','lbActivationThreshold'])
            finalEUtranFreqRelation_df.sort_values('MO',inplace=True) 
            finalEUtranFreqRelation_df=finalEUtranFreqRelation_df.drop_duplicates()
            finalEUtranFreqRelation_df.reset_index(inplace=True,drop=True)
            # ************************************** EUtranCellRelation ********************************************#
            eutranCellRelation_df=neighbourData_df.loc[neighbourData_df['SourceSite']==siteName,['SourceCellName','DestinationCellName']].copy()
            eutranCellRelation_df.reset_index(inplace=True,drop=True)
            for item in list(dict.fromkeys(list(eutranCellRelation_df['SourceCellName'].drop_duplicates()))):eutranCellRelation_df.loc[len(eutranCellRelation_df ['SourceCellName']),['SourceCellName','DestinationCellName']]=[item,item]
            eutranCellRelation_df.reset_index(inplace=True,drop=True)
            eutranCellRelation_df=eutranCellRelation_df.merge(lteData_df[['CellName','DivisionDuplex']].copy(),how='inner',left_on='SourceCellName',right_on=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9])
            eutranCellRelation_df.rename(columns={'CellName':'Source'},inplace=True)
            eutranCellRelation_df=(eutranCellRelation_df[['Source','DivisionDuplex','DestinationCellName']].copy()).merge(lteData_df[['CellName','EarfcnDl']].copy(),how='inner',left_on='DestinationCellName',right_on=lteData_df['CellName'].str[0:2]+lteData_df['CellName'].str[4:9])
            eutranCellRelation_df.rename(columns={'CellName':'EUtranCellRelationId'},inplace=True)
            eutranCellRelation_df['Source_eNodeB']=eutranCellRelation_df['Source'].str[:2]+'D'+eutranCellRelation_df['Source'].str[3:-2]
            eutranCellRelation_df[['cellIndividualOffsetEUtran','isHoAllowed','qOffsetCellEUtran','isRemoveAllowed','includeInSystemInformation','coverageIndicator','loadBalancing','sCellCandidate','lbBnrAllowed']]=[0,'true',0,'false','true','0 (NONE)','0 (NOT_ALLOWED)','2 (AUTO)','true']
            eutranCellRelation_df=eutranCellRelation_df.loc[(eutranCellRelation_df['Source']!=eutranCellRelation_df['EUtranCellRelationId']),:]            
            finalEutranCellRelation_df=eutranCellRelation_df.reindex(columns=['Source_eNodeB','Source','EUtranCellRelationId','cellIndividualOffsetEUtran','isHoAllowed','qOffsetCellEUtran','isRemoveAllowed','includeInSystemInformation','coverageIndicator','loadBalancing','sCellCandidate','lbBnrAllowed'])
            finalEutranCellRelation_df.sort_values('Source',inplace=True)
            finalEutranCellRelation_df=finalEutranCellRelation_df.drop_duplicates()
            finalEutranCellRelation_df.reset_index(inplace=True,drop=True)
            # **************************************** UtranFrequency **********************************************#
            utranFrequency_df=pd.DataFrame()
            tempUtranFrequency_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            tempUtranFrequency_df['eNodeB']=tempUtranFrequency_df['CellName'].str[:2]+'D'+tempUtranFrequency_df['CellName'].str[3:-2]
            # for item in urfcnDlList:
            for item in list(umtsFreq_df['UarfcnDl']):
                tempUtranFrequency_df[['UtranFrequencyId','arfcnValueUtranDl']]=[item,item]
                utranFrequency_df=pd.concat([utranFrequency_df,tempUtranFrequency_df],axis=0)
            utranFrequency_df['MO']='MeContext='+utranFrequency_df['eNodeB']+',ManagedElement=1,ENodeBFunction=1,UtraNetwork=1,UtranFrequency='+utranFrequency_df['UtranFrequencyId']
            finalUtranFrequency_df=utranFrequency_df.reindex(columns=['eNodeB','MO','UtranFrequencyId','arfcnValueUtranDl'])
            finalUtranFrequency_df['UtranFrequencyId']=finalUtranFrequency_df['UtranFrequencyId'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranFrequency_df['arfcnValueUtranDl']=finalUtranFrequency_df['arfcnValueUtranDl'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalUtranFrequency_df.sort_values('UtranFrequencyId',inplace=True)
            finalUtranFrequency_df=finalUtranFrequency_df.drop_duplicates()
            finalUtranFrequency_df.reset_index(inplace=True,drop=True)
            # *************************************** UtranFreqRelation ********************************************#
            utranFreqRelation_df=pd.DataFrame()
            tempUtranFreqRelation_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            tempUtranFreqRelation_df.rename(columns={'CellName':'MO'},inplace=True)
            tempUtranFreqRelation_df['Source_eNodeB']=tempUtranFreqRelation_df['MO'].str[:2]+'D'+tempUtranFreqRelation_df['MO'].str[3:-2]
            tempUtranFreqRelation_df.loc[(tempUtranFreqRelation_df['DivisionDuplex']=='TDD'),'Source_eNodeB']=tempUtranFreqRelation_df['MO'].str[:2]+'5'+tempUtranFreqRelation_df['MO'].str[3:-2]
            tempUtranFreqRelation_df.reset_index(inplace=True,drop=True)
            # for item in urfcnDlList:
            for item in list(umtsFreq_df['UarfcnDl']):
                tempUtranFreqRelation_df['UtranFreqRelationId']=int(item)
                utranFreqRelation_df=pd.concat([utranFreqRelation_df,tempUtranFreqRelation_df],axis=0)
            utranFreqRelation_df.reset_index(inplace=True,drop=True)
            utranFreqRelation_df[['anrMeasOn','cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC','mobilityAction','mobilityActionCsfb','pMaxUtra','maxNrUtranCellRelations','qOffsetFreq','qQualMin','qRxLevMin']]=['false',4,4,4,4,'0 (RELEASE_WITH_REDIRECT)','0 (RELEASE_WITH_REDIRECT)',24,32,0,-18,-115]
            finalUtranFreqRelation_df=utranFreqRelation_df.reindex(columns=['Source_eNodeB','MO','UtranFreqRelationId','anrMeasOn','cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC','mobilityAction','mobilityActionCsfb','pMaxUtra','maxNrUtranCellRelations','qOffsetFreq','qQualMin','qRxLevMin'])
            finalUtranFreqRelation_df.sort_values('MO',inplace=True)
            finalUtranFreqRelation_df=finalUtranFreqRelation_df.drop_duplicates()
            finalUtranFreqRelation_df.reset_index(inplace=True,drop=True)
            # *************************************** GeranFreqGroup ********************************************#
            geranFreqGroup_df=pd.DataFrame()
            tempgeranFreqGroup_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            tempgeranFreqGroup_df['MO']=tempgeranFreqGroup_df['CellName'].str[:2]+'D'+tempgeranFreqGroup_df['CellName'].str[3:-2]
            tempgeranFreqGroup_df.loc[(tempgeranFreqGroup_df['DivisionDuplex']=='TDD'),'MO']=tempgeranFreqGroup_df['CellName'].str[:2]+'5'+tempgeranFreqGroup_df['CellName'].str[3:-2]
            tempgeranFreqGroup_df.reset_index(inplace=True,drop=True)
            counter=0
            for item in ['900F','1800F1','1800F2']:
                counter+=1
                tempgeranFreqGroup_df[['GeranFreqGroupId','frequencyGroupId']]=[item,counter]
                geranFreqGroup_df=pd.concat([geranFreqGroup_df,tempgeranFreqGroup_df],axis=0)
            geranFreqGroup_df.reset_index(inplace=True,drop=True)
            finalGeranFreqGroup_df=geranFreqGroup_df.reindex(columns=['MO','GeranFreqGroupId','frequencyGroupId'])
            finalGeranFreqGroup_df=finalGeranFreqGroup_df.drop_duplicates()
            finalGeranFreqGroup_df.reset_index(inplace=True,drop=True)
            # ***************************************** GeranFrequency *********************************************#
            geranFrequency_df=pd.DataFrame()
            tempGeranFrequency_df=finalGeranFreqGroup_df[['MO','GeranFreqGroupId']].copy()
            tempGeranFrequency_df.rename(columns={'MO':'eNodeB'},inplace=True)
            for j in range(0,len(tempGeranFrequency_df['eNodeB']),1):
                firstTempGeranFrequency_df=pd.DataFrame()
                if tempGeranFrequency_df.loc[j,'GeranFreqGroupId']=='900F':
                    for i in range(0,len(geranFreqGroup900List),1):firstTempGeranFrequency_df.loc[i,['GeranFrequencyId','eNodeB','bandIndicator','FrequencyGroup']]=[geranFreqGroup900List[i],tempGeranFrequency_df.loc[j,'eNodeB'],'0 (DCS_900)',tempGeranFrequency_df.loc[j,'GeranFreqGroupId']]
                elif tempGeranFrequency_df.loc[j,'GeranFreqGroupId']=='1800F1':
                    for i in range(0,len(geranFreqGroup1800List),1):firstTempGeranFrequency_df.loc[i,['GeranFrequencyId','eNodeB','bandIndicator','FrequencyGroup']]=[geranFreqGroup1800List[i],tempGeranFrequency_df.loc[j,'eNodeB'],'0 (DCS_1800)',tempGeranFrequency_df.loc[j,'GeranFreqGroupId']]
                elif tempGeranFrequency_df.loc[j,'GeranFreqGroupId']=='1800F2':
                    for i in range(0,len(geranFreqGroup1800List),1):firstTempGeranFrequency_df.loc[i,['GeranFrequencyId','eNodeB','bandIndicator','FrequencyGroup']]=[geranFreqGroup1800List[i],tempGeranFrequency_df.loc[j,'eNodeB'],'0 (DCS_1800)',tempGeranFrequency_df.loc[j,'GeranFreqGroupId']]
                geranFrequency_df=pd.concat([geranFrequency_df,firstTempGeranFrequency_df],axis=0)
            geranFrequency_df.reset_index(inplace=True,drop=True)
            geranFrequency_df['MO']='MeContext='+geranFrequency_df['eNodeB']+',ManagedElement=1,ENodeBFunction=1,GeraNetwork=1,GeranFreqGroup='+geranFrequency_df['FrequencyGroup']
            geranFrequency_df['GeranFrequencyId']=geranFrequency_df['GeranFrequencyId'].apply(lambda x:float(x) if isDecimal(x) else x)
            geranFrequency_df['arfcnValueGeranDl']=geranFrequency_df['GeranFrequencyId']
            finalGeranFrequency_df=geranFrequency_df.reindex(columns=['eNodeB','MO','GeranFrequencyId','bandIndicator','arfcnValueGeranDl'])
            finalGeranFrequency_df=finalGeranFrequency_df.drop_duplicates()
            finalGeranFrequency_df.reset_index(inplace=True,drop=True)
            # *************************************** GeranFreqGroupRelation ********************************************#
            geranFreqGroupRelation_df=pd.DataFrame()
            tempGeranFreqGroupRelation_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            tempGeranFreqGroupRelation_df.rename(columns={'CellName':'MO'},inplace=True)
            tempGeranFreqGroupRelation_df['eNodeB']=tempGeranFreqGroupRelation_df['MO'].str[:2]+'D'+tempGeranFreqGroupRelation_df['MO'].str[3:-2]
            tempGeranFreqGroupRelation_df.loc[(tempGeranFreqGroupRelation_df['DivisionDuplex']=='TDD'),'eNodeB']=tempGeranFreqGroupRelation_df['MO'].str[:2]+'5'+tempGeranFreqGroupRelation_df['MO'].str[3:-2]
            tempGeranFreqGroupRelation_df.reset_index(inplace=True,drop=True)
            for item in ['900F','1800F1','1800F2']:
                tempGeranFreqGroupRelation_df['GeranFreqGroupRelationId']=item
                geranFreqGroupRelation_df=pd.concat([geranFreqGroupRelation_df,tempGeranFreqGroupRelation_df],axis=0)
            geranFreqGroupRelation_df.reset_index(inplace=True,drop=True)
            geranFreqGroupRelation_df[['cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC','anrMeasOn','qRxLevMin','pMaxGeran','nccPermitted','qOffsetFreq','mobilityAction','mobilityActionCsfb']]=[2,2,2,2,'false',-101,1000,11111111,0,'0 (RELEASE_WITH_REDIRECT)','0 (RELEASE_WITH_REDIRECT)']
            geranFreqGroupRelation_df.loc[geranFreqGroupRelation_df['GeranFreqGroupRelationId']!='900F',['cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC']]=[1,1,1,1]
            geranFreqGroupRelation_df.loc[geranFreqGroupRelation_df['eNodeB'].str[2:4]=='BL','anrMeasOn']='True'
            finalGeranFreqGroupRelation_df=geranFreqGroupRelation_df.reindex(columns=['eNodeB','MO','GeranFreqGroupRelationId','anrMeasOn','cellReselectionPriority','connectedModeMobilityPrio','csFallbackPrio','csFallbackPrioEC','qRxLevMin','pMaxGeran','nccPermitted','qOffsetFreq','mobilityAction','mobilityActionCsfb'])
            finalGeranFreqGroupRelation_df=finalGeranFreqGroupRelation_df.drop_duplicates()
            finalGeranFreqGroupRelation_df.reset_index(inplace=True,drop=True)
            # **************************************** ALL ANR BASELINE ********************************************#
            allAnrBaselineMoClassList=['AnrFunctionEUtran','AnrFunctionEUtran','AnrFunction','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunction','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionEUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionUtran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran','AnrFunctionGeran']
            allAnrBaselineParameterList=['cellAddRsrqThresholdEutran','hoAllowedEutranPolicy','removeNcellTime','removeNenbTime','removeNrelTime','anrUesEUtraIntraFMax','anrUesEUtraIntraFMin','anrUesEUtraIntraFDecr','anrUesEUtraIntraFIncrHo','anrUesEUtraIntraFIncrAnr','prioTime','prioHoSuccRate','prioHoRate','maxNoPciReportsInact','maxTimeEventBasedPciConf','maxNoPciReportsEvent','nrHoNeededToAddCellRelation','anrUesThreshInterFMax','anrUesThreshInterFMin','anrUesThreshInterFDecr','anrUesThreshInterFIncrHo','anrUesThreshInterFIncrAnr','anrInterFreqState','anrIntraFreqState','anrUesEUtraIntraFDecr','cellAddRsrpThresholdEutran','anrUesEUtraIntraFIncrHo','cellAddRsrqThresholdEutran','anrUesEUtraIntraFMin','anrUesEUtraIntraFMax','hoAllowedEutranPolicy','anrUesEUtraIntraFIncrAnr','lbCellOffloadCapacityPolicy','anrStateUtran','anrUtranMeasReportMax','anrUtranMeasReportMin','anrUtranMeasReportDecr','anrUtranMeasReportIncr','hoAllowedUtranPolicy','anrUtranMeasReportAcIncr','anrUtranAcMeasOn','rimIntegrationEnabled','cellAddRscpThresholdUtranDelta','cellAddEcNoThresholdUtranDelta','srvccPolicy','anrStateGsm','anrGeranMeasReportMax','anrGeranMeasReportMin','anrGeranMeasReportDecr','anrGeranMeasReportIncr','rimIntegrationEnabled','anrGeranMeasReportRacIncr','anrGeranRacMeasOn']
            allAnrBaselineProposedValueList=[-1920,'true',30,7,30,20,1,10,100,20,100,100,100,30,30,15,0,20,1,10,100,20,'1 (ACTIVATED)','1 (ACTIVATED)',10,-1160,100,-1920,1,20,'true',20,1000,'0 (DEACTIVATED)',100,5,1,10,'true',20,'true','true',-1,-10,'1 (CS_ONLY_SUPPORTED)','0 (DEACTIVATED)',100,5,1,10,'true',20,'true']
            allAnrBaseline_df=pd.DataFrame([allAnrBaselineMoClassList,allAnrBaselineParameterList,allAnrBaselineProposedValueList])
            finalAllAnrBaseline_df=allAnrBaseline_df.transpose()
            finalAllAnrBaseline_df.columns=['MO Class','Parameter','Proposed Value']
            # ********************************** ReportConfigEUtraBadCovPrim ***************************************#
            reportConfigEUtraBadCovPrim_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigEUtraBadCovPrim_df[['a2ThresholdRsrpPrim','a2ThresholdRsrqSec','triggerQuantityA2Prim','triggerQuantityA2Sec','hysteresisA2Prim','hysteresisA2Sec','timeToTriggerA2Prim','timeToTriggerA2Sec','filterCoefficientEUtraRsrp','sMeasure']]=[-122,-195,'0 (RSRP)','1 (RSRQ)',10,150,640,640,9,-80]
            reportConfigEUtraBadCovPrim_df['MO']=reportConfigEUtraBadCovPrim_df['CellName']
            finalReportConfigEUtraBadCovPrim_df=reportConfigEUtraBadCovPrim_df.reindex(columns=['MO','a2ThresholdRsrpPrim','a2ThresholdRsrqSec','triggerQuantityA2Prim','triggerQuantityA2Sec','hysteresisA2Prim','hysteresisA2Sec','timeToTriggerA2Prim','timeToTriggerA2Sec','filterCoefficientEUtraRsrp','sMeasure'])
            finalReportConfigEUtraBadCovPrim_df=finalReportConfigEUtraBadCovPrim_df.drop_duplicates()
            finalReportConfigEUtraBadCovPrim_df.reset_index(inplace=True,drop=True)
            # ************************************** ReportConfigA1Prim ********************************************#
            reportConfigA1Prim_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigA1Prim_df[['a1ThresholdRsrpPrim','a1ThresholdRsrqPrim','hysteresisA1Prim','timeToTriggerA1Prim']]=[-118,-30,10,640]
            reportConfigA1Prim_df['MO']=reportConfigA1Prim_df['CellName']
            finalReportConfigA1Prim_df=reportConfigA1Prim_df.reindex(columns=['MO','a1ThresholdRsrpPrim','a1ThresholdRsrqPrim','hysteresisA1Prim','timeToTriggerA1Prim'])
            finalReportConfigA1Prim_df=finalReportConfigA1Prim_df.drop_duplicates()
            finalReportConfigA1Prim_df.reset_index(inplace=True,drop=True)
            # *************************************** ReportConfigA1Sec ********************************************#
            reportConfigA1Sec_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigA1Sec_df[['a1ThresholdRsrpSec','a1ThresholdRsrqSec','hysteresisA1Sec','timeToTriggerA1Sec']]=[-44,-30,10,640]
            reportConfigA1Sec_df['MO']=reportConfigA1Sec_df['CellName']
            finalReportConfigA1Sec_df=reportConfigA1Sec_df.reindex(columns=['MO','a1ThresholdRsrpSec','a1ThresholdRsrqSec','hysteresisA1Sec','timeToTriggerA1Sec'])
            finalReportConfigA1Sec_df=finalReportConfigA1Sec_df.drop_duplicates()
            finalReportConfigA1Sec_df.reset_index(inplace=True,drop=True)
            # ********************************** ReportConfigEUtraIFBestCell ***************************************#
            reportConfigEUtraIFBestCell_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigEUtraIFBestCell_df[['a3offset','hysteresisA3','timeToTriggerA3','triggerQuantityA3']]=[30,10,320,'0 (RSRP)']
            reportConfigEUtraIFBestCell_df['MO']=reportConfigEUtraIFBestCell_df['CellName']
            finalReportConfigEUtraIFBestCell_df=reportConfigEUtraIFBestCell_df.reindex(columns=['MO','a3offset','hysteresisA3','timeToTriggerA3','triggerQuantityA3'])
            finalReportConfigEUtraIFBestCell_df=finalReportConfigEUtraIFBestCell_df.drop_duplicates()
            finalReportConfigEUtraIFBestCell_df.reset_index(inplace=True,drop=True)
            # **************************************** ReportConfigA5 **********************************************#
            reportConfigA5_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigA5_df[['a5Threshold1Rsrp','a5Threshold2Rsrp','hysteresisA5','timeToTriggerA5','triggerQuantityA5']]=[-100,-100,10,480,'0 (RSRP)']
            reportConfigA5_df['MO']=reportConfigA5_df['CellName']
            finalReportConfigA5_df=reportConfigA5_df.reindex(columns=['MO','a5Threshold1Rsrp','a5Threshold2Rsrp','hysteresisA5','timeToTriggerA5','triggerQuantityA5'])
            finalReportConfigA5_df=finalReportConfigA5_df.drop_duplicates()
            finalReportConfigA5_df.reset_index(inplace=True,drop=True)
            # ************************************** ReportConfigB2Utra ********************************************#
            reportConfigB2Utra_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigB2Utra_df[['b2Threshold1Rsrp','b2Threshold1Rsrq','b2Threshold2EcNoUtra','b2Threshold2RscpUtra']]=[-110,-195,-140,-109]
            reportConfigB2Utra_df['MO']=reportConfigB2Utra_df['CellName']
            finalReportConfigB2Utra_df=reportConfigB2Utra_df.reindex(columns=['MO','b2Threshold1Rsrp','b2Threshold1Rsrq','b2Threshold2EcNoUtra','b2Threshold2RscpUtra'])
            finalReportConfigB2Utra_df=finalReportConfigB2Utra_df.drop_duplicates()
            finalReportConfigB2Utra_df.reset_index(inplace=True,drop=True)
            # ************************************** ReportConfigB2Geran ********************************************#
            reportConfigB2Geran_df=lteData_df[lteData_df['lteSiteName']==siteName].copy()
            reportConfigB2Geran_df[['b2Threshold1Rsrp','b2Threshold1Rsrq','b2Threshold2Geran']]=[-110,-195,-101]
            reportConfigB2Geran_df['MO']=reportConfigB2Geran_df['CellName']
            finalReportConfigB2Geran_df=reportConfigB2Geran_df.reindex(columns=['MO','b2Threshold1Rsrp','b2Threshold1Rsrq','b2Threshold2Geran'])
            finalReportConfigB2Geran_df=finalReportConfigB2Geran_df.drop_duplicates()
            finalReportConfigB2Geran_df.reset_index(inplace=True,drop=True)
            # **************************************** Feature Baseline ********************************************#
            featureBaselineMoClassList=['CsfbToGeranUtran','Drx','IntraLTEHODataFwd','IntraLTEHODataFwd','MultiErabsPerUser','PmInitiatedUeMeasurements','InterFrequencyLTEHandover','CsfbToGeranUtran','MaximumCellRange','UlFss','WcdmaSessionContinuity','GsmSessionContinuity','EnhCellIdInTraces','QosAwareScheduler','Aisgv2FwDownload','TmaSupport','DlFss','Irc','AdvCellSup','Anr','PmInitiatedUeMeasurements','IntraLTEHODataFwd','DualAntDlPerfPkg','InterFrequencySessionContinuity','RetSupport','VswrSupervision','Drx','MultiErabsPerUser','Pfs','RetCascading','CsfbForLimitedDualRadioUE','RetConfigurationMgt','EventStreaming','Ailg','PtpFreq','PtpTime','DynamicQoSModification','DualAntDlPerfPkg','WcdmaHandover','WcdmaHandover','InterFrequencySessionContinuity','InterFrequencySessionContinuity','WcdmaSessionContinuity','WcdmaSessionContinuity','GsmSessionContinuity','GsmSessionContinuity','DynamicQoSModification','DynamicQoSModification']
            featureBaselineParameterList=['featureStateCsfbToGeranUtran','featureStateDrx','featureStateIntraLTEHODataFwd','featureStateIntraLTEHODataFwd','featureStateMultiErabsPerUser','featureStatePmInitiatedUeMeasurements','featureStateInterFrequencyLTEHandover','featureStateCsfbToGeranUtran','featureStateMaximumCellRange','featureStateUlFss','featureStateWcdmaSessionContinuity','featureStateGsmSessionContinuity','featureStateEnhCellIdInTraces','featureStateQosAwareScheduler','featureStateAisgv2FwDownload','featureStateTmaSupport','featureStateDlFss','featureStateIrc','featureStateAdvCellSup','featureStateAnr','featureStatePmInitiatedUeMeasurements','featureStateIntraLTEHODataFwd','featureStateDualAntDlPerfPkg','featureStateInterFrequencySessionContinuity','featureStateRetSupport','featureStateVswrSupervision','featureStateDrx','featureStateMultiErabsPerUser','featureStatePfs','featureStateRetCascading','featureStateCsfbForLimitedDualRadioUE','featureStateRetConfigurationMgt','featureStateEventStreaming','featureStateAilg','featureStatePtpFreq','featureStatePtpTime','featureStateDynamicQoSModification','featureStateDualAntDlPerfPkg','WcdmaHandoverId','featureStateWcdmaHandover','InterFrequencySessionContinuityId','featureStateInterFrequencySessionContinuity','WcdmaSessionContinuityId','featureStateWcdmaSessionContinuity','GsmSessionContinuityId','featureStateGsmSessionContinuity','DynamicQoSModificationId','featureStateDynamicQoSModification']
            featureBaselineProposedValueList=['1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)','1 (ACTIVATED)',0,1,0,0,1,1,0,1,0,0,0,0,0,0,1,1,1,0,1,0,1,1,0,0,0,1,1,0,1,0,1,'1 (ACTIVATED)',1,'0 (DEACTIVATED)',1,'1 (ACTIVATED)',1,'1 (ACTIVATED)',1,'1 (ACTIVATED)',1,'1 (ACTIVATED)']
            finalFeatureBaseline_df=pd.DataFrame([featureBaselineMoClassList,featureBaselineParameterList,featureBaselineProposedValueList])
            finalFeatureBaseline_df=finalFeatureBaseline_df.transpose()
            finalFeatureBaseline_df.columns=['MO Class','Parameter','Proposed Value']
            # ******************************************* BSC-AXEPARS **********************************************#
            bscAxepars={'CRESLTE':[1],'FASTRETURNLTE':[1],'LTEGSMNACC':[0]}
            finalBscAxepars_df=pd.DataFrame(data=bscAxepars)
            finalBscAxepars_df=finalBscAxepars_df.reindex(columns=['CRESLTE','FASTRETURNLTE','LTEGSMNACC'])
            # ******************************************* First-RLEFP **********************************************#
            firstRlefp_df=pd.DataFrame()
            tempFirstRlefp_df=neighbourData_df[(neighbourData_df['SourceSite']==siteName)&(neighbourData_df['DestinationSite']==siteName)].copy()
            tempFirstRlefp_df.reset_index(inplace=True,drop=True)
            tempFirstRlefp_df=tempFirstRlefp_df.merge(gsmData_df[['gsmSiteName','BSC']].copy(),how='inner',left_on='DestinationSite',right_on='gsmSiteName')
            tempFirstRlefp_df.rename(columns={'DestinationCellName':'Cell'},inplace=True)
            tempFirstRlefp_df=tempFirstRlefp_df[((tempFirstRlefp_df['Cell']).isin(list(gsmData_df['CellName']))&(tempFirstRlefp_df['BSC'].str[-1]=='E'))].copy()
            # for item in earfcnDlList:
            for item in list(lteFreq_df['EarfcnDl']):
                tempFirstRlefp_df['EARFCN']=item
                firstRlefp_df=pd.concat([firstRlefp_df,tempFirstRlefp_df],axis=0)
            if len(firstRlefp_df['Cell'])>0:firstRlefp_df['SCRIPT']='RLEFC:CELL='+firstRlefp_df['Cell']+',ADD,EARFCN='+firstRlefp_df['EARFCN']+';'
            else:firstRlefp_df['SCRIPT']=''
            finalFirstRlefp_df=firstRlefp_df.reindex(columns=['BSC','Cell','EARFCN','SCRIPT'])
            finalFirstRlefp_df['EARFCN']=finalFirstRlefp_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalFirstRlefp_df=finalFirstRlefp_df.drop_duplicates()
            finalFirstRlefp_df.reset_index(inplace=True,drop=True)
            # ******************************************* Second-RLRLP **********************************************#
            secondRlefp_df=firstRlefp_df[['BSC','Cell','EARFCN']].copy()
            secondRlefp_df[['FASTRETLTE','COVERAGEE']]=['ACTIVE','GOOD']
            if len(secondRlefp_df['Cell'])>0:
                secondRlefp_df['1. SCRIPT']='RLRLI:CELL='+secondRlefp_df['Cell']+';' 
                secondRlefp_df['2. SCRIPT']='RLRLC:CELL='+secondRlefp_df['Cell']+',EARFCN='+secondRlefp_df['EARFCN']+',COVERAGEE='+secondRlefp_df['COVERAGEE']+';'
            else:
                secondRlefp_df['1. SCRIPT']=''
                secondRlefp_df['2. SCRIPT']=''
            finalSecondRlefp_df=secondRlefp_df.reindex(columns=['BSC','Cell','FASTRETLTE','EARFCN','COVERAGEE','1. SCRIPT','2. SCRIPT'])
            finalSecondRlefp_df['EARFCN']=finalSecondRlefp_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalSecondRlefp_df=finalSecondRlefp_df.drop_duplicates()
            finalSecondRlefp_df.reset_index(inplace=True,drop=True)
            # ******************************************* Third-RLRLP **********************************************#
            thirdRlefp_df=firstRlefp_df[['BSC','Cell','EARFCN']].copy()
            thirdRlefp_df['MINCHBW']=2
            if len(thirdRlefp_df['Cell'])>0:thirdRlefp_df['SCRIPT']='RLESC:CELL='+thirdRlefp_df['Cell']+',EARFCN='+thirdRlefp_df['EARFCN']+',MINCHBW='+thirdRlefp_df['MINCHBW'].map(str)+';'
            else:thirdRlefp_df['SCRIPT']=''
            finalThirdRlefp_df=thirdRlefp_df.reindex(columns=['BSC','Cell','EARFCN','MINCHBW','SCRIPT'])
            finalThirdRlefp_df['EARFCN']=finalThirdRlefp_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalThirdRlefp_df=finalThirdRlefp_df.drop_duplicates()
            finalThirdRlefp_df.reset_index(inplace=True,drop=True)
            # ******************************************* Fourth-RLRLP **********************************************#
            fourthRlefp_df=firstRlefp_df[['BSC','Cell','EARFCN']].copy()
            fourthRlefp_df[['PRIOCR','RATPRIO','MEASTHR','PRIOTHR','HPRIO','TRES','RATPRIO2','HPRIOTHR','LPRIOTHR','QRXLEVMINE']]=['1 (ON)',1,1,2,0,0,6,10,10,5]
            fourthRlefp_df['FINAL SCRIPT']='RLSRI:CELL='+fourthRlefp_df['Cell']+';' 
            if len(thirdRlefp_df['Cell'])>0:
                fourthRlefp_df['1. SCRIPT']='RLSRC:CELL='+fourthRlefp_df['Cell']+',RATPRIO='+fourthRlefp_df['RATPRIO'].map(str)+',MEASTHR='+fourthRlefp_df['MEASTHR'].map(str)+',PRIOTHR='+fourthRlefp_df['PRIOTHR'].map(str)+',HPRIO='+fourthRlefp_df['HPRIO'].map(str)+',TRES='+fourthRlefp_df['TRES'].map(str)+';' 
                fourthRlefp_df['2. SCRIPT']='RLSRC:CELL='+fourthRlefp_df['Cell']+',EARFCN='+fourthRlefp_df['EARFCN']+',RATPRIO='+fourthRlefp_df['RATPRIO2'].map(str)+',HPRIOTHR='+fourthRlefp_df['HPRIOTHR'].map(str)+',LPRIOTHR='+fourthRlefp_df['LPRIOTHR'].map(str)+',QRXLEVMINE='+fourthRlefp_df['QRXLEVMINE'].map(str)+';' 
            else:
                fourthRlefp_df['1. SCRIPT']=''
                fourthRlefp_df['2. SCRIPT']=''
            finalFourthRlefp_df=fourthRlefp_df.reindex(columns=['BSC','Cell','PRIOCR','FINAL SCRIPT','RATPRIO','MEASTHR','PRIOTHR','HPRIO','TRES','1. SCRIPT','EARFCN','RATPRIO2','HPRIOTHR','LPRIOTHR','QRXLEVMINE','2. SCRIPT'])
            finalFourthRlefp_df['EARFCN']=finalFourthRlefp_df['EARFCN'].apply(lambda x:float(x) if isDecimal(x) else x)
            finalFourthRlefp_df=finalFourthRlefp_df.drop_duplicates()
            finalFourthRlefp_df.reset_index(inplace=True,drop=True)
            # ******************************************************************************************************#
            # ******************************************************************************************************#
            with pd.ExcelWriter(lteCddAddress,engine='xlsxwriter') as writer:
                finalEutranCellFDD_df.to_excel(writer,sheet_name='EUtranCellFDD',index=False)
                finalReportConfigEUtraBestCell_df.to_excel(writer,sheet_name='ReportConfigEUtraBestCell',index=False)
                finalUeMeasControl_df.to_excel(writer,sheet_name='UeMeasControl',index=False)
                finalENodeBFunction_df.to_excel(writer,sheet_name='ENodeBFunction',index=False)
                finalSectorCarrier_df.to_excel(writer,sheet_name='SectorCarrier',index=False)
                finalSectorEquipmentFunction_df.to_excel(writer,sheet_name='SectorEquipmentFunction',index=False)
                finalDualAntDlPerfPkg_df.to_excel(writer,sheet_name='DualAntDlPerfPkg',index=False)
                finalWcdmaHandover_df.to_excel(writer,sheet_name='WcdmaHandover',index=False)
                finalWcdmaSessionContinuity_df.to_excel(writer,sheet_name='WcdmaSessionContinuity',index=False)
                finalGsmSessionContinuity_df.to_excel(writer,sheet_name='GsmSessionContinuity',index=False)
                finalDynamicQoSModification_df.to_excel(writer,sheet_name='DynamicQoSModification',index=False)
                finalEutranFrequency_df.to_excel(writer,sheet_name='EUtranFrequency',index=False)
                finalEUtranFreqRelation_df.to_excel(writer,sheet_name='EUtranFreqRelation',index=False)
                finalEutranCellRelation_df.to_excel(writer,sheet_name='EUtranCellRelation',index=False)
                finalUtranFrequency_df.to_excel(writer,sheet_name='UtranFrequency',index=False)
                finalUtranFreqRelation_df.to_excel(writer,sheet_name='UtranFreqRelation',index=False)
                finalGeranFreqGroup_df.to_excel(writer,sheet_name='GeranFreqGroup',index=False)
                finalGeranFrequency_df.to_excel(writer,sheet_name='GeranFrequency',index=False)
                finalGeranFreqGroupRelation_df.to_excel(writer,sheet_name='GeranFreqGroupRelation',index=False)
                finalAllAnrBaseline_df.to_excel(writer,sheet_name='ALL ANR BASELINE',index=False)
                finalReportConfigEUtraBadCovPrim_df.to_excel(writer,sheet_name='ReportConfigEUtraBadCovPrim',index=False)
                finalReportConfigA1Prim_df.to_excel(writer,sheet_name='ReportConfigA1Prim',index=False)
                finalReportConfigA1Sec_df.to_excel(writer,sheet_name='ReportConfigA1Sec',index=False)
                finalReportConfigEUtraIFBestCell_df.to_excel(writer,sheet_name='ReportConfigEUtraIFBestCell',index=False)
                finalReportConfigA5_df.to_excel(writer,sheet_name='ReportConfigA5',index=False)
                finalReportConfigB2Utra_df.to_excel(writer,sheet_name='ReportConfigB2Utra',index=False)
                finalReportConfigB2Geran_df.to_excel(writer,sheet_name='ReportConfigB2Geran',index=False)
                finalFeatureBaseline_df.to_excel(writer,sheet_name='Feature Baseline',index=False)
                finalBscAxepars_df.to_excel(writer,sheet_name='BSC-AXEPARS',index=False)
                finalFirstRlefp_df.to_excel(writer,sheet_name='First-RLEFP',index=False)
                finalSecondRlefp_df.to_excel(writer,sheet_name='Second-RLEFP',index=False)
                finalThirdRlefp_df.to_excel(writer,sheet_name='Third-RLEFP',index=False)
                finalFourthRlefp_df.to_excel(writer,sheet_name='Fourth-RLEFP',index=False)
            lteMsg='ResponceOK.'
        else:lteMsg=ericssonLteCDDEmpty(siteName,lteCddAddress)
        return(lteMsg)
    except:return('ValueError')
def ericssonGsmCGI(siteName:str,gsmCgiAddress:str,siteDataDict:list,gsmDataDict:list):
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
def ericssonUmtsCGI(siteName:str,umtsCgiAddress:str,siteDataDict:list,umtsDataDict:list):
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
def tehranEricssonCDD(folderAddress:str,mongoDbDataBaseUrl:str,provinceName:str,cddTypeList:list,siteName:list):
    try:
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
            lteFddTxtAddress='{}/{}/TH5L{}.txt'.format(folderAddress,folderName,item[2:])
            lteFddTxtFileName='TH5L{}.txt'.format(item[2:])
            lteTddTxtAddress='{}/{}/THDL{}.txt'.format(folderAddress,folderName,item[2:])
            lteTddTxtFileName='THDL{}.txt'.format(item[2:])
            gsmCGIAddress='{}/{}/gsmCGI({}).xlsx'.format(folderAddress,folderName,item)
            gsmCGIFileName='gsmCGI({}).xlsx'.format(item)
            umtsCGIAddress='{}/{}/umtsCGI({}).xlsx'.format(folderAddress,folderName,item)
            umtsCGIAFileName='umtsCGI({}).xlsx'.format(item)
            neighbourData_df=pd.DataFrame(list(myclient[dbName]['Neighbour'].find({'$or':[{'SourceSite':item},{'DestinationSite':item}]},{'_id':False,'SourceSite':True,'SourceCellName':True,'DestinationCellName':True,'DestinationSite':True})))
            neighbourData_df=neighbourData_df.reindex(columns=['SourceSite','SourceCellName','DestinationCellName','DestinationSite'])
            neighbourData_df=neighbourData_df.drop_duplicates()
            neighbourData_df.reset_index(inplace=True,drop=True)
            if len(neighbourData_df)>0:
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
                    gsmVendorName_df=gsmData_df[((gsmData_df['gsmSiteName']==str(item))&(gsmData_df['BSC'].str[-1]=='E')&(gsmData_df['PlanStatus']==True))].copy()
                    gsmVendorName_df.reset_index(inplace=True,drop=True)
                    if len(gsmVendorName_df)>0:ericssonGsmCDD(item,gsmCddAddress,neighbourDataDict,siteDataDict,gsmDataDict,umtsDataDict,lteDataDict,umtsFreqDict,urfcnDlList,urfcnUlList,lteFreqDict,earfcnDlList,earfcnUlList)
                    else:ericssonGsmCDDEmpty(item,gsmCddAddress)
                else:ericssonGsmCDDEmpty(item,gsmCddAddress)
                gsmCddList.append(gsmCddFileName)
            if 'UMTS' in cddTypeList:
                if len(umtsData_df)>0:
                    umtsVendorName_df=umtsData_df[((umtsData_df['umtsSiteName']==str(item))&(umtsData_df['RNC'].str[-1]=='E')&(umtsData_df['PlanStatus']==True))].copy()
                    umtsVendorName_df.reset_index(inplace=True,drop=True)
                    if len(umtsVendorName_df)>0:ericssonUmtsCDD(item,umtsCddAddress,neighbourDataDict,siteDataDict,gsmDataDict,umtsDataDict,lteDataDict,umtsFreqDict,urfcnDlList,urfcnUlList,lteFreqDict,earfcnDlList,earfcnUlList)
                    else:ericssonUmtsCDDEmpty(item,umtsCddAddress)
                else:ericssonUmtsCDDEmpty(item,umtsCddAddress)
                umtsCddList.append(umtsCddFileName)
            if 'LTE' in cddTypeList:
                if len(lteData_df)>0:
                    lteVendorName_df=lteData_df[((lteData_df['lteSiteName']==str(item))&(lteData_df['Vendor']=='Ericsson')&(lteData_df['PlanStatus']==True))].copy()
                    lteVendorName_df.reset_index(inplace=True,drop=True)
                    if len(lteVendorName_df)>0:ericssonLteCDD(item,lteCddAddress,neighbourDataDict,siteDataDict,gsmDataDict,umtsDataDict,lteDataDict,umtsFreqDict,urfcnDlList,urfcnUlList,lteFreqDict,earfcnDlList,earfcnUlList,lteFddTxtAddress,lteTddTxtAddress)
                    else:ericssonLteCDDEmpty(item,lteCddAddress)
                else:ericssonLteCDDEmpty(item,lteCddAddress)
                lteCddList.append(lteCddFileName)
            if 'CGI2G' in cddTypeList:
                if len(gsmData_df)>0:ericssonGsmCGI(item,gsmCGIAddress,siteDataDict,gsmDataDict)
                else:ericssonGsmCGIEmpty(item,gsmCGIAddress)
                gsmCgiList.append(gsmCGIFileName)
            if 'CGI3G' in cddTypeList:
                if len(umtsData_df)>0:ericssonUmtsCGI(item,umtsCGIAddress,siteDataDict,umtsDataDict)
                else:ericssonUmtsCGIEmpty(item,umtsCGIAddress)
                umtsCgiList.append(umtsCGIAFileName)
        # shutil.make_archive('{}/{}'.format(folderAddress,folderName),'zip','{}/{}'.format(folderAddress,folderName))
        return('ResponceOK')
    except:return('ValueError')

# st = time.time()
# # x=tehranEricssonCDD('Export/CDD','mongodb://localhost:27017/','Tehran',['GSM','UMTS','LTE','CGI2G','CGI3G'],['th1053'])
# x=tehranEricssonCDD('Export/CDD','mongodb://localhost:27017/','Tehran',['UMTS','LTE','CGI3G'],['th5637'])
# # x=tehranEricssonCDD('testFolder/1053','mongodb://172.27.131.98:27017/','TehranPlanningDB',['GSM','UMTS','LTE','GSMCGI','UMTSCGI'],['th8484'])
# # x=tehranEricssonCDD('testFolder','mongodb://172.27.131.98:27017/','Tehran',['GSM','UMTS','LTE','GSMCGI','UMTSCGI'],['th1053','th1053','th0001','th0002','th0003','th0004','th0005','th0006','th0007','th0008','th0009','th0010','th1053','th1053'])
# print(x)
# print(time.time()-st)

from app.utils.files import list_dir, make_archive
from app.utils.files import send_from_directory
from fastapi import HTTPException
import os


async def download(query):
    huaweiCmFileType=['huaweiLteToGeranRelation','huaweiLteToUtranRelation','huaweiLteToLteRelation','huaweiTddFrameAudit','huaweiPciAudit','huaweiLteToGsmUmtsParameter','huaweiSrvccParameter','huaweiMmeAudit','huaweiIdleMobilityParameter','huaweiTacLacMapping','huaweiIbs','huaweiCsfbParameter','huaweiNrAnchoringParameter','huaweiCaParameter','huaweiVolteParameter','huaweiUmtsToGsmRelation','huaweiUmtsToLteRelation','huaweiUmtsIntraFreqRelation','huaweiUmtsInterFreqRelation','huaweiRtwpParameter','huaweiHandoverParameter','huaweiRncLevelParameter','huaweiUmtsCellLevelParameter','huaweiGsmCellLevelParameter','huaweiGsmToLteRelation','huaweiGsmToUmtsRelation','huaweiNFreqRelation','huaweiConnectedModParameter','huaweiMissingAnchor','huaweiRetParameter','nrx2','nrx2MissingAbnormal','huaweiCellAudit','huaweiOverlapIndicatorAudit','huaweiCrsPortMapAudit']
    ericssonCmFileType=['ericssonRetParameter','ericssonMasterDB','ericssonBoardCapabilityParameter','ericssonLteCaAudit','ericssonCsfbParameter','ericssonEnodeBFunctionParameter','ericssonEutranCellParameter','ericssonLteToGeranRelation','ericssonLteToGsmUmtsParameter','ericssonLteToLteRelation','ericssonLteToUtranRelation','ericssonMmeAudit','ericssonCellAudit','ericssonSrvccParameter','ericssonVolteParameter','ericssonMissingAnchor','lteTermpointToENB','nrTermpointToGNB','ericssonExternalMIMOParameter','ericssonRimParameter','ericssonNoOfTxParameter','ericssonBscExternalCellParameter','ericssonUmtsToGsmRelation','ericssonUmtsToUmtsRelation','ericssonAbnormalX2Audit']
    cmripoType=['ericssonUmtsCellStatus','ericssonGsmCellStatus','networkUmtsPscConflict','networkGsmBcchConflict','networkGsmCoFreqConflict']
    huaweiPsFileType=['huaweiPsCrsPortMapAudit','huaweiPsPADicrepancyAudit','huaweiPsOverlapIndicatorAudit','huaweiPsCellDiscrepancyAudit','huaweiPsRetAudit','huaweiPsVolteFeatureAudit','huaweiOverDistanceLteToLteRelation','huaweiAntennaStudy','huaweiOverDistanceNrToNrRelation','huaweiOverDistanceLteToNrRelation']
    ericssonPsFileType=['ericssonEndcParaDicrepancyAudit','ericssonOverDistanceLteToLteRelation','ericssonAntennaStudy','ericssonPZero','ericssonTacLacMapping','ericssonLteToUmtsPSCConflict','ericssonTermPointToGNB','TddSync']
    ericssonGsmFileType=['']
    fileType=query['fileType']
    if fileType=='siteDataExport':
        fileName=await list_dir(os.getcwd()+'/Export/SiteData/{}'.format(query['folderName']))
        return await send_from_directory(os.getcwd()+'/Export/SiteData/{}'.format(query['folderName']),fileName[0])
    elif fileType=='cellIDExport':
        fileName=await list_dir(os.getcwd()+'/Export/CellID/{}'.format(query['folderName']))
        return await send_from_directory(os.getcwd()+'/Export/CellID/{}'.format(query['folderName']),fileName[0])
    elif fileType=='borderKml':
        return await send_from_directory(os.getcwd()+'/Export/Border/{}'.format(query['provinceName']),'{}.kml'.format(query['fileName']))
    elif fileType=='routeKmlExport':
        return await send_from_directory(os.getcwd()+'/Export/Route','{}.kml'.format(query['fileName']))
    elif fileType=='kmlExport':
        kmlType=query['kmlType']
        if (kmlType=='kmlGenerate'):
            folderName=query['folderName']
            return await send_from_directory(os.getcwd()+'/Export/Kml','{}.zip'.format(folderName))
    elif fileType=='epDataExport':
        folderName=query['folderName']
        fileNameList=await list_dir(os.getcwd()+'/Export/EP/{}'.format(query['folderName']))
        await make_archive(os.getcwd()+'/Export/EP/{}/{}'.format(query['folderName'],str(fileNameList[0]).split('.')[0]),'zip',os.getcwd()+'/Export/EP/{}'.format(query['folderName']),fileNameList[0])
        fileNameList=await list_dir(os.getcwd()+'/Export/EP/{}'.format(query['folderName']))
        for item in fileNameList:
            if item.split('.')[1]=='zip':fileName=item
        return await send_from_directory(os.getcwd()+'/Export/EP/{}'.format(query['folderName']),fileName)
    elif fileType=='cellFileDataExport':
        folderName=query['folderName']
        fileNameList=await list_dir(os.getcwd()+'/Export/CellFile/{}'.format(query['folderName']))
        await make_archive(os.getcwd()+'/Export/CellFile/{}/{}'.format(query['folderName'],str(fileNameList[0]).split('.')[0]),'zip',os.getcwd()+'/Export/CellFile/{}'.format(query['folderName']),fileNameList[0])
        fileNameList=await list_dir(os.getcwd()+'/Export/CellFile/{}'.format(query['folderName']))
        for item in fileNameList:
            if item.split('.')[1]=='zip':fileName=item
        return await send_from_directory(os.getcwd()+'/Export/CellFile/{}'.format(query['folderName']),fileName)
    elif fileType=='cellRefDataExport':
        folderName=query['folderName']
        fileNameList=await list_dir(os.getcwd()+'/Export/CellRef/{}'.format(query['folderName']))
        await make_archive(os.getcwd()+'/Export/CellRef/{}/{}'.format(query['folderName'],str(fileNameList[0]).split('.')[0]),'zip',os.getcwd()+'/Export/CellRef/{}'.format(query['folderName']),fileNameList[0])
        fileNameList=await list_dir(os.getcwd()+'/Export/CellRef/{}'.format(query['folderName']))
        for item in fileNameList:
            if item.split('.')[1]=='zip':fileName=item
        return await send_from_directory(os.getcwd()+'/Export/CellRef/{}'.format(query['folderName']),fileName)
    elif fileType=='cddExport':
        return await send_from_directory(os.getcwd()+'/Export/CDD','{}.zip'.format(query['folderName']))
    elif fileType=='NrToNrRelationCommand':
        return await send_from_directory(os.getcwd()+'/Export/NrToNrRelationCommand','{}.zip'.format(query['folderName']))
    elif fileType=='NrAnchoringFileExport':
        return await send_from_directory(os.getcwd()+'/Export/CM/Huawei/NrAnchoring','{}.zip'.format(query['folderName']))
    elif fileType in huaweiPsFileType:
        return await send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(query['folderName']))
    elif fileType in ericssonPsFileType:
        return await send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(query['folderName']))
    elif fileType in ericssonGsmFileType:
        return await send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(query['folderName']))
    elif fileType=='ericssonPlanningSchima':
        return await send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(query['folderName']))
    elif fileType in huaweiCmFileType:
        return await send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(query['folderName']))
    elif fileType in ericssonCmFileType:
        return await send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(query['folderName']))
    elif fileType in cmripoType:
        return await send_from_directory(os.getcwd()+'/Export/temp','{}.zip'.format(query['folderName']))
    elif fileType in ['ericssonModernization','huaweiModernization']:
        return await send_from_directory(os.getcwd()+'/Export/Modernization','{}.zip'.format(query['fileName']))
    elif fileType=='ericssonPciAudit':
        return await send_from_directory(os.getcwd()+'/Export/CM/Ericsson/PciAudit','{}.zip'.format(query['folderName']))
    elif fileType=='ericssonTddFrameAudit':
        return await send_from_directory(os.getcwd()+'/Export/CM/Ericsson/TddFrameAudit','{}.zip'.format(query['folderName']))
    elif fileType=='carrierAggCommand':
        return await send_from_directory(os.getcwd()+'/Export/CM/Huawei/CA','{}.zip'.format(query['folderName']))
    elif fileType=='rawDumpAudit':
        return await send_from_directory(os.getcwd()+'/Export/RawDump/{}_{}'.format(query['vendorName'],query['cmDate']),'{}.zip'.format(query['moName']))
    elif fileType=='cellToCellComparison':
        return await send_from_directory(os.getcwd()+'/Export/CellToCellComparison','{}.zip'.format(query['folderName']))
    elif fileType=='cellIn2DateComparison':
        return await send_from_directory(os.getcwd()+'/Export/CellIn2DateComparison','{}.zip'.format(query['folderName']))
    elif fileType=='kpiData':
        return await send_from_directory(os.getcwd()+'/Export/KPIData','{}.csv'.format(query['folderName']))
    elif fileType=='ericssonNiActivity':
        return await send_from_directory(os.getcwd()+'/Export/niActivity','{}.zip'.format(query['folderName']))
    elif fileType=='logExport':
        return await send_from_directory(os.getcwd()+'/Export/Log','{}.csv'.format(query['fileName']))
    raise HTTPException(404, "Unknown file type")

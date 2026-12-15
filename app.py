import warnings
warnings.filterwarnings('ignore')
# from waitress import serve
import os,sys,jwt,pymongo,uuid,shutil,json,pathlib,zipfile
import pickle
from shapely.geometry import Polygon
import pandas as pd
from flask import Flask,request,Response,send_from_directory,send_file
from flask_cors import CORS
from gevent.pywsgi import WSGIServer
from datetime import datetime
from script.actionLog import createActionLog,updateActionLog,exportActionLog
from script.login import loginRegister
from script.siteData import siteDataFileImport,cellDataModifi,cellIdFileImport,siteNameListExport,siteDataFileExport,cellIdFileExport,cellDataRemove,cellIDDataRemove,cellNeighbourDataRemove
from script.cddEricssonOld import tehranEricssonCDD
from script.cddHuawei import tehranHuaweiCDD
from script.layerExport import siteNameListLayerExport#,siteDataAllLayerExport
from script.siteDataLayerExport import siteDataAllLayerExport,planningSectorDataExport,planningSiteAllSectorDataExport
from script.dt import epExport,cellFileExport,cellRefExport
from script.kml import kmlExport#,kmlSiteNameListExport
from script.PLNNeighbour import planinngNeigbourJsonExport,planinngNeigbourJsonEdit
from script.atoll import tehranAtollFileExport
from script.PlanningIBSTrackerExport import PlanningIBSDumpTemplatePrepareData
# Aras
from script.ArasData import imageCategoryExport,imageExport,arasImageExportFile,arasLocationExportFile
# Huawei
from script.cmHuaweiNrToNrRelation import nrToNrRelation
from script.cmHuaweiNrToLteAnchering import nrAnchoring,nrAnchoringFileExport
from script.cmHuaweiGeranRelatin import cmHuaweiGeranRelation
from script.cmHuaweiUtranRelation import cmHuaweiUtranRelation
from script.cmHuaweiTddFrameAudit import cmHuaweiTddFrameAudit
from script.cmHuaweiLteToLteRelation import cmHuaweiLteToLteRelation
from script.cmHuaweiPciAudit import cmHuaweiPciAudit
from script.cmHuaweiIdleMobilityParameterDiscrepancy import cmHuaweiIdleMobilityParameter
from script.cmHuaweiLteToGsmUmtsParameterDiscrepancy import cmHuaweiLteToGsmUmtsParameter
from script.cmHuaweiSrvccParameterDiscrepancy import cmHuaweiSrvccParameter
from script.cmHuaweiTacLacMappingAudit import cmHuaweiTacLacMappingAudit
from script.cmHuaweiCsfbParameterDiscrepancy import cmHuaweiCsfbParameter
from script.cmHuaweiMmeDescrapency import cmHuaweiMmeIPAudit
from script.cmHuaweiNFreqRelationDiscrepancy import cmHuaweiNFreqRelation
from script.cmHuaweiConnectedModeParameterDiscrepancy import cmHuaweiConnectedModeParameter
from script.cmHuaweiCA import cmHuaweiCaRelationCommand,cmHuaweiCADiscrepancy
from script.cmHuaweiCAParameterDiscrepancy import cmHuaweiCaDiscrepancy
from script.cmHuaweiVolteParameterDiscrepancy import cmHuaweiVolteDiscrepancy
from script.rawDump import cmHuaweiRawDumpExport,cmDateExport,cmMoNameExport,cmHuaweiLteCellToCellCompare,cmHuaweiLteCellIn2DateCompare,cmMoExportTable
from script.cmHuaweiNrAnchoringParameterAudit import cmHuaweiNrAnchoringParameterAudit
from script.cmHuaweiIbsAudit import cmHuaweIbsAudit
from script.cmHuaweiMissingAnchorAudit import cmHuaweiMissingAnchorCommand
from script.cmHuaweiLteCellAudit import cmHuaweiLteCellDiscrepancy
from script.cmHuaweiLteOverlapIndicatorAudit import cmHuaweiLteOverlapIndicatorDiscrepancy
# from script.cmHuaweiLteCrsPortMapAudit import cmHuaweiLteCrsPortMapDiscrepancy
# from script.cmHuaweiLtePAAudit import cmHuaweiLtePADiscrepancy

from script.cmHuaweiPsFunctions import cmHuaweiPsFunction
from script.cmEricssonPsFunctions import cmEricssonPsFunction

from script.cmHuaweiLteBaseLineCreator import cmHuaweiFddBaseLineCreate,cmHuaweiTddBaseLineCreate
from script.cmHuaweiNrBaseLineCreator import cmHuaweiNrBaseLineTacData,cmHuaweiNrBaseLinePCIData,cmHuaweiBaseLineCreate,cmHuaweiOverLayerBaseLineCreate
from script.cmEricssonBaseLineCreator import cmEricssonBaseLineCreate

from script.ltePsDashboard import ltePsSiteKmlJsonCreate,ltePsTrafficLastDataExport,ltePsThroughputLastDataExport,ltePsKpiDataGraph,ltePsPPMDataGraph,ltePsMimoDataExport,ltePsFreqDataExport,ltePsCellFddTddTypeDataExport,ltePsAvailableSiteDataExport,ltePsAvailableSiteDataGraph,ltePsTopSectorDataExport,ltePsTrafficKmlJsonCreate,ltePsTrafficHeatmapJsonCreate,ltePsLegendDataExport,ltePsNeNameListExport,ltePsMiMoListExport,ltePsDlBandWidthListExport
from script.nrShare2 import nrShareNrSiteKmlJsonCreate2,nrShareKmlJsonCreate2,nrShareHeatmapJsonCreate2,legendDataExport,nrShareNeNameListExport2,nrshareDataGraph2,nrShareSiteCountListExport2,nrShareSiteDataGraph2,nrShareLastDataExport2,nrShareLastSiteDataExport2,nrbestWorstSectorTableDataExport2,nrShareSelectedKpiLastDataExport2,nrShareSelectedKpiNeNameListExport2,nrShareSelectedKpiDataGraph2,nrShareThroughputLastDataExport2,nrShareSyncDataExport2,nrShareMimoDataExport2,nrShareinitFreqDataExport2,nrShareFreqDataExport2
from script.DTDashbourd import dtSectorDataToJsonLayer,dtRawDataToJsonLayer,dtRawDataLegend,dtCarrierRawDataToJson,dtPCIRawDataToJson,dtKpiPerDistanceGraph,dtCountOfEachKpiValueGraph,dtRawDataToCsvExport,dtRawDataImport
# from script.cmHuaweiRetParameterDiscrepancy import cmHuaweiRetParameter
# from script.cmHuaweiPsMasterDb import cmHuaweiPsMasterDbExport
from script.termPointAndX2 import nrX2LayerExport,nrX2FileExport,nrX2MissingAbnormalFileExport,lteTermpointENBLayerExport,lteTermpointENBFileExport,lteTermpointGNBLayerExport,lteTermpointGNBFileExport,x2DataFileImport

from script.cmHuaweiCSUmtsCellLevelDiscrepancy import cmHuaweiCSUmtsCellLevel
from script.cmHuaweiCSRncLevelDiscrepancy import cmHuaweiCSRncLevel
from script.cmHuaweiCSHandoverDiscrepancy import cmHuaweiCSHandover
from script.cmHuaweiCSRtwpDiscrepancy import cmHuaweiCSRtwp
from script.cmHuaweiCSUmtsInterFreqRelation import cmHuaweiCSUmtsInterFreqRelation
from script.cmHuaweiCSUmtsIntraFreqRelation import cmHuaweiCSUmtsIntraFreqRelation
from script.cmHuaweiCSUmtsToLteRelation import cmHuaweiCSUmtsToLteRelation
from script.cmHuaweiCSUmtsToGsmRelation import cmHuaweiCSUmtsToGsmRelation

from script.cmHuaweiCSGsmCellLevelDiscrepancy import cmHuaweiCSGsmCellLevel
from script.cmHuaweiCSGsmToLteRelation import cmHuaweiCSGsmToLteRelation
from script.cmHuaweiCSGsmToUmtsRelation import cmHuaweiCSGsmToUmtsRelation
from script.huaweiGsmService import cmHuaweiGsmMasterDbExport
# Ericsson
from script.cmEricssonPciRachAudit import cmEricssonPciRachParameter
from script.cmEricssonTddFrameAudit import cmEricssonTddFrameAudit
from script.cmEricssonLteToLteRelation import cmEricssonLteToLteRelationAudit
from script.cmEricssonLteToUtranRelation import cmEricssonLteToUtranRelationAudit
from script.cmEricssonLteToGeranRelation import cmEricssonLteToGeranRelationAudit
from script.cmEricssonCARelation import cmEricssonCAAudit
from script.cmEricssonMasterDBExport import cmEricssonMasterDBExport
from script.cmEricssonLteToGsmUmtsParameterDiscrepancy import cmEricssonLteToGsmUmtsAudit
from script.cmEricssonMmeDescrapency import cmEricssonMmeIPAudit
from script.cmEricssonLteCellAudit import cmEricssonLteCellDiscrepancy
from script.cmEricssonFeatureStateDescrapency import cmEricssonFeatureAuditAudit
from script.cmEricssonSrvccParameterDiscrepancy import cmEricssonSrvccParameter
from script.cmEricssonVolteParameterDiscrepancy import cmEricssonVolteParameter
from script.cmEricssonRetParameterDiscrepancy import cmEricssonRetParameter
from script.cmEricssonRimParameterDiscrepancy import cmEricssonRimParameter
from script.cmEricssonAbnormalX2Discrepancy import cmEricssonAbnormalX2Check
from script.cmEricssonExternalMimoParameterDiscrepancy import cmEricssonExternalMimoParameter
from script.cmEricssonCsfbParameterDiscrepancy import cmEricssonCsfbParameter
from script.cmEricssonEnodeBFunctionParameterDiscrepancy import cmEricssonEnodeBFunctionParameter
from script.cmEricssonBoardCapabilityAudit import cmEricssonBoardCapabilityParameter
from script.cmEricssonEutranCellAudit import cmEricssonEutranCellParameter
from script.cmEricssonMissingAnchorAudit import cmEricssonMissingAnchorCommand
from script.niActivityAddLayerAddSector import niActivityAddLayerSector,niActivityDateListExport

from script.cmEricssonNoOfTxDiscrepancy import cmEricssonNoOfTxParameter
from script.cmEricssonBscExternalCellDiscrepancy import cmEricssonBscExternalCellParameter

from script.cmEricssonUmtsToUmtsRelation import cmEricssonUmtsToUmtsRelationAudit
from script.cmEricssonUmtsToGsmRelation import cmEricssonUmtsToGsmRelationAudit
from script.cmgsmUmtsCellStatus import cmEricssonGsmCellStatus,cmEricssonUmtsCellStatus,cmEricssonGsmMasterDbExport

from script.cmUmtsPscConflictDiscrepancy import cmNetworkUmtsPscConflict
from script.cmGsmBcchConflictDiscrepancy import cmNetworkGsmBcchConflict
from script.cmGsmCoFreqConflictDiscrepancy import cmNetworkGsmCoFreqConflict

# # from script.kmlAndLayerExport import siteLayerExport,gsmLayerExport,umtsLayerExport,lteLayerExport,nrLayerExport,repeaterLayerExport,gsmSectorDataExport,umtsSectorDataExport,lteSectorDataExport,nrSectorDataExport,generalKmlExport,totalKmlExport
from script.pscPciAfpPrach import pscCodeReuse,pscCodeAssign,pciCodeReuse,pciCodeAssign
from script.route import nonProvinceRouteExport
from script.heatmap import heatmapKpiList,heatmapKmlSetLegend,kpiProcess,parsKpiNameList,sectorKpiProcessTest,cellKpiProcessTest,sectorKpiProcess,cellKpiProcess
# from script.heatmap import kpiProcess1,heatmapKpiList,heatmapKmlSetLegend,kpiProcess,parsKpiNameList
# from script.heatmapFinal import cellLevelHourlyKpiProccess
from script.heatmapFinal2 import cellLevelHourlyKpiProccess,sectorLevelHourlyKpiProccess
# from script.kpiExport import ExportKpiGraph #,ExportCellNameForKpi
from script.kpiExport2 import exportCellNameForKpi,exportKpiForGraph

from script.exportKPI import kpiDataExport
from script.psShare import psShareDataExport
# from script.overshoot import taDateListExort #,huaweiTAJsonData
from script.overShootServicesold import huaweiTAJsonData,taDateListExort
from script.overShootServices import timingAdvanceDateListExort,timingAdvanceDateaLayerExort
from script.lteHandover import lteHandovercellToSectorJson

from script.cmdbChange import dropMongoCmData
from script.powerBI import PowerSiteData
from script.demElevation import demElevationProfileExport,getPointElevationData

from script.huaweiLoadBalancingPayloadWithIntra import huaweiLoadBalancingBaseOnPayloadBH
from script.ericssonLoadBalancingPayloadWithIntra import ericssonLoadBalancingBaseOnPayloadBH
from script.ericssonModernization import ericssonModernization
from script.huaweiModernization import huaweiModernization
from script.siteToSiteDistance import siteToSiteDistanceCalculator

# hostName=ifcfg.interfaces()['Wireless LAN adapter Wi-Fi']['inet']
# hostName='localhost'
# hostName='172.27.131.98'
hostName='0.0.0.0'
port=7000
print(hostName,port)
app=Flask(__name__)
CORS(app)
mongoStatus=True
serverErrorMsg='Server Error: An unexpected condition prevented the server from fulfilling the request.\nPlease contact Ghasem Yari (Ghasem.Yari@nak-mci.ir, 09907616282) for support.'
mongoDBErrorMsg='\033[91m***************************************** Mongo DB Connection Error!... *****************************************\033]0m'
mongoDbDataBaseUrl='mongodb://localhost:27017/'
# mongoDbDataBaseUrl='mongodb://172.27.131.98:27017/'
myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
routeDaata=pickle.load(open('GeoData/countryRoadData.alireza','rb'))
if not os.path.exists(os.getcwd()+'/tempImport'):os.makedirs(os.getcwd()+'/tempImport')
if not os.path.exists(os.getcwd()+'/UploadedBackup/SiteData'):os.makedirs(os.getcwd()+'/UploadedBackup/SiteData')
if not os.path.exists(os.getcwd()+'/UploadedBackup/CellID'):os.makedirs(os.getcwd()+'/UploadedBackup/CellID')
if not os.path.exists(os.getcwd()+'/Export/Layer'):os.makedirs(os.getcwd()+'/Export/Layer')
if not os.path.exists(os.getcwd()+'/Export/Route'):os.makedirs(os.getcwd()+'/Export/Route')
if not os.path.exists(os.getcwd()+'/Export/Kml'):os.makedirs(os.getcwd()+'/Export/Kml')
if not os.path.exists(os.getcwd()+'/Export/DtSiteData'):os.makedirs(os.getcwd()+'/Export/DtSiteData')

# Login or Register service
@app.route('/login',methods=['POST']) 
def login():
    reqBody=request.get_json()
    userName,password=reqBody['userName'],reqBody['password']
    # print(reqBody)
    date,clientIP=datetime.now(),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        resMsg=loginRegister(userName,password,mongoDbDataBaseUrl,date,clientIP)
        if resMsg=='Login failed. Invalid user name/password. Please contact the administrator.':
            print('Login Error(Invalid user name/password)==>{}'.format(userName))
            return Response(resMsg,status=401,mimetype='application/json')
        elif resMsg=='ValueError':
            print('Login Error(Server Error!...)==>{}'.format(userName))
            return Response(serverErrorMsg,status=500,mimetype='application/json')
        else:
            print('Login==>{}'.format(userName))
            return Response(json.dumps({'token':resMsg}),status=200,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Action Log Export
@app.route('/exportLog',methods=['POST'])
def exportLog():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['userName']=='M.Garshasbi')|(userDbLoadDict['userName']=='amini')|(userDbLoadDict['userName']=='mehdi.amirinasab')|(userDbLoadDict['userName']=='ghasem.yari')|(userDbLoadDict['userName']=='amirreza.bolandjah')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportLog',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/Log/{}.csv'.format(requestID)
                resState=exportActionLog(fileAddress,mongoDbDataBaseUrl,'Tehran',reqBody,requestID)
                if resState=='ResponceOK' :
                    print('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=logExport&fileName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif resState=='ValueError':
                    print('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Log({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Site Data Excel Import service
@app.route('/siteDataImport',methods=['POST'])
def siteDataImport():
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ImportSiteData',userDbLoadDict['province'],requestID,clientIP)
                importedFile=request.files['file']
                fileFormat=pathlib.Path(importedFile.filename).suffix
                fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
                importedFile.save(fileAddress)
                backupFileAddress=os.getcwd()+'/UploadedBackup/SiteData/{}({}){}'.format(userDbLoadDict['userName'],requestID,fileFormat)
                shutil.copyfile(fileAddress,backupFileAddress)
                os.remove(fileAddress)
                if fileFormat=='.xlsx':
                    resState,resMsg=siteDataFileImport(backupFileAddress,mongoDbDataBaseUrl,userDbLoadDict['userName'],userDbLoadDict['province'])
                else:
                    resState,resMsg='Error','Error! Incorrect file format(correct format .xlsx)'
                if resState=='ResponceOK':
                    print('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response(resMsg,status=415,mimetype='application/json')
            else:return Response('Error! Access denied',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')    
# Site Data Excel Import service
@app.route('/siteDataModifi',methods=['POST'])
def siteDataModifi():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ModifiSiteData',userDbLoadDict['province'],requestID,clientIP)
                resState,resMsg=cellDataModifi(mongoDbDataBaseUrl,userDbLoadDict['userName'],userDbLoadDict['province'],reqBody,requestID)
                if (resState=='ResponceOK')|(resState=='Error'):
                    print('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,resState)
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Import Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response(resMsg,status=415,mimetype='application/json')
            else:return Response('Error! Access denied',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')    
# Site Data Excel Export
@app.route('/siteDataExport',methods=['POST'])
def siteDataExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportSiteData',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/SiteData/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                fileAddress='{}/SiteData.xlsx'.format(folderAddress)
                siteListExportRes,siteNameDict=siteNameListExport(mongoDbDataBaseUrl,reqBody)
                if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
                    resState=siteDataFileExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                else:resState='ValueError'
                if resState=='ResponceOK' :
                    print('Export Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=siteDataExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif resState=='ValueError':
                    print('Export Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Site Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Site Data Remove service
@app.route('/siteDataRemove',methods=['POST'])
def siteDataRemove():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'RemoveSiteData',userDbLoadDict['province'],requestID,clientIP)
                resState,resMsg=cellDataRemove(mongoDbDataBaseUrl,reqBody['SiteName'],userDbLoadDict['province'])
                # resState,resMsg='ResponceOK','dataRemoved'
                if (resState=='ResponceOK') :
                    print('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Site Data Layer Export
@app.route('/siteDataLayerExport',methods=['POST'])
def siteDataLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    # print(date)
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportSiteDataLayer',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                if reqBody['initValue']==False:
                    resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                    fileNameID=requestID
                else:
                    if os.path.exists(os.getcwd()+'/Export/Layer/initLayer.zip'):
                        shutil.rmtree(folderAddress)
                        fileNameID='initLayer'
                        resState='ResponceOK'
                    else:
                        resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                        fileNameID=requestID
                # resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    # shutil.rmtree(folderAddress)
                    print('Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(datetime.now(),userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/Layer','{}.zip'.format(fileNameID))
                elif (resState=='NoData') :
                    print('Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# **************************************************test*************************************************************
# **************************************************test*************************************************************
# Site Data Layer Export
@app.route('/siteDataLayerExport1',methods=['POST'])
def siteDataLayerExport1(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    # print(date)
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportSiteDataLayer',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                if reqBody['initValue']==False:
                    resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                    fileNameID=requestID
                else:
                    if os.path.exists(os.getcwd()+'/Export/Layer/initLayer.zip'):
                        shutil.rmtree(folderAddress)
                        fileNameID='initLayer'
                        resState='ResponceOK'
                    else:
                        resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                        fileNameID=requestID
                # resState=siteDataAllLayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    # shutil.rmtree(folderAddress)
                    print('***************Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(datetime.now(),userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/Layer','{}.zip'.format(fileNameID))
                elif (resState=='NoData') :
                    print('Export Site Data Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Site Data Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# **************************************************test*************************************************************
# Sector Data Export
@app.route('/sectorDataExport',methods=['POST'])
def sectorDataExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportSectorData',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=planningSectorDataExport(mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export Sector Data({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Site All Sector Data Export
@app.route('/siteAllSectorDataExport',methods=['POST'])
def siteAllSectorDataExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportAllSectorData',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=planningSiteAllSectorDataExport(mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export Sector Data({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Sector Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# Cell ID Excel Import service
@app.route('/cellIdImport',methods=['POST'])
def cellIdImport():
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='PLN'))):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ImportCellID',userDbLoadDict['province'],requestID,clientIP) 
                importedFile=request.files['file']
                fileFormat=pathlib.Path(importedFile.filename).suffix
                fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
                importedFile.save(fileAddress)
                backupFileAddress=os.getcwd()+'/UploadedBackup/CellID/{}({}){}'.format(userDbLoadDict['userName'],requestID,fileFormat)
                shutil.copyfile(fileAddress,backupFileAddress)
                os.remove(fileAddress)
                if fileFormat=='.xlsx':
                    resState,resMsg=cellIdFileImport(backupFileAddress,mongoDbDataBaseUrl,userDbLoadDict['userName'],userDbLoadDict['province'])
                else:
                    resState,resMsg='Error','Error! Incorrect file format(correct format .xlsx)'
                if resState=='ResponceOK':
                    print('Import Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Import Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Import Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response(resMsg,status=415,mimetype='application/json')
            else:return Response('Error! Access denied',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')    
# Cell ID Data Excel Export
@app.route('/cellIdExport',methods=['POST'])
def cellIdExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportCellID',userDbLoadDict['province'],requestID,clientIP) 
                folderAddress=os.getcwd()+'/Export/CellID/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                fileAddress='{}/CellID.xlsx'.format(folderAddress)
                siteListExportRes,siteNameDict=siteNameListExport(mongoDbDataBaseUrl,reqBody)
                if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
                    resState=cellIdFileExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                else:resState='ValueError'
                if resState=='ResponceOK' :
                    print('Export Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=cellIDExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif resState=='ValueError':
                    print('Export Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Cell ID Remove service
@app.route('/cellIdRemove',methods=['POST'])
def cellIdRemove():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (userDbLoadDict['role']=='Developer')|((userDbLoadDict['role']=='SuperAdmin')&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'RemoveCellID',userDbLoadDict['province'],requestID,clientIP)
                resState,resMsg=cellIDDataRemove(mongoDbDataBaseUrl,reqBody['SiteName'],userDbLoadDict['province'])
                if (resState=='ResponceOK') :
                    print('Remove Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Remove Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Remove Cell ID({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Site Data Remove service
@app.route('/neighbourDataRemove',methods=['POST'])
def neighbourDataRemove():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin'))&((userDbLoadDict['team']=='DEV')|(userDbLoadDict['team']=='NPO')|(userDbLoadDict['team']=='PLN'))):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'RemoveNeighbourData',userDbLoadDict['province'],requestID,clientIP)
                resState,resMsg=cellNeighbourDataRemove(mongoDbDataBaseUrl,reqBody['SiteName'],userDbLoadDict['province'])
                # resState,resMsg='ResponceOK','dataRemoved'
                if (resState=='ResponceOK') :
                    print('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Remove Cell Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Neighbour Layer Export
@app.route('/neighbourLayerExport',methods=['POST'])
def neighbourLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNeighbourLayer',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                resState=planinngNeigbourJsonExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    shutil.rmtree(folderAddress)
                    print('Export Neighbour Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(datetime.now(),userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/Layer','{}.zip'.format(requestID))
                elif (resState=='NoData') :
                    print('Export Neighbour Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Neighbour Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Neighbour Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Neighbour Data Update
@app.route('/neighbourDataModifi',methods=['POST'])
def neighbourDataModifi(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ModifiNeighbourData',userDbLoadDict['province'],requestID,clientIP)
                # folderAddress=os.getcwd()+'/Export/Layer/{}'.format(requestID)
                # if folderAddress:os.makedirs(folderAddress)
                resState,resMsg=planinngNeigbourJsonEdit(mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK')|(resState=='Error'):
                    print('Neighbour Data Modifi({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,resState)
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Neighbour Data Modifi({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Neighbour Data Modifi({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response(resMsg,status=415,mimetype='application/json')
            else:return Response('Error! Access denied',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')  
# CDD Export
@app.route('/cddExport',methods=['POST'])
def cddExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportCDD',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CDD/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                fileAddress='{}/SiteData.xlsx'.format(folderAddress)
                if reqBody['vendor']=='Ericsson':resState=tehranEricssonCDD(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody['cddType'],reqBody['siteName'])
                if reqBody['vendor']=='Huawei':resState=tehranHuaweiCDD(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody['cddType'],reqBody['siteName'])
                if (resState=='ResponceOK') :
                    # shutil.make_archive(folderAddress,'zip',folderAddress)
                    with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
                        for root,dirs,files in os.walk(folderAddress):
                            for file in files:
                                fullPath=os.path.join(root,file)
                                relativePath=os.path.relpath(fullPath,folderAddress)
                                zipf.write(fullPath,relativePath)
                    # shutil.rmtree(folderAddress)
                    print('Export CDD Export({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=cddExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export CDD Export({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export CDD Export({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Border Layer Export
@app.route('/borderLayerExport',methods=['POST'])
def borderLayerExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportBorderLayer',userDbLoadDict['province'],requestID,clientIP)
                if 'provinceName' in list(reqBody.keys()):provinceName=reqBody['provinceName']
                else:provinceName='tehran'
                print('Export Border({})==>UserName:{},BorderProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],provinceName,requestID))
                updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                return send_from_directory(os.getcwd()+'/Export/Border','{}.zip'.format(provinceName))
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Border KML Export
@app.route('/borderKmlExport',methods=['POST'])
def borderKmlExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportBorderKML',userDbLoadDict['province'],requestID,clientIP)
                if 'provinceName' in list(reqBody.keys()):provinceName=reqBody['provinceName']
                else:provinceName='tehran'
                fileName=reqBody['kmlType']
                print('Export {} KML({})==>UserName:{},BorderProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(reqBody['kmlType'],date,userDbLoadDict['userName'],provinceName,requestID))
                updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                return Response('/download?provinceName={}&fileType=borderKml&fileName={}'.format(provinceName,fileName),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# EP Export
@app.route('/epDataExport',methods=['POST'])
def epDataExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportEP',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/EP/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                fileAddress='{}/epData.csv'.format(folderAddress)
                siteListExportRes,siteNameDict=siteNameListLayerExport(mongoDbDataBaseUrl,reqBody)
                if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
                    resState=epExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                else:resState='ValueError'
                if resState=='ResponceOK':
                    print('Export EP Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=epDataExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData'):
                    print('Export EP Data(reuse) Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(404)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif resState=='ValueError':
                    print('Export EP Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export EP Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# CellFile Export
@app.route('/cellFileDataExport',methods=['POST'])
def cellFileDataExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportCellFile',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CellFile/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                fileAddress='{}/cellFileData.xml'.format(folderAddress)
                siteListExportRes,siteNameDict=siteNameListLayerExport(mongoDbDataBaseUrl,reqBody)
                if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
                    resState=cellFileExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                else:resState='ValueError'
                if resState=='ResponceOK':
                    print('Export CellFile Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=cellFileDataExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData'):
                    print('Export CellFile Data(reuse) Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(404)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif resState=='ValueError':
                    print('Export CellFile Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export CellFile Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# CellRef Export
@app.route('/cellRefDataExport',methods=['POST'])
def cellRefDataExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportCellRef',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CellRef/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                fileAddress='{}/cellRefData.txt'.format(folderAddress)
                siteListExportRes,siteNameDict=siteNameListLayerExport(mongoDbDataBaseUrl,reqBody)
                if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
                    resState=cellRefExport(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                else:resState='ValueError'
                if resState=='ResponceOK':
                    print('Export CellRef Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=cellRefDataExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData'):
                    print('Export CellRef Data(reuse) Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(404)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif resState=='ValueError':
                    print('Export CellRef Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export CellRef Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Site Data KML Generate
@app.route('/kmlGenerate',methods=['POST'])
def kmlGenerate():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportSiteDataKML',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/KML/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                # siteListExportRes,siteNameDict=kmlSiteNameListExport(mongoDbDataBaseUrl,reqBody)
                siteListExportRes,siteNameDict=siteNameListExport(mongoDbDataBaseUrl,reqBody)
                if (siteListExportRes=='ResponceOK')&('provinceName' in list(reqBody.keys())):
                    resState=kmlExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],siteNameDict,reqBody)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                else:resState='ValueError'
                if resState=='ResponceOK' :
                    print('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    shutil.make_archive(os.getcwd()+'/Export/Kml/{}'.format(requestID),'zip',os.getcwd()+'/Export/Kml/{}'.format(requestID),os.listdir(os.getcwd()+'/Export/Kml/{}'.format(requestID))[0])
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=kmlExport&kmlType=kmlGenerate&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif resState=='NoData':
                    print('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=NoData(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData.',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Route Data Json Expoet
@app.route('/gis/routeExport',methods=['POST'])
def routeExport():
    reqBody=request.get_json()
    coordinateList,classList=reqBody['coordinate'],reqBody['class']
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportRouteLayer',userDbLoadDict['province'],requestID,clientIP)
                jsonFileAddress=os.getcwd()+'/Export/Route/{}.json'.format(requestID)
                kmlFileAddress=os.getcwd()+'/Export/Route/{}.kml'.format(requestID)
                resState,retMsg=nonProvinceRouteExport(jsonFileAddress,kmlFileAddress,routeDaata,coordinateList,[str(x).lower() for x in classList],requestID)
                if resState=='ResponceOK':
                    print('Export Route({})==>UserName:{},Role:{},ProvinceName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif resState=='NoData':
                    print('Export Route({})==>UserName:{},ProvinceName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Route({})==>UserName:{},ProvinceName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Route({})==>UserName:{},ProvinceName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['province'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')                     
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Route Data KML Expoet
@app.route('/gis/routeKmlExport',methods=['POST'])
def routeKmlExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportRouteKML',userDbLoadDict['province'],requestID,clientIP)
                print('Export Route KML({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                return Response('/download?fileType=routeKmlExport&fileName={}'.format(reqBody['requestID']),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied',status=403,mimetype='application/json')
        else:return Response('Error!... Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# PSC Reuse Layer Export
@app.route('/pscReuseLayerExport',methods=['POST'])
def pscReuseLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPSCReuseLayer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/PscLayer/{}.json'.format(requestID)
                if ('provinceName' in list(reqBody.keys())):
                    resState,retMsg=pscCodeReuse(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],requestID)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                if (resState=='ResponceOK') :
                    print('Export PSC Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export PSC Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export PSC Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export PSC Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# PSC Assign Layer Export
@app.route('/pscAssignLayerExport',methods=['POST'])
def pscAssignLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPSCAssignLayer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/PscLayer/{}.json'.format(requestID)
                if ('provinceName' in list(reqBody.keys())):
                    resState,retMsg=pscCodeAssign(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                if (resState=='ResponceOK') :
                    print('Export PSC Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export PSC Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export PSC Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export PSC Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# PCI Reuse Layer Export
@app.route('/pciReuseLayerExport',methods=['POST'])
def pciReuseLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPCIReuseLayer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/PciLayer/{}.json'.format(requestID)
                if ('provinceName' in list(reqBody.keys())):
                    resState,retMsg=pciCodeReuse(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],requestID)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                if (resState=='ResponceOK') :
                    print('Export PCI Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export PCI Reuse Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export PCI Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export PCI Reuse Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# PSC Assign Layer Export
@app.route('/pciAssignLayerExport',methods=['POST'])
def pciAssignLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPCIAssignLayer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/PciLayer/{}.json'.format(requestID)
                if ('provinceName' in list(reqBody.keys())):
                    resState,retMsg=pciCodeAssign(fileAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                elif ('provinceName' not in list(reqBody.keys())):resState='NoData'
                if (resState=='ResponceOK') :
                    print('Export PCI Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export PCI Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export PCI Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export PCI Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Planning IBS Template Export
@app.route('/PlanningIBSTrackerExport',methods=['POST'])
def PlanningIBSTrackerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPlanningIBSTracker',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/PlanningIBSTrackerExport/{}'.format(requestID)
                os.makedirs(fileAddress,exist_ok=True)
                resState,retMsg=PlanningIBSDumpTemplatePrepareData(fileAddress,mongoDbDataBaseUrl,reqBody,reqBody['provinceName'],requestID)
                if (resState=='ResponceOK') :
                    print('Export IBS Tracker({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/PlanningIBSTrackerExport','{}.zip'.format(requestID))
                elif (resState=='NoData') :
                    print('Export PCI Assign Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export PCI Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export PCI Assign Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# ******************************************************** EI Layer ******************************************************* #
# EI Layer Export
@app.route('/eiLayerExport',methods=['POST'])
def eiLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportInterferenceLayer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/EILayer/EI.zip'
                if not os.path.exists(fileAddress):resState,retMsg='NoData','Not found data'
                else:resState,retMsg='ResponceOK',''
                if (resState=='ResponceOK') :
                    print('Export EI Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/EILayer','EI.zip')
                elif (resState=='NoData') :
                    print('Export EI Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export EI Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export EI Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# ******************************************************* NR Huawei ******************************************************* #
# NR X2 Layer Export
@app.route('/nrx2LayerExport',methods=['POST'])
def nrx2LayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNR_X2LinkLayer',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState=nrX2LayerExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export NR X2 Interface Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(requestID))
                elif (resState=='NoData') :
                    print('Export NR X2 Interface Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export NR X2 Interface Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export NR X2 Interface Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# NR X2 File Export
@app.route('/nrx2DataExport',methods=['POST'])
def nrx2DataExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNR_X2LinkData',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState=nrX2FileExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export NR X2 X2 Link({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=nrx2&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export NR X2 X2 Link({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export NR X2 X2 Link({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export NR X2 X2 Link({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# NR X2 Link Missing & Abnormal Export
@app.route('/nrx2LinkMissingExport',methods=['POST'])
def nrx2LinkMissingExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNR_X2LinkMissing&AbnormalDiscrepancy',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CM/Huawei/Temp'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState=nrX2MissingAbnormalFileExport(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                print(resState)
                if (resState=='ResponceOK') :
                    print('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=nrx2MissingAbnormal&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],'Country',requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export NR_X2 Link Missing & Abnormal({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# X2 Data Import service
@app.route('/x2DataImport',methods=['POST'])
def x2DataImport():
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User'))&(userDbLoadDict['userName'] in ['ghasem.yari','mehdi.amirinasab','amini','M.Garshasbi','mostafa.ghanavati','a.mohammadiraeisi','hamed.tahmasebi','mahmoudreza.safaei','rfallah']):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,'Tehran','ImportX2Data',userDbLoadDict['userName'],requestID,clientIP)
                importedFile=request.files['file']
                fileFormat=pathlib.Path(importedFile.filename).suffix
                fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
                importedFile.save(fileAddress)
                backupFileAddress=os.getcwd()+'/UploadedBackup/X2/{}({}){}'.format(userDbLoadDict['userName'],requestID,fileFormat)
                shutil.copyfile(fileAddress,backupFileAddress)
                os.remove(fileAddress)
                if fileFormat=='.csv':
                    resState,resMsg=x2DataFileImport(backupFileAddress,mongoDbDataBaseUrl,'Tehran',requestID)
                else:
                    resState,resMsg='Error','Error! Incorrect file format(correct format .xlsx)'
                if resState=='ResponceOK':
                    print('Import X2 Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(resMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Import X2 Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Import X2 Data({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response(resMsg,status=415,mimetype='application/json')
            else:return Response('Error! Access denied',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')    


# ******************************************************* PS Huawei ******************************************************* #
# Nr To Nr Relation Layer Export
@app.route('/nrToNrRelationLayerExport',methods=['POST'])
def nrToNrRelationLayerExport(): 
    reqBody=request.get_json()
    provinceName:str
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'Export5Gto5GRelationLayer',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/NrToNrRelation/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                resState,retMsg=nrToNrRelation(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    shutil.rmtree(folderAddress)
                    print('Export NrToNrRelation({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/NrToNrRelation','{}.zip'.format(requestID))
                elif (resState=='NoData') :
                    print('Export NrToNrRelation({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export NrToNrRelation({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export NrToNrRelation({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Nr Anchering Command Export
@app.route('/nrAncheringCommandExport',methods=['POST'])
def nrAncheringCommandExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'Export5GAncheringCommand',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CM/Huawei/NrAnchoring/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                resState,resMsg=nrAnchoring(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    shutil.rmtree(folderAddress)
                    print('Export Anchering Layer({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/CM/Huawei/NrAnchoring','{}.zip'.format(requestID))
                    # return send_file(resMsg,as_attachment=True,download_name='Export.zip',status=200,mimetype='application/zip')
                elif (resState=='NoData') :
                    print('Export Anchering Layer({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Anchering Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Anchering Layer({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Nr Anchering Command Export
@app.route('/nrAncheringFileExport',methods=['POST'])
def nrAncheringFileExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'Export5GAncheringCommand',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CM/Huawei/NrAnchoring/{}'.format(requestID)
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState=nrAnchoringFileExport(folderAddress,mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK') :
                    shutil.rmtree(folderAddress)
                    print('Export Anchering File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=NrAnchoringFileExport&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export Anchering File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Anchering File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Anchering File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# *******************************************************************************************************************************
# *******************************************************************************************************************************
# *******************************************************************************************************************************
# *******************************************************************************************************************************
def mongoCheck():
    try:
        myclient.server_info()
        return False
    except:
        print('\033[91m***************************************** Mongo DB Connection Error!... *****************************************\033]0m')
        return True
def AuthCheck(auth:str,accessList:list):
    try:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if len(userDbLoadDict)==0:return (401,'Access Denied:Your token has expired. Please authenticate again.')
        if userDbLoadDict[0]['role'] not in accessList:return (403,'Access Denied:Insufficient permissions to access the requested resource.')
        return (200,'AccessOk')
    except:return(500,serverErrorMsg)
@app.route('/huawei/ps',methods=['POST'])
def huaweiPs():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    if reqBody['serviceName'] in ['CrsPortMap','PADicrepancy','OverlapIndicator','CellDiscrepancy','Ret','VolteFeature','OverDistanceLteToLteRelation','AntennaStudy','OverDistanceNrToNrRelation','OverDistanceLteToNrRelation']:
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=cmHuaweiPsFunction(reqBody,mongoDbDataBaseUrl,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
@app.route('/ericsson/ps',methods=['POST'])
def ericssonPs():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    if reqBody['serviceName'] in ['EndcParaDicrepancy','OverDistanceLteToLteRelation','AntennaStudy','PZero','TacLacMapping','LteToUmtsPSCConflict','TermPointToGNB','TddSync']:
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=cmEricssonPsFunction(reqBody,mongoDbDataBaseUrl,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
@app.route('/EricssonSchima',methods=['POST'])
def planningEricssonSchima():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,'EricssonSchima','Tehran',requestID,clientIP)
    if not os.path.exists('Export/CMServiceRipo/Schima/PlanningSchima'):return Response('Not found data.',status=404,mimetype='application/json')
    folderAddress=os.path.join(os.getcwd(),'Export/TempFolder',requestID)
    os.makedirs(folderAddress,exist_ok=True)
    shutil.copy2('Export/CMServiceRipo/Schima/PlanningSchima',os.path.join(folderAddress,'PlanningSchima'))
    if len(os.listdir(folderAddress))>0:
        with zipfile.ZipFile('{}.zip'.format(folderAddress),'w',zipfile.ZIP_DEFLATED) as zipf:
            for root,dirs,files in os.walk(folderAddress):
                for file in files:
                    fullPath=os.path.join(root,file)
                    relativePath=os.path.relpath(fullPath,folderAddress)
                    zipf.write(fullPath,relativePath)
    shutil.rmtree(folderAddress)
    return Response('/download?fileType=ericssonPlanningSchima&folderName={}'.format(requestID),status=200,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/dashboard/ltePs',methods=['POST'])
def ltePs():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # 4G site KML layer(Geojson)
    if reqBody['serviceName']=='siteLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/4GPS/Layer')
        functionResStatusCode,functionResMsg=ltePsSiteKmlJsonCreate(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS KML layer(Geojson)
    elif reqBody['serviceName']=='kmlLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/4GPS/Layer')
        functionResStatusCode,functionResMsg=ltePsTrafficKmlJsonCreate(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS heatmap layer(Geojson)
    elif reqBody['serviceName']=='heatmapLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/4GPS/Layer')
        functionResStatusCode,functionResMsg=ltePsTrafficHeatmapJsonCreate(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS Heatmap layer legend
    elif reqBody['serviceName']=='heatmapLayerLegend':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsLegendDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G Traffic last data
    elif reqBody['serviceName']=='ltePsTrafficLastData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsTrafficLastDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G Throughput last data
    elif reqBody['serviceName']=='ltePsThroughputLastData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsThroughputLastDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS KPI Data Graph
    elif reqBody['serviceName']=='ltePsKpiDataGraph':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsKpiDataGraph(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS PPM Data Graph
    elif reqBody['serviceName']=='ltePsPPMDataGraph':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsPPMDataGraph(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS KPI Name list
    elif reqBody['serviceName']=='ltePsKpiNameList':
        # actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList={}
        if reqBody.get('vendor','Huawei'):
            neTypeList={
                'Total_Traffic':'Total_Traffic(GB)(Hu_Cell)',
                'DL_THR':'Average_Downlink_User_Throughput(Mbit/s)(Hu_Cell)',
                'RRC_User':'Average_No_Of_Users(Hu_4g)(HUAWEI_CELL_4G)',
                'Cell_Availability':'Cell_Availability_Rate_Exclude_Blocking(Cell_Hu)',
                'License':'L_Cell_UserLic_Limit_Num',
                'DL_Traffic':'DL_Traffic(GB)(HUAWEI_CELL_4G)',
                'UL_Traffic':'UL_Traffic(GB)(HUAWEI_CELL_4G)'
            }
        elif reqBody.get('vendor','Ericsson'):
            neTypeList={
                'Total_Traffic':'Total_Traffic(UL+DL)(GB)(EUCell_Eric)',
                'DL_THR':'Average_UE_DL_Throughput(Mbps)(EUCell_Eric)',
                'RRC_User':'Average_RRC_Connected_Users(EUCell_Eric)',
                'Cell_Availability':'Cell_Availability_Rate_Exclude_Blocking(Cell_EricLTE)',
                'DL_Traffic':'DL_Traffic(GB)(EUCell_Eric)',
                'UL_Traffic':'UL_Traffic(GB)(EUCell_Eric)',
            }
        # updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'dataList':neTypeList}),status=200,mimetype='application/json')
    # 4G PS MIMO data
    elif reqBody['serviceName']=='ltePsMIMOData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsMimoDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS Freq data
    elif reqBody['serviceName']=='ltePsFreqData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsFreqDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS FDD/TDD data
    elif reqBody['serviceName']=='ltePsFddTddData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsCellFddTddTypeDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS available site data
    elif reqBody['serviceName']=='ltePsAvailableSiteData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsAvailableSiteDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS available site data graph
    elif reqBody['serviceName']=='ltePsAvailableSiteDataGraph':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsAvailableSiteDataGraph(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS best/worst table data
    elif reqBody['serviceName']=='ltePsTableData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsTopSectorDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS ne type list
    elif reqBody['serviceName']=='ltePsSiteCountNeTypeList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Vendor','City','RNC','TAC']
        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'dataList':neTypeList}),status=200,mimetype='application/json')
    # 4G PS ne name list
    elif reqBody['serviceName']=='ltePsNeNameList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsNeNameListExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS MIMO list
    elif reqBody['serviceName']=='ltePsMIMOList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsMiMoListExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 4G PS DL_BW list
    elif reqBody['serviceName']=='ltePsDlBWList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=ltePsDlBandWidthListExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/dashboard/nrShare',methods=['POST'])
def nrShare():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # 5G share site KML layer(Geojson)
    if reqBody['serviceName']=='siteLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/5GShare/Layer')
        functionResStatusCode,functionResMsg=nrShareNrSiteKmlJsonCreate2(OutputFolderAddress)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share KML layer(Geojson)
    elif reqBody['serviceName']=='kmlLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/5GShare/Layer')
        functionResStatusCode,functionResMsg=nrShareKmlJsonCreate2(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share Heatmap layer(Geojson)
    elif reqBody['serviceName']=='heatmapLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/5GShare/Layer')
        functionResStatusCode,functionResMsg=nrShareHeatmapJsonCreate2(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share Heatmap layer legend
    elif reqBody['serviceName']=='heatmapLayerLegend':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=legendDataExport(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share ne type list
    elif reqBody['serviceName']=='nrShareGraphNeTypeList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Province','Vendor','City','Districts','RNC','TAC','Site','Sector']
        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'dataList':neTypeList}),status=200,mimetype='application/json')
    # 5G share ne name list
    elif reqBody['serviceName']=='nrShareGraphNeNameList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareNeNameListExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share ne data
    elif reqBody['serviceName']=='nrShareGraphNeData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrshareDataGraph2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G/4G site count type list
    elif reqBody['serviceName']=='siteCountGraphNeTypeList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Province','Vendor','City','Districts','RNC','TAC']
        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'dataList':neTypeList}),status=200,mimetype='application/json')
    # 5G/4G site count name list
    elif reqBody['serviceName']=='siteCountGraphNeNameList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareSiteCountListExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # # 5G/4G site count ne data
    elif reqBody['serviceName']=='siteCountGraphNeData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareSiteDataGraph2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share last data
    elif reqBody['serviceName']=='nrShareLastData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareLastDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G site count last data
    elif reqBody['serviceName']=='siteCountLastData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareLastSiteDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share best/worst table data
    elif reqBody['serviceName']=='nrShareTableData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrbestWorstSectorTableDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # ***************************************
    # 5G share MIMO data
    elif reqBody['serviceName']=='nrShareMIMOData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareMimoDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share Init Freq data
    elif reqBody['serviceName']=='nrShareInitFreqData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareinitFreqDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share Freq data
    elif reqBody['serviceName']=='nrShareFreqData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareFreqDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # ***************************************
    # 5G share Selected KPI last data
    elif reqBody['serviceName']=='nrShareSelectedKpiLastData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareSelectedKpiLastDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share Selected KPI ne type list
    elif reqBody['serviceName']=='nrShareSelectedKpiNeTypeList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Province','Vendor','City','Districts','RNC','TAC','Site','Sector']
        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'dataList':neTypeList}),status=200,mimetype='application/json')
    # 5G share Selected KPI Name list
    elif reqBody['serviceName']=='nrShareSelectedKpiNameList':
        # actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList={
            'N_GAP':'N_GAP_LastSymbol_Pwr_dBm_Huawei_Cell_5G_',
            'RRC_User':'Average_number_of_UEs_in_RRC_CONNECTED_mode_Huawei_Cell_5G(HUAWEI_CELL_5G)',
            'Symbol6':'N.UL.Last.Symbol6.Pwr_dBm(HU_5G_CELL)',
            'Symbol13':'N.UL.Last.Symbol13.Pwr_dBm(HU_5G_CELL)',
            'License':'N_NsaDc_SgNB_Add_Fail_Radio_License',
            'DL_THR':'Downlink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
            'UL_THR':'Uplink_User_Throughput_Mbps_RLC_Layer(HU_5G_CELL)',
            # 'Total_Pay':'Total_Traffic_GB_RLC_Layer',
        }
        # updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'dataList':neTypeList}),status=200,mimetype='application/json')
    # 5G share ne name list
    elif reqBody['serviceName']=='nrShareSelectedKpiNeNameList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareSelectedKpiNeNameListExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share ne name list
    elif reqBody['serviceName']=='nrShareSelectedKpiGraphNeData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareSelectedKpiDataGraph2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share THR Last Data
    elif reqBody['serviceName']=='nrShareThrLastData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareThroughputLastDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # 5G share sync Data
    elif reqBody['serviceName']=='nrShareSyncData':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=nrShareSyncDataExport2(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/dashboard/dt',methods=['POST'])
def dt():
    content_type=request.headers.get('Content-Type', '')
    if 'multipart/form-data' in content_type:
        reqBody=request.form.to_dict()
        importedFile=request.files.get('file')
        if importedFile:reqBody['file']=importedFile
    else:reqBody:dict=request.get_json()
    # print(reqBody)
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # DT tec list
    if reqBody['serviceName']=='dtTecList':
        return Response(json.dumps({'dataList':['2G','3G','4G','5G']}),status=200,mimetype='application/json')
    # DT sector layer
    elif reqBody['serviceName']=='dtSectorLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=dtSectorDataToJsonLayer(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT KPI raw data layer
    elif reqBody['serviceName']=='dtRawDataLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=dtRawDataToJsonLayer(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT layer legend
    elif reqBody['serviceName']=='dtLayerLegend':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=dtRawDataLegend(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT PCI raw data layer
    elif reqBody['serviceName']=='dtPciDataLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=dtPCIRawDataToJson(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT Carrier raw data layer
    elif reqBody['serviceName']=='dtCarrierDataLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=dtCarrierRawDataToJson(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT KPI per distance graph
    elif reqBody['serviceName']=='dtKpiPerDistanceGraph':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=dtKpiPerDistanceGraph(reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT count of each KPI value graph
    elif reqBody['serviceName']=='dtCountOfEachKpiValueGraph':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=dtCountOfEachKpiValueGraph(reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT raw data export
    elif reqBody['serviceName']=='dtRawDataExport':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=dtRawDataToCsvExport(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # DT raw data import
    elif reqBody['serviceName']=='importDTFile':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        fileFormat=pathlib.Path(importedFile.filename).suffix
        if fileFormat!='.csv':return Response(json.dumps({'msg':'Error! Incorrect file format(correct format .csv)'}),status=415,mimetype='application/json')
        os.makedirs(os.path.join(os.getcwd(),'UploadedBackup','DT',requestID),exist_ok=True)
        importedFileAddress=os.path.join(os.getcwd(),'UploadedBackup','DT',requestID,importedFile.filename)
        importedFile.save(importedFileAddress)
        functionResStatusCode,functionResMsg=dtRawDataImport(importedFileAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        else:return Response(json.dumps({'msg':functionResMsg}),status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/dashboard/loadBalancing',methods=['POST'])
def loadBalancing():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # Huawei Load Balancing
    if reqBody['serviceName']=='huaweiLoadBalancing':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/LoadBalance')
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=huaweiLoadBalancingBaseOnPayloadBH(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            print(functionResMsg)
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # Ericsson Load Balancing
    elif reqBody['serviceName']=='ericssonLoadBalancing':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/LoadBalance')
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=ericssonLoadBalancingBaseOnPayloadBH(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            print(functionResMsg)
            return send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')

    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/modernization',methods=['POST'])
def modernization():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # Ericsson Modernization
    if reqBody['serviceName']=='ericssonModernization':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Modernization')
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=ericssonModernization(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response('/download?fileType=ericssonModernization&fileName={}'.format(functionResMsg),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # Huawei Modernization
    elif reqBody['serviceName']=='huaweiModernization':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Modernization')
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=huaweiModernization(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response('/download?fileType=huaweiModernization&fileName={}'.format(functionResMsg),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/huawei/ltebaseLineCheck',methods=['POST'])
def baseLineCheck():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    if reqBody['serviceName']=='moName':
        baseLineCMDate=reqBody['cmDate']
        moNameList=myclient['HuaweiBaseLineDiscrepancy'].list_collection_names()
        exportDict={}
        for item in moNameList:exportDict[item]=len(list(myclient['HuaweiBaseLineDiscrepancy'][item].find({'CMDate':baseLineCMDate},{'_id':True})))
        return Response(json.dumps(exportDict),status=200,mimetype='application/json')
    elif reqBody['serviceName']=='parameterCount':
        baseLineCMDate,moName=reqBody['cmDate'],reqBody['moName']
        data_df=pd.DataFrame(list(myclient['HuaweiBaseLineDiscrepancy'][moName].find({'CMDate':baseLineCMDate},{'_id':False})))
        parameterNameList=data_df.columns.tolist()
        exportDict={}
        for item in parameterNameList:
            if (item+'Check' in parameterNameList)&(item+'DefaultValue' in parameterNameList):
                falseSize=len(data_df[data_df[item+'Check']==False])
                if falseSize>0:exportDict[item]=falseSize
        return Response(json.dumps(exportDict),status=200,mimetype='application/json')
    elif reqBody['serviceName']=='discrepancyDataExport':
        baseLineCMDate,moName=reqBody['cmDate'],reqBody['moName']
        dataList=list(myclient['HuaweiBaseLineDiscrepancy'][moName].find({'CMDate':baseLineCMDate},{'_id':False}))
        print(len(dataList))
        return Response(json.dumps({'Data':dataList}),status=200,mimetype='application/json')
    elif reqBody['serviceName']=='Create':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Huawei','Temp',requestID)
        os.makedirs(OutputFolderAddress,exist_ok=True)
        # print(reqBody)
        if reqBody['baseLineType']=='FDD':resState,fileName=cmHuaweiFddBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        elif reqBody['baseLineType']=='TDD':resState,fileName=cmHuaweiTddBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if resState=='ResponceOK':
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,fileName)
        else:
            return Response(serverErrorMsg,status=500,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/huawei/nrBaseLine',methods=['POST'])
def huaweiNrBaseLine():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # Huawei NR Baseline TAC 
    if reqBody['serviceName']=='huaweiNrTacExport':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=cmHuaweiNrBaseLineTacData(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # Huawei NR Baseline PCI 
    elif reqBody['serviceName']=='huaweiNrPciExport':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=cmHuaweiNrBaseLinePCIData(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dataList':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    # Huawei NR Baseline Create 
    elif reqBody['serviceName']=='huaweiNrBaseLineCreate':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Huawei','Temp',requestID)
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=cmHuaweiBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        else:
            return Response(serverErrorMsg,status=500,mimetype='application/json')
    # Huawei Over Layer NR Baseline Create 
    elif reqBody['serviceName']=='huaweiOverLayerNrBaseLineCreate':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Huawei','Temp',requestID)
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=cmHuaweiOverLayerBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(OutputFolderAddress,functionResMsg)
        else:
            return Response(serverErrorMsg,status=500,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/ericsson/BaseLineCheck',methods=['POST'])
def ericssonBaseLineCheck():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    if reqBody['serviceName']=='Create':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','CM','Ericsson','Temp',requestID)
        os.makedirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=cmEricssonBaseLineCreate(OutputFolderAddress,reqBody,mongoDbDataBaseUrl)
        if functionResStatusCode==200:return send_from_directory(os.path.join(os.getcwd(),'Export','CM','Ericsson','Temp'),'{}.zip'.format(requestID))
        elif functionResStatusCode in [404,500]:return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        else:return Response(json.dumps({'msg':serverErrorMsg}),status=500,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/siteToSiteDistance',methods=['POST'])
def siteToSiteDistance():
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,'siteToSiteDistance','Tehran',requestID,clientIP)
    importedFile=request.files['file']
    fileFormat=pathlib.Path(importedFile.filename).suffix
    fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
    importedFile.save(fileAddress)
    if fileFormat!='.csv':return Response('Error! Incorrect file format(correct format .csv)',status=200,mimetype='application/json')
    os.rename(fileAddress,os.getcwd()+'/tempImport/{}.csv'.format(requestID))
    os.makedirs(os.getcwd()+'/Export/TempFolder/{}'.format(requestID),exist_ok=True)
    functionResStatusCode,functionResMsg=siteToSiteDistanceCalculator({'sourceFilePath':os.getcwd()+'/tempImport/{}.csv'.format(requestID),'outputFolderPath':os.getcwd()+'/Export/TempFolder/{}'.format(requestID)})
    if functionResStatusCode==200:
        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return send_from_directory(os.getcwd()+'/Export/TempFolder/{}'.format(requestID),functionResMsg)
    elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
    else:return Response(functionResMsg,status=400,mimetype='application/json')
@app.route('/kpi/kpiExportServices',methods=['POST'])
def kpiExportServices():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    # kpi Name List
    if reqBody['serviceName']=='kpiNameListExport':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        if not os.path.exists('DependencyFiles/kpiName.csv'):return Response('Not found data.',status=404,mimetype='application/json')
        kpiNameList_df=pd.read_csv('DependencyFiles/kpiName.csv')
        kpiNameList=[]
        if (reqBody['agg'].lower()=='hourly')&(reqBody['kpiLevel'].lower()=='cell'):kpiNameList=kpiNameList_df.loc[(kpiNameList_df['technology']==reqBody['technology'].upper())&(kpiNameList_df['vendor']==reqBody['vendor'].title()),'kpiName'].unique().tolist()
        else:kpiNameList=kpiNameList_df.loc[(kpiNameList_df['technology']==reqBody['technology'].upper())&(kpiNameList_df['vendor']==reqBody['vendor'].title())&(kpiNameList_df['is_derived']==True),'kpiName'].unique().tolist()
        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
        return Response(json.dumps({'KPIName':kpiNameList}),status=200,mimetype='application/json')
    elif reqBody['serviceName']=='exportCellName':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=exportCellNameForKpi(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [500]:return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        else:return Response(json.dumps({'msg':functionResMsg}),status=400,mimetype='application/json')
    elif reqBody['serviceName']=='kpiGraphDataExport':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=exportKpiForGraph(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        elif functionResStatusCode in [500]:return Response(json.dumps({'msg':functionResMsg}),status=functionResStatusCode,mimetype='application/json')
        else:return Response(json.dumps({'msg':functionResMsg}),status=400,mimetype='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/handOverServices',methods=['POST'])
def handOverServices():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    if reqBody['serviceName']=='hoDataDate':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        if reqBody['tec']=='4G':
            hoDataList=list(myclient['TH_OPT']['{}{}HoSuccessAttemp'.format(reqBody['vendor'],reqBody['tec'])].find({},{'_id':False,'DateKey':True}))
            if len(hoDataList)==0:return Response(json.dumps({'dateList':[]}),status=200,mimetype='application/json')
            dateList=list(pd.DataFrame(hoDataList)['DateKey'].unique())
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dateList':dateList}),status=200,mimetype='application/json')
        elif reqBody['tec']=='3G':
            hoDataList=list(myclient['TH_OPT']['{}{}HoSuccessAttemp'.format(reqBody['vendor'],reqBody['tec'])].find({},{'_id':False,'DateKey':True}))
            if len(hoDataList)==0:return Response(json.dumps({'dateList':[]}),status=200,mimetype='application/json')
            dateList=list(pd.DataFrame(hoDataList)['DateKey'].unique())
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dateList':dateList}),status=200,mimetype='application/json')
        elif reqBody['tec']=='2G':
            hoDataList=list(myclient['TH_OPT']['{}{}HoSuccessAttemp'.format(reqBody['vendor'],reqBody['tec'])].find({},{'_id':False,'DateKey':True}))
            if len(hoDataList)==0:return Response(json.dumps({'dateList':[]}),status=200,mimetype='application/json')
            dateList=list(pd.DataFrame(hoDataList)['DateKey'].unique())
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dateList':dateList}),status=200,mimetype='application/json')
        return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
    elif reqBody['serviceName']=='layerDataExport':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        if reqBody['tec']=='4G':
            OutputFolderPath=os.path.join('Export','TempFolder',requestID)
            os.makedirs(OutputFolderPath,exist_ok=True)
            functionResStatusCode,functionResMsg=lteHandovercellToSectorJson(OutputFolderPath,reqBody,requestID)
            if functionResStatusCode==200:
                updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                return send_from_directory(os.getcwd()+'/Export/TempFolder',functionResMsg)
            elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
            else:return Response(functionResMsg,status=400,mimetype='application/json')
    return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')
    # importedFile=request.files['file']
    # fileFormat=pathlib.Path(importedFile.filename).suffix
    # fileAddress=os.getcwd()+'/tempImport/'+importedFile.filename
    # importedFile.save(fileAddress)
    # if fileFormat!='.csv':return Response('Error! Incorrect file format(correct format .csv)',status=200,mimetype='application/json')
    # os.rename(fileAddress,os.getcwd()+'/tempImport/{}.csv'.format(requestID))
    # os.makedirs(os.getcwd()+'/Export/TempFolder/{}'.format(requestID),exist_ok=True)
    # functionResStatusCode,functionResMsg=siteToSiteDistanceCalculator({'sourceFilePath':os.getcwd()+'/tempImport/{}.csv'.format(requestID),'outputFolderPath':os.getcwd()+'/Export/TempFolder/{}'.format(requestID)})
    # if functionResStatusCode==200:return send_from_directory(os.getcwd()+'/Export/TempFolder/{}'.format(requestID),functionResMsg)
    # elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
    # else:return Response(functionResMsg,status=400,mimetype='application/json')
# *******************************************************************************************************************************
@app.route('/overShootServices',methods=['POST'])
def overShootServices():
    reqBody:dict=request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    if reqBody['serviceName']=='timingAdvanceDateList':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=timingAdvanceDateListExort(reqBody)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'dateList':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    elif reqBody['serviceName']=='timingAdvanceDataLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderPath=os.path.join('Export','Overshoot',requestID)
        os.makedirs(OutputFolderPath,exist_ok=True)
        functionResStatusCode,functionResMsg=timingAdvanceDateaLayerExort(OutputFolderPath,reqBody,requestID)
        if functionResStatusCode==200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return send_from_directory(os.getcwd()+'/Export/Overshoot',functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status=functionResStatusCode,mimetype='application/json')
        else:return Response(functionResMsg,status=400,mimetype='application/json')
    return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status=404,mimetype='application/json')


# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
from script.maryam3 import (defaultDate,countvalue, CarrierDistributLayer, siteTypeDistribut,trafficDistribution, 
                            mimoTrafficByBand, mimoCellsByBand,hardwareUnits,mimoTrafficAndCellsByBand,mimoTrafficAndCellsByBandwithregion)
# # *****
@app.route("/dashboard/ericssonLteHW", methods=["POST"])
def ericssonLteHW():
    reqBody: dict = request.get_json()
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
    authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
    if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
    userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
    serviceName = reqBody.get("serviceName")
# # *****    
    if serviceName == 'defaultDate':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=defaultDate(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(json.dumps(functionResMsg), status=functionResStatusCode, mimetype='application/json')
        else: return Response(json.dumps(functionResMsg), status=400, mimetype='application/json')
    if serviceName == 'countvalue':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=countvalue(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')
# # *****
    if serviceName == 'CarrierDistributLayer':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=CarrierDistributLayer(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')
# # *****
    if serviceName == 'siteTypeDistribut':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=siteTypeDistribut(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')
    if serviceName == 'trafficDistribution':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=trafficDistribution(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')
    if serviceName == 'mimoTrafficAndCellsByBand':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=mimoTrafficAndCellsByBand(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')        
        
    if serviceName == 'trafficDistribution':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=trafficDistribution(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')
    if serviceName == 'mimoTrafficAndCellsByBandwithregion':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=mimoTrafficAndCellsByBandwithregion(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')   


    if serviceName == 'hardwareUnits':
        actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=hardwareUnits(reqBody)
        if functionResStatusCode == 200:
            updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
            return Response(json.dumps({'msg':functionResMsg}),status=200,mimetype='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status=functionResStatusCode, mimetype='application/json')
        else: return Response(functionResMsg, status=400, mimetype='application/json')        
        
      


# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# @app.route('/heatmapServices',methods=['POST'])
# def heatmapServices():
#     reqBody:dict=request.get_json()
#     auth=request.headers['Authorization']
#     auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
#     if mongoCheck():return Response(serverErrorMsg,status=500,mimetype='application/json')
#     authStatusCode,AuthMsg=AuthCheck(request.headers['Authorization'].split(' ')[1],['Developer','SuperAdmin','Admin','User'])
#     if authStatusCode in [401,403,500]:return Response(AuthMsg,status=authStatusCode,mimetype='application/json')
#     userName=jwt.decode(request.headers['Authorization'].split(' ')[1],options={'verify_signature':False})['userName']
#     if reqBody['serviceName']=='insertLegend':
#         actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
#         unctionResStatusCode,functionResMsg=heatmapKpiNameListExport(reqBody,requestID)
#     elif reqBody['serviceName']=='insertLegend':
#         actionlogID=createActionLog(mongoDbDataBaseUrl,date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
#         unctionResStatusCode,functionResMsg=legendInsert(reqBody,requestID)
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# # *******************************************************************************************************************************
# ****************************************************** CS Huawei ******************************************************* #

# Volte Parameter Audit
@app.route('/niActivity',methods=['POST'])
def ericssonNiActivity():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportEricssonNiActivity',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/niActivity/{}'.format(requestID)
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState=niActivityAddLayerSector(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK'):
                    print('Export NI Activity({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=ericssonNiActivity&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export NI Activity({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export NI Activity({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Raw Dump Date Export
@app.route('/niActivityDateExport',methods=['POST'])
def niActivityDateExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportRawDumpDate',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=niActivityDateListExport(reqBody['provinceName'],mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export NI Activity Date List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export NI Activity Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export NI Activity Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# Raw Dump Date Export
@app.route('/rawDumpDateExport',methods=['POST'])
def rawDumpDateExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportRawDumpDate',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=cmDateExport(reqBody['provinceName'],reqBody['vendorName'],requestID)
                if (resState=='ResponceOK') :
                    print('Export raw Dump Date List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export raw Dump Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export raw Dump Date List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Raw Dump MO Name Export
@app.route('/rawDumpMoNameExport',methods=['POST'])
def rawDumpMoNameExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportRawDumpMoName',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=cmMoNameExport(reqBody['provinceName'],reqBody['vendorName'],reqBody['cmDate'],requestID)
                if (resState=='ResponceOK') :
                    print('Export raw Dump MO Name List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (retMsg=='notFoundData'):
                    print('Export raw Dump MO Name List({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(retMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export raw Dump MO Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export raw Dump MO Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Raw Dump Export
@app.route('/rawDumpExport',methods=['POST'])
def rawDumpExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportRawDump',userDbLoadDict['province'],requestID,clientIP)                
                sourceFilePath=os.getcwd()+'/Export/RawDump/{}_{}/{}.zip'.format(reqBody['vendorName'],reqBody['cmDate'],reqBody['moName'])
                print(sourceFilePath)
                if os.path.isfile(sourceFilePath):
                    print('Export rawDump({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=rawDumpAudit&vendorName={}&cmDate={}&moName={}'.format(reqBody['vendorName'],reqBody['cmDate'],reqBody['moName']),status=200,mimetype='application/json')
                else:
                    print('Export rawDump({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('not Found File',status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Cell in 2 Date Comparison Export
@app.route('/cmExportTable',methods=['POST'])
def cmExportTable():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportCMTable',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/CellIn2DateComparison/{}'.format(requestID)
                # if folderAddress:os.makedirs(folderAddress)
                resState,retMsg=cmMoExportTable(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export CMTable({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps({'Data':retMsg}),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export CMTable({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export CMTable({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# Aras Image Category Export
@app.route('/arasImageCategoryExport',methods=['POST'])
def arasImageCategoryExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportArasImageCategory',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=imageCategoryExport(mongoDbDataBaseUrl,reqBody['siteName'],requestID)
                if (resState=='ResponceOK') :
                    print('Export aras Image Category Name List({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (retMsg=='notFoundData'):
                    print('Export aras Image Category Name List({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(retMsg,status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export aras Image Category Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export aras Image Category Name List({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Aras Image Export
@app.route('/arasImageExport',methods=['POST'])
def arasImageExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportSiteDataLayer',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/temp/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                resState=imageExport(folderAddress,mongoDbDataBaseUrl,reqBody['siteName'],reqBody['category'],requestID)
                if (resState=='ResponceOK') :
                    shutil.rmtree(folderAddress)
                    print('Export aras Image({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/temp','{}.zip'.format(requestID))
                elif (resState=='NoData') :
                    print('Export aras Image({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export aras Image({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export aras Image({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')


@app.route('/arasImageDownloadAll',methods=['POST'])
def arasImageDownloadAll(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'arasImageFileExport',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/temp/{}'.format(requestID)
                if folderAddress:os.makedirs(folderAddress)
                resState=arasImageExportFile(folderAddress,mongoDbDataBaseUrl,'Tehran',reqBody,requestID)
                if (resState=='ResponceOK') :
                    shutil.rmtree(folderAddress)
                    print('Export aras Image File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/temp','{}.zip'.format(requestID))
                elif (resState=='NoData') :
                    print('Export aras Image File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(resState,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export aras Image File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export aras Image File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Aras Location File Export
@app.route('/arasLocationFileExport',methods=['POST'])
def arasLocationFileExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'araslocationFileExport',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=arasLocationExportFile(mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK') :
                    print('Export aras Location File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return send_from_directory(os.getcwd()+'/Export/Aras/Location','{}.csv'.format(retMsg))
                elif (resState=='NoData') :
                    print('Export aras Location File({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export aras Location File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export aras Location File({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json') 
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')


# PCI MOD3 Layer Export
@app.route('/pciMod3LayerExport',methods=['POST'])
def pciMod3LayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPCIRMod3Layer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/CM/Network/MOD3/{}.json'.format(str(reqBody['provinceName']).lower())
                with open(fileAddress,'r',encoding='utf-8') as file:data=json.load(file)
                print('Export PCI MOD3 Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                return Response(json.dumps(data),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# PS Freq BW Combination Layer Export
@app.route('/psFreqBwCombinationLayerExport',methods=['POST'])
def psFreqBwCombinationLayerExport(): 
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPSFreqBwCombinationLayer',userDbLoadDict['province'],requestID,clientIP)
                fileAddress=os.getcwd()+'/Export/CMServiceRipo/FreqBWCombination/LteFreqBWCombination.zip'
                if os.path.exists(fileAddress):
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    print('Export Freq BW Combination Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    return send_from_directory(os.getcwd()+'/Export/CMServiceRipo/FreqBWCombination/','LteFreqBWCombination.zip')
                else:
                    print('Export Freq BW Combination Layer({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# Umts PSC Conflict
@app.route('/networkUmtsPscConflict',methods=['POST'])
def networkUmtsPscConflict():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNetworkUmtsPscConflict',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/temp'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState,retMsg=cmNetworkUmtsPscConflict(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK'):
                    if (retMsg=='ResponceOK'):
                        print('Export Network UMTS PSC Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                        return Response('/download?fileType=networkUmtsPscConflict&folderName={}'.format(requestID),status=200,mimetype='application/json')
                    elif (retMsg=='notFoundDiscrepancy'):
                        print('Export Network UMTS PSC Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                        return Response(retMsg,status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export Network UMTS PSC Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Network UMTS PSC Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Network UMTS PSC Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
# Gsm BCCH Conflict
@app.route('/networkGsmBcchConflict',methods=['POST'])
def networkGsmBcchConflict():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNetworkGsmBCCHConflict',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/temp'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState,retMsg=cmNetworkGsmBcchConflict(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK'):
                    if (retMsg=='ResponceOK'):
                        print('Export Network GSM BCCH Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                        return Response('/download?fileType=networkGsmBcchConflict&folderName={}'.format(requestID),status=200,mimetype='application/json')
                    elif (retMsg=='notFoundDiscrepancy'):
                        print('Export Network GSM BCCH Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                        return Response(retMsg,status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export Network GSM BCCH Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Network GSM BCCH Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Network GSM BCCH Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# Gsm co Freq Conflict
@app.route('/networkGsmCoFreqConflict',methods=['POST'])
def networkGsmCoFreqConflict():
    reqBody=request.get_json()
    reqBody:dict
    auth=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportNetworkGsmCoFreqConflict',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/temp'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState,retMsg=cmNetworkGsmCoFreqConflict(folderAddress,mongoDbDataBaseUrl,reqBody['provinceName'],reqBody,requestID)
                if (resState=='ResponceOK'):
                    if (retMsg=='ResponceOK'):
                        print('Export Network GSM CoFreq Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                        return Response('/download?fileType=networkGsmCoFreqConflict&folderName={}'.format(requestID),status=200,mimetype='application/json')
                    elif (retMsg=='notFoundDiscrepancy'):
                        print('Export Network GSM CoFreq Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                        updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                        return Response(retMsg,status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export Network GSM CoFreq Conflict({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Network GSM CoFreq Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Network GSM CoFreq Conflict({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json')
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

@app.route('/pmRawDataExport',methods=['POST'])
def pmRawDataExport():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportKPIData',userDbLoadDict['province'],requestID,clientIP)
                folderAddress=os.getcwd()+'/Export/KPIData'
                if not os.path.exists(folderAddress):os.makedirs(folderAddress)
                resState=kpiDataExport(folderAddress,mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK'):
                    print('Export KPI({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response('/download?fileType=kpiData&folderName={}'.format(requestID),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export KPI({})==>UserName:{},LayerProvince:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],reqBody['provinceName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response('NoData',status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export KPI({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export KPI({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')


@app.route('/cmDataDate',methods=['POST'])
def cmDataDate():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'cmDataDate',userDbLoadDict['province'],requestID,clientIP)
                mainDict={'Ericsson_ENM':'','Ericsson_GSM':'','Huawei':'','Nokia':'','Aras':''}
                if os.path.exists('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json'):
                    with open('D:/Backend/ServerDependency/serverTask/DependencyFiles/CMDateData.json','r',encoding='utf-8') as outfile: dumpDateKeyDict=json.load(outfile)
                    mainDict['Huawei']=dumpDateKeyDict.get('HuaweiCfgmmlDump','')
                    mainDict['Ericsson_ENM']=dumpDateKeyDict.get('EricssonENMDump','')
                    mainDict['Nokia']=dumpDateKeyDict.get('NokiaXmlDump','')
                    mainDict['Ericsson_GSM']=dumpDateKeyDict.get('EricssonGsmDump','')
                collectionNameList=myclient['ArasData'].list_collection_names()
                arasDate=''
                for item in collectionNameList:
                    if str(item).startswith('TehranArasData_20'):
                        if arasDate=='':
                            try:arasDate=int(str(item)[-8:])
                            except:continue
                        else:
                            try:
                                if int(str(item)[-8:])>arasDate:arasDate=int(str(item)[-8:])
                            except:continue
                if arasDate!='':mainDict['Aras']=str(int(arasDate))
                return Response(json.dumps(mainDict),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

@app.route('/ericssonCmTaskSchedule',methods=['POST'])
def ericssonCmTaskSchedule():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                if reqBody['taskCheck']==False:
                    print(reqBody)
                    actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ericssonCmTaskSchedule',userDbLoadDict['province'],requestID,clientIP)
                    # taskDict={'taskName':'Ericsson3GPPPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
                    if reqBody['reqType']=='3gpp':taskDict={'taskName':'Ericsson3GPPPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
                    elif reqBody['reqType']=='gsm':taskDict={'taskName':'EricssonGSMPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
                    myclient['NPOUser']['TaskSchedule'].insert_one(taskDict)
                    print('CM Ericsson task schedule({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps({'requestID':requestID}),status=200,mimetype='application/json')
                elif reqBody['taskCheck']==True:
                    taskCheckList=list(myclient['NPOUser']['TaskSchedule'].find({'requestID':reqBody['requestID']},{'_id':False}))
                    if len(taskCheckList)>0:
                        taskCheckDict=taskCheckList[0]
                        return Response(json.dumps({'status':taskCheckDict['status'],'Msg':taskCheckDict['Msg']}),status=200,mimetype='application/json')
                    else:
                        return Response(json.dumps({'Msg':'not found data.'}),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
@app.route('/huawei/cs/CmTaskSchedule',methods=['POST'])
def huaweiCmTaskSchedule():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                if reqBody['taskCheck']==False:
                    actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'huaweiCmTaskSchedule',userDbLoadDict['province'],requestID,clientIP)
                    taskDict={'taskName':'HuaweiPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'lteBackupType':reqBody['lteBackupType'],'status':'Create','Msg':''}
                    myclient['NPOUser']['TaskSchedule'].insert_one(taskDict)
                    print('CM Huawei task schedule({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps({'requestID':requestID}),status=200,mimetype='application/json')
                elif reqBody['taskCheck']==True:
                    taskCheckList=list(myclient['NPOUser']['TaskSchedule'].find({'requestID':reqBody['requestID']},{'_id':False}))
                    if len(taskCheckList)>0:
                        taskCheckDict=taskCheckList[0]
                        return Response(json.dumps({'status':taskCheckDict['status'],'Msg':taskCheckDict['Msg']}),status=200,mimetype='application/json')
                    else:
                        return Response(json.dumps({'Msg':'not found data.'}),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
@app.route('/nokiaCmTaskSchedule',methods=['POST'])
def nokiaCmTaskSchedule():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                if reqBody['taskCheck']==False:
                    actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'nokiaCmTaskSchedule',userDbLoadDict['province'],requestID,clientIP)
                    taskDict={'taskName':'NokiaPaser','requestID':requestID,'taskType':'','startDateTime':reqBody['startDateTime'],'folderName':reqBody['folderName'],'taskList':reqBody['taskList'],'status':'Create','Msg':''}
                    myclient['NPOUser']['TaskSchedule'].insert_one(taskDict)
                    print('CM Nokia task schedule({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps({'requestID':requestID}),status=200,mimetype='application/json')
                elif reqBody['taskCheck']==True:
                    taskCheckList=list(myclient['NPOUser']['TaskSchedule'].find({'requestID':reqBody['requestID']},{'_id':False}))
                    if len(taskCheckList)>0:
                        taskCheckDict=taskCheckList[0]
                        return Response(json.dumps({'status':taskCheckDict['status'],'Msg':taskCheckDict['Msg']}),status=200,mimetype='application/json')
                    else:
                        return Response(json.dumps({'Msg':'not found data.'}),status=200,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')

# ***************************************************** map tools *****************************************************
@app.route('/demElevationProfile',methods=['POST'])
def demElevationProfile():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportDEMElevationProfile',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=demElevationProfileExport(mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK'):
                    print('Export DTM Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export DTM Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export DTM Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export DTM Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
@app.route('/getPointElevation',methods=['POST'])
def getPointElevation():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if ((userDbLoadDict['role']=='Developer')|(userDbLoadDict['role']=='SuperAdmin')|(userDbLoadDict['role']=='Admin')|(userDbLoadDict['role']=='User')):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'ExportPointElevation',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=getPointElevationData(mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK'):
                    print('Export Point Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps(retMsg),status=200,mimetype='application/json')
                elif (resState=='NoData') :
                    print('Export Point Profile({})==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'NoData')
                    return Response(retMsg,status=404,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('Export Point Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(serverErrorMsg,status=500,mimetype='application/json')
                else:
                    print('Export Point Profile({})==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response('Error!...',status=415,mimetype='application/json')
            else:return Response('Error!... Access denied1',status=403,mimetype='application/json')
        else:return Response('Error! Access denied',status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(serverErrorMsg,status=500,mimetype='application/json')
@app.route('/cmDataDelete',methods=['POST'])
def cmDataDelete():
    reqBody=request.get_json()
    reqBody:dict
    auth=token=request.headers['Authorization']
    auth,date,requestID,clientIP=str(auth).split(' ')[1],datetime.now(),str(uuid.uuid4()),request.headers.get('X-Forwarded-For',request.remote_addr).split(':')[0]
    mongoStatus=True
    try:myclient.server_info()
    except:mongoStatus=False
    if mongoStatus:
        userDbLoadDict=list(myclient['NPOUser']['User'].find({'token':auth}))
        if (len(userDbLoadDict)>0):
            userDbLoadDict=userDbLoadDict[0]
            if (userDbLoadDict['userName'] in ['ghasem.yari','mehdi.amirinasab']):
                actionlogID=createActionLog(mongoDbDataBaseUrl,date,userDbLoadDict['userName'],'CMDataDelete',userDbLoadDict['province'],requestID,clientIP)
                resState,retMsg=dropMongoCmData(mongoDbDataBaseUrl,reqBody,requestID)
                if (resState=='ResponceOK'):
                    print('CM Data Delete==>UserName:{},ActionID:{},ResponseStatus=successfully(200)'.format(date,userDbLoadDict['userName'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ResponceOK')
                    return Response(json.dumps({'retMsg':retMsg}),status=200,mimetype='application/json')
                elif (resState=='ValueError'):
                    print('CM Data Delete==>UserName:{},Role:{},ActionID:{},ResponseStatus=ServerError(500)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerError')
                    return Response(json.dumps({'retMsg':retMsg}),status=500,mimetype='application/json')
                else:
                    print('CM Data Delete==>UserName:{},Role:{},ActionID:{},ResponseStatus=Error(415)'.format(date,userDbLoadDict['userName'],userDbLoadDict['role'],requestID))
                    updateActionLog(mongoDbDataBaseUrl,actionlogID,'ServerUnsupported')
                    return Response(json.dumps({'retMsg':'Error!...'}),status=415,mimetype='application/json')
            else:return Response(json.dumps({'retMsg':'Error!... Access denied'}),status=403,mimetype='application/json')
        else:return Response(json.dumps({'retMsg':'Error!... Access denied'}),status=403,mimetype='application/json') 
    else:
        print(mongoDBErrorMsg)
        return Response(json.dumps({'retMsg':serverErrorMsg}),status=500,mimetype='application/json')


# File Download
@app.route('/download',methods=['GET'])
def download():
    huaweiCmFileType=['huaweiLteToGeranRelation','huaweiLteToUtranRelation','huaweiLteToLteRelation','huaweiTddFrameAudit','huaweiPciAudit','huaweiLteToGsmUmtsParameter','huaweiSrvccParameter','huaweiMmeAudit','huaweiIdleMobilityParameter','huaweiTacLacMapping','huaweiIbs','huaweiCsfbParameter','huaweiNrAnchoringParameter','huaweiCaParameter','huaweiVolteParameter','huaweiUmtsToGsmRelation','huaweiUmtsToLteRelation','huaweiUmtsIntraFreqRelation','huaweiUmtsInterFreqRelation','huaweiRtwpParameter','huaweiHandoverParameter','huaweiRncLevelParameter','huaweiUmtsCellLevelParameter','huaweiGsmCellLevelParameter','huaweiGsmToLteRelation','huaweiGsmToUmtsRelation','huaweiNFreqRelation','huaweiConnectedModParameter','huaweiMissingAnchor','huaweiRetParameter','nrx2','nrx2MissingAbnormal','huaweiCellAudit','huaweiOverlapIndicatorAudit','huaweiCrsPortMapAudit']
    ericssonCmFileType=['ericssonRetParameter','ericssonMasterDB','ericssonBoardCapabilityParameter','ericssonLteCaAudit','ericssonCsfbParameter','ericssonEnodeBFunctionParameter','ericssonEutranCellParameter','ericssonLteToGeranRelation','ericssonLteToGsmUmtsParameter','ericssonLteToLteRelation','ericssonLteToUtranRelation','ericssonMmeAudit','ericssonCellAudit','ericssonSrvccParameter','ericssonVolteParameter','ericssonMissingAnchor','lteTermpointToENB','nrTermpointToGNB','ericssonExternalMIMOParameter','ericssonRimParameter','ericssonNoOfTxParameter','ericssonBscExternalCellParameter','ericssonUmtsToGsmRelation','ericssonUmtsToUmtsRelation','ericssonAbnormalX2Audit']
    cmripoType=['ericssonUmtsCellStatus','ericssonGsmCellStatus','networkUmtsPscConflict','networkGsmBcchConflict','networkGsmCoFreqConflict']
    huaweiPsFileType=['huaweiPsCrsPortMapAudit','huaweiPsPADicrepancyAudit','huaweiPsOverlapIndicatorAudit','huaweiPsCellDiscrepancyAudit','huaweiPsRetAudit','huaweiPsVolteFeatureAudit','huaweiOverDistanceLteToLteRelation','huaweiAntennaStudy','huaweiOverDistanceNrToNrRelation','huaweiOverDistanceLteToNrRelation']
    ericssonPsFileType=['ericssonEndcParaDicrepancyAudit','ericssonOverDistanceLteToLteRelation','ericssonAntennaStudy','ericssonPZero','ericssonTacLacMapping','ericssonLteToUmtsPSCConflict','ericssonTermPointToGNB','TddSync']
    ericssonGsmFileType=['']
    fileType=request.args['fileType']
    if fileType=='siteDataExport':
        fileName=os.listdir(os.getcwd()+'/Export/SiteData/{}'.format(request.args['folderName']))
        return send_from_directory(os.getcwd()+'/Export/SiteData/{}'.format(request.args['folderName']),fileName[0])
    elif fileType=='cellIDExport':
        fileName=os.listdir(os.getcwd()+'/Export/CellID/{}'.format(request.args['folderName']))
        return send_from_directory(os.getcwd()+'/Export/CellID/{}'.format(request.args['folderName']),fileName[0])
    elif fileType=='borderKml':
        return send_from_directory(os.getcwd()+'/Export/Border/{}'.format(request.args['provinceName']),'{}.kml'.format(request.args['fileName']))
    elif fileType=='routeKmlExport':
        return send_from_directory(os.getcwd()+'/Export/Route','{}.kml'.format(request.args['fileName']))
    elif fileType=='kmlExport':
        kmlType=request.args['kmlType']
        if (kmlType=='kmlGenerate'):
            folderName=request.args['folderName']
            return send_from_directory(os.getcwd()+'/Export/Kml','{}.zip'.format(folderName))
    elif fileType=='epDataExport':
        folderName=request.args['folderName']
        fileNameList=os.listdir(os.getcwd()+'/Export/EP/{}'.format(request.args['folderName']))
        shutil.make_archive(os.getcwd()+'/Export/EP/{}/{}'.format(request.args['folderName'],str(fileNameList[0]).split('.')[0]),'zip',os.getcwd()+'/Export/EP/{}'.format(request.args['folderName']),fileNameList[0])
        fileNameList=os.listdir(os.getcwd()+'/Export/EP/{}'.format(request.args['folderName']))
        for item in fileNameList:
            if item.split('.')[1]=='zip':fileName=item
        return send_from_directory(os.getcwd()+'/Export/EP/{}'.format(request.args['folderName']),fileName)
    elif fileType=='cellFileDataExport':
        folderName=request.args['folderName']
        fileNameList=os.listdir(os.getcwd()+'/Export/CellFile/{}'.format(request.args['folderName']))
        shutil.make_archive(os.getcwd()+'/Export/CellFile/{}/{}'.format(request.args['folderName'],str(fileNameList[0]).split('.')[0]),'zip',os.getcwd()+'/Export/CellFile/{}'.format(request.args['folderName']),fileNameList[0])
        fileNameList=os.listdir(os.getcwd()+'/Export/CellFile/{}'.format(request.args['folderName']))
        for item in fileNameList:
            if item.split('.')[1]=='zip':fileName=item
        return send_from_directory(os.getcwd()+'/Export/CellFile/{}'.format(request.args['folderName']),fileName)
    elif fileType=='cellRefDataExport':
        folderName=request.args['folderName']
        fileNameList=os.listdir(os.getcwd()+'/Export/CellRef/{}'.format(request.args['folderName']))
        shutil.make_archive(os.getcwd()+'/Export/CellRef/{}/{}'.format(request.args['folderName'],str(fileNameList[0]).split('.')[0]),'zip',os.getcwd()+'/Export/CellRef/{}'.format(request.args['folderName']),fileNameList[0])
        fileNameList=os.listdir(os.getcwd()+'/Export/CellRef/{}'.format(request.args['folderName']))
        for item in fileNameList:
            if item.split('.')[1]=='zip':fileName=item
        return send_from_directory(os.getcwd()+'/Export/CellRef/{}'.format(request.args['folderName']),fileName)
    elif fileType=='cddExport':
        return send_from_directory(os.getcwd()+'/Export/CDD','{}.zip'.format(request.args['folderName']))
    elif fileType=='NrToNrRelationCommand':
        return send_from_directory(os.getcwd()+'/Export/NrToNrRelationCommand','{}.zip'.format(request.args['folderName']))
    elif fileType=='NrAnchoringFileExport':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/NrAnchoring','{}.zip'.format(request.args['folderName']))
    elif fileType in huaweiPsFileType:
        return send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(request.args['folderName']))
    elif fileType in ericssonPsFileType:
        return send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(request.args['folderName']))
    elif fileType in ericssonGsmFileType:
        return send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonPlanningSchima':
        return send_from_directory(os.getcwd()+'/Export/TempFolder','{}.zip'.format(request.args['folderName']))
    elif fileType in huaweiCmFileType:
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType in ericssonCmFileType:
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType in cmripoType:
        return send_from_directory(os.getcwd()+'/Export/temp','{}.zip'.format(request.args['folderName']))
    elif fileType in ['ericssonModernization','huaweiModernization']:
        return send_from_directory(os.getcwd()+'/Export/Modernization','{}.zip'.format(request.args['fileName']))
    elif fileType=='ericssonPciAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/PciAudit','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonTddFrameAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/TddFrameAudit','{}.zip'.format(request.args['folderName']))
    elif fileType=='carrierAggCommand':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/CA','{}.zip'.format(request.args['folderName']))
    elif fileType=='rawDumpAudit':
        return send_from_directory(os.getcwd()+'/Export/RawDump/{}_{}'.format(request.args['vendorName'],request.args['cmDate']),'{}.zip'.format(request.args['moName']))
    elif fileType=='cellToCellComparison':
        return send_from_directory(os.getcwd()+'/Export/CellToCellComparison','{}.zip'.format(request.args['folderName']))
    elif fileType=='cellIn2DateComparison':
        return send_from_directory(os.getcwd()+'/Export/CellIn2DateComparison','{}.zip'.format(request.args['folderName']))
    elif fileType=='kpiData':
        return send_from_directory(os.getcwd()+'/Export/KPIData','{}.csv'.format(request.args['folderName']))
    elif fileType=='ericssonNiActivity':
        return send_from_directory(os.getcwd()+'/Export/niActivity','{}.zip'.format(request.args['folderName']))
    elif fileType=='logExport':
        return send_from_directory(os.getcwd()+'/Export/Log','{}.csv'.format(request.args['fileName']))
    '''
    elif fileType=='ericssonBoardCapabilityParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonLteCaAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonCsfbParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonEnodeBFunctionParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonEutranCellParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonLteToGeranRelation':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonLteToGsmUmtsParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonLteToLteRelation':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonLteToUtranRelation':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonMmeAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonSrvccParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonVolteParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='lteTermpointToENB':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonMasterDB':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='ericssonRetParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Ericsson/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiLteToGeranRelation':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiLteToUtranRelation':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/UtranRelation','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiLteToLteRelation':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiTddFrameAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiPciAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiLteToGsmUmtsParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiSrvccParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiMmeAudit':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiIdleMobilityParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))    
    elif fileType=='huaweiTacLacMapping':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiIbs':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiCsfbParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiNrAnchoringParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiCaParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    elif fileType=='huaweiVolteParameter':
        return send_from_directory(os.getcwd()+'/Export/CM/Huawei/Temp','{}.zip'.format(request.args['folderName']))
    '''

if __name__=='__main__':
    # app.run(host=hostName,port=port,debug='on')
    # serve(app,host=hostName,port=port,threads=4)
    app.run(host=hostName,port=port)
    http_server=WSGIServer((hostName,port),app)
    http_server.serve_forever()
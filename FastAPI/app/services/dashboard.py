from app.utils.files import encode_json, make_dirs
import logging
from app.utils.files import save_upload
from app.utils.files import send_from_directory
from app.utils.request import client_ip
from datetime import datetime
from fastapi import Response
from app.services.DTDashbourd import dtCarrierRawDataToJson
from app.services.DTDashbourd import dtCountOfEachKpiValueGraph
from app.services.DTDashbourd import dtKpiPerDistanceGraph
from app.services.DTDashbourd import dtPCIRawDataToJson
from app.services.DTDashbourd import dtRawDataImport
from app.services.DTDashbourd import dtRawDataLegend
from app.services.DTDashbourd import dtRawDataToCsvExport
from app.services.DTDashbourd import dtRawDataToJsonLayer
from app.services.DTDashbourd import dtSectorDataToJsonLayer
from app.services.actionLog import createActionLog
from app.services.actionLog import updateActionLog
from app.services.ericssonLoadBalancingPayloadWithIntra import ericssonLoadBalancingBaseOnPayloadBH
from app.services.ericssonModernization import ericssonModernization
from app.services.huaweiLoadBalancingPayloadWithIntra import huaweiLoadBalancingBaseOnPayloadBH
from app.services.huaweiModernization import huaweiModernization
from app.services.ltePsDashboard import ltePsAvailableSiteDataExport
from app.services.ltePsDashboard import ltePsAvailableSiteDataGraph
from app.services.ltePsDashboard import ltePsCellFddTddTypeDataExport
from app.services.ltePsDashboard import ltePsDlBandWidthListExport
from app.services.ltePsDashboard import ltePsFreqDataExport
from app.services.ltePsDashboard import ltePsKpiDataGraph
from app.services.ltePsDashboard import ltePsLegendDataExport
from app.services.ltePsDashboard import ltePsMiMoListExport
from app.services.ltePsDashboard import ltePsMimoDataExport
from app.services.ltePsDashboard import ltePsNeNameListExport
from app.services.ltePsDashboard import ltePsPPMDataGraph
from app.services.ltePsDashboard import ltePsSiteKmlJsonCreate
from app.services.ltePsDashboard import ltePsThroughputLastDataExport
from app.services.ltePsDashboard import ltePsTopSectorDataExport
from app.services.ltePsDashboard import ltePsTrafficHeatmapJsonCreate
from app.services.ltePsDashboard import ltePsTrafficKmlJsonCreate
from app.services.ltePsDashboard import ltePsTrafficLastDataExport
from app.services.maryam3 import CarrierDistributLayer
from app.services.maryam3 import countvalue
from app.services.maryam3 import defaultDate
from app.services.maryam3 import hardwareUnits
from app.services.maryam3 import mimoTrafficAndCellsByBand
from app.services.maryam3 import mimoTrafficAndCellsByBandwithregion
from app.services.maryam3 import siteTypeDistribut
from app.services.maryam3 import trafficDistribution
from app.services.nrShare2 import legendDataExport
from app.services.nrShare2 import nrShareFreqDataExport2
from app.services.nrShare2 import nrShareHeatmapJsonCreate2
from app.services.nrShare2 import nrShareKmlJsonCreate2
from app.services.nrShare2 import nrShareLastDataExport2
from app.services.nrShare2 import nrShareLastSiteDataExport2
from app.services.nrShare2 import nrShareMimoDataExport2
from app.services.nrShare2 import nrShareNeNameListExport2
from app.services.nrShare2 import nrShareNrSiteKmlJsonCreate2
from app.services.nrShare2 import nrShareSelectedKpiDataGraph2
from app.services.nrShare2 import nrShareSelectedKpiLastDataExport2
from app.services.nrShare2 import nrShareSelectedKpiNeNameListExport2
from app.services.nrShare2 import nrShareSiteCountListExport2
from app.services.nrShare2 import nrShareSiteDataGraph2
from app.services.nrShare2 import nrShareSyncDataExport2
from app.services.nrShare2 import nrShareThroughputLastDataExport2
from app.services.nrShare2 import nrShareinitFreqDataExport2
from app.services.nrShare2 import nrbestWorstSectorTableDataExport2
from app.services.nrShare2 import nrshareDataGraph2
import os
import pathlib
import uuid

logger = logging.getLogger(__name__)


async def ltePs(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # 4G site KML layer(Geojson)
    if reqBody['serviceName']=='siteLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/4GPS/Layer')
        functionResStatusCode,functionResMsg=await ltePsSiteKmlJsonCreate(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS KML layer(Geojson)
    elif reqBody['serviceName']=='kmlLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/4GPS/Layer')
        functionResStatusCode,functionResMsg=await ltePsTrafficKmlJsonCreate(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS heatmap layer(Geojson)
    elif reqBody['serviceName']=='heatmapLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/4GPS/Layer')
        functionResStatusCode,functionResMsg=await ltePsTrafficHeatmapJsonCreate(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS Heatmap layer legend
    elif reqBody['serviceName']=='heatmapLayerLegend':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsLegendDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G Traffic last data
    elif reqBody['serviceName']=='ltePsTrafficLastData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsTrafficLastDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G Throughput last data
    elif reqBody['serviceName']=='ltePsThroughputLastData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsThroughputLastDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS KPI Data Graph
    elif reqBody['serviceName']=='ltePsKpiDataGraph':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsKpiDataGraph(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS PPM Data Graph
    elif reqBody['serviceName']=='ltePsPPMDataGraph':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsPPMDataGraph(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS KPI Name list
    elif reqBody['serviceName']=='ltePsKpiNameList':
        # actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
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
        # await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'dataList':neTypeList}),status_code=200,media_type='application/json')
    # 4G PS MIMO data
    elif reqBody['serviceName']=='ltePsMIMOData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsMimoDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS Freq data
    elif reqBody['serviceName']=='ltePsFreqData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsFreqDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS FDD/TDD data
    elif reqBody['serviceName']=='ltePsFddTddData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsCellFddTddTypeDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS available site data
    elif reqBody['serviceName']=='ltePsAvailableSiteData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsAvailableSiteDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS available site data graph
    elif reqBody['serviceName']=='ltePsAvailableSiteDataGraph':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsAvailableSiteDataGraph(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS best/worst table data
    elif reqBody['serviceName']=='ltePsTableData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsTopSectorDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS ne type list
    elif reqBody['serviceName']=='ltePsSiteCountNeTypeList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Vendor','City','RNC','TAC']
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'dataList':neTypeList}),status_code=200,media_type='application/json')
    # 4G PS ne name list
    elif reqBody['serviceName']=='ltePsNeNameList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsNeNameListExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS MIMO list
    elif reqBody['serviceName']=='ltePsMIMOList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsMiMoListExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 4G PS DL_BW list
    elif reqBody['serviceName']=='ltePsDlBWList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await ltePsDlBandWidthListExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def nrShare(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # 5G share site KML layer(Geojson)
    if reqBody['serviceName']=='siteLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/5GShare/Layer')
        functionResStatusCode,functionResMsg=await nrShareNrSiteKmlJsonCreate2(OutputFolderAddress)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share KML layer(Geojson)
    elif reqBody['serviceName']=='kmlLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/5GShare/Layer')
        functionResStatusCode,functionResMsg=await nrShareKmlJsonCreate2(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share Heatmap layer(Geojson)
    elif reqBody['serviceName']=='heatmapLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/5GShare/Layer')
        functionResStatusCode,functionResMsg=await nrShareHeatmapJsonCreate2(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share Heatmap layer legend
    elif reqBody['serviceName']=='heatmapLayerLegend':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await legendDataExport(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share ne type list
    elif reqBody['serviceName']=='nrShareGraphNeTypeList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Province','Vendor','City','Districts','RNC','TAC','Site','Sector']
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'dataList':neTypeList}),status_code=200,media_type='application/json')
    # 5G share ne name list
    elif reqBody['serviceName']=='nrShareGraphNeNameList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareNeNameListExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share ne data
    elif reqBody['serviceName']=='nrShareGraphNeData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrshareDataGraph2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G/4G site count type list
    elif reqBody['serviceName']=='siteCountGraphNeTypeList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Province','Vendor','City','Districts','RNC','TAC']
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'dataList':neTypeList}),status_code=200,media_type='application/json')
    # 5G/4G site count name list
    elif reqBody['serviceName']=='siteCountGraphNeNameList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareSiteCountListExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # # 5G/4G site count ne data
    elif reqBody['serviceName']=='siteCountGraphNeData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareSiteDataGraph2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share last data
    elif reqBody['serviceName']=='nrShareLastData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareLastDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G site count last data
    elif reqBody['serviceName']=='siteCountLastData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareLastSiteDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share best/worst table data
    elif reqBody['serviceName']=='nrShareTableData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrbestWorstSectorTableDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # ***************************************
    # 5G share MIMO data
    elif reqBody['serviceName']=='nrShareMIMOData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareMimoDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share Init Freq data
    elif reqBody['serviceName']=='nrShareInitFreqData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareinitFreqDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share Freq data
    elif reqBody['serviceName']=='nrShareFreqData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareFreqDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # ***************************************
    # 5G share Selected KPI last data
    elif reqBody['serviceName']=='nrShareSelectedKpiLastData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareSelectedKpiLastDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share Selected KPI ne type list
    elif reqBody['serviceName']=='nrShareSelectedKpiNeTypeList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        neTypeList=['Province','Vendor','City','Districts','RNC','TAC','Site','Sector']
        await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'dataList':neTypeList}),status_code=200,media_type='application/json')
    # 5G share Selected KPI Name list
    elif reqBody['serviceName']=='nrShareSelectedKpiNameList':
        # actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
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
        # await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
        return Response(await encode_json({'dataList':neTypeList}),status_code=200,media_type='application/json')
    # 5G share ne name list
    elif reqBody['serviceName']=='nrShareSelectedKpiNeNameList':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareSelectedKpiNeNameListExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share ne name list
    elif reqBody['serviceName']=='nrShareSelectedKpiGraphNeData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareSelectedKpiDataGraph2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share THR Last Data
    elif reqBody['serviceName']=='nrShareThrLastData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareThroughputLastDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # 5G share sync Data
    elif reqBody['serviceName']=='nrShareSyncData':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await nrShareSyncDataExport2(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def dt(request, reqBody: dict, importedFile):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # DT tec list
    if reqBody['serviceName']=='dtTecList':
        return Response(await encode_json({'dataList':['2G','3G','4G','5G']}),status_code=200,media_type='application/json')
    # DT sector layer
    elif reqBody['serviceName']=='dtSectorLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=await dtSectorDataToJsonLayer(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT KPI raw data layer
    elif reqBody['serviceName']=='dtRawDataLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=await dtRawDataToJsonLayer(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT layer legend
    elif reqBody['serviceName']=='dtLayerLegend':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await dtRawDataLegend(reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT PCI raw data layer
    elif reqBody['serviceName']=='dtPciDataLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=await dtPCIRawDataToJson(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT Carrier raw data layer
    elif reqBody['serviceName']=='dtCarrierDataLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=await dtCarrierRawDataToJson(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT KPI per distance graph
    elif reqBody['serviceName']=='dtKpiPerDistanceGraph':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await dtKpiPerDistanceGraph(reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT count of each KPI value graph
    elif reqBody['serviceName']=='dtCountOfEachKpiValueGraph':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await dtCountOfEachKpiValueGraph(reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'dataList':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT raw data export
    elif reqBody['serviceName']=='dtRawDataExport':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join(os.getcwd(),'Export','Dashboard','DT')
        functionResStatusCode,functionResMsg=await dtRawDataToCsvExport(OutputFolderAddress,reqBody,requestID)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # DT raw data import
    elif reqBody['serviceName']=='importDTFile':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        fileFormat=pathlib.Path(importedFile.filename).suffix
        if fileFormat!='.csv':return Response(await encode_json({'msg':'Error! Incorrect file format(correct format .csv)'}),status_code=415,media_type='application/json')
        await make_dirs(os.path.join(os.getcwd(),'UploadedBackup','DT',requestID),exist_ok=True)
        importedFileAddress=os.path.join(os.getcwd(),'UploadedBackup','DT',requestID,importedFile.filename)
        await save_upload(importedFile, importedFileAddress)
        functionResStatusCode,functionResMsg=await dtRawDataImport(importedFileAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(await encode_json({'msg':functionResMsg}),status_code=functionResStatusCode,media_type='application/json')
        else:return Response(await encode_json({'msg':functionResMsg}),status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def loadBalancing(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # Huawei Load Balancing
    if reqBody['serviceName']=='huaweiLoadBalancing':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/LoadBalance')
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await huaweiLoadBalancingBaseOnPayloadBH(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            logger.info(functionResMsg)
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # Ericsson Load Balancing
    elif reqBody['serviceName']=='ericssonLoadBalancing':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Dashboard/LoadBalance')
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await ericssonLoadBalancingBaseOnPayloadBH(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            logger.info(functionResMsg)
            return await send_from_directory(OutputFolderAddress,functionResMsg)
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')

    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def modernization(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    # Ericsson Modernization
    if reqBody['serviceName']=='ericssonModernization':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Modernization')
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await ericssonModernization(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response('/download?fileType=ericssonModernization&fileName={}'.format(functionResMsg),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    # Huawei Modernization
    elif reqBody['serviceName']=='huaweiModernization':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,reqBody['serviceName'],'Tehran',requestID,clientIP)
        OutputFolderAddress=os.path.join('Export/Modernization')
        await make_dirs(OutputFolderAddress,exist_ok=True)
        functionResStatusCode,functionResMsg=await huaweiModernization(OutputFolderAddress,reqBody)
        if functionResStatusCode==200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response('/download?fileType=huaweiModernization&fileName={}'.format(functionResMsg),status_code=functionResStatusCode,media_type='application/json')
        elif functionResStatusCode in [404,500]:return Response(functionResMsg,status_code=functionResStatusCode,media_type='application/json')
        else:return Response(functionResMsg,status_code=400,media_type='application/json')
    else:return Response('Bad Request: The server could not understand or process your request due to invalid syntax or malformed data.',status_code=404,media_type='application/json')


async def ericssonLteHW(request, reqBody: dict):
    date, requestID, clientIP = datetime.now(), str(uuid.uuid4()), client_ip(request)
    userName = request.state.user['userName']
    serviceName = reqBody.get("serviceName")
# # *****
    if serviceName == 'defaultDate':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await defaultDate(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(await encode_json(functionResMsg), status_code=functionResStatusCode, media_type='application/json')
        else: return Response(await encode_json(functionResMsg), status_code=400, media_type='application/json')
    if serviceName == 'countvalue':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await countvalue(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')
# # *****
    if serviceName == 'CarrierDistributLayer':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await CarrierDistributLayer(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')
# # *****
    if serviceName == 'siteTypeDistribut':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await siteTypeDistribut(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')
    if serviceName == 'trafficDistribution':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await trafficDistribution(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')
    if serviceName == 'mimoTrafficAndCellsByBand':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await mimoTrafficAndCellsByBand(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')

    if serviceName == 'trafficDistribution':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await trafficDistribution(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')
    if serviceName == 'mimoTrafficAndCellsByBandwithregion':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await mimoTrafficAndCellsByBandwithregion(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')


    if serviceName == 'hardwareUnits':
        actionlogID=await createActionLog(request.app.state.mongo, date,userName,serviceName,'Tehran',requestID,clientIP)
        functionResStatusCode,functionResMsg=await hardwareUnits(reqBody)
        if functionResStatusCode == 200:
            await updateActionLog(request.app.state.mongo, actionlogID,'ResponceOK')
            return Response(await encode_json({'msg':functionResMsg}),status_code=200,media_type='application/json')
        elif functionResStatusCode in [404, 500]: return Response(functionResMsg, status_code=functionResStatusCode, media_type='application/json')
        else: return Response(functionResMsg, status_code=400, media_type='application/json')

from app.utils.workers import offload
import json,pymongo,time,pickle
from shapely.geometry import Polygon,LineString,MultiLineString
import geopandas as gpd
import pandas as pd
from matplotlib import pyplot as plt

@offload
def nonProvinceRouteExport(jsonFileAddress:str,kmlFileAddress:str,RouteData,coordinateList:list,classList:list,requestID:str):
    # try:
        # print(coordinateList)
        region=Polygon(coordinateList)
        Route_gdf=gpd.GeoDataFrame(RouteData)
        Route_gdf=Route_gdf[Route_gdf['class'].isin(classList)].copy()
        Route_gdf.reset_index(inplace=True,drop=True)
        regionRoute_gdf=Route_gdf.clip(region)
        regionRoute_gdf.reset_index(inplace=True,drop=True)
        if len(regionRoute_gdf)>0:
            regionRouteLength=regionRoute_gdf.length.sum()*111000
            polygonSeriesJson=regionRoute_gdf.to_json()
            polygonSeriesJsonDict=json.loads(polygonSeriesJson)
            regionRoute_gdf['color']='#00dddd'
            regionRoute_gdf.loc[regionRoute_gdf['class']=='secondary','color']='#007dff'
            regionRoute_gdf.loc[regionRoute_gdf['class']=='primary','color']='#0000ff'
            regionRoute_gdf.to_file(jsonFileAddress)
            with open(jsonFileAddress,'r',encoding='utf-8') as jsonfile:routeDataJson=json.load(jsonfile)
            routeDataJson['requestID']=routeDataJson.pop('name')
            routeDataJson['requestID']=requestID
            routeDataJson['RouteLength']=regionRouteLength
            with open(jsonFileAddress,'w',encoding='utf-8') as outfile:json.dump(routeDataJson,outfile,indent=4)
            lableColor,lineColor,lineSize='ff000000',['ffff0000','ffff7d00','ffdddd00'],[6,3,1.5]
            KML=open(kmlFileAddress,'w',encoding='utf-8')
            KML.write('<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2" xmlns:gx="http://www.google.com/kml/ext/2.2" xmlns:kml="http://www.opengis.net/kml/2.2" xmlns:atom="http://www.w3.org/2005/Atom">\n<Document><name>Route</name>\n<open>1</open>\n')
            KML.write('<Style id="primary"><LabelStyle><color>{}</color><scale>0</scale></LabelStyle><LineStyle><color>{}</color><width>{}</width></LineStyle></Style>\n'.format(lableColor,lineColor[0],lineSize[0]))
            KML.write('<Style id="secondary"><LabelStyle><color>{}</color><scale>0</scale></LabelStyle><LineStyle><color>{}</color><width>{}</width></LineStyle></Style>\n'.format(lableColor,lineColor[1],lineSize[0]))
            KML.write('<Style id="alley"><LabelStyle><color>{}</color><scale>0</scale></LabelStyle><LineStyle><color>{}</color><width>{}</width></LineStyle></Style>\n'.format(lableColor,lineColor[2],lineSize[0]))
            KML.write('<Folder>\n<name>RoadName</name>\n')
            for item in polygonSeriesJsonDict['features']:
                roadName=item['properties']['roadName']
                roadClass=item['properties']['class']
                lineStringType=item['geometry']['type']
                lineStringCoordinates=item['geometry']['coordinates']
                KML.write('<Placemark><name>{}</name><visibility>0</visibility><Snippet maxLines="0"></Snippet><description><![CDATA[<html xmlns:fo="http://www.w3.org/1999/XSL/Format" xmlns:msxsl="urn:schemas-microsoft-com:xslt"><head><META http-equiv="Content-Type" content="text/html"><meta http-equiv="content-type" content="text/html; charset=UTF-8"></head><body style="margin:0px 0px 0px 0px;overflow:auto;background:#FFFFFF;"><table style="font-family:Times New Roman,Verdana,Times;font-size:11px;text-align:left;width:100%;border-collapse:collapse;padding:3px 3px 3px 3px"><tr bgcolor="#D4E4F3"><td>RoadClass</td><td>{}</td></tr></table>]]></description><styleUrl>#{}</styleUrl><MultiGeometry>'.format(roadName,roadClass,roadClass))
                if lineStringType=='LineString':
                    cordinateString=''
                    for element in lineStringCoordinates:
                        element=str(element)
                        element=element.replace(' ','')
                        element=element.replace('[','')
                        element=element.replace(']',',0 ')
                        cordinateString+=element
                    cordinateString=cordinateString.replace(',0 ,0 ',',0 ')
                    KML.write('<LineString><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><coordinates>{}</coordinates></LineString>'.format(cordinateString))
                elif lineStringType=='MultiLineString':
                    for element in lineStringCoordinates:
                        cordinateString=''
                        for subElement in lineStringCoordinates:
                            subElement=str(subElement)
                            subElement=subElement.replace(' ','')
                            subElement=subElement.replace('[','')
                            subElement=subElement.replace(']',',0 ')
                            cordinateString+=subElement
                        cordinateString=cordinateString.replace(',0 ,0 ',',0 ')
                        KML.write('<LineString><tessellate>1</tessellate><extrude>1</extrude><altitudeMode>clampToGround</altitudeMode><coordinates>{}</coordinates></LineString>'.format(cordinateString))
                KML.write('</MultiGeometry></Placemark>\n')
            KML.write('</Folder>\n</Document>\n</kml>\n')
            return('ResponceOK',routeDataJson)
        else:return('NoData','NoData')
    # except:return('ValueError','OperationError')
# print(nonProvinceRouteExport('Route.json','Route.kml',[[46.16775034209493,38.03937171048963],[46.16615836049732,38.0414962871051],[46.16296795553454,38.04203227700989],[46.15742114724308,38.04289198963147],[46.15370344582713,38.04280659750185],[46.14861769968741,38.04113932269585],[46.14263861516288,38.03886020458096],[46.13709125057667,38.03432543899672],[46.1188249218229,38.01637217739722],[46.11843230129613,38.0158517889958],[46.12468954270692,38.01775762481876],[46.13610269107971,38.01388213766369],[46.14113075706528,38.01474333085134],[46.15041671416961,38.01610112569026],[46.16691157430667,38.02180784815992],[46.17145163674696,38.02663155412507],[46.17122599372705,38.0339962048333],[46.16775034209493,38.03937171048963]],['primary','secondary'],'356f2e0a-f336-4e43-b6c3-acac06e20c69'))
 
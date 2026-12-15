from app.utils.workers import offload

import os,math,pymongo,json
import numpy as np
from PIL import Image
from pyproj import Geod
import matplotlib.pyplot as plt

def rgb_to_elevation(r,g,b):
    code=(int(r)<<16)+(int(g)<<8)+int(b)
    return code*0.1-10000.0
def bilinear_sample_elevation(im,xf,yf):
    width,height=im.size
    if xf<0: xf=0.0
    if yf<0: yf=0.0
    if xf>width-1: xf=width-1.0
    if yf>height-1: yf=height-1.0
    x0=int(math.floor(xf))
    y0=int(math.floor(yf))
    x1=min(x0+1,width-1)
    y1=min(y0+1,height-1)
    dx=xf-x0
    dy=yf-y0
    h0=rgb_to_elevation(*im.getpixel((x0,y0)))*(1-dx)+rgb_to_elevation(*im.getpixel((x1,y0)))*dx
    h1=rgb_to_elevation(*im.getpixel((x0,y1)))*(1-dx)+rgb_to_elevation(*im.getpixel((x1,y1)))*dx
    h=h0*(1-dy)+h1*dy
    return h

@offload
def demElevationProfileExport(mongoDbDataBaseUrl:str,dataFilter:dict,requestID:str):
    # try:
        myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
        startLat,startLong,endLat,endLong=dataFilter.get('startLat',''),dataFilter.get('startLong',''),dataFilter.get('endLat',''),dataFilter.get('endLong','')
        numSamples,zoom,tileSize=100,16,512
        tilesDir='D:/TileServer/tiles/dem-v4'
        geod=Geod(ellps="WGS84")
        distances=[0.0]
        geoPointsLat=[startLat]
        geoPointsLong=[startLong]
        lats=np.linspace(startLat,endLat,numSamples)
        lons=np.linspace(startLong,endLong,numSamples)
        path_coords=list(zip(lats,lons))
        tileCache,elevations,badTiles={},[],set()
        for idx,(lat,lon) in enumerate(path_coords):
            xg=(lon+180.0)/360.0*(2.0**zoom)*tileSize
            yg=(1.0-math.log(math.tan(math.radians(lat))+1.0/math.cos(math.radians(lat)))/math.pi)/2.0*(2.0**zoom)*tileSize
            tile_x=int(math.floor(xg/tileSize))
            tile_y=int(math.floor(yg/tileSize))
            frac_x=(xg-tile_x*tileSize)/tileSize
            frac_y=(yg-tile_y*tileSize)/tileSize
            tilePath=os.path.join(tilesDir,str(zoom),str(tile_x),'{}.png'.format(tile_y))
            if not os.path.exists(tilePath):
                elevations.append(np.nan)
                badTiles.add((tile_x,tile_y))
                continue
            key=(zoom,tile_x,tile_y)
            if key in tileCache:im=tileCache[key]
            else:
                try:
                    im=Image.open(tilePath).convert("RGB")
                    tileCache[key]=im
                except Exception as e:
                    elevations.append(np.nan)
                    badTiles.add((tile_x,tile_y))
                    continue
            width,height=im.size
            px=frac_x*width
            py=frac_y*height
            if px<0: px=0.0
            if py<0: py=0.0
            if px>width-1: px=width-1.0
            if py>height-1: py=height-1.0
            try:elevation=bilinear_sample_elevation(im,px,py)
            except Exception as e:elevation=np.nan
            elevations.append(elevation)
        for i in range(1,len(path_coords)):
            lat1,lon1=path_coords[i-1]
            lat2,lon2=path_coords[i]
            _,_,d_m=geod.inv(lon1,lat1,lon2,lat2)
            distances.append(distances[-1]+d_m/1000.0)
            geoPointsLat.append(lat2)
            geoPointsLong.append(lon2)
            # geoPoints.append([lat2,lon2])
        badVals=[v for v in elevations if not np.isnan(v) and (v<-11000 or v>12000)]
        if badVals:return('NoData',{'data':[]})
        resultFinal=list(zip(distances,elevations))
        if len(distances)&len(elevations):output=[[dis*1000,elev] for dis,elev in resultFinal]
        # with open('outputjson.json','w',encoding='utf-8') as outfile:json.dump({'data':output},outfile,indent=4)
        return('ResponceOK',{'data':output})
    # except:return('ValueError','NoData')

# print(demElevationProfileExport('mongodb://localhost:27017/',{'startLat':35.12357480084898,'startLong':50.76519724165297,'endLat':35.95462917258295,'endLong':52.1117402315238},'03e6151f-cf95-4999-afaf-be73c8f61440')[1]['data'][0])
# demElevationProfileExport('mongodb://localhost:27017/',{'startLat':35.75512342101987,'startLong':51.33659420828396,'endLat':35.75526975204959,'endLong':51.34924037747113},'03e6151f-cf95-4999-afaf-be73c8f61440')


@offload
def getPointElevationData(mongoDbDataBaseUrl: str,dataFilter: dict,requestID: str):
    myclient=pymongo.MongoClient(mongoDbDataBaseUrl)
    startLat=dataFilter.get('startLat','')
    startLong=dataFilter.get('startLong','')
    zoom,tileSize=16,512
    tilesDir='D:/TileServer/tiles/dem-v4'
    tileCache={}
    xg=(startLong+180.0)/360.0*(2.0**zoom)*tileSize
    yg=(1.0-math.log(math.tan(math.radians(startLat))+1.0/math.cos(math.radians(startLat)))/math.pi)/2.0*(2.0**zoom)*tileSize
    tile_x=int(math.floor(xg/tileSize))
    tile_y=int(math.floor(yg/tileSize))
    frac_x=(xg-tile_x*tileSize)/tileSize
    frac_y=(yg-tile_y*tileSize)/tileSize
    tilePath=os.path.join(tilesDir,str(zoom),str(tile_x),f"{tile_y}.png")
    if not os.path.exists(tilePath):return ('NoData',{'data': []})
    try:im=Image.open(tilePath).convert("RGB")
    except:
        return ('NoData',{'data': []})
    width,height=im.size
    px=frac_x*width
    py=frac_y*height
    px=min(max(px,0.0),width-1.0)
    py=min(max(py,0.0),height-1.0)
    try:elevation=bilinear_sample_elevation(im,px,py)
    except:elevation=np.nan
    if np.isnan(elevation) or elevation<-11000 or elevation>12000:return ('NoData',{'data': []})

    return ('ResponceOK',{'PointData':[startLat,startLong,elevation]})
# print(getPointElevationData('mongodb://localhost:27017/',{'startLat':35.12357480084898,'startLong':50.76519724165297},'03e6151f-cf95-4999-afaf-be73c8f61440')[1]['PointData'])

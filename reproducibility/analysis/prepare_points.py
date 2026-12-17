"""Reconstruct the 4 km candidate seed from the two archived CSDI point layers."""
import json
from pathlib import Path
import geopandas as gpd
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
origin=gpd.GeoSeries.from_xy([114.1347709],[22.2855625],crs=4326).to_crs(2326).iloc[0]
seed=gpd.GeoDataFrame(geometry=[origin.buffer(4000)],crs=2326)
frames=[]
for filename,kind,namefield in [('public-open-space.geojson','green','NAME_EN'),('outdoor-fitness-equipment.geojson','gym','Name_en')]:
 frame=gpd.read_file(ROOT/'data/raw'/filename)
 if frame.crs is None:frame=frame.set_crs(4326)
 frame=gpd.clip(frame.to_crs(2326),seed).to_crs(4326)
 frames.append(gpd.GeoDataFrame({'name':frame[namefield],'kind':kind},geometry=frame.geometry,crs=4326))
combined=gpd.GeoDataFrame(pd.concat(frames,ignore_index=True),crs=4326)
out=ROOT/'outputs/prepared';out.mkdir(parents=True,exist_ok=True)
combined.to_file(out/'access-points.geojson',driver='GeoJSON',index=False)
print('Prepared',len(combined),'point records:',combined['kind'].value_counts().to_dict())

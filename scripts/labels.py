'''

import geopandas as gpd
gdf = gpd.read_file("D:/tif/CG_shp-file/shp-file/Built_Up_Area_type.shp")
print(sorted(gdf["Village_Co"].unique()))'''

import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.geometry import box, mapping
from shapely.ops import unary_union
import numpy as np

village_code = "28457"
raster_path  = r"D:\tif\PB_training_dataSet_shp_file\PB_training_dataSet_shp_file\PINDORI MAYA SINGH-TUGALWAL_28456_ortho.tif"
shp_folder   = "D:/tif/PB_training_dataSet_shp_file/PB_training_dataSet_shp_file/shp-file/"
output_path  = "D:/processed/village_28457.tif"

shp_files = [
    "Built_Up_Area_typ.shp",  # ← typ not type
    "Road.shp",
    "Bridge.shp",
    "Water_Body.shp",
    "Utility_Poly_.shp",
]

# open raster
with rasterio.open(raster_path) as src:
    raster_crs = src.crs
    print(f"Raster CRS: {raster_crs}")

# load and filter all SHPs
all_geoms = []
for shp in shp_files:
    path = shp_folder + shp
    gdf  = gpd.read_file(path)
    
    # filter by village code
    if "Village_Co" in gdf.columns:
        gdf = gdf[gdf["Village_Co"] == village_code]
    
    if len(gdf) == 0:
        print(f"⚠️ No features for village {village_code} in {shp}")
        continue
    
    # reproject to raster CRS
    gdf = gdf.to_crs(raster_crs)
    all_geoms.extend(gdf.geometry.tolist())
    print(f"✅ {shp} → {len(gdf)} features")

if not all_geoms:
    print("❌ No geometries found!")
else:
    # dissolve + buffer
    dissolved = unary_union(all_geoms)
    buffered  = dissolved.buffer(buffer_dist)
    
    print(f"Buffered bounds: {buffered.bounds}")
    
    # clip raster
    with rasterio.open(raster_path) as src:
        out_image, out_transform = mask(
            src,
            [mapping(buffered)],
            crop=True,
            nodata=0
        )
        
        out_profile = src.profile.copy()
        out_profile.update({
            "driver"    : "GTiff",
            "height"    : out_image.shape[1],
            "width"     : out_image.shape[2],
            "transform" : out_transform,
            "compress"  : "LZW",
            "bigtiff"   : "YES"
        })
        
        with rasterio.open(output_path, "w", **out_profile) as dst:
            dst.write(out_image)
    
    print(f"✅ Saved to {output_path}") 
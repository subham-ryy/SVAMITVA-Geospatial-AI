import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.ops import unary_union
from shapely.geometry import mapping

# ===== INPUT =====
village_code = "28457"

raster_path  = r"D:\tif\PB_training_dataSet_shp_file\PB_training_dataSet_shp_file\PINDORI MAYA SINGH-TUGALWAL_28456_ortho.tif"
shp_folder   = "D:/tif/PB_training_dataSet_shp_file/PB_training_dataSet_shp_file/shp-file/"
output_path  = "D:/processed/village_28457.tif"

# IMPORTANT: add buffer distance
buffer_dist = 30   # meters (small safe value)

shp_files = [
    "Built_Up_Area_typ.shp",
    "Road.shp",
    "Bridge.shp",
    "Water_Body.shp",
    "Utility_Poly_.shp",
]

# ===== LOAD RASTER =====
with rasterio.open(raster_path) as src:
    raster_crs = src.crs
    print(f"Raster CRS: {raster_crs}")

# ===== LOAD + FILTER SHPs =====
all_geoms = []

for shp in shp_files:
    path = shp_folder + shp
    gdf  = gpd.read_file(path)

    if "Village_Co" in gdf.columns:
        gdf = gdf[gdf["Village_Co"] == village_code]

    if len(gdf) == 0:
        print(f"⚠️ No features in {shp}")
        continue

    gdf = gdf.to_crs(raster_crs)

    # fix geometries (IMPORTANT)
    gdf = gdf[gdf.is_valid]

    all_geoms.extend(gdf.geometry.tolist())
    print(f"✅ {shp} → {len(gdf)} features")

# ===== PROCESS =====
if not all_geoms:
    print("❌ No geometries found!")
else:
    print("Merging geometries...")

    dissolved = unary_union(all_geoms)

    print("Buffering...")
    buffered = dissolved.buffer(buffer_dist)

    # ===== CLIP RASTER =====
    with rasterio.open(raster_path) as src:
        out_image, out_transform = mask(
            src,
            [mapping(buffered)],
            crop=True,
            nodata=0
        )

        out_profile = src.profile.copy()
        out_profile.update({
            "driver": "GTiff",
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform,
            "compress": "LZW",
            "BIGTIFF": "YES"
        })

        with rasterio.open(output_path, "w", **out_profile) as dst:
            dst.write(out_image)


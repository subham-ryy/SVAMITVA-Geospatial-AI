import geopandas as gpd
import rasterio
from rasterio.windows import Window
from rasterio.windows import bounds as window_bounds
from rasterio.windows import transform as window_transform
from shapely.geometry import box, Polygon, MultiPolygon, GeometryCollection
import numpy as np
import os

# ===== PATHS =====
village_code = "28457"
raster_path   = "D:/processed/village_28457.tif"
shp_folder    = "D:/tif/PB_training_dataSet_shp_file/PB_training_dataSet_shp_file/shp-file/"
labels_folder = "D:/processed/labels"

tile_size = 640
stride    = 320

os.makedirs(labels_folder, exist_ok=True)

# ===== CLASS MAP =====
class_map = {
    "Built_Up_Area_typ.shp" : 0,
    "Road.shp"               : 1,
    "Bridge.shp"             : 1,
    "Water_Body.shp"         : 2,
    "Utility_Poly_.shp"      : 3,
}

# ===== LOAD SHPs =====
# ===== LOAD SHPs =====
dataset   = rasterio.open(raster_path)
transform = dataset.transform
import pandas as pd

gdfs = {}
for shp_name, class_id in class_map.items():
    path = os.path.join(shp_folder, shp_name)
    if os.path.exists(path):
        gdf = gpd.read_file(path)
        gdf = gdf.to_crs(dataset.crs)
        
        if class_id not in gdfs:
            gdfs[class_id] = gdf  # first time seeing this class
        else:
            # merge into existing (Road + Bridge both become class 1)
            gdfs[class_id] = gpd.GeoDataFrame(
                pd.concat([gdfs[class_id], gdf], ignore_index=True),
                crs=gdfs[class_id].crs
            )
        print(f"✅ {shp_name} → class {class_id} ({len(gdf)} features)")
    else:
        print(f"❌ NOT FOUND: {shp_name}")

# ===== HELPER =====
def get_polygons(geom):
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    if isinstance(geom, GeometryCollection):
        result = []
        for g in geom.geoms:
            if isinstance(g, Polygon):
                result.append(g)
            elif isinstance(g, MultiPolygon):
                result.extend(list(g.geoms))
        return result
    return []

# ===== MAIN LOOP =====
tile_id        = 0
labels_written = 0

for ty in range(0, dataset.height, stride):
    for tx in range(0, dataset.width, stride):

        window    = Window(tx, ty, tile_size, tile_size)

        # mirror tile.py exactly
        tile_data = dataset.read(window=window)

        if tile_data.shape[1] != tile_size or tile_data.shape[2] != tile_size:
            padded = np.zeros((tile_data.shape[0], tile_size, tile_size),
                              dtype=tile_data.dtype)
            padded[:, :tile_data.shape[1], :tile_data.shape[2]] = tile_data
            tile_data = padded

        # skip black tiles exactly like tile.py
        tile_rgb = np.transpose(tile_data, (1, 2, 0))
        if np.mean(tile_rgb) < 5:
            continue  # no tile_id increment

        # generate labels
        win_trans   = window_transform(window, transform)
        tile_bbox   = box(*window_bounds(window, transform))
        label_lines = []

        for class_id, gdf in gdfs.items():
            intersects = gdf[gdf.intersects(tile_bbox)]
            if intersects.empty:
                continue

            for geom in intersects.geometry:
                clipped = geom.intersection(tile_bbox)
                polys   = get_polygons(clipped)

                for poly in polys:
                    if poly.is_empty or poly.area < 1e-10:
                        continue

                    if len(poly.exterior.coords) > 50:
                        poly = poly.simplify(1.0, preserve_topology=True)

                    coords      = list(poly.exterior.coords)
                    yolo_coords = []

                    for lon, lat in coords:
                        px, py = ~win_trans * (lon, lat)
                        px = max(0.0, min(1.0, px / tile_size))
                        py = max(0.0, min(1.0, py / tile_size))
                        yolo_coords.extend([round(px, 6), round(py, 6)])

                    if len(yolo_coords) < 6:
                        continue

                    label_lines.append(f"{class_id} " +
                                       " ".join(map(str, yolo_coords)))

        # write label file
        label_path = os.path.join(labels_folder, f"{village_code}_tile_{tile_id}.txt")
        with open(label_path, "w") as f:
            f.write("\n".join(label_lines))

        if label_lines:
            labels_written += 1

        tile_id += 1

        if tile_id % 500 == 0:
            print(f"Progress: {tile_id} tiles...")

print(f"\n✅ Done!")
print(f"Total tiles      : {tile_id}")
print(f"Labels with data : {labels_written}")
print(f"Background tiles : {tile_id - labels_written}")
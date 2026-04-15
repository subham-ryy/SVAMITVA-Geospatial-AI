import os
import geopandas as gpd
import rasterio
from shapely.geometry import Polygon

# ===== UPDATE THESE PATHS =====
pred_folder = r"D:\processed\predictions\vill5\labels"
raster_path = r"D:\test\live_demo_3\KARTARPUR_AMRITSAR_37842_ORTHO\KARTARPUR_AMRITSAR_37842_ORTHO.tif"
output_gpkg = r"D:\processed\vill5_output.gpkg"

def stitch_to_gpkg():
    # ===== LOAD RASTER =====
    dataset = rasterio.open(raster_path)
    transform = dataset.transform

    geoms = []
    classes = []

    print(f"Reading labels from: {pred_folder}")

    # Prevent crash if folder doesn't exist
    if not os.path.exists(pred_folder):
        print(f"❌ Could not find folder: {pred_folder}")
        return

    for file in os.listdir(pred_folder):
        if not file.endswith(".txt"):
            continue

        # Extract tile x,y from filename like: vill1_x320_y640.txt
        name = file.replace(".txt", "")
        parts = name.split("_")

        try:
            x_offset = int(parts[-2].replace("x", ""))
            y_offset = int(parts[-1].replace("y", ""))
        except ValueError:
            print(f"Skipping invalid filename: {file}")
            continue

        label_path = os.path.join(pred_folder, file)

        with open(label_path, "r") as f:
            for line in f:
                data = list(map(float, line.strip().split()))
                cls = int(data[0])
                
                # If you used save_conf=True in YOLO, the last value is confidence.
                # So we slice up to the second-to-last element for coordinates.
                # If you didn't use save_conf=True, use coords = data[1:]
                coords = data[1:-1] 

                pts = []
                
                # YOLOv8 segmentation outputs points as pairs of [x_normalized, y_normalized]
                for i in range(0, len(coords), 2):
                    norm_x = coords[i]
                    norm_y = coords[i+1]
                    
                    # 1. Convert normalized (0-1) to pixel space within the 640x640 tile
                    local_px = norm_x * 640 
                    local_py = norm_y * 640 
                    
                    # 2. Add the global tile offset from the filename
                    global_px = local_px + x_offset
                    global_py = local_py + y_offset

                    # 3. Convert pixel to absolute geographic coordinates
                    lon, lat = transform * (global_px, global_py)
                    pts.append((lon, lat))

                # A polygon needs at least 3 points
                if len(pts) >= 3:
                    poly = Polygon(pts)
                    geoms.append(poly)
                    classes.append(cls)

    # ===== SAVE =====
    if len(geoms) > 0:
        gdf = gpd.GeoDataFrame({"class": classes}, geometry=geoms, crs=dataset.crs)
        gdf.to_file(output_gpkg, driver="GPKG")
        print(f"✅ Created {output_gpkg} with {len(gdf)} polygons.")
    else:
        print("❌ No valid polygons found to save.")

if __name__ == '__main__':
    stitch_to_gpkg()
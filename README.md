# SVAMITVA Drone Image Feature Extraction

![Project Target](https://img.shields.io/badge/Status-Completed-success)
![Tech Stack](https://img.shields.io/badge/Python-YOLOv8%20|%20Geopandas%20|%20Rasterio-blue)

A complete end-to-end Computer Vision & Geospatial pipeline built to map drone orthophotos to OGC-compliant GeoPackages (.gpkg). Developed for extracting building footprints, roads, and water bodies from massive `.tif` files.

## 🚀 The Pipeline

This repository takes raw, gigabyte-sized aerial drone imagery, runs a custom instance segmentation model on it, and exports the detected features perfectly aligned to real-world geographical coordinates.

### 1. Geospatial Tiling (`scripts/tile.py`)
Slices massive TIFs into overlapping 640x640 grids (50% stride to prevent edge-cutoff), reading directly via `rasterio` and saving individual tile offsets `_x_y` in the filename for future geospatial reconstruction.

### 2. Autonomous Inference (`scripts/predict.py`)
Runs robust **YOLOv8-Seg** predictions across tens of thousands of tiles.
*   **High Precision:** Leverages `retina_masks=True` for flawless segmentation boundaries.
*   **Memory Management:** Employs generator streaming (`stream=True`) to seamlessly process 40,000+ files without memory leaks or VRAM overflow.

### 3. Geographical Stitching (`scripts/create_gpkg.py`)
The crux of the geospatial translation. 
*   Parses the raw normalized pixel coordinates from YOLO `.txt` labels.
*   Scales them to local tile pixels, adds global file offsets, and utilizes the original TIF's Affine Transform matrix to calculate precise real-world geographic coordinates (Long/Lat).
*   Combines thousands of Shapely polygons into a `GeoPandas` DataFrame and exports directly to `.gpkg`.

## 🛠️ Built With

*   **Deep Learning:** Ultralytics (YOLOv8)
*   **Geospatial & Vector Data:** Rasterio, GeoPandas, Shapely
*   **Image Processing:** OpenCV, NumPy

## 🧠 What I Learned
1. Seamless integration of AI computer vision models with real-world GIS coordinates.
2. Managing hardware constraints (thermal throttling, VRAM leaks) over massive image datasets using streamed generator loops.
3. Reading, transforming, and persisting geographical data schemas.

*Developed by a B.Tech First-Year Student.*
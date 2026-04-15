from ultralytics import YOLO

model = YOLO("E:/yolo_runs/segment/village_seg_final2/weights/best.pt") # Use the correct path here

results = model.predict(
    source="D:/processed/test_tiles/vill5",
    imgsz=640,
    conf=0.15,
    save=False,          # <--- SET TO FALSE to beat the deadline (saves huge time)
    save_txt=True,       # <--- MUST KEEP THIS to get coordinates for GIS
    save_conf=True,      # This saves confidence scores in the .txt files
    retina_masks=True,   # High-resolution masks (Great for GPKG quality)
    project="D:/processed/predictions",
    name="vill5",
    exist_ok=True,
    stream=True          # <--- PREVENTS MEMORY LEAKS OR CACHE FILL
)

# Required to execute the generator
for r in results:
    pass

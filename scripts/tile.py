import rasterio
from rasterio.windows import Window
import numpy as np
import cv2
import os
# ===== INPUT =====
village_code = "vill5"  # ← change this per village
input_path = r"D:\test\live_demo_3\KARTARPUR_AMRITSAR_37842_ORTHO\KARTARPUR_AMRITSAR_37842_ORTHO.tif"
output_folder = r"D:\processed\test_tiles\vill5"
tile_size = 640
stride = 320
os.makedirs(output_folder, exist_ok=True)
# ===== OPEN DATASET =====
dataset = rasterio.open(input_path)
H = dataset.height
W = dataset.width
tile_id = 0
# ===== LOOP OVER WINDOWS =====
for y in range(0, H, stride):
    for x in range(0, W, stride):
        # define window
        window = Window(x, y, tile_size, tile_size)
        # read tile (only this part)
        tile = dataset.read(window=window)
        # if smaller (edge case)
        if tile.shape[1] != tile_size or tile.shape[2] != tile_size:
            padded = np.zeros((tile.shape[0], tile_size, tile_size), dtype=tile.dtype)
            padded[:, :tile.shape[1], :tile.shape[2]] = tile
            tile = padded
        # convert (bands, H, W) → (H, W, C)
        tile = np.transpose(tile, (1, 2, 0))
        


        filename = f"{village_code}_x{x}_y{y}.png"
        tile_path = os.path.join(output_folder, filename)

        
        cv2.imwrite(tile_path, cv2.cvtColor(tile, cv2.COLOR_RGB2BGR))
        tile_id += 1
print(f"Total tiles created: {tile_id}")

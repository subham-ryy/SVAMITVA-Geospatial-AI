import os
import random
import shutil

tiles_folder  = "D:/processed/tiles"
labels_folder = "D:/processed/labels"
base_path = "E:/yolo_data"
train_ratio   = 0.9

tiles = [f for f in os.listdir(tiles_folder) if f.endswith(".png")]
random.shuffle(tiles)

split_idx   = int(len(tiles) * train_ratio)
train_tiles = tiles[:split_idx]
val_tiles   = tiles[split_idx:]

def move_files(tile_list, split):
    for tile in tile_list:
        name    = tile.replace(".png", "")
        src_img = os.path.join(tiles_folder, tile)
        src_lbl = os.path.join(labels_folder, name + ".txt")
        dst_img = os.path.join(base_path, "images", split, tile)
        dst_lbl = os.path.join(base_path, "labels", split, name + ".txt")

        shutil.copy(src_img, dst_img)

        # only copy label if it exists
        if os.path.exists(src_lbl):
            shutil.copy(src_lbl, dst_lbl)
        else:
            # create empty label file for background tiles
            open(dst_lbl, "w").close()

move_files(train_tiles, "train")
move_files(val_tiles, "val")

print(f"Train : {len(train_tiles)} tiles")
print(f"Val   : {len(val_tiles)} tiles")
print("Dataset split done ✅")
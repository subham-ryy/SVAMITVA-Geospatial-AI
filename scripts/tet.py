import cv2
import numpy as np

tile_id      = 1700  # ← pick any number after running
village_code = "28457"

img = cv2.imread(rf"D:\processed\tiles\{village_code}_tile_{tile_id}.png")
h, w = img.shape[:2]

with open(rf"D:\processed\labels\{village_code}_tile_{tile_id}.txt") as f:
    lines = f.readlines()

print(f"Label lines in tile {tile_id}: {len(lines)}")

for line in lines:
    parts  = line.strip().split()
    cls    = int(parts[0])
    coords = list(map(float, parts[1:]))

    pts = []
    for i in range(0, len(coords), 2):
        x = int(coords[i] * w)
        y = int(coords[i+1] * h)
        pts.append([x, y])

    pts = np.array(pts, np.int32)
    cv2.polylines(img, [pts], True, (0, 255, 0), 2)

cv2.imshow("label check", img)
cv2.waitKey(0)
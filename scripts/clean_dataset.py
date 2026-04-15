
import os

labels_folder = "D:/processed/labels"
village_code = "28996"

deleted = 0

for file in os.listdir(labels_folder):
    if file.startswith(village_code + "_") and file.endswith(".txt"):
        os.remove(os.path.join(labels_folder, file))
        deleted += 1

print(f"Deleted {deleted} labels for village {village_code} ✅")
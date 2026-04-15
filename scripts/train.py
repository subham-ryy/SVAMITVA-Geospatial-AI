from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO("E:/yolo_runs/segment/village_seg_final2/weights/best.pt")
    
    model.train(
        data="E:/yolo_data/data.yaml",
        epochs=50,
        patience=15,
        imgsz=640,
        batch=4,
        device=0,
        workers=2,
        optimizer='AdamW',
        lr0=0.0005,
        cos_lr=True,
        degrees=90.0,
        flipud=0.5,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.0,
        project="E:/yolo_runs/segment",
        name="village_seg_finetune"
    )
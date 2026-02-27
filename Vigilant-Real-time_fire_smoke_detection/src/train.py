import os
from ultralytics import YOLO


DATA_YAML = "configs/data.yaml"
MODEL = "yolov8n.pt"          
IMG_SIZE = 640
EPOCHS = 50
BATCH = 16
PROJECT = "runs/train"
NAME = "vigilant_exp"

def main():
    model = YOLO(MODEL)
    
    results = model.train(
        data=DATA_YAML,
        imgsz=IMG_SIZE,
        epochs=EPOCHS,
        batch=BATCH,
        device=0,          
        half=True,
        project=PROJECT,
        name=NAME,
        patience=50,
        exist_ok=True,
        plots=True
    )
    
    print("Training finished")
    print(f"model: {results.save_dir}/weights/best.pt")

if __name__ == "__main__":
    main()
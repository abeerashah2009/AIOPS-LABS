import argparse
from pathlib import Path
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="datasets/rackvision/data.yaml")
ap.add_argument("--epochs", type=int, default=25)
ap.add_argument("--batch", type=int, default=16)
ap.add_argument("--fraction", type=float, default=1.0)
ap.add_argument("--name", default="rackvision")
args = ap.parse_args()

model = YOLO("yolov8n.pt")
model.train(
    data=args.data,
    epochs=args.epochs,
    imgsz=320,
    batch=args.batch,
    device="cpu",
    workers=2,
    cache=True,
    fraction=args.fraction,
    project=str(Path.cwd() / "runs"),
    name=args.name,
    exist_ok=True,
    seed=0,
    deterministic=True,
    patience=10,
    hsv_h=0.015,
    hsv_s=0.5,
    hsv_v=0.4,
    fliplr=0.5,
    flipud=0.0,
    degrees=0.0,
    translate=0.1,
    scale=0.5,
    mosaic=1.0,
    close_mosaic=5,
    plots=True,
    verbose=True,
)

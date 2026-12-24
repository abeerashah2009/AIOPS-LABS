import torch
from ultralytics import YOLO
from ultralytics.utils import ASSETS

print("=== Load COCO-pretrained YOLOv8n ===")
model = YOLO("yolov8n.pt")
model.info()

net = model.model.eval()
with torch.no_grad():
    for size in (640, 320):
        output = net(torch.zeros(1, 3, size, size))
        pred = output[0] if isinstance(output, (list, tuple)) else output
        print(f"raw output @{size}x{size}: {tuple(pred.shape)}")

print("number of COCO classes:", len(model.names))

sources = [
    ASSETS / "bus.jpg",
    "datasets/rackvision/images/val/img_00000.jpg",
]

for src in sources:
    result = model.predict(
        str(src), imgsz=640, conf=0.25, device="cpu", verbose=False
    )[0]
    print(f"\n{src}: {len(result.boxes)} detections, "
          f"inference {result.speed['inference']:.0f} ms")
    for box in result.boxes:
        print(
            f"  {model.names[int(box.cls)]:15s} "
            f"conf={float(box.conf):.2f} "
            f"box={[round(v) for v in box.xyxy[0].tolist()]}"
        )

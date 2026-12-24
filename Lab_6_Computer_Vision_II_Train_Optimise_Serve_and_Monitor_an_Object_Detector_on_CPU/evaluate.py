import argparse
import json
from pathlib import Path
from ultralytics import YOLO

parser = argparse.ArgumentParser()
parser.add_argument("--data", default="datasets/rackvision/data.yaml")
parser.add_argument("--name", default="rackvision_test")
parser.add_argument("--out", default="metrics_test.json")
args = parser.parse_args()

model = YOLO("runs/rackvision/weights/best.pt")
metrics = model.val(
    data=args.data,
    split="test",
    imgsz=320,
    batch=16,
    device="cpu",
    conf=0.001,
    iou=0.6,
    plots=True,
    project=str(Path.cwd() / "runs"),
    name=args.name,
    exist_ok=True,
    verbose=False,
)

names = metrics.names
result = {
    "data": args.data,
    "map50": float(metrics.box.map50),
    "map50_95": float(metrics.box.map),
    "precision": float(metrics.box.mp),
    "recall": float(metrics.box.mr),
    "per_class": {},
}

for i, class_id in enumerate(metrics.box.ap_class_index):
    class_name = names[int(class_id)]
    result["per_class"][class_name] = {
        "ap50": float(metrics.box.ap50[i]),
        "ap50_95": float(metrics.box.ap[i]),
        "precision": float(metrics.box.p[i]),
        "recall": float(metrics.box.r[i]),
    }

cm = getattr(metrics, "confusion_matrix", None)
if cm is not None:
    result["confusion_matrix"] = cm.matrix.astype(int).tolist()

print(json.dumps(result, indent=2))
Path(args.out).write_text(json.dumps(result, indent=2))
print(f"\nSaved: {args.out}")

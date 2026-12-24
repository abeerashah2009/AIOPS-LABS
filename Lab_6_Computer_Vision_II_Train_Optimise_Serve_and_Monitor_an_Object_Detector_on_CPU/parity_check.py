import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from ultralytics import YOLO
from ultralytics.utils import ops

from cvlab_utils import box_iou
from ort_detector import OrtDetector

WEIGHTS = "runs/rackvision/weights/best.pt"
ONNX = "runs/rackvision/weights/best.onnx"
CONF = 0.001
IOU = 0.5

pt = YOLO(WEIGHTS)
det = OrtDetector(ONNX, conf=CONF, iou=IOU)

def pytorch_detect(img):
    x, r, pad = det.preprocess(img)
    tensor = torch.from_numpy(x)

    with torch.no_grad():
        raw = pt.model(tensor)
        if isinstance(raw, (tuple, list)):
            raw = raw[0]

    results = ops.non_max_suppression(
        raw,
        conf_thres=CONF,
        iou_thres=IOU,
        max_det=300
    )[0].cpu().numpy()

    if len(results) == 0:
        return []

    boxes = results[:, :4].copy()
    boxes[:, [0, 2]] -= pad[0]
    boxes[:, [1, 3]] -= pad[1]
    boxes /= r

    w, h = img.size
    boxes[:, [0, 2]] = boxes[:, [0, 2]].clip(0, w)
    boxes[:, [1, 3]] = boxes[:, [1, 3]].clip(0, h)

    return [
        {
            "box": boxes[i],
            "class_id": int(results[i, 5]),
            "confidence": float(results[i, 4])
        }
        for i in range(len(results))
    ]

images = sorted(Path("datasets/rackvision/images/test").glob("*.jpg"))[:20]
total_pt = total_onnx = matched = 0
confidence_diffs = []

for path in images:
    img = Image.open(path).convert("RGB")
    p = pytorch_detect(img)
    o = det(img)

    total_pt += len(p)
    total_onnx += len(o)

    if p and o:
        pb = np.array([d["box"] for d in p])
        ob = np.array([d["box"] for d in o])
        ious = box_iou(pb, ob)
        used = set()

        for i, pd in enumerate(p):
            candidates = np.argsort(-ious[i])
            for j in candidates:
                if (j not in used and
                    ious[i, j] >= 0.8 and
                    pd["class_id"] == o[j]["class_id"]):
                    used.add(int(j))
                    matched += 1
                    confidence_diffs.append(
                        abs(pd["confidence"] - o[j]["confidence"])
                    )
                    break

rate = matched / max(total_pt, 1)

print(f"Images compared: {len(images)}")
print(f"PyTorch detections: {total_pt}")
print(f"ONNX detections: {total_onnx}")
print(f"Matched detections (IoU >= 0.8): {matched}")
print(f"Parity match rate: {rate:.2%}")
print(f"Maximum confidence difference: "
      f"{max(confidence_diffs) if confidence_diffs else 0:.6f}")
print(f"Mean confidence difference: "
      f"{np.mean(confidence_diffs) if confidence_diffs else 0:.6f}")

# Benchmark both paths using identical preprocessing and post-processing.
img = Image.open(images[0]).convert("RGB")

for _ in range(3):
    pytorch_detect(img)
    det(img)

runs = 10
start = time.perf_counter()
for _ in range(runs):
    pytorch_detect(img)
pt_ms = (time.perf_counter() - start) * 1000 / runs

start = time.perf_counter()
for _ in range(runs):
    det(img)
onnx_ms = (time.perf_counter() - start) * 1000 / runs

print(f"PyTorch CPU average: {pt_ms:.2f} ms/image")
print(f"ONNX Runtime CPU average: {onnx_ms:.2f} ms/image")
print(f"ONNX speed change: {(pt_ms / onnx_ms - 1) * 100:.1f}%")

if rate >= 0.90:
    print("PARITY CHECK PASSED")
else:
    print("PARITY CHECK BELOW 90% - review results")
    raise SystemExit(1)

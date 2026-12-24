import json
from pathlib import Path
import numpy as np
from ultralytics import YOLO
from cvlab_utils import box_iou, yolo_to_xyxy

root = Path("datasets/rackvision")
model = YOLO("runs/rackvision/weights/best.pt")
imgs = sorted((root / "images" / "test").glob("*.jpg"))
nc = len(model.names)
preds, gts = {}, {}

for r in model.predict([str(p) for p in imgs], imgsz=320, conf=0.05,
                       iou=0.6, device="cpu", verbose=False, stream=True):
    stem = Path(r.path).stem
    h, w = r.orig_shape
    preds[stem] = (r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy(),
                   r.boxes.cls.cpu().numpy().astype(int))
    rows = [list(map(float, l.split())) for l in
            (root / "labels" / "test" / f"{stem}.txt").read_text().splitlines() if l.strip()]
    gts[stem] = (
        np.array([yolo_to_xyxy(*x[1:], w, h) for x in rows]).reshape(-1, 4),
        np.array([int(x[0]) for x in rows], dtype=int))

def score(t):
    tp = fp = fn = 0
    for stem, (pb, ps, pc) in preds.items():
        gb, gc = gts[stem]
        keep = ps >= t
        pb, ps, pc = pb[keep], ps[keep], pc[keep]
        for c in range(nc):
            pi, gi = np.where(pc == c)[0], np.where(gc == c)[0]
            pi = pi[np.argsort(-ps[pi])]
            matched = np.zeros(len(gi), dtype=bool)
            ious = box_iou(pb[pi], gb[gi]) if len(pi) and len(gi) else None
            for k in range(len(pi)):
                cand = np.where(~matched & (ious[k] >= 0.5))[0] if ious is not None else []
                if len(cand):
                    matched[cand[np.argmax(ious[k, cand])]] = True
                    tp += 1
                else:
                    fp += 1
            fn += int((~matched).sum())
    p = tp / (tp + fp) if tp + fp else 0
    r = tp / (tp + fn) if tp + fn else 0
    f = 2*p*r/(p+r) if p+r else 0
    return tp, fp, fn, p, r, f

print(f"{'conf':>5} {'TP':>5} {'FP':>5} {'FN':>5} {'prec':>6} {'recall':>6} {'F1':>6}")
best = None
for t in np.round(np.arange(.1, 1, .1), 2):
    tp, fp, fn, p, r, f = score(t)
    print(f"{t:5.2f} {tp:5d} {fp:5d} {fn:5d} {p:6.3f} {r:6.3f} {f:6.3f}")
    if best is None or f > best["f1"]:
        best = {"conf_threshold": float(t), "precision": p, "recall": r, "f1": f}
Path("operating_point.json").write_text(json.dumps(best, indent=2))
print("selected operating point:", best)

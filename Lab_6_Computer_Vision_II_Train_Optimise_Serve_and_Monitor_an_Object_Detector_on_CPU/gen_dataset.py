#!/usr/bin/env python3
"""Generate the synthetic RackVision object-detection dataset in YOLO format."""
import argparse
from pathlib import Path
import cv2
import numpy as np

CLASSES = ["status_led", "warning_sign", "cable_tag"]
W, H = 640, 480
LED_COLOURS = [(40, 220, 40), (40, 40, 230), (30, 170, 250)]
TAG_COLOURS = [(235, 235, 235), (230, 200, 150), (180, 230, 255)]

def make_background(rng):
    base = int(rng.integers(35, 71))
    img = np.full((H, W, 3), base, dtype=np.uint8)
    for _ in range(int(rng.integers(3, 8))):
        y = int(rng.integers(0, H))
        c = int(np.clip(base + int(rng.integers(-20, 26)), 0, 255))
        cv2.line(img, (0, y), (W - 1, y), (c, c, c), int(rng.integers(1, 4)))
    for _ in range(int(rng.integers(4, 11))):
        cx, cy = int(rng.integers(10, W - 10)), int(rng.integers(10, H - 10))
        g = int(rng.integers(90, 141))
        cv2.circle(img, (cx, cy), int(rng.integers(3, 7)), (g, g, g), -1)
    noise = rng.normal(0, 6, img.shape)
    return np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)

def propose(cls, rng):
    if cls == 0:
        r = int(rng.integers(10, 23))
        cx = int(rng.integers(r + 4, W - r - 4))
        cy = int(rng.integers(r + 4, H - r - 4))
        return (cx-r-3, cy-r-3, cx+r+3, cy+r+3), {"cx":cx, "cy":cy, "r":r}
    if cls == 1:
        s = int(rng.integers(40, 91))
        h = int(s * 0.87)
        x, y = int(rng.integers(3, W-s-3)), int(rng.integers(3, H-h-3))
        return (x-1, y-1, x+s+1, y+h+1), {"x":x, "y":y, "s":s, "h":h}
    w, h = int(rng.integers(50, 121)), int(rng.integers(18, 37))
    x, y = int(rng.integers(2, W-w-2)), int(rng.integers(2, H-h-2))
    return (x, y, x+w, y+h), {"x":x, "y":y, "w":w, "h":h}

def draw(img, cls, p, rng):
    if cls == 0:
        col = LED_COLOURS[int(rng.integers(0, 3))]
        glow = tuple(int(v * 0.45) for v in col)
        cv2.circle(img, (p["cx"], p["cy"]), p["r"]+3, glow, -1, cv2.LINE_AA)
        cv2.circle(img, (p["cx"], p["cy"]), p["r"], col, -1, cv2.LINE_AA)
        cv2.circle(img, (p["cx"]-p["r"]//3, p["cy"]-p["r"]//3),
                   max(2, p["r"]//4), (255,255,255), -1, cv2.LINE_AA)
    elif cls == 1:
        x, y, s, h = p["x"], p["y"], p["s"], p["h"]
        pts = np.array([[x+s//2,y], [x,y+h], [x+s,y+h]], dtype=np.int32)
        cv2.fillPoly(img, [pts], (0,215,255), cv2.LINE_AA)
        cv2.polylines(img, [pts], True, (0,0,0), max(2,s//20), cv2.LINE_AA)
        t = max(2,s//12)
        cv2.line(img, (x+s//2,y+int(h*.35)), (x+s//2,y+int(h*.68)), (0,0,0), t)
        cv2.circle(img, (x+s//2,y+int(h*.83)), t, (0,0,0), -1)
    else:
        x, y, w, h = p["x"], p["y"], p["w"], p["h"]
        col = TAG_COLOURS[int(rng.integers(0,3))]
        cv2.rectangle(img, (x,y), (x+w,y+h), col, -1)
        cv2.rectangle(img, (x,y), (x+w,y+h), (60,60,60), 1)
        for k in range(2):
            yy = y + int(h*(.35+.35*k))
            cv2.line(img, (x+5,yy), (x+int(w*rng.uniform(.4,.9)),yy), (40,40,40), 2)

def overlaps(box, boxes, margin=6):
    x1,y1,x2,y2 = box
    return any(x1 < b[2]+margin and x2 > b[0]-margin and
               y1 < b[3]+margin and y2 > b[1]-margin for b in boxes)

def make_image(rng):
    img = make_background(rng)
    boxes, labels = [], []
    target, attempts = int(rng.integers(1,7)), 0
    while len(boxes) < target and attempts < 200:
        attempts += 1
        cls = int(rng.choice(3, p=[.45,.25,.30]))
        box, params = propose(cls, rng)
        if overlaps(box, boxes):
            continue
        draw(img, cls, params, rng)
        boxes.append(box)
        labels.append(cls)
    return img, boxes, labels

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="datasets/rackvision")
    ap.add_argument("--train", type=int, default=300)
    ap.add_argument("--val", type=int, default=60)
    ap.add_argument("--test", type=int, default=60)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    out = Path(args.out).resolve()
    for split, n in (("train",args.train),("val",args.val),("test",args.test)):
        (out/"images"/split).mkdir(parents=True, exist_ok=True)
        (out/"labels"/split).mkdir(parents=True, exist_ok=True)
        counts = [0]*len(CLASSES)
        for i in range(n):
            img, boxes, labels = make_image(rng)
            name = f"img_{i:05d}"
            cv2.imwrite(str(out/"images"/split/f"{name}.jpg"), img,
                        [cv2.IMWRITE_JPEG_QUALITY,92])
            lines = []
            for (x1,y1,x2,y2), c in zip(boxes,labels):
                x1,x2 = max(0,x1),min(W,x2)
                y1,y2 = max(0,y1),min(H,y2)
                lines.append(f"{c} {(x1+x2)/2/W:.6f} {(y1+y2)/2/H:.6f} "
                             f"{(x2-x1)/W:.6f} {(y2-y1)/H:.6f}")
                counts[c] += 1
            (out/"labels"/split/f"{name}.txt").write_text("\n".join(lines)+"\n")
        print(f"{split:5s}: {n} images, objects per class: {dict(zip(CLASSES,counts))}")
    yaml_text = (f"path: {out}\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n"
                 + "".join(f"  {i}: {c}\n" for i,c in enumerate(CLASSES)))
    (out/"data.yaml").write_text(yaml_text)
    print(f"wrote {out/'data.yaml'}")

if __name__ == "__main__":
    main()

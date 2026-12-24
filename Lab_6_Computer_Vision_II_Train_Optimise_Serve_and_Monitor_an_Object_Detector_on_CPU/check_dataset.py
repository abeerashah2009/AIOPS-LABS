#!/usr/bin/env python3
"""Validate a YOLO-format detection dataset."""
import sys
from pathlib import Path
import yaml

root = Path(sys.argv[1] if len(sys.argv)>1 else "datasets/rackvision")
cfg = yaml.safe_load((root/"data.yaml").read_text())
names = cfg["names"]
nc = len(names)
errors = []

for split in ("train","val","test"):
    img_dir, lbl_dir = root/"images"/split, root/"labels"/split
    if not img_dir.is_dir():
        errors.append(f"{split}: missing directory {img_dir}")
        continue
    imgs = {p.stem:p for p in img_dir.glob("*.jpg")}
    lbls = {p.stem:p for p in lbl_dir.glob("*.txt")}
    for s in sorted(set(imgs)-set(lbls)):
        errors.append(f"{split}/{s}: image has no label file")
    for s in sorted(set(lbls)-set(imgs)):
        errors.append(f"{split}/{s}: label file has no image")
    counts, nboxes = [0]*nc, 0
    for s, lp in sorted(lbls.items()):
        for ln, line in enumerate(lp.read_text().splitlines(),1):
            if not line.strip():
                continue
            parts = line.split()
            where = f"{split}/{s}.txt:{ln}"
            if len(parts)!=5:
                errors.append(f"{where}: expected 5 fields, got {len(parts)}")
                continue
            try:
                c, vals = int(parts[0]), [float(v) for v in parts[1:]]
            except ValueError:
                errors.append(f"{where}: non-numeric field: {line}")
                continue
            if not 0<=c<nc:
                errors.append(f"{where}: class id {c} outside 0..{nc-1}")
                continue
            if any(v<0 or v>1 for v in vals):
                errors.append(f"{where}: coordinate outside [0,1]: {line}")
                continue
            if vals[2]<=0 or vals[3]<=0:
                errors.append(f"{where}: zero-size box: {line}")
                continue
            counts[c] += 1
            nboxes += 1
    print(f"{split:5s}: {len(imgs):4d} images, {nboxes:5d} boxes, per class: "
          + ", ".join(f"{names[i]}={counts[i]}" for i in range(nc)))

for e in errors:
    print("ERROR",e)
print("DATASET OK" if not errors else f"DATASET HAS {len(errors)} ERRORS")
sys.exit(1 if errors else 0)

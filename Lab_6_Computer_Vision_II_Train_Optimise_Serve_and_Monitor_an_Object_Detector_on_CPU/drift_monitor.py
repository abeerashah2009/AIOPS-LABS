import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--reference", default="datasets/rackvision/images/train")
ap.add_argument("--images", required=True)
ap.add_argument("--z", type=float, default=3.0)
ap.add_argument("--max-outlier-frac", type=float, default=0.2)
ap.add_argument("--out", required=True)
a = ap.parse_args()

def brightness(d):
    return np.array([
        np.asarray(Image.open(p).convert("L"), dtype=np.float32).mean()
        for p in sorted(Path(d).glob("*.jpg"))
    ])

ref, cur = brightness(a.reference), brightness(a.images)
mu, sd = float(ref.mean()), float(ref.std())
z = (cur-mu)/sd
frac = float((np.abs(z)>a.z).mean())
report = {
    "images": a.images, "n": int(cur.size),
    "ref_mean": round(mu,2), "ref_std": round(sd,2),
    "batch_mean": round(float(cur.mean()),2),
    "outlier_fraction": round(frac,3),
    "drift": bool(frac>a.max_outlier_frac)
}
Path(a.out).write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
sys.exit(2 if report["drift"] else 0)

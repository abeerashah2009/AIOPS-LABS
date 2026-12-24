import argparse, shutil
from pathlib import Path
import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="datasets/rackvision")
ap.add_argument("--dst", default="datasets/rackvision_shifted")
ap.add_argument("--gain", type=float, default=0.25)
ap.add_argument("--blur", type=int, default=7)
ap.add_argument("--noise", type=float, default=12.0)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()

rng = np.random.default_rng(a.seed)
src, dst = Path(a.src), Path(a.dst).resolve()
(dst / "images/test").mkdir(parents=True, exist_ok=True)
(dst / "labels/test").mkdir(parents=True, exist_ok=True)

imgs = sorted((src / "images/test").glob("*.jpg"))
for p in imgs:
    img = cv2.imread(str(p)).astype(np.float32) * a.gain
    img = cv2.GaussianBlur(img, (a.blur, a.blur), 0)
    img = np.clip(img + rng.normal(0, a.noise, img.shape), 0, 255).astype(np.uint8)
    cv2.imwrite(str(dst / "images/test" / p.name), img)
    shutil.copy(src / "labels/test" / f"{p.stem}.txt", dst / "labels/test")

(dst / "data.yaml").write_text(
    f"path: {dst}\ntrain: images/test\nval: images/test\ntest: images/test\n"
    "names:\n  0: status_led\n  1: warning_sign\n  2: cable_tag\n")
print(f"wrote {len(imgs)} degraded images to {dst}")

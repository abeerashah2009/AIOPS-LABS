import argparse, json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import requests

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:8000/predict")
ap.add_argument("--images", required=True)
ap.add_argument("--concurrency", type=int, default=4)
ap.add_argument("--repeat", type=int, default=2)
ap.add_argument("--out")
a = ap.parse_args()

def call(path):
    t = time.perf_counter()
    with open(path, "rb") as f:
        r = requests.post(a.url, files={"file": (path.name, f, "image/jpeg")}, timeout=30)
    return r.status_code, (time.perf_counter()-t)*1000, r.json() if r.ok else None

imgs = sorted(Path(a.images).glob("*.jpg")) * a.repeat
t = time.perf_counter()
with ThreadPoolExecutor(a.concurrency) as pool:
    results = list(pool.map(call, imgs))
wall = time.perf_counter()-t
ok = [r for r in results if r[0] == 200]
lat = np.array([r[1] for r in ok])
server = np.array([r[2]["inference_ms"] for r in ok])
ndet = np.array([len(r[2]["detections"]) for r in ok])
confs = np.array([d["confidence"] for r in ok for d in r[2]["detections"]] or [0.0])
summary = {
    "requests": len(results), "errors": len(results)-len(ok),
    "throughput_rps": round(len(results)/wall, 1),
    "client_p50_ms": round(float(np.percentile(lat,50)),1),
    "client_p95_ms": round(float(np.percentile(lat,95)),1),
    "server_infer_mean_ms": round(float(server.mean()),1),
    "detections_per_image": round(float(ndet.mean()),2),
    "mean_confidence": round(float(confs.mean()),3),
    "empty_rate": round(float((ndet==0).mean()),3)
}
print(json.dumps(summary, indent=2))
if a.out:
    Path(a.out).write_text(json.dumps(summary, indent=2))

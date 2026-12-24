import argparse, json, sys
ap = argparse.ArgumentParser()
ap.add_argument("metrics")
ap.add_argument("--min-map50", type=float, default=.80)
ap.add_argument("--min-class-ap50", type=float, default=.70)
a = ap.parse_args()
m = json.load(open(a.metrics))
fails = []
if m["map50"] < a.min_map50:
    fails.append(f"mAP50 {m['map50']:.3f} < {a.min_map50}")
for c, v in m["per_class"].items():
    if v["ap50"] < a.min_class_ap50:
        fails.append(f"{c} AP50 {v['ap50']:.3f} < {a.min_class_ap50}")
print(f"mAP50={m['map50']:.3f} mAP50-95={m['map50_95']:.3f}")
for f in fails:
    print("FAIL:", f)
print("QUALITY GATE:", "PASS" if not fails else "FAIL")
sys.exit(1 if fails else 0)

import sys
import pandas as pd

path = sys.argv[1] if len(sys.argv) > 1 else "runs/rackvision/results.csv"
df = pd.read_csv(path)
df.columns = df.columns.str.strip()

cols = [
    "epoch", "train/box_loss", "train/cls_loss", "val/box_loss",
    "metrics/precision(B)", "metrics/recall(B)",
    "metrics/mAP50(B)", "metrics/mAP50-95(B)"
]
view = pd.concat([df[cols].iloc[::5], df[cols].tail(1)]).drop_duplicates()
print(view.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

best = df.loc[df["metrics/mAP50-95(B)"].idxmax()]
print(
    f"\nbest epoch {int(best['epoch'])}: "
    f"mAP50={best['metrics/mAP50(B)']:.3f} "
    f"mAP50-95={best['metrics/mAP50-95(B)']:.3f}"
)

first = df["train/box_loss"].iloc[0]
last = df["train/box_loss"].iloc[-1]
print(
    f"train/box_loss {first:.3f} -> {last:.3f} "
    f"({'decreasing' if last < first else 'NOT decreasing'})"
)

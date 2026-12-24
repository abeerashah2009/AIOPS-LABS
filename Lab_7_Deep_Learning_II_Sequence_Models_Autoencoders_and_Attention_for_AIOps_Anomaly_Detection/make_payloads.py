#!/usr/bin/env python3
import json
import pandas as pd
from common import FEATURES, WINDOW

df = pd.read_csv("data/metrics.csv")

def dump(end, path):
    w = df.iloc[end - WINDOW + 1:end + 1][FEATURES].round(4).values.tolist()
    json.dump({"window": w}, open(path, "w"))
    kind = df.anomaly_type.fillna("normal").iloc[end]
    print(f"{path}: {len(w)} rows ending at row {end} ({kind})")

dump(16787, "serve/payload_normal.json")
dump(16409, "serve/payload_spike.json")
dump(17509, "serve/payload_errors.json")

json.dump(
    {"window": df.iloc[0:59][FEATURES].values.tolist()},
    open("serve/payload_bad.json", "w")
)
print("serve/payload_bad.json: 59 rows (invalid on purpose)")

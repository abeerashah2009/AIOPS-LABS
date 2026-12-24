#!/usr/bin/env python3
import numpy as np
from common import FEATURES, WINDOW, Scaler, load_splits, make_windows

train, val, test = load_splits()
print(f"splits      : train={len(train)} val={len(val)} test={len(test)} "
      f"(test starts at row {test.index[0]})")
print("anomalous points per split:", int(train.is_anomaly.sum()),
      int(val.is_anomaly.sum()), int(test.is_anomaly.sum()))

scaler = Scaler().fit(train[FEATURES].to_numpy())
tgt = FEATURES.index("latency_ms")
sc = {k: scaler.transform(d[FEATURES].to_numpy()) for k, d in
      {"train": train, "val": val, "test": test}.items()}

Xtr, ytr = make_windows(sc["train"], WINDOW, 5, tgt)
Xva, _ = make_windows(sc["val"], WINDOW, 5, tgt)
Xte, _ = make_windows(sc["test"], WINDOW, 5, tgt)

print(f"forecast X/y: train {Xtr.shape} {ytr.shape} | val {Xva.shape} | test {Xte.shape}")
A = [make_windows(sc[k], WINDOW).shape for k in ("train", "val", "test")]
print(f"autoenc X   : train {A[0]} | val {A[1]} | test {A[2]}")

assert Xtr.dtype == np.float32 and ytr.dtype == np.float32
assert Xtr.flags.writeable and ytr.flags.writeable
assert np.allclose(Xtr[0], sc["train"][:WINDOW])
assert np.allclose(ytr[0], sc["train"][WINDOW:WINDOW + 5, tgt])
assert np.allclose(Xtr[1, -1], sc["train"][WINDOW])
assert Xva.dtype == np.float32 and Xte.dtype == np.float32
print("window/target alignment: OK")

full_data = np.concatenate([train, val, test])
full = Scaler().fit(full_data[:, 1:5].astype(float))
print("scaler mean (train only):", np.round(scaler.mean_, 3))
print("scaler mean (ALL data)  :", np.round(full.mean_, 3),
      "<- fitting here would leak test statistics")

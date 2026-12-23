#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from scipy.stats import ks_2samp
from sklearn.ensemble import IsolationForest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from features import build_features, METRICS
from drift_core import psi
from aiops_eval import report, make_payload

ROOT = Path(__file__).resolve().parent.parent
DAY = 1440
MODEL_NAME = "metric-anomaly-detector"

ref = pd.read_csv(ROOT / "data/metrics.csv", parse_dates=["timestamp"]).iloc[:7200]
cur = pd.read_csv(ROOT / "data/metrics_week2.csv", parse_dates=["timestamp"])

print("Feature drift (week 1 reference vs week 2)")
drift = {}

for m in METRICS:
    p = psi(ref[m], cur[m])
    ks = ks_2samp(ref[m], cur[m])
    status = "SIGNIFICANT" if p > 0.25 else ("moderate" if p > 0.1 else "stable")
    drift[m] = {
        "psi": round(p, 4),
        "ks_stat": round(float(ks.statistic), 4),
        "ks_pvalue": float(ks.pvalue),
        "status": status,
    }
    print(f"{m:<11} PSI={p:.3f} KS={ks.statistic:.3f} p={ks.pvalue:.2e} {status}")

drifted = [m for m, v in drift.items() if v["psi"] > 0.25]

old = joblib.load(ROOT / "models/iforest.joblib")
Xc = build_features(cur, old["window"])[old["features"]]
y = cur["is_anomaly"].to_numpy()

d1 = slice(0, DAY)
d2 = slice(DAY, 2 * DAY)

old_scores = -old["model"].score_samples(Xc)
old_flags = old_scores > old["threshold"]

new_model = IsolationForest(
    n_estimators=200, max_samples=512, random_state=42, n_jobs=2
).fit(Xc.iloc[d1])

new_thr = float(np.quantile(-new_model.score_samples(Xc.iloc[d1]), 0.97))
new_scores = -new_model.score_samples(Xc)
new_flags = new_scores > new_thr

print("\nEvaluation on week-2 day 2:")
m_old = report("v1 (week-1 model)", y[d2], old_flags[d2])
m_new = report("v2 (retrained day 1)", y[d2], new_flags[d2])

old_rate = float(old_flags[d2].mean())
new_rate = float(new_flags[d2].mean())
print(f"Alert rate: v1={old_rate:.1%} v2={new_rate:.1%} (budget 3%)")

joblib.dump(
    {
        "model": new_model,
        "features": old["features"],
        "window": old["window"],
        "threshold": new_thr,
    },
    ROOT / "models/iforest_v2.joblib",
)

fixed = np.where(
    (y == 0) & old_flags & ~new_flags & (np.arange(len(y)) >= DAY)
)[0]

print(f"Normal day-2 minutes falsely alerted by v1 but not v2: {len(fixed)}")

if len(fixed):
    idx = int(fixed[np.argmax(old_scores[fixed])])
    with open(ROOT / "reports/payload_week2.json", "w") as fh:
        json.dump(make_payload(cur, idx), fh)

report_doc = {
    "psi": {m: v["psi"] for m, v in drift.items()},
    "details": drift,
    "drifted_features": drifted,
    "old_alert_rate": round(old_rate, 4),
    "new_alert_rate": round(new_rate, 4),
    "v1_day2": m_old,
    "v2_day2": m_new,
    "fp_fixed": int(len(fixed)),
}

with open(ROOT / "reports/drift_report.json", "w") as fh:
    json.dump(report_doc, fh, indent=2)

mlflow.set_tracking_uri(
    os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
)
mlflow.set_experiment(MODEL_NAME)

def numeric_metrics(data):
    return {
        k: float(v)
        for k, v in data.items()
        if k in ("precision", "recall", "f1")
    }

with mlflow.start_run(run_name="v1-on-week2"):
    mlflow.log_params({
        "trained_on": "week1-days1-5",
        "threshold": round(old["threshold"], 4),
    })
    mlflow.log_metrics({**numeric_metrics(m_old), "alert_rate": old_rate})

with mlflow.start_run(run_name="v2-retrained") as run:
    mlflow.log_params({
        "trained_on": "week2-day1",
        "threshold": round(new_thr, 4),
        "budget": 0.03,
        "drifted_features": ",".join(drifted),
    })
    mlflow.log_metrics({**numeric_metrics(m_new), "alert_rate": new_rate})
    mlflow.log_dict(report_doc, "drift_report.json")
    mlflow.sklearn.log_model(
        new_model,
        artifact_path="model",
        registered_model_name=MODEL_NAME,
    )
    run_id = run.info.run_id

client = MlflowClient()
versions = client.search_model_versions(f"name='{MODEL_NAME}'")
ver = next(v for v in versions if v.run_id == run_id)
client.set_registered_model_alias(MODEL_NAME, "champion", ver.version)

print(
    f"Registered {MODEL_NAME} version {ver.version} as champion; "
    f"drifted={drifted}"
)

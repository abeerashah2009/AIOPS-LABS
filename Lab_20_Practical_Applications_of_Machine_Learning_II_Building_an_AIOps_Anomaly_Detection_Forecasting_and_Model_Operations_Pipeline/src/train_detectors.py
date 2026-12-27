#!/usr/bin/env python3
import argparse
import mlflow
import mlflow.sklearn
from mlflow.exceptions import MlflowException
from mlflow.models import infer_signature
from mlflow.tracking import MlflowClient
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from eval_utils import best_threshold, evaluate
from features import build_features, load_metrics, time_split

MODEL_NAME = "infra-anomaly-detector"
EXPERIMENT = "infra-anomaly"
PIP_REQS = ["scikit-learn==1.4.2", "numpy==1.26.4", "pandas==2.2.2"]

def candidates():
    cands = []
    for n in (100, 200):
        for s in (256, 1024):
            cands.append((f"iforest_n{n}_s{s}",
                {"model": "iforest", "n_estimators": n, "max_samples": s},
                IsolationForest(n_estimators=n, max_samples=s, random_state=42, n_jobs=-1)))
    for k in (20, 50):
        cands.append((f"lof_k{k}", {"model": "lof", "n_neighbors": k},
            LocalOutlierFactor(n_neighbors=k, novelty=True, n_jobs=-1)))
    return cands

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/metrics.csv")
    ap.add_argument("--run-tag", default="initial")
    ap.add_argument("--tracking-uri", default="http://127.0.0.1:5000")
    args = ap.parse_args()

    mlflow.set_tracking_uri(args.tracking_uri)
    mlflow.set_experiment(EXPERIMENT)
    df = load_metrics(args.data)
    X = build_features(df)
    tr, va, te = time_split(df)
    Xtr, Xva, Xte = X.loc[tr.index], X.loc[va.index], X.loc[te.index]
    yva, yte = va["is_anomaly"].to_numpy(), te["is_anomaly"].to_numpy()

    results = []
    for name, params, est in candidates():
        with mlflow.start_run(run_name=f"{args.run_tag}-{name}") as run:
            pipe = make_pipeline(StandardScaler(), est)
            pipe.fit(Xtr)
            sva = -pipe.score_samples(Xva)
            threshold, _ = best_threshold(sva, yva)
            ste = -pipe.score_samples(Xte)
            mva = evaluate(yva, (sva >= threshold).astype(int))
            mte = evaluate(yte, (ste >= threshold).astype(int))
            mlflow.log_params({**params, "threshold": round(threshold, 6), "train_rows": len(Xtr)})
            mlflow.set_tags({"run_tag": args.run_tag, "data_file": args.data})
            mlflow.log_metrics({f"val_{k}": v for k, v in mva.items()} |
                               {f"test_{k}": v for k, v in mte.items()})
            mlflow.sklearn.log_model(pipe, artifact_path="model",
                signature=infer_signature(Xva.head(50), sva[:50]), pip_requirements=PIP_REQS)
            results.append({"name": name, "run_id": run.info.run_id,
                "threshold": threshold, "val_f1": mva["f1"], "test_f1": mte["f1"]})
            print(f"{name:<22} val_f1={mva['f1']:.3f} test_f1={mte['f1']:.3f} "
                  f"event_recall={mte['event_recall']:.2f} "
                  f"false_alerts/day={mte['false_alerts_per_day']:.1f}", flush=True)

    best = max(results, key=lambda r: r["val_f1"])
    print(f"\nBest by validation F1: {best['name']} ({best['val_f1']:.3f})")
    client = MlflowClient()
    mv = mlflow.register_model(f"runs:/{best['run_id']}/model", MODEL_NAME)
    for key in ("threshold", "candidate", "data_file"):
        value = {"threshold": best["threshold"], "candidate": best["name"],
                 "data_file": args.data}[key]
        client.set_model_version_tag(MODEL_NAME, mv.version, key, str(value))
    try:
        client.get_model_version_by_alias(MODEL_NAME, "champion")
        alias = "challenger"
    except MlflowException:
        alias = "champion"
    client.set_registered_model_alias(MODEL_NAME, alias, mv.version)
    print(f"Registered version {mv.version} with alias '{alias}'")

if __name__ == "__main__":
    main()

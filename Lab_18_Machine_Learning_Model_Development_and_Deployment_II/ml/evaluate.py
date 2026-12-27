#!/usr/bin/env python3
"""Evaluate a registry alias on v1 and v2 held-out test splits."""
import argparse
import mlflow.sklearn
from mlflow import MlflowClient
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from common import FEATURES, MODEL_NAME, TARGET, load_splits

DATASETS = [("v1", "data/telemetry_v1.csv"), ("v2", "data/telemetry_v2.csv")]

def evaluate_alias(alias):
    client = MlflowClient()
    mv = client.get_model_version_by_alias(MODEL_NAME, alias)
    model = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}@{alias}")
    threshold = client.get_run(mv.run_id).data.metrics["val_best_threshold"]
    result = {"alias": alias, "version": str(mv.version), "threshold": threshold}
    for tag, path in DATASETS:
        _, _, test = load_splits(path)
        proba = model.predict_proba(test[FEATURES])[:, 1]
        pred = (proba >= threshold).astype(int)
        result[f"{tag}_roc_auc"] = roc_auc_score(test[TARGET], proba)
        result[f"{tag}_pr_auc"] = average_precision_score(test[TARGET], proba)
        result[f"{tag}_f1"] = f1_score(test[TARGET], pred, zero_division=0)
        result[f"{tag}_pred_rate"] = float(pred.mean())
        result[f"{tag}_true_rate"] = float(test[TARGET].mean())
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--alias", default="champion")
    args = p.parse_args()
    client = MlflowClient()
    mv = client.get_model_version_by_alias(MODEL_NAME, args.alias)
    model = mlflow.sklearn.load_model(f"models:/{MODEL_NAME}@{args.alias}")
    threshold = client.get_run(mv.run_id).data.metrics["val_best_threshold"]
    results = {}
    for tag, path in DATASETS:
        _, _, test = load_splits(path)
        proba = model.predict_proba(test[FEATURES])[:, 1]
        pred = (proba >= threshold).astype(int)
        results[tag] = {
            "roc_auc": roc_auc_score(test[TARGET], proba),
            "pr_auc": average_precision_score(test[TARGET], proba),
            "f1": f1_score(test[TARGET], pred, zero_division=0),
            "pred_rate": pred.mean(),
            "true_rate": test[TARGET].mean(),
        }
    print(f"alias={args.alias} version={mv.version} threshold={threshold:.4f}")
    print(f"{'metric':<10} {'v1 test':>8} {'v2 test':>8}")
    for metric in ["roc_auc", "pr_auc", "f1", "pred_rate", "true_rate"]:
        print(f"{metric:<10} {results['v1'][metric]:>8.4f} {results['v2'][metric]:>8.4f}")

if __name__ == "__main__":
    main()

import json
import time
import lightgbm as lgb
import mlflow
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from xgboost import XGBClassifier

from common import ART, EXPERIMENT, load_series, split_masks
from features import make_features

X, y = make_features(load_series()[0])
m = split_masks(X.index)

Xtr, ytr = X[m["train"]], y[m["train"]]
Xte, yte = X[m["test"]], y[m["test"]]

spw = float((ytr == 0).sum() / (ytr == 1).sum())
print(f"train={len(Xtr)} test={len(Xte)} test_rate={yte.mean():.3f} scale_pos_weight={spw:.2f}")

models = {
    "xgboost": XGBClassifier(
        n_estimators=300, max_depth=5, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, tree_method="hist",
        scale_pos_weight=spw, eval_metric="aucpr", n_jobs=2,
        random_state=42
    ),
    "lightgbm": lgb.LGBMClassifier(
        n_estimators=300, num_leaves=31, learning_rate=0.05,
        subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
        scale_pos_weight=spw, n_jobs=2, random_state=42, verbose=-1
    )
}

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment(EXPERIMENT)
results = {}

for name, model in models.items():
    with mlflow.start_run(run_name=f"baseline-{name}"):
        start = time.time()
        model.fit(Xtr, ytr)
        fit_s = time.time() - start
        p = model.predict_proba(Xte)[:, 1]

        res = {
            "roc_auc": roc_auc_score(yte, p),
            "pr_auc": average_precision_score(yte, p),
            "f1_at_0.5": f1_score(yte, (p >= 0.5).astype(int)),
            "fit_seconds": fit_s
        }
        mlflow.log_param("model", name)
        mlflow.log_metrics(res)
        results[name] = res

        print(name, res)

results["test_positive_rate"] = float(yte.mean())
with open(ART / "metrics_baseline.json", "w") as fh:
    json.dump(results, fh, indent=2)

print("Saved artifacts/metrics_baseline.json")

"""Final validation for Lab 17."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
R, M, D = ROOT / "reports", ROOT / "models", ROOT / "data"
results = []

def j(name):
    return json.loads((R / name).read_text())

def check(name, fn):
    try:
        ok = bool(fn())
    except Exception as exc:
        ok = False
        name = f"{name} ({type(exc).__name__}: {exc})"
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}")

def rows(f):
    with open(D / f) as fh:
        return sum(1 for _ in fh) - 1

check("T1 data splits", lambda: [rows(f"{s}.csv") for s in ("train","val","test")] == [3600,1200,1200])
check("T2 linear regression", lambda: j("linreg.json")["r2_test"] > .9 and j("linreg.json")["max_diff_gd_closed"] < 1e-4)
check("T2 ridge regularisation", lambda: all(a >= b for a,b in zip(j("linreg.json")["ridge_norms"],j("linreg.json")["ridge_norms"][1:])))
check("T3 logistic regression", lambda: j("logreg.json")["grad_check_rel_error"] < 1e-6 and j("logreg.json")["max_diff_sklearn"] < 1e-3 and (M/"logreg.npz").exists())
check("T4 metrics and CV", lambda: all(j("metrics.json")["checks"].values()) and len(j("metrics.json")["cv"]) == 5)
check("T5 PCA", lambda: j("pca.json")["max_diff_eig_vs_svd"] < 1e-8 and j("pca.json")["identity_gap"] < 1e-8 and j("pca.json")["test_auc"] > .8)
check("T6 Gaussian", lambda: j("gaussian.json")["max_diff_logpdf_scipy"] < 1e-8 and j("gaussian.json")["test_auc"] > .95 and j("gaussian.json")["val_normal_fpr"] < .01)
check("T7 MLP", lambda: j("mlp.json")["grad_check_rel_error"] < 1e-6 and j("mlp.json")["test_macro_f1"] > .85 and np.load(M/"mlp.npz")["W1"].shape == (8,16))
check("T8 incident report", lambda: j("incident_report.json")["rows"] == 500 and j("incident_report.json")["evaluation"]["recall"] > .8)
check("T8 deterministic reports", lambda: (R/"run_a.json").read_bytes() == (R/"run_b.json").read_bytes())
check("T8 unit tests", lambda: subprocess.run([sys.executable,"-m","pytest","-q"],cwd=ROOT,capture_output=True).returncode == 0)

print(f"\n{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)

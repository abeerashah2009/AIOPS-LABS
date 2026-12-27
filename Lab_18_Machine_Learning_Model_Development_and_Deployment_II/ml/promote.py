#!/usr/bin/env python3
"""Compare champion and challenger; promote only when both gates pass."""
import argparse
import json
from pathlib import Path
from mlflow import MlflowClient
from common import MODEL_NAME
from evaluate import evaluate_alias


def gate(champion, challenger, min_gain, max_regression):
    reasons = []
    passed = True

    gain = challenger["v2_pr_auc"] - champion["v2_pr_auc"]
    if gain >= min_gain:
        reasons.append(f"PASS v2 PR-AUC gain {gain:+.4f} >= {min_gain:.4f}")
    else:
        passed = False
        reasons.append(f"FAIL v2 PR-AUC gain {gain:+.4f} < {min_gain:.4f}")

    regression = champion["v1_pr_auc"] - challenger["v1_pr_auc"]
    if regression <= max_regression:
        reasons.append(f"PASS v1 PR-AUC regression {regression:+.4f} <= {max_regression:.4f}")
    else:
        passed = False
        reasons.append(f"FAIL v1 PR-AUC regression {regression:+.4f} > {max_regression:.4f}")

    return passed, reasons


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--min-gain", type=float, default=0.01)
    p.add_argument("--max-regression", type=float, default=0.05)
    args = p.parse_args()

    champion = evaluate_alias("champion")
    challenger = evaluate_alias("challenger")
    passed, reasons = gate(champion, challenger, args.min_gain, args.max_regression)

    report = {
        "passed": passed,
        "min_gain": args.min_gain,
        "max_regression": args.max_regression,
        "champion": champion,
        "challenger": challenger,
        "reasons": reasons,
    }

    Path("reports").mkdir(exist_ok=True)
    Path("reports/promotion_report.json").write_text(json.dumps(report, indent=2) + "\n")

    print("\n".join(reasons))
    client = MlflowClient()
    if passed:
        client.set_registered_model_alias(MODEL_NAME, "previous", champion["version"])
        client.set_registered_model_alias(MODEL_NAME, "champion", challenger["version"])
        client.delete_registered_model_alias(MODEL_NAME, "challenger")
        client.set_model_version_tag(MODEL_NAME, challenger["version"], "promotion", "approved")
        print(f"PROMOTED: version {challenger['version']} is champion; previous={champion['version']}")
    else:
        print("REJECTED: champion unchanged; challenger retained for review")
    print("Report: reports/promotion_report.json")
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()

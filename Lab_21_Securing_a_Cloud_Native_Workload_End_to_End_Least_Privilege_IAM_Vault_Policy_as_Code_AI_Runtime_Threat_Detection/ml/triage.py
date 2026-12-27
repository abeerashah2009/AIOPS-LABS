import json
import sys
import pandas as pd
from sklearn.ensemble import IsolationForest

PRIORITY = {
    "EMERGENCY": 7, "ALERT": 6, "CRITICAL": 5, "ERROR": 4,
    "WARNING": 3, "NOTICE": 2, "INFORMATIONAL": 1, "INFO": 1, "DEBUG": 0
}

def load_csv(path):
    return pd.read_csv(path)

def load_falco_jsonl(path):
    rows = []
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            event = json.loads(line)
            fields = event.get("output_fields", {})
            rows.append({
                "time": event.get("time"),
                "rule": event.get("rule", ""),
                "priority": event.get("priority", "NOTICE"),
                "ns": fields.get("k8s.ns.name", "unknown"),
                "pod": fields.get("k8s.pod.name", event.get("hostname", "unknown")),
                "proc": fields.get("proc.name", "unknown"),
                "file": fields.get("fd.name", ""),
                "is_attack": 0
            })
    return pd.DataFrame(rows)

def build_features(df):
    df = df.copy()
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df["window"] = df["time"].dt.floor("5min")
    df["priority_score"] = df["priority"].str.upper().map(PRIORITY).fillna(2)
    df["n_shell_event"] = df["rule"].str.contains("shell", case=False, na=False).astype(int)
    df["n_secret_event"] = df["file"].fillna("").str.startswith("/vault/secrets").astype(int)
    df["night_event"] = df["time"].dt.hour.between(0, 5).astype(int)

    features = df.groupby(["ns", "pod", "window"]).agg(
        n_events=("rule", "size"),
        n_rules=("rule", "nunique"),
        n_procs=("proc", "nunique"),
        max_prio=("priority_score", "max"),
        n_shell=("n_shell_event", "sum"),
        n_secret=("n_secret_event", "sum"),
        night=("night_event", "max"),
        is_attack=("is_attack", "max")
    ).reset_index()
    return features

def explain(row):
    signals = []
    for key in ["n_events", "n_rules", "n_procs", "max_prio", "n_shell", "n_secret", "night"]:
        signals.append(f"{key}={row[key]}")
    return ", ".join(signals)

def main():
    data = load_csv("ml/events_week.csv")
    features = build_features(data)
    columns = ["n_events", "n_rules", "n_procs", "max_prio", "n_shell", "n_secret", "night"]

    model = IsolationForest(n_estimators=300, contamination=0.005, random_state=42)
    model.fit(features[columns])
    features["anomaly_score"] = -model.decision_function(features[columns])
    features["flagged"] = model.predict(features[columns]) == -1

    ranked = features.sort_values("anomaly_score", ascending=False)
    print("\nTOP 8 ANOMALOUS WINDOWS")
    print(ranked.head(8)[["ns", "pod", "window", "anomaly_score", "flagged", "is_attack"]].to_string(index=False))

    actual = features["is_attack"] == 1
    detected = features["flagged"]
    tp = (actual & detected).sum()
    precision = tp / max(detected.sum(), 1)
    recall = tp / max(actual.sum(), 1)
    print(f"\nRecall: {recall:.3f} | Precision: {precision:.3f}")
    print(f"Attack windows: {actual.sum()} | Flagged windows: {detected.sum()}")

    import os
    os.makedirs("results", exist_ok=True)
    ranked.head(50).to_csv("results/triage_report.csv", index=False)

    if len(sys.argv) > 1:
        live = load_falco_jsonl(sys.argv[1])
        if not live.empty:
            live_features = build_features(live)
            live_features["anomaly_score"] = -model.decision_function(live_features[columns])
            live_features["flagged"] = model.predict(live_features[columns]) == -1
            live_features["explanation"] = live_features.apply(explain, axis=1)
            live_features.to_csv("results/live_scored.csv", index=False)
            print("\nLIVE FALCO SCORES")
            print(live_features[["pod", "anomaly_score", "flagged", "explanation"]].to_string(index=False))
            print(f"Live flagged: {live_features['flagged'].sum()}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""LSTM autoencoder anomaly detector for multivariate service metrics."""
import argparse
import json

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import precision_recall_fscore_support
from torch.utils.data import DataLoader, TensorDataset

from common import FEATURES, WINDOW, Scaler, fit, load_splits, make_windows, predict, set_seed

LAST_K = 5


class LSTMAutoencoder(nn.Module):
    """Encoder LSTM -> latent vector -> repeated over time -> decoder LSTM."""

    def __init__(self, n_features=4, hidden=32, latent=16, seq_len=WINDOW):
        super().__init__()
        self.seq_len = seq_len
        self.encoder = nn.LSTM(n_features, hidden, batch_first=True)
        self.to_latent = nn.Linear(hidden, latent)
        self.decoder = nn.LSTM(latent, hidden, batch_first=True)
        self.out = nn.Linear(hidden, n_features)

    def forward(self, x):
        _, (h, _) = self.encoder(x)
        z = self.to_latent(h[-1])
        z_seq = z.unsqueeze(1).repeat(1, self.seq_len, 1)
        dec, _ = self.decoder(z_seq)
        return self.out(dec)


def window_scores(x, recon, last_k=LAST_K):
    """MSE over the last last_k time steps and all features."""
    if not 1 <= last_k <= x.shape[1]:
        raise ValueError("last_k must be between 1 and sequence length")
    return ((x[:, -last_k:, :] - recon[:, -last_k:, :]) ** 2).mean(axis=(1, 2))


def choose_threshold(val_scores, q):
    """Return the q-th percentile as a Python float."""
    return float(np.percentile(val_scores, q))


def flag_runs(flags):
    runs, i = [], 0
    while i < len(flags):
        if flags[i]:
            j = i
            while j < len(flags) and flags[j]:
                j += 1
            runs.append((i, j))
            i = j
        else:
            i += 1
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--q", type=float, default=99.5)
    args = ap.parse_args()
    set_seed(42)

    train, val, test = load_splits()
    scaler = Scaler().fit(train[FEATURES].to_numpy())
    scaler.save("models/scaler.json")

    Xtr, Xva, Xte = (
        make_windows(scaler.transform(d[FEATURES].to_numpy()), WINDOW)
        for d in (train, val, test)
    )

    tr_dl = DataLoader(
        TensorDataset(torch.from_numpy(Xtr), torch.from_numpy(Xtr)),
        batch_size=256, shuffle=True
    )
    va_dl = DataLoader(
        TensorDataset(torch.from_numpy(Xva), torch.from_numpy(Xva)),
        batch_size=1024
    )

    model = LSTMAutoencoder()
    print(f"autoencoder parameters: {sum(p.numel() for p in model.parameters())}")

    fit(model, tr_dl, va_dl, nn.MSELoss(),
        epochs=args.epochs, lr=2e-3, patience=4, clip=1.0)
    torch.save(model.state_dict(), "models/lstm_ae.pt")

    val_scores = window_scores(Xva, predict(model, Xva))
    threshold = choose_threshold(val_scores, args.q)
    test_scores = window_scores(Xte, predict(model, Xte))

    print(
        f"\nval score median={np.median(val_scores):.4f}  "
        f"threshold (p{args.q} of val)={threshold:.4f}"
    )

    # A window's score is assigned to its final time point.
    point_score = np.zeros(len(test))
    point_score[WINDOW - 1:] = test_scores
    flags = point_score > threshold
    y = test["is_anomaly"].to_numpy()

    ev = slice(WINDOW - 1, None)
    p, r, f1, _ = precision_recall_fscore_support(
        y[ev], flags[ev], average="binary", zero_division=0
    )
    print(f"point-wise  precision={p:.3f} recall={r:.3f} f1={f1:.3f}")

    offset = int(test.index[0])
    per_event = []
    print(f"\n{'incident':<24}{'start':>6}{'dur':>5}  detected  delay_min  max_score")

    for anomaly in json.load(open("data/anomalies.json")):
        s = anomaly["start"] - offset
        e = s + anomaly["duration"]
        hits = np.where(flags[s:e])[0]
        detected = len(hits) > 0
        delay = int(hits[0]) if detected else None

        per_event.append({
            "type": anomaly["type"],
            "detected": detected,
            "delay_min": delay,
            "max_score": float(point_score[s:e].max())
        })

        print(
            f"{anomaly['type']:<24}{anomaly['start']:>6}{anomaly['duration']:>5}  "
            f"{'yes' if detected else 'NO ':<8}  {str(delay):>9}  "
            f"{point_score[s:e].max():9.3f}"
        )

    false_alarms = sum(
        1 for s, e in flag_runs(flags) if y[s:e].sum() == 0
    )
    detected_count = sum(event["detected"] for event in per_event)

    print(
        f"\nincidents detected: {detected_count}/{len(per_event)}   "
        f"false-alarm episodes: {false_alarms}"
    )

    with open("models/ae_config.json", "w") as f:
        json.dump({
            "window": WINDOW,
            "last_k": LAST_K,
            "threshold": threshold,
            "features": FEATURES
        }, f, indent=2)

    with open("reports/ae_eval.json", "w") as f:
        json.dump({
            "threshold": threshold,
            "q": args.q,
            "precision": float(p),
            "recall": float(r),
            "f1": float(f1),
            "events_detected": detected_count,
            "events_total": len(per_event),
            "false_alarm_episodes": false_alarms,
            "per_event": per_event
        }, f, indent=2)

    print("saved models/lstm_ae.pt models/ae_config.json reports/ae_eval.json")


if __name__ == "__main__":
    main()

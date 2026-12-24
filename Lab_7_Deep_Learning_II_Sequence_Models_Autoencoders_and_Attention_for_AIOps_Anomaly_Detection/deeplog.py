#!/usr/bin/env python3
"""DeepLog-style next-event LSTM for log anomaly detection."""
import json
import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import precision_recall_fscore_support
from torch.utils.data import DataLoader, TensorDataset

from common import EOS, PAD, VOCAB, fit, load_sessions, set_seed

H = 5


def to_pairs(seqs):
    X, y = [], []
    for s in seqs:
        full = [PAD] * H + list(s) + [EOS]
        for i in range(H, len(full)):
            X.append(full[i-H:i])
            y.append(full[i])
    return torch.tensor(X, dtype=torch.long), torch.tensor(y, dtype=torch.long)


class DeepLog(nn.Module):
    def __init__(self, vocab=VOCAB, emb=16, hidden=64, layers=2):
        super().__init__()
        self.emb = nn.Embedding(vocab, emb)
        self.lstm = nn.LSTM(emb, hidden, num_layers=layers, batch_first=True)
        self.fc = nn.Linear(hidden, vocab)

    def forward(self, x):
        out, _ = self.lstm(self.emb(x))
        return self.fc(out[:, -1])


def target_rank(logits, y):
    """Count classes with logits strictly greater than the true class."""
    true = logits.gather(1, y.unsqueeze(1))
    return (logits > true).sum(dim=1)


@torch.no_grad()
def session_max_rank(model, seqs):
    model.eval()
    out = []
    for s in seqs:
        X, y = to_pairs([s])
        out.append(int(target_rank(model(X), y).max()))
    return np.array(out)


def prf(y_true, y_pred):
    p, r, f, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    return p, r, f


def main():
    set_seed(42)
    tr, va, te = load_sessions()
    tr_norm = tr[tr.label == 0]
    Xtr, ytr = to_pairs(tr_norm.seq)
    Xva, yva = to_pairs(va[va.label == 0].seq)

    print(f"normal train sessions: {len(tr_norm)} -> {len(Xtr)} pairs | val pairs: {len(Xva)}")

    model = DeepLog()
    print(f"DeepLog parameters: {sum(p.numel() for p in model.parameters())}")

    fit(
        model,
        DataLoader(TensorDataset(Xtr, ytr), batch_size=256, shuffle=True),
        DataLoader(TensorDataset(Xva, yva), batch_size=2048),
        nn.CrossEntropyLoss(), epochs=12, lr=3e-3, patience=3, clip=1.0
    )
    torch.save(model.state_dict(), "models/deeplog.pt")

    va_rank = session_max_rank(model, va.seq)
    print(f"\n{'k':>2} {'prec':>6} {'rec':>6} {'f1':>6}   (validation, all sessions)")
    best_k, best_f = None, -1.0

    for k in range(1, 10):
        p, r, f = prf(va.label, (va_rank >= k).astype(int))
        print(f"{k:>2} {p:6.3f} {r:6.3f} {f:6.3f}")
        if f > best_f:
            best_k, best_f = k, f

    print(f"best k on validation: {best_k}")

    te_pred = (session_max_rank(model, te.seq) >= best_k).astype(int)
    p, r, f = prf(te.label, te_pred)
    print(f"TEST k={best_k} precision={p:.3f} recall={r:.3f} f1={f:.3f}")

    te = te.assign(pred=te_pred)
    by_kind = te[te.label == 1].groupby("kind")["pred"].mean().round(3).to_dict()
    fp_rate = float(te[te.label == 0]["pred"].mean())

    print("recall by anomaly kind:", by_kind, f"| false-positive rate on normal: {fp_rate:.3f}")

    with open("reports/deeplog.json", "w") as out:
        json.dump({
            "k": best_k,
            "precision": float(p),
            "recall": float(r),
            "f1": float(f),
            "recall_by_kind": by_kind,
            "fp_rate": fp_rate
        }, out, indent=2)


if __name__ == "__main__":
    main()

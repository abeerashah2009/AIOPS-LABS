"""Task 2: linear regression, conditioning and ridge."""
import argparse
import json
import numpy as np

from common import load, Standardizer, add_bias, REG_FEATURES, REG_TARGET, REPORTS

TRUE_COEF = {
    "cpu_util": 1.5, "mem_util": 0.0, "req_rate": 0.08,
    "disk_io_wait": 0.0, "gc_pause_ms": 0.8, "net_retrans": 40.0
}


def penalty_mask(d):
    m = np.ones(d)
    m[0] = 0.0
    return m


def mse(X, y, w):
    r = X @ w - y
    return float(np.mean(r * r))


def r2_score(y, yhat):
    return float(1.0 - np.sum((y-yhat)**2) / np.sum((y-y.mean())**2))


def fit_closed_form(X, y, lam=0.0):
    n, d = X.shape
    A = X.T @ X / n + lam * np.diag(penalty_mask(d))
    return np.linalg.solve(A, X.T @ y / n)


def hessian(X, lam=0.0):
    n, d = X.shape
    return 2.0 * X.T @ X / n + 2.0 * lam * np.diag(penalty_mask(d))


def fit_gd(X, y, lam=0.0, lr=None, iters=5000):
    n, d = X.shape
    m = penalty_mask(d)
    if lr is None:
        lr = 1.0 / np.linalg.eigvalsh(hessian(X, lam)).max()
    w = np.zeros(d)
    history = []
    step = max(1, iters // 5)

    for t in range(iters):
        grad = 2.0 * X.T @ (X @ w-y) / n + 2.0 * lam * m * w
        w -= lr * grad
        if t % step == 0 or t == iters-1:
            history.append((t, mse(X, y, w)))

    return w, lr, history


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", action="store_true")
    ap.add_argument("--lr", type=float, default=None)
    ap.add_argument("--iters", type=int, default=5000)
    args = ap.parse_args()

    tr, va, te = load("train"), load("val"), load("test")
    Xraw = tr[REG_FEATURES].to_numpy(float)
    ytr = tr[REG_TARGET].to_numpy(float)
    yva = va[REG_TARGET].to_numpy(float)
    yte = te[REG_TARGET].to_numpy(float)

    if args.raw:
        X = add_bias(Xraw)
        ev = np.linalg.eigvalsh(hessian(X))
        print(f"cond(X'X) raw            : {ev.max()/ev.min():.3e}")
        print(f"largest Hessian eigenval : {ev.max():.3e}")
        print(f"max stable lr (2/L)      : {2.0/ev.max():.3e}")
        lr = 0.01 if args.lr is None else args.lr
        with np.errstate(over="ignore", invalid="ignore"):
            _, _, hist = fit_gd(X, ytr, lr=lr, iters=args.iters)
        for t, loss in hist:
            print(f"iter {t:5d}  lr={lr:.1e}  mse={loss:.4e}")
        return

    sc = Standardizer().fit(Xraw)
    Xtr = add_bias(sc.transform(Xraw))
    Xva = add_bias(sc.transform(va[REG_FEATURES].to_numpy(float)))
    Xte = add_bias(sc.transform(te[REG_FEATURES].to_numpy(float)))

    ev = np.linalg.eigvalsh(hessian(Xtr))
    print(f"cond(X'X) standardised   : {ev.max()/ev.min():.3e}")

    wcf = fit_closed_form(Xtr, ytr)
    wls, *_ = np.linalg.lstsq(Xtr, ytr, rcond=None)
    wgd, lr, hist = fit_gd(Xtr, ytr, lr=args.lr, iters=args.iters)

    print(f"gradient descent lr = 1/L = {lr:.4f}")
    for t, loss in hist:
        print(f"  iter {t:5d}  train mse={loss:.4f}")

    dls = float(np.abs(wcf-wls).max())
    dgd = float(np.abs(wcf-wgd).max())
    print(f"max |w_closed - w_lstsq| = {dls:.2e}")
    print(f"max |w_closed - w_gd|    = {dgd:.2e}")

    coef = wcf[1:] / sc.std_
    intercept = float(wcf[0] - np.sum(wcf[1:]*sc.mean_/sc.std_))

    print(f"\n{'feature':15s} {'true':>8s} {'estimated':>10s}")
    print(f"{'intercept':15s} {120.0:8.3f} {intercept:10.3f}")
    for name, c in zip(REG_FEATURES, coef):
        print(f"{name:15s} {TRUE_COEF[name]:8.3f} {c:10.3f}")

    r2 = r2_score(yte, Xte @ wcf)
    rmse = float(np.sqrt(mse(Xte, yte, wcf)))
    print(f"\ntest R^2 = {r2:.4f}   test RMSE = {rmse:.2f} ms")

    print("\nRidge path (fit on train, scored on validation):")
    lams = [0.0, 0.01, 0.1, 1.0, 10.0]
    norms, val_mse = [], []

    for lam in lams:
        w = fit_closed_form(Xtr, ytr, lam)
        norms.append(float(np.linalg.norm(w[1:])))
        val_mse.append(mse(Xva, yva, w))
        print(f"  lambda={lam:<6} ||w||={norms[-1]:8.3f}  val mse={val_mse[-1]:10.3f}")

    best = lams[int(np.argmin(val_mse))]
    print(f"best lambda on validation: {best}")

    REPORTS.mkdir(exist_ok=True)
    report = {
        "r2_test": r2,
        "rmse_test": rmse,
        "max_diff_lstsq_closed": dls,
        "max_diff_gd_closed": dgd,
        "intercept_raw": intercept,
        "coef_raw": {k: float(v) for k, v in zip(REG_FEATURES, coef)},
        "ridge_lambdas": lams,
        "ridge_norms": norms,
        "ridge_val_mse": val_mse,
        "best_lambda": best
    }
    (REPORTS / "linreg.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

import pandas as pd


def make_features(df: pd.DataFrame):
    v = df["value"]
    f = pd.DataFrame(index=df.index)
    f["value"] = v

    for lag in (1, 3, 6, 12):
        f[f"lag_{lag}"] = v.shift(lag)

    f["diff_1"] = v.diff(1)
    f["diff_12"] = v.diff(12)

    for w in (12, 36, 288):
        f[f"roll_mean_{w}"] = v.rolling(w).mean()
        f[f"roll_std_{w}"] = v.rolling(w).std()

    f["zscore_288"] = (v - f["roll_mean_288"]) / (f["roll_std_288"] + 1e-6)
    f["dev_from_mean_36"] = v - f["roll_mean_36"]
    f["hour"] = df.index.hour
    f["dayofweek"] = df.index.dayofweek

    valid = f.notna().all(axis=1).to_numpy()
    X = f.iloc[valid].astype("float64")
    y = df["label"].iloc[valid].astype(int)
    y.index = X.index

    return X, y

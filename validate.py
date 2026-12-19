import numpy as np
import pandas as pd

data = pd.read_csv("bahrain_2024_clean.csv")


def fit(train, cols):
    X = np.column_stack([np.ones(len(train))] + [train[c] for c in cols])
    coef, *_ = np.linalg.lstsq(X, train["lap_duration"].to_numpy(), rcond=None)
    return coef


def predict(coef, test, cols):
    X = np.column_stack([np.ones(len(test))] + [test[c] for c in cols])
    return X @ coef


def rmse(y, pred):
    return float(np.sqrt(np.mean((y - pred) ** 2)))


MODELS = {
    "baseline (average)": [],
    "fuel only": ["lap_number"],
    "fuel + tyre age": ["lap_number", "tyre_age"],
}

for compound, g in data.groupby("compound"):
    print("\n%s (%d laps)" % (compound, len(g)))
    for name, cols in MODELS.items():
        errors = []
        for driver in g["name_acronym"].unique():
            train = g[g["name_acronym"] != driver]
            test = g[g["name_acronym"] == driver]
            coef = fit(train, cols)
            pred = predict(coef, test, cols)
            errors.append(rmse(test["lap_duration"].to_numpy(), pred))
        print("  %-20s average RMSE: %.3f s" % (name, np.mean(errors)))

import pandas as pd

data = pd.read_csv("bahrain_2024_clean.csv")

for compound, group in data.groupby("compound"):
    print("\n", compound)
    print("  max tyre age:", group["tyre_age"].max())
    by_age = group.groupby(pd.cut(group["tyre_age"], [-1, 5, 10, 15, 20, 25, 30, 40]))
    print(by_age["lap_duration"].agg(["count", "mean"]).round(2))

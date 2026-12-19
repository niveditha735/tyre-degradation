import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("bahrain_2024_clean.csv")

results = {}
for compound, g in data.groupby("compound"):
    # lap_time = a + fuel * lap_number + wear * tyre_age
    X = np.column_stack([np.ones(len(g)), g["lap_number"], g["tyre_age"]])
    y = g["lap_duration"].to_numpy()
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ coef
    ss_res = ((y - pred) ** 2).sum()
    ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot
    results[compound] = coef
    print("\n%s (%d laps)" % (compound, len(g)))
    print("  fuel effect: %+.4f s per lap of race" % coef[1])
    print("  tyre wear:   %+.4f s per lap of tyre age" % coef[2])
    print("  R^2: %.3f" % r2)

# Plot data and fitted wear at an average race lap
for compound, g in data.groupby("compound"):
    plt.scatter(g["tyre_age"], g["lap_duration"], s=8, alpha=0.4, label=compound)
    a, fuel, wear = results[compound]
    ages = np.linspace(0, g["tyre_age"].max(), 50)
    plt.plot(ages, a + fuel * g["lap_number"].mean() + wear * ages, linewidth=2)
plt.xlabel("Tyre age (laps)")
plt.ylabel("Lap time (s)")
plt.legend()
plt.show()

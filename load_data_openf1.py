import requests
import pandas as pd
import matplotlib.pyplot as plt

BASE = "https://api.openf1.org/v1"


def get(endpoint, **params):
    r = requests.get(BASE + "/" + endpoint, params=params, timeout=60)
    r.raise_for_status()
    return pd.DataFrame(r.json())


sessions = get("sessions", year=2024, country_name="Bahrain", session_name="Race")
print(sessions[["session_key", "session_name", "country_name", "date_start"]])
key = int(sessions.iloc[0]["session_key"])

laps = get("laps", session_key=key)
stints = get("stints", session_key=key)
drivers = get("drivers", session_key=key)
print("Raw laps:", len(laps), "| stints:", len(stints))

# The last stint of a race has no in-lap, so mark which stint is each driver's last
stints["lap_end"] = stints["lap_end"].fillna(laps["lap_number"].max())
stints["tyre_age_at_start"] = stints["tyre_age_at_start"].fillna(0)
stints["is_last"] = stints["stint_number"] == stints.groupby("driver_number")["stint_number"].transform("max")

# Give every lap its tyre compound and tyre age
rows = []
for _, s in stints.iterrows():
    mask = ((laps["driver_number"] == s["driver_number"])
            & (laps["lap_number"] >= s["lap_start"])
            & (laps["lap_number"] <= s["lap_end"]))
    part = laps[mask].copy()
    part["compound"] = s["compound"]
    part["stint_number"] = s["stint_number"]
    part["tyre_age"] = s["tyre_age_at_start"] + (part["lap_number"] - s["lap_start"])
    part["is_in_lap"] = (part["lap_number"] == s["lap_end"]) & (not s["is_last"])
    rows.append(part)
data = pd.concat(rows)

# Clean: keep only normal racing laps
data = data.dropna(subset=["lap_duration"])
data = data[(data["is_pit_out_lap"] != True) & (~data["is_in_lap"])]
data = data[data["lap_number"] > 1]  # standing start
data = data[data["compound"].isin(["SOFT", "MEDIUM", "HARD"])]
cutoff = 1.07 * data["lap_duration"].median()  # drops safety car and slow laps
print("Dropping laps slower than %.1f s (107%% of the median)" % cutoff)
data = data[data["lap_duration"] <= cutoff]

data = data.merge(drivers[["driver_number", "name_acronym", "team_name"]],
                  on="driver_number", how="left")
data = data[["name_acronym", "team_name", "lap_number", "lap_duration",
             "compound", "tyre_age", "stint_number"]]
print("Clean laps:", len(data))

data.to_csv("bahrain_2024_clean.csv", index=False)
print(data.groupby("compound")["lap_duration"].agg(["count", "mean"]))

for compound, group in data.groupby("compound"):
    plt.scatter(group["tyre_age"], group["lap_duration"], s=8, label=compound)
plt.xlabel("Tyre age (laps)")
plt.ylabel("Lap time (s)")
plt.legend()
plt.show()
    

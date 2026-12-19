import requests
import pandas as pd

r = requests.get("https://api.openf1.org/v1/stints",
                 params={"session_key": 9472}, timeout=60)
stints = pd.DataFrame(r.json())
print(stints["compound"].value_counts(dropna=False))
print(stints[["driver_number", "stint_number", "compound",
              "lap_start", "lap_end", "tyre_age_at_start"]].head(30))

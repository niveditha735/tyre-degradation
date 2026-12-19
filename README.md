<h1 align="center">🏎️ F1 Tyre Degradation Model</h1>

<p align="center">
  How much slower does an F1 car get per lap of tyre age, once you separate it from the car getting lighter as fuel burns off?
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/NumPy-least%20squares-013243?logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/pandas-data%20cleaning-150458?logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/Data-OpenF1-e10600" alt="OpenF1">
  <img src="https://img.shields.io/badge/Race-Bahrain%202024-orange" alt="Race">
  <img src="https://img.shields.io/badge/Laps-1%2C024-brightgreen" alt="Laps">
</p>

---

## 📌 At a glance

| | |
|---|---|
| **Data** | 2024 Bahrain Grand Prix, 1,024 clean laps (HARD 731, SOFT 293) |
| **Model** | Per-compound linear regression, written with NumPy least squares |
| **Validation** | Leave-one-driver-out, compared with two baselines |
| **Main result** | Tyre age improves predictions for **HARD** (error 0.975 s → 0.800 s). For **SOFT** it adds almost nothing. |

> [!NOTE]
> This is a small, honest study of one race. The limitations section matters as much as the results.

---

## 🔄 How it works

```mermaid
flowchart LR
    A["🌐 OpenF1 API<br/>laps, stints, drivers"] --> B["🧹 Clean<br/>1,129 → 1,024 laps"]
    B --> C["📈 Fit model<br/>per compound"]
    C --> D["🧪 Validate<br/>leave one driver out"]
    D --> E["📝 Findings"]

    style A fill:#e10600,color:#fff,stroke:#8a0300
    style B fill:#ff8c00,color:#fff,stroke:#a35c00
    style C fill:#2e86de,color:#fff,stroke:#1b4f8a
    style D fill:#27ae60,color:#fff,stroke:#176b3a
    style E fill:#555,color:#fff,stroke:#222
```

---

## 🗂️ Data

- **Source:** [OpenF1](https://openf1.org) API (laps, stints and drivers endpoints), 2024 Bahrain Grand Prix race, session key 9472.
- **Why not FastF1?** I tried it first, but F1's timing archive started refusing unauthenticated requests (FastF1 issue #978), so the data would not load. OpenF1 needs no key for historical data.
- **Raw:** 1,129 laps, 63 stints. **Cleaned:** 1,024 laps. The race data has no MEDIUM stints.

<details>
<summary><b>🧹 Cleaning steps (click to expand)</b></summary>

- Remove pit in-laps and out-laps, and the standing-start lap 1.
- Remove laps with no lap time.
- Keep only SOFT, MEDIUM and HARD tyres.
- Remove laps slower than 107% of the median lap (103.7 s). OpenF1 has no track-status flag, so this is an approximation for safety-car and slow laps.
- Tyre age = laps already on the set at the stint start + laps run in the stint (some drivers started on used tyres).

</details>

---

## 🧮 Model

For each compound, ordinary least squares:

```
lap_time = a + fuel × lap_number + wear × tyre_age
```

| Term | Meaning |
|---|---|
| `wear` | Slowdown in seconds per lap of tyre age |
| `fuel` | Change in seconds per lap of race. Negative because the car gets lighter. It also absorbs anything else that improves with race lap, such as the track rubbering in, so it is not pure fuel effect. |

### Fitted coefficients (all laps, in-sample)

| Compound | Fuel (s per race lap) | Tyre wear (s per tyre lap) | R² |
|---|---|---|---|
| 🔘 HARD (731 laps) | -0.069 | +0.105 | 0.47 |
| 🔴 SOFT (293 laps) | -0.071 | +0.073 | 0.72 |

![Lap time vs tyre age with fitted lines](images/lap_time_vs_tyre_age.png)

---

## 🧪 Validation

Leave-one-driver-out: fit on 19 drivers, predict the 20th driver's laps, repeat for every driver, and average the RMSE (typical error in seconds, lower is better).

| Compound | Baseline (average) | Fuel only | Fuel + tyre age |
|---|---|---|---|
| 🔘 HARD | 1.077 s | 0.975 s | **0.800 s** ✅ |
| 🔴 SOFT | 1.395 s | 0.770 s | 0.761 s ➖ |

![Validation error by model](images/validation_rmse.png)

---

## 💡 Findings

> [!TIP]
> **HARD:** adding tyre age cuts the error on unseen drivers from 0.975 s to 0.800 s (about 18%). Tyre age carries real information.

- **SOFT:** fuel alone does nearly all the work. Tyre age improves the error by only 0.009 s, so this model does not show that it learned SOFT wear.
- **The two effects hide each other.** Raw average lap time by tyre-age band looks almost flat for SOFT, because wear (about +0.07 s per lap) and the lightening car (about -0.07 s per lap) roughly cancel. Including lap number in the model separates them.
- **The fuel estimate agrees across compounds** (-0.069 and -0.071), a sign that it is picking up something real.

---

## ⚠️ Limitations

> [!WARNING]
> Do not read these numbers as general facts about F1 tyres. They describe one race.

- One race, one track, one season. Nothing here generalises to other circuits.
- No driver, team or traffic terms. Errors of 0.76 to 0.80 s are large compared with a wear effect of about 0.1 s per lap, so the model is good for trends, not for predicting individual laps.
- Tyre age and lap number are strongly correlated, especially for stints that start at lap 1, so the two coefficients are hard to separate. The SOFT data only reaches 20 laps of tyre age.
- I do not claim HARD wears faster than SOFT. The fit shows 0.105 against 0.073, the opposite of what I would expect, and the SOFT estimate is not supported by validation.
- The 107% filter is a crude stand-in for track status. Some slow laps may remain and some valid laps may be dropped.
- Linear wear only. Real tyres often degrade slowly and then fall off a cliff.
- R² is measured on the same laps the model was fitted to. Use the validation table to judge performance.

---

## 📁 Files

| File | Purpose |
|---|---|
| `load_data_openf1.py` | Downloads laps, stints and drivers from OpenF1, cleans them, saves the CSV and draws a chart |
| `bahrain_2024_clean.csv` | The cleaned dataset (1,024 laps) |
| `chart_check.py` | Prints mean lap time by tyre-age band for each compound |
| `model.py` | Fits the per-compound model and prints the coefficients |
| `validate.py` | Leave-one-driver-out comparison against the baselines |
| `make_charts.py` | Creates the two images in `images/` |

## ▶️ How to run

Needs Python 3 with `requests`, `pandas`, `numpy` and `matplotlib`.

```bash
pip install requests pandas numpy matplotlib
python load_data_openf1.py
python chart_check.py
python model.py
python validate.py
python make_charts.py
```

The first script needs an internet connection. The CSV is included, so you can skip it and run the rest.

---

## 🛣️ Next

- [ ] Add driver or team pace so the model is not blind to who is driving
- [ ] Use OpenF1 race-control messages for exact safety-car laps instead of the 107% filter
- [ ] Add more races and tracks, and test whether the coefficients carry over
- [ ] Try a non-linear wear curve
- [ ] Use the fitted numbers in a pit-stop strategy simulator

## 🙏 Data credit

Race data from [OpenF1](https://openf1.org). Check their terms before reusing the data.

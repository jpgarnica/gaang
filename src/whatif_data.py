# src/whatif_data.py
# Dashboard What-If data: three outside factors, each cleaned to one row per year.
# Run after python -m src.series:  python -m src.whatif_data
#   1. DART ridership       Federal Transit Administration, National Transit Database (NTD)
#   2. Dallas home prices   FRED series ATNHPIUS19124Q (Dallas-Plano-Irving house price index)
#   3. Dallas County poverty FRED series PPAATX48113A156NCEN (Census poverty estimates)
# None of the three needs an API key.
import json                              # read/write the raw DART cache
from pathlib import Path                 # Path lets us check whether a cache file exists
import pandas as pd                      # bring in pandas, nicknamed pd
import requests                          # downloads from the web
import statsmodels.formula.api as smf    # OLS regression written as a formula string

data_dir = Path("data")                  # raw downloads live here (gitignored)
dart_raw = data_dir / "dart_raw.json"
hpi_raw = data_dir / "hpi_raw.csv"
poverty_raw = data_dir / "poverty_raw.csv"

ntd_url = "https://data.transportation.gov/resource/8bui-9xvu.json"   # NTD monthly ridership
fred_csv = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="      # + series id


# --- Step 1: download each source once, then read the saved copy on every rerun ---
def fetch_dart() -> list[dict]:
    if dart_raw.exists():
        print("using cache", dart_raw)
        return json.loads(dart_raw.read_text())
    r = requests.get(ntd_url, params={                        # SoQL: let the server add up the months
        "$select": "date_extract_y(date) AS year, sum(upt) AS riders",   # upt = unlinked passenger trips
        "$where": "ntd_id = '60056'",                         # 60056 = Dallas Area Rapid Transit
        "$group": "year",                                     # one total per year, all bus + rail modes
        "$order": "year",
    }, timeout=60)
    r.raise_for_status()                                      # fail loudly if the server says no
    rows = r.json()                                           # list of {"year": "2002", "riders": "69550729"}
    dart_raw.write_text(json.dumps(rows))
    return rows


def fetch_fred(series_id: str, dest: Path) -> pd.DataFrame:
    if not dest.exists():                                     # download only if we have no copy yet
        r = requests.get(fred_csv + series_id, timeout=60)
        r.raise_for_status()
        dest.write_bytes(r.content)
    else:
        print("using cache", dest)
    df = pd.read_csv(dest)                                    # columns: observation_date, <series_id>
    df["year"] = df.observation_date.str[:4].astype(int)      # "1975-10-01" -> 1975
    df["value"] = pd.to_numeric(df[series_id], errors="coerce")   # FRED writes missing as "."
    return df[["year", "value"]]


# --- Step 2: clean each source to one row per year ---
dart = pd.DataFrame(fetch_dart())
dart["year"] = dart.year.astype(int)                          # "2002" -> 2002
dart["dart_riders_m"] = (dart.riders.astype(float) / 1_000_000).round(2)   # 69550729 -> 69.55 million
dart = dart[dart.year <= 2025][["year", "dart_riders_m"]]     # 2026 is still in progress: leave it out

hpi = fetch_fred("ATNHPIUS19124Q", hpi_raw)                   # quarterly index values
quarters = hpi.groupby("year").value.count()                  # how many quarters each year has
full_years = quarters[quarters == 4].index                    # only years with all 4 quarters
hpi = hpi[hpi.year.isin(full_years)]                          # drop part-years (1975, 2026)
hpi = hpi.groupby("year", as_index=False).value.mean()        # 4 quarters -> 1 yearly average
hpi = hpi.rename(columns={"value": "home_price_index"})
hpi["home_price_index"] = hpi.home_price_index.round(1)

poverty = fetch_fred("PPAATX48113A156NCEN", poverty_raw)      # already one value per year
poverty = poverty.rename(columns={"value": "poverty_pct"})

# --- Step 3: line the factors up beside the Dallas series, one row per year ---
series = pd.read_csv("reports/dallas_series.csv")             # year, reported, cleared, clearance
series["clearance_pct"] = (series.clearance * 100).round(1)   # 0.94 -> 94.0
factors = series[["year", "reported", "clearance_pct"]]
for f in (dart, hpi, poverty):                                # attach each factor by year
    factors = factors.merge(f, on="year", how="left")         # left: keep every series year; NaN if missing
factors.to_csv("reports/whatif_factors.csv", index=False)     # the What-If page reads this
print(f"reports/whatif_factors.csv: {len(factors)} rows")

# --- Step 4: one simple line per factor and outcome, for the What-If slider ---
# 2025 is a partial FBI year (its murder count is still being reported), so it stays out of every fit
labels = {"dart_riders_m": "DART riders (millions)",
          "home_price_index": "Home price index",
          "poverty_pct": "Poverty rate (%)"}
outcomes = {"reported": "Murders reported", "clearance_pct": "Clearance (%)"}
fits = []                                                     # one dict per factor/outcome pair
for factor, factor_label in labels.items():
    for outcome, outcome_label in outcomes.items():
        rows = factors[factors.year < 2025].dropna(subset=[factor, outcome])   # years with both numbers
        m = smf.ols(f"{outcome} ~ {factor}", data=rows).fit()  # outcome = intercept + slope * factor
        r = rows[factor].corr(rows[outcome])                   # correlation, -1 to +1
        no_covid = rows[~rows.year.isin([2020, 2021])]         # robustness: drop the two pandemic years
        r_no_covid = no_covid[factor].corr(no_covid[outcome])  # does the pattern survive without them?
        fits.append({
            "factor": factor, "factor_label": factor_label,
            "outcome": outcome, "outcome_label": outcome_label,
            "intercept": m.params["Intercept"], "slope": m.params[factor],
            "r": round(r, 3), "p": round(m.pvalues[factor], 4), "r2": round(m.rsquared, 3),
            "r_without_2020_2021": round(r_no_covid, 3),
            "n": len(rows), "first_year": int(rows.year.min()), "last_year": int(rows.year.max()),
            "factor_min": rows[factor].min(), "factor_max": rows[factor].max(),
        })
fits = pd.DataFrame(fits)
fits.to_csv("reports/whatif_fits.csv", index=False)           # slope, intercept, r, p, n per pair
print(fits[["factor", "outcome", "slope", "r", "p", "r2", "r_without_2020_2021", "n"]].to_string(index=False))

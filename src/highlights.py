# src/highlights.py
# Week 14 addition: numbers the dashboard shows that week 9 did not produce.
# The app computes nothing itself, so this script computes them and saves them to reports/.
# Run after python -m src.series:  python -m src.highlights
import pandas as pd   # bring in pandas, nicknamed pd

s = pd.read_csv("reports/dallas_series.csv")   # year, reported, cleared, clearance
s["cleared"] = s.cleared.astype(int)           # the FBI file stores counts as 109.0; make them 109

# --- File 1: murders per year, split into cleared and not cleared ---
counts = s[["year", "reported", "cleared"]].copy()            # copy, so s is never changed
counts["not_cleared"] = counts.reported - counts.cleared      # reported = cleared + not cleared
counts.to_csv("reports/murders_by_year.csv", index=False)     # the Murders tab reads this
print(f"reports/murders_by_year.csv: {len(counts)} rows")     # expect 61

# --- File 2: the 5 highest and 5 lowest clearance years ---
# 2025 is a partial year that is still being reported, so it is left out of the ranking
full_years = s[s.year < 2025].copy()                          # 1965-2024, complete years only
full_years["clearance_pct"] = (full_years.clearance * 100).round(1)   # 0.9396 -> 94.0
highest = full_years.nlargest(5, "clearance_pct")             # the 5 biggest clearance rates
highest["rank_type"] = "highest"                              # tag each row with its list
lowest = full_years.nsmallest(5, "clearance_pct")             # the 5 smallest clearance rates
lowest["rank_type"] = "lowest"
extremes = pd.concat([highest, lowest])                       # stack the two lists into one table
extremes = extremes[["rank_type", "year", "reported", "cleared", "clearance_pct"]]   # columns to keep
extremes.to_csv("reports/clearance_extremes.csv", index=False)   # the Series tab reads this
print(extremes.to_string(index=False))                        # show both lists

# --- File 3: headline numbers for the Overview page, plus two checks the Recommendations cite ---
latest = full_years[full_years.year == full_years.year.max()].iloc[0]   # 2024, the last complete year
peak = full_years.loc[full_years.reported.idxmax()]           # the year with the most murders
full_years["next_reported"] = full_years.reported.shift(-1)   # next year's murders, on this year's row
headline = pd.DataFrame([                                     # one row per number: key, value
    {"key": "latest_year", "value": int(latest.year)},
    {"key": "latest_clearance_pct", "value": latest.clearance_pct},
    {"key": "latest_reported", "value": int(latest.reported)},
    {"key": "not_cleared_total", "value": int((full_years.reported - full_years.cleared).sum())},
    {"key": "first_year", "value": int(full_years.year.min())},
    {"key": "peak_year", "value": int(peak.year)},
    {"key": "peak_reported", "value": int(peak.reported)},
    # do busy years clear fewer cases? correlation of murders with same-year clearance
    {"key": "r_reported_vs_clearance", "value": round(full_years.reported.corr(full_years.clearance), 3)},
    # does higher clearance go with fewer murders the next year? (a deterrence check)
    {"key": "r_clearance_vs_next_reported",
     "value": round(full_years.clearance.corr(full_years.next_reported), 3)},
])
headline.to_csv("reports/headline_numbers.csv", index=False)  # the Overview page reads this
print(headline.to_string(index=False))

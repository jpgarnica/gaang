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

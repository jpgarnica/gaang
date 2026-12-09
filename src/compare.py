# src/compare.py
# One table of yearly murders and clearance from three sources, so the Series page can compare them.
#   FBI (via MAP)            1965-2025  cleared = arrest OR exceptional means, counted by the FBI
#   City feed                2014-2025  cleared = status "Clear by Arrest" or "Clear by Exceptional Arrest"
#   City feed (arrest only)  2014-2025  cleared = status "Clear by Arrest"
#   Washington Post          2007-2017  cleared = disposition "Closed by arrest" (arrest only)
# Run after python -m src.series, python -m src.get_data and python -m src.fetch_city:
#   python -m src.compare
import sqlite3        # the city feed lives in data/case.db
import pandas as pd   # bring in pandas, nicknamed pd

rows = []   # one DataFrame per source, stacked at the end

# --- Source 1: FBI, straight from the week 9 series ---
fbi = pd.read_csv("reports/dallas_series.csv")
fbi = fbi.assign(source="FBI", cleared=fbi.cleared.astype(int), partial=fbi.year == 2025)
rows.append(fbi[["year", "source", "reported", "cleared", "partial"]])

# --- Sources 2 and 3: the city feed, by service year, using each case's current status ---
con = sqlite3.connect("data/case.db")
city = pd.read_sql("SELECT servyr AS year, status FROM incidents WHERE servyr BETWEEN 2014 AND 2025", con)
statuses = pd.read_sql("SELECT status, COUNT(*) AS n FROM incidents GROUP BY status", con)
con.close()
print("city feed statuses:")
print(statuses.to_string(index=False))
city["year"] = city.year.astype(int)
city["any_clear"] = city.status.isin(["Clear by Arrest", "Clear by Exceptional Arrest"])   # FBI-style
city["arrest"] = city.status == "Clear by Arrest"                                         # arrest only
# "Closed/Cleared" is not counted: the feed does not say whether it meets either definition
by_year = city.groupby("year").agg(reported=("status", "size"), any_clear=("any_clear", "sum"),
                                   arrest=("arrest", "sum")).reset_index()
by_year["partial"] = by_year.year == 2014                  # the feed starts June 1, 2014
rows.append(by_year.assign(source="City feed", cleared=by_year.any_clear)
            [["year", "source", "reported", "cleared", "partial"]])
rows.append(by_year.assign(source="City feed (arrest only)", cleared=by_year.arrest)
            [["year", "source", "reported", "cleared", "partial"]])

# --- Source 4: the Washington Post's case file ---
w = pd.read_csv("data/wapo_dallas.csv")
w["year"] = w.reported_date.astype(str).str[:4].astype(int)   # 20070103 -> 2007
w["arrest"] = w.disposition == "Closed by arrest"
post = w.groupby("year").agg(reported=("uid", "count"), cleared=("arrest", "sum")).reset_index()
post = post.assign(source="Washington Post", partial=post.year == 2017)   # 2017 has only 45 cases
rows.append(post[["year", "source", "reported", "cleared", "partial"]])

# --- Stack, derive the rate and the not-cleared count, save ---
compare = pd.concat(rows, ignore_index=True)
compare["cleared"] = compare.cleared.astype(int)
compare["not_cleared"] = compare.reported - compare.cleared
compare["clearance_pct"] = (100 * compare.cleared / compare.reported).round(1)
compare.to_csv("reports/series_compare.csv", index=False)   # the Series page reads this
print(f"reports/series_compare.csv: {len(compare)} rows")
overlap = compare.pivot(index="year", columns="source", values="clearance_pct").loc[2014:2025]
print(overlap.to_string())

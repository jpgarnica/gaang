# src/curfew_data.py
# Data for the curfew What-If: city-feed murders counted by year, night of the week and hour.
# Run after python -m src.fetch_city:  python -m src.curfew_data
import sqlite3        # the city feed lives in data/case.db
import pandas as pd   # bring in pandas, nicknamed pd

con = sqlite3.connect("data/case.db")
# full years only: the feed starts June 1, 2014, and 2026 is still in progress
m = pd.read_sql("SELECT servyr AS year, day1, time1 FROM incidents WHERE servyr BETWEEN 2015 AND 2025", con)
con.close()

m["year"] = m.year.astype(int)

# "00:00" exactly is almost always an unknown time: 62 rows sit at 00:00 while the other minutes of
# that hour average about one each. Counting them as midnight would inflate a curfew's numbers.
unknown = int((m.time1 == "00:00").sum())
m = m[m.time1 != "00:00"].copy()
pd.DataFrame([{"key": "unknown_time_rows", "value": unknown}]).to_csv("reports/curfew_notes.csv", index=False)
print(f"left out {unknown} murders recorded at exactly 00:00 (unknown time)")

m["hour"] = m.time1.str[:2].astype(int)                  # "23:37" -> 23 (when the offense began)

# A curfew runs overnight, so a 2 am killing belongs to the night before:
# Saturday 2 am counts as "Friday night". Hours before noon move back one day.
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
previous = {d: days[i - 1] for i, d in enumerate(days)}   # Mon -> Sun, Tue -> Mon, ...
m["night"] = m.day1
m.loc[m.hour < 12, "night"] = m.loc[m.hour < 12, "day1"].map(previous)

counts = m.groupby(["year", "night", "hour"]).size().reset_index(name="murders")   # one row per combination
counts.to_csv("reports/murders_by_hour.csv", index=False)  # the What-If page reads this
print(f"reports/murders_by_hour.csv: {counts.murders.sum()} murders, {m.year.nunique()} years (2015-2025)")
print(m.groupby("hour").size().to_string())

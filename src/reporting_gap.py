# src/reporting_gap.py
# Finals deliverable: the Reporting-Gap Audit (wk16 supplement, section 3).
# Year-by-year FBI count vs the city's public feed, the suspicious-year register,
# and the city-feed numbers the dashboard quotes (top beats, residence share).
# Run after python -m src.series and python -m src.fetch_city:  python -m src.reporting_gap
import sqlite3        # the city feed lives in data/case.db
import pandas as pd   # bring in pandas, nicknamed pd

series = pd.read_csv("reports/dallas_series.csv")   # FBI: year, reported, cleared, clearance
con = sqlite3.connect("data/case.db")               # built by fetch_city.py

# --- Step 1: quarantine check: service years outside the feed's real range (June 2014 on) ---
years = pd.read_sql("SELECT servyr, COUNT(*) AS n FROM incidents GROUP BY servyr", con)
quarantined = int(years[~years.servyr.between(2014, 2026)].n.sum())   # garbage years like 1011, 1429
print(f"rows quarantined (service year outside 2014-2026): {quarantined}")

# --- Step 2: the year-by-year comparison, for years both sources cover ---
city = years[years.servyr.between(2014, 2026)].rename(columns={"servyr": "year", "n": "city_feed"})
gap = series[["year", "reported"]].rename(columns={"reported": "fbi_reported"})
gap = gap.merge(city, on="year", how="inner")       # 2014-2025: years in both sources
gap["city_pct_of_fbi"] = (100 * gap.city_feed / gap.fbi_reported).round(1)
gap["missing_from_feed"] = gap.fbi_reported - gap.city_feed
gap.to_csv("reports/reporting_gap.csv", index=False)   # the Data Gaps page charts this
print(gap.to_string(index=False))

# full years only for the headline share: 2014 starts June 1 and 2025 is partial in the FBI series
full = gap[gap.year.between(2015, 2024)]

# --- Step 3: the city-feed facts the dashboard quotes ---
top_beats = pd.read_sql("""SELECT beat, COUNT(*) AS murders FROM incidents
                           WHERE beat IS NOT NULL GROUP BY beat ORDER BY murders DESC LIMIT 5""", con)
residence = pd.read_sql("""SELECT ROUND(100.0 * SUM(premise LIKE '%RESIDENCE%') / COUNT(*), 1) AS pct
                           FROM incidents""", con).pct[0]
total_rows = pd.read_sql("SELECT COUNT(*) AS n FROM incidents", con).n[0]
multi_rows = pd.read_sql("""SELECT COUNT(*) AS n FROM incidents
                            WHERE offincident = 'CAPITAL MURDER OF MULTIPLE PERSONS'""", con).n[0]
fetched = pd.read_sql("SELECT MAX(date1) AS d FROM incidents", con).d[0][:10]   # newest incident in the pull
con.close()

summary = pd.DataFrame([                            # key, value: the numbers other pages read
    {"key": "city_rows", "value": int(total_rows)},
    {"key": "quarantined_rows", "value": quarantined},
    {"key": "min_pct", "value": gap.city_pct_of_fbi.min()},
    {"key": "max_pct", "value": gap.city_pct_of_fbi.max()},
    {"key": "full_years_pct", "value": round(100 * full.city_feed.sum() / full.fbi_reported.sum(), 1)},
    {"key": "full_years_missing", "value": int(full.missing_from_feed.sum())},   # murders missing, 2015-2024
    {"key": "residence_pct", "value": residence},
])
summary.to_csv("reports/reporting_gap_summary.csv", index=False)
top_beats.to_csv("reports/top_beats.csv", index=False)

# --- Step 4: the suspicious-year register, from the FBI series ---
s = series.set_index("year")
pct = (s.clearance * 100).round(1)                  # clearance in percent, by year
compare = pd.read_csv("reports/series_compare.csv")   # from compare.py: the city feed's own clearance rate
city_pct = compare[compare.source == "City feed"].set_index("year").clearance_pct
register = [   # year, what is suspicious, the evidence (computed), status
    (2017, "Clearance jumps in one year", f"{pct[2016]}% in 2016 → {pct[2017]}% in 2017",
     f"Unexplained. The FBI counts a solved case in the year it is solved, so this could be a reporting "
     f"change or many older cases closed in 2017. The city's data shows {city_pct[2016]}%, "
     f"{city_pct[2017]}% and {city_pct[2018]}% for 2016–2018, but starts in 2014 and can't show older cases."),
    (2018, "Clearance falls the next year", f"{pct[2017]}% in 2017 → {pct[2018]}% in 2018",
     f"Goes with 2017: the biggest one-year change in 60 years. The city's data shows "
     f"{city_pct[2018]}% for 2018, no matching drop."),
    (2007, "Start of a long decline", f"{pct[2006]}% in 2006 → {pct[2007]}% in 2007",
     "Unexplained. The start of a slide that lasted until 2011; we didn't test why."),
    (1974, "Drops for one year, then recovers", f"{pct[1973]}% → {pct[1974]}% → {pct[1975]}% (1973–75)",
     "Unexplained. Too early for any of our other sources to check."),
    (2025, "Partial year", f"{int(s.reported[2025])} murders reported so far",
     "Expected. Still being reported, so we leave it out of rankings and trend lines."),
    (2024, "FBI and Dallas police disagree", f"{pct[2024]}% in FBI records; Dallas police say 79%",
     f"Unexplained. The department found errors in its 2020 reporting ([CBS Texas](https://www.cbsnews.com/texas/news/crime-without-punishment-dallas-forth-worth-homicide-clearance-rate/)); "
     f"2024 may have the same problem. Its 79% is from [FOX 4](https://www.fox4news.com/news/dallas-police-2024-homicide-cases)."),
]

# --- Step 5: write the audit as markdown ---
lines = ["# Reporting-Gap Audit", "",
         "Three sources count Dallas homicides differently. This audit compares what Dallas reported to the "
         "FBI with what the city's own public incident feed shows, year by year, and lists the years in the FBI "
         "numbers that need explaining.", "",
         "Sources: FBI UCR via Murder Accountability Project (`reports/dallas_series.csv`); City of Dallas "
         f"Open Data, Police Incidents (`qv6i-rri7`), {int(total_rows):,} murder rows, newest incident "
         f"{fetched}. Murder filter: `offincident like '%MURDER%' OR offincident = 'HOMICIDE'`.", "",
         "## FBI count vs the city's public feed", "",
         "| Year | FBI reported | City feed | City as % of FBI | Missing from feed |",
         "|---|---|---|---|---|"]
for row in gap.itertuples():
    note = " (feed starts June 1)" if row.year == 2014 else (" (FBI partial)" if row.year == 2025 else "")
    lines.append(f"| {row.year}{note} | {row.fbi_reported} | {row.city_feed} | {row.city_pct_of_fbi}% | "
                 f"{row.missing_from_feed} |")
lines += ["", f"Over the full years 2015–2024, the feed holds **{summary.value[4]}%** of the murders "
          f"reported to the FBI (range {gap.city_pct_of_fbi.min()}–{gap.city_pct_of_fbi.max()}% across "
          f"2014–2025). Rows removed for an impossible year: {quarantined}.", "",
          "**Possible reasons.** (1) The city filters the data for privacy before publishing it. Its "
          "description of the dataset lists offenses where a victim or suspect is under 17 among the "
          "exclusions ([Dallas OpenData, Police Incidents](https://www.dallasopendata.com/Public-Safety/Police-Incidents/qv6i-rri7)). It doesn't mention murders specifically, "
          "but this likely removes some. (2) Some killings are first "
          "logged as another crime, like an assault, and updated to murder after the public copy is made. "
          "(3) One row can cover several victims. (4) The feed is a public copy, not the police's official "
          "record; the city points to its DPD Crime Analytics Dashboard for official numbers.",
          "",
          f"**What we could check:** reason 3, partly. The feed has {multi_rows} rows for killings with "
          "several victims. Even at three victims each, that adds at most "
          f"{2 * multi_rows} uncounted victims, against {int(gap.missing_from_feed.sum()):,} murders missing "
          "from the feed in 2014–2025, so it can't explain the gap. **What we couldn't check:** "
          "how many murders each of reasons 1, 2 and 4 removes, which needs the city's internal records. "
          "The public data has no ages, so we can't check reason 1 directly. We did not scale up or adjust "
          "the feed's numbers to match.", "",
          "## Years in the FBI numbers that need explaining", "",
          "| Year | What happened | The numbers | What we think |", "|---|---|---|---|"]
for year, flag, evidence, status in register:
    lines.append(f"| {year} | {flag} | {evidence} | {status} |")
with open("reports/reporting_gap.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("wrote reports/reporting_gap.md")

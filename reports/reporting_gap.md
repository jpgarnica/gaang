# Reporting-Gap Audit

Three sources count Dallas homicides differently. This audit compares what Dallas reported to the FBI with what the city's own public incident feed shows, year by year, and lists the years in the FBI numbers that need explaining.

Sources: FBI UCR via Murder Accountability Project (`reports/dallas_series.csv`); City of Dallas Open Data, Police Incidents (`qv6i-rri7`), 1,167 murder rows, newest incident 2026-11-15. Murder filter: `offincident like '%MURDER%' OR offincident = 'HOMICIDE'`.

## FBI count vs the city's public feed

| Year | FBI reported | City feed | City as % of FBI | Missing from feed |
|---|---|---|---|---|
| 2014 (feed starts June 1) | 116 | 44 | 37.9% | 72 |
| 2015 | 136 | 70 | 51.5% | 66 |
| 2016 | 171 | 122 | 71.3% | 49 |
| 2017 | 167 | 119 | 71.3% | 48 |
| 2018 | 153 | 74 | 48.4% | 79 |
| 2019 | 201 | 86 | 42.8% | 115 |
| 2020 | 247 | 102 | 41.3% | 145 |
| 2021 | 206 | 92 | 44.7% | 114 |
| 2022 | 206 | 111 | 53.9% | 95 |
| 2023 | 242 | 115 | 47.5% | 127 |
| 2024 | 180 | 93 | 51.7% | 87 |
| 2025 (FBI partial) | 139 | 85 | 61.2% | 54 |

Over the full years 2015–2024, the feed holds **51.5%** of the murders reported to the FBI (range 37.9–71.3% across 2014–2025). Rows removed for an impossible year: 0.

**Possible reasons.** (1) The city filters the data for privacy before publishing it. Its description of the dataset lists offenses where a victim or suspect is under 17 among the exclusions ([Dallas OpenData, Police Incidents](https://www.dallasopendata.com/Public-Safety/Police-Incidents/qv6i-rri7)). It doesn't mention murders specifically, but this likely removes some. (2) Some killings are first logged as another crime, like an assault, and updated to murder after the public copy is made. (3) One row can cover several victims. (4) The feed is a public copy, not the police's official record; the city points to its DPD Crime Analytics Dashboard for official numbers.

**What we could check:** reason 3, partly. The feed has 54 rows for killings with several victims. Even at three victims each, that adds at most 108 uncounted victims, against 1,051 murders missing from the feed in 2014–2025, so it can't explain the gap. **What we couldn't check:** how many murders each of reasons 1, 2 and 4 removes, which needs the city's internal records. The public data has no ages, so we can't check reason 1 directly. We did not scale up or adjust the feed's numbers to match.

## Years in the FBI numbers that need explaining

| Year | What happened | The numbers | What we think |
|---|---|---|---|
| 2017 | Clearance jumps in one year | 49.7% in 2016 → 79.6% in 2017 | Unexplained. The FBI counts a solved case in the year it is solved, so this could be a reporting change or many older cases closed in 2017. The city's data shows 50.0%, 55.5% and 50.0% for 2016–2018, but starts in 2014 and can't show older cases. |
| 2018 | Clearance falls the next year | 79.6% in 2017 → 39.9% in 2018 | Goes with 2017: the biggest one-year change in 60 years. The city's data shows 50.0% for 2018, no matching drop. |
| 2007 | Start of a long decline | 80.7% in 2006 → 58.0% in 2007 | Unexplained. The start of a slide that lasted until 2011; we didn't test why. |
| 1974 | Drops for one year, then recovers | 90.4% → 68.9% → 89.0% (1973–75) | Unexplained. Too early for any of our other sources to check. |
| 2025 | Partial year | 139 murders reported so far | Expected. Still being reported, so we leave it out of rankings and trend lines. |
| 2024 | FBI and Dallas police disagree | 46.1% in FBI records; Dallas police say 79% | Unexplained. The department found errors in its 2020 reporting ([CBS Texas](https://www.cbsnews.com/texas/news/crime-without-punishment-dallas-forth-worth-homicide-clearance-rate/)); 2024 may have the same problem. Its 79% is from [FOX 4](https://www.fox4news.com/news/dallas-police-2024-homicide-cases). |

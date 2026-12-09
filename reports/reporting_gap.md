# Reporting-Gap Audit

Three sources count Dallas homicides differently. This audit compares what Dallas reported to the FBI with what the city's own public incident feed shows, year by year, and keeps a register of years in the FBI series that need explaining.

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

Over the full years 2015–2024, the feed holds **51.5%** of the murders reported to the FBI (range 37.9–71.3% across 2014–2025). Rows quarantined for an impossible service year: 0.

**Candidate explanations.** (1) Privacy filtering before publication. (2) Homicides first coded as another offense (aggravated assault, death investigation) and reclassified after the public export. (3) One incident row covering several victims. (4) The feed is a research copy, not the system of record; the portal names the DPD Crime Analytics Dashboard as authoritative.

**What we could test:** explanation 3 in part. The feed has 54 `CAPITAL MURDER OF MULTIPLE PERSONS` rows; even at three victims each, that adds at most 108 uncounted victims against 1,051 murders missing from the feed in 2014–2025, so it cannot close the gap. **What we could not test:** explanations 1, 2 and 4, which need the city's internal records. We did not scale or adjust the feed to match.

## Suspicious-year register (FBI series)

| Year | Flag | Evidence | Status |
|---|---|---|---|
| 2017 | Clearance jumps in one year | 49.7% in 2016 → 79.6% in 2017 | Likely a reporting change. The city feed's own status field shows 50.0%, 55.5% and 50.0% for 2016–2018: no spike. |
| 2018 | Clearance falls the next year | 79.6% in 2017 → 39.9% in 2018 | Read with 2017. The biggest one-year move in the series; the city feed shows 50.0% for 2018, no matching drop. |
| 2007 | Start of a multi-year slide | 80.7% in 2006 → 58.0% in 2007 | Open. Coincides with the 2007–2011 decline; not tested. |
| 1974 | One-year dip and rebound | 90.4% → 68.9% → 89.0% (1973–75) | Open. Too early for any source we have to check. |
| 2025 | Partial year | 139 murders reported so far | Expected. Still being reported; excluded from rankings and fits. |

### Gaps we found in the public data

| Gap | Evidence | What it means |
|---|---|---|
| The city's public feed is missing about half of all murders | 38–71% of the FBI count each year, 2014–2025 (2020: 102 in the feed vs 247 reported to the FBI) | Public counts by neighborhood are too low. The feed is a filtered public copy, not the police's official record. The city says it leaves out any offense where a victim or suspect is under 17, so those murders are missing by design ([Dallas Police public data](https://www3.dallascityhall.com/publicdata/index.html)). |
| Case status in the city feed is a snapshot | The `status` field shows each case as it stood on the day we downloaded it, not the date it was solved. 15 rows say only "Closed/Cleared", which doesn't say how | City clearance rates for recent years will rise as more cases are solved. We count the 15 unclear rows as not cleared |
| No victim details in the Post's Dallas file | Age, sex and race read "Unknown" on all 1,567 rows | Our models had only time and place to learn from |
| Two definitions of "cleared" | The FBI counts arrests plus "exceptional" clearances; the Post counts arrests only (78 Dallas cases were closed without an arrest) | Clearance rates from different sources can't be compared directly |
| A suspicious swing in the FBI series | 80% clearance in 2017, then 40% in 2018; the city's own feed shows 50.0%, 55.5%, 50.0% for 2016–2018 | The FBI credits a solved case to the year it was solved, not the year of the killing. The jump could be a reporting change or a burst of older cases closed in 2017; the public data can't tell which. Either way, it throws off any trend that includes those years |
| Incomplete years | 2025 FBI counts are still being reported; the Post's 2017 has only 45 cases | Incomplete years are marked on the chart and left out of rankings and trend lines |
| No public detective staffing table | We found no yearly count of DPD homicide detectives | We can't test whether detectives with fewer cases solve more of them |
| The city's crime category starts late | The standard crime-category column (`nibrs_crime_category`) is filled in only from 2017 on | We find murders by the offense description instead, which covers every year |

### Problems we solved, and how we cleaned the data

| Problem | How we fixed it | Library | Script |
|---|---|---|---|
| "Dallas" matches four agencies (TX, GA, NC, OR) in the FBI archive | Filtered on the FBI agency code `TXDPD00` instead of the name | pandas | `series.py` |
| The documented column names were wrong (real names: `YEAR`, `MRD`, `CLR`) | Printed the columns before writing any analysis | pandas | `series.py` |
| The Post's file isn't UTF-8 and crashed on load | Read it with `encoding="latin-1"` | pandas | `get_data.py` |
| Victim names in the Post's file | Dropped both name columns on load; no names in any output | pandas | `get_data.py` |
| The city API returns at most 5,000 rows per request | Paged with `$limit`/`$offset` and a stable `$order` | requests | `fetch_city.py` |
| Calling the API repeatedly is slow and rate-limited | Saved the raw JSON once and reused it on every rerun | json, pathlib | `fetch_city.py` |
| Locations came as a nested dict that SQL can't store | Flattened it into `lat` and `lon` columns | pandas | `fetch_city.py` |
| The service year was stored as text | Converted it to a number before grouping | pandas | `fetch_city.py` |
| The city data needed fast, repeatable queries | Stored it in a local SQLite database, `case.db` | sqlite3 | `fetch_city.py` |
| API tokens must never be committed | Read from a gitignored `.env` file | python-dotenv | `fetch_city.py` |
| FRED marks missing values with "." | Converted with `errors="coerce"` so "." becomes blank | pandas | `factor.py`, `whatif_data.py` |
| Home prices are quarterly and DART ridership is monthly | Averaged quarters and summed months into one row per year; dropped part-years | pandas | `whatif_data.py` |
| A year missing from the trend chart could be silently bridged | Reindexed to every year so a gap would show as a break | pandas, matplotlib | `charts.py` |

### The libraries

| Library | What we used it for |
|---|---|
| **pandas** | Loading, filtering, merging and reshaping every dataset |
| **requests** | Downloading from the FBI/MAP, Post, City of Dallas, FRED and FTA sources |
| **sqlite3** | The local case database built from the city feed |
| **json**, **pathlib** | Saving raw downloads once and reusing them |
| **python-dotenv** | Keeping the city API token out of the code |
| **statsmodels** | The trend lines behind the unemployment, DART, home-price and poverty comparisons |
| **scikit-learn** | The three models on the Model page |
| **matplotlib**, **folium** | The trend chart image and the case map |
| **Streamlit**, **Altair** | This dashboard and its charts |

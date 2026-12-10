### Gaps we found in the public data

| Gap | What it means for this project |
|---|---|
| The city's public data holds only 38–71% of the murders Dallas reports to the FBI each year | Public counts are too low. One likely reason: the city says it filters out offenses where a victim or suspect is under 17 ([Dallas OpenData](https://www.dallasopendata.com/Public-Safety/Police-Incidents/qv6i-rri7)). See The reporting gap on the Series page. |
| City case status is a snapshot from the day we downloaded it | City clearance rates for recent years will rise as more cases are solved. 15 rows say only "Closed/Cleared" without saying how; we count them as not cleared. |
| The Post's Dallas file has no victim age, sex or race, no weapon and no victim–killer relationship | The models had only time and place to learn from. |
| FBI records show 46.1% cleared in 2024; [Dallas police say 79%](https://www.fox4news.com/news/dallas-police-2024-homicide-cases) | Recent FBI clearance rates may be too low. Dallas police [found errors in their 2020 reporting](https://www.cbsnews.com/texas/news/crime-without-punishment-dallas-forth-worth-homicide-clearance-rate/). Any recent trend based on these rates needs caution. |
| FBI clearance jumps to 80% in 2017 and falls to 40% in 2018 | The public data can't explain it, so we flag those years rather than trust them. |
| Incomplete years: the FBI's 2025 and the Post's 2017 | Marked on the charts and left out of rankings and trend lines. |
| No public count of Dallas homicide detectives by year | We can't test whether detectives with fewer cases solve more of them. |

### Problems we solved, and how we cleaned the data

| Problem | How we fixed it | Script |
|---|---|---|
| "Dallas" matches four police agencies (Texas, Georgia, North Carolina, Oregon) in the FBI file | Filtered on the Texas agency code `TXDPD00` instead of the name | `series.py` |
| The FBI file's real column names (`YEAR`, `MRD`, `CLR`) didn't match the documentation | Printed the columns before writing any analysis | `series.py` |
| The Post's file crashed on load because it isn't standard text encoding | Read it with `encoding="latin-1"` | `get_data.py` |
| The Post's file includes victim names | Dropped both name columns on load; no names appear anywhere | `get_data.py` |
| The city's API returns at most 5,000 rows per request | Requested the data in pages, in a fixed order, until none were left | `fetch_city.py` |
| Calling the API on every run is slow and rate-limited | Saved the download once and loaded it into a local SQLite database, `case.db` | `fetch_city.py` |
| City locations arrive nested, and years arrive as text | Split locations into `lat` and `lon` columns and converted years to numbers | `fetch_city.py` |
| The city's crime-category column is only filled in from 2017 on | Found murders by the offense description instead, which covers every year | `fetch_city.py` |
| The API token must never be committed | Read it from a `.env` file that git ignores | `fetch_city.py` |
| FRED marks missing values with "." | Converted "." to blank before doing any math | `factor.py`, `whatif_data.py` |
| Home prices are quarterly and DART ridership is monthly | Combined both into one row per year and dropped part-years | `whatif_data.py` |
| The 62 city murders logged at exactly 12:00 am have no real time | Left them out of the curfew counts | `curfew_data.py` |

### The libraries

| Library | What we used it for |
|---|---|
| **pandas** | Loading, filtering, merging and reshaping every dataset |
| **requests** | Downloading every source |
| **sqlite3**, **json**, **pathlib** | The local city database and the saved downloads |
| **python-dotenv** | Keeping the city API token out of the code |
| **statsmodels** | The regressions behind the unemployment, DART, home-price and poverty comparisons |
| **scikit-learn** | The three models on the Model page |
| **matplotlib**, **folium** | The trend chart image and the case map |
| **Streamlit**, **Altair** | This dashboard and its charts |

### Where the data comes from

Every number in this dashboard traces to a script in `src/` and a public source. The raw downloads are not stored in the repo; the scripts download them fresh from each publisher.

| Page | Source | What it contains | Script |
|---|---|---|---|
| Series | Murder Accountability Project (MAP), UCR homicide and clearance data (`UCR65_25.csv`) | Murders reported and cleared each year by the Dallas Police Department (FBI agency code `TXDPD00`), 1965–2025 | `get_data.py`, `series.py` |
| Map, Model | The Washington Post, Unsolved Homicide Database | 1,567 Dallas homicide cases, 2007–2017, with location and outcome; victim names removed on download | `get_data.py` |
| What-If recommendations | Federal Transit Administration, National Transit Database, Complete Monthly Ridership (`8bui-9xvu`) | DART riders per year, 2002–2025 (NTD agency `60056`) | `whatif_data.py` |
| What-If recommendations | FRED, All-Transactions House Price Index, Dallas–Plano–Irving (`ATNHPIUS19124Q`) | Home price index, 1976–2025 (first quarter of 1995 = 100; not adjusted for inflation) | `whatif_data.py` |
| What-If recommendations | FRED / US Census Bureau, poverty estimates for Dallas County (`PPAATX48113A156NCEN`) | Share of people in poverty, 1989–2024 | `whatif_data.py` |
| Series, What-If | City of Dallas OpenData, Police Incidents (`qv6i-rri7`) | Murder incidents from June 2014 to now, with case status, time of day, beat, premise and location (the curfew uses the time of day) | `fetch_city.py`, `compare.py`, `reporting_gap.py`, `curfew_data.py` |
| What-If recommendations | FRED, unemployment rate, Dallas–Fort Worth–Arlington (`LAUMT481910000000003A`) | Unemployment rate by year, 1990–2025 | `factor.py` |

**Murder Accountability Project.** A nonprofit founded by investigative reporter Thomas Hargrove. It republishes the FBI's Uniform Crime Report homicide counts for every US police agency and adds records it obtained through public-records (FOIA) requests. Cite as: Murder Accountability Project, UCR homicide and clearance data (UCR65_25), murderdata.org.

**The Washington Post.** Collected case-level records from 50 large US police departments for its 2018 investigation "Where Killings Go Unsolved." License: CC BY-NC-SA 4.0 (attribution, non-commercial). Cite as: The Washington Post, Unsolved Homicide Database, github.com/washingtonpost/data-homicides, 2018.

**Federal Transit Administration.** Cite as: FTA National Transit Database, Complete Monthly Ridership (with adjustments and estimates), data.transportation.gov.

**FRED.** Federal Reserve Bank of St. Louis, Federal Reserve Economic Data, fred.stlouisfed.org, series as listed above.

**City of Dallas.** Cite as: City of Dallas Open Data, Police Incidents (qv6i-rri7), dallasopendata.com.

### Two definitions of "cleared"

- **FBI and the city feed (Series page):** a case is cleared by an arrest, or by "exceptional means" (for example, the suspect died or prosecutors declined to charge). The FBI counts each clearance in the year it happens, even when the killing was in an earlier year ([FBI, *Offenses Cleared*](https://ucr.fbi.gov/crime-in-the-u.s/2016/crime-in-the-u.s.-2016/topic-pages/clearances.pdf)).
- **Washington Post (Map and Model pages, and the Post line on Series):** a case counts as solved only if it was closed by an arrest.

All analysis is aggregate. No victim names appear in any output.

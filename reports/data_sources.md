### Where the data comes from

Every number on this dashboard comes from a script in `src/` and a public source. The scripts download each source fresh; no raw files are stored in the repo.

| Used on | Source | What it contains | Script |
|---|---|---|---|
| Series | Murder Accountability Project, UCR homicide and clearance data (`UCR65_25.csv`) | Murders reported and cleared each year by Dallas police (FBI agency code `TXDPD00`), 1965–2025 | `get_data.py`, `series.py` |
| Map, Model | The Washington Post, Unsolved Homicide Database | 1,567 Dallas homicide cases, 2007–2017, with location and outcome | `get_data.py` |
| Series, What-If | City of Dallas OpenData, Police Incidents (`qv6i-rri7`) | Murders from June 2014 to now, with case status, time of day, beat, premise and location | `fetch_city.py`, `compare.py`, `reporting_gap.py`, `curfew_data.py` |
| Recommendations 06–07 | Federal Transit Administration, National Transit Database (`8bui-9xvu`) | DART riders per year, 2002–2025 | `whatif_data.py` |
| Recommendations 06–07 | FRED: Dallas home price index (`ATNHPIUS19124Q`), Dallas County poverty (`PPAATX48113A156NCEN`), DFW unemployment (`LAUMT481910000000003A`) | Yearly values: home prices 1976–2025, poverty 1989–2024, unemployment 1990–2025 | `whatif_data.py`, `factor.py` |

**Notes on the main sources.** The Murder Accountability Project is a nonprofit that republishes the FBI's homicide counts for every US police agency (murderdata.org). The Washington Post collected these case records from 50 large police departments for its 2018 investigation "Where Killings Go Unsolved" (github.com/washingtonpost/data-homicides; license CC BY-NC-SA 4.0). The other sources are cited by the dataset IDs in the table: dallasopendata.com, data.transportation.gov and fred.stlouisfed.org.

### Two definitions of "cleared"

- **FBI and the city's data (Series page):** cleared by an arrest, or by "exceptional means," such as when the suspect has died. The FBI counts each clearance in the year it happens, even when the killing was in an earlier year ([FBI, *Offenses Cleared*](https://ucr.fbi.gov/crime-in-the-u.s/2016/crime-in-the-u.s.-2016/topic-pages/clearances.pdf)).
- **Washington Post (Map and Model pages):** solved only if closed by an arrest. 78 Dallas cases were closed without one.

Rates using different definitions can't be compared directly.

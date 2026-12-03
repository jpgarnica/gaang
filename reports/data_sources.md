### Where the data comes from

Every number in this dashboard traces to a script in `src/` and a public source. Raw files are not stored in the repo; `python -m src.get_data` downloads them again from the publishers.

| Tab | Source | What it contains |
|---|---|---|
| Series, Murders, What-If | Murder Accountability Project (MAP), UCR homicide and clearance data (`UCR65_25.csv`) | Murders reported and cleared each year by the Dallas Police Department (FBI agency code `TXDPD00`), 1965–2025 |
| Map, Model | The Washington Post, Unsolved Homicide Database | 1,567 Dallas homicide cases, 2007–2017, with location and outcome. Victim names are removed when the file is downloaded. |

**Murder Accountability Project.** A nonprofit founded by investigative reporter Thomas Hargrove. It republishes the FBI's Uniform Crime Report homicide counts for every US police agency and adds records it obtained through public-records (FOIA) requests that agencies never sent to the FBI.
Cite as: Murder Accountability Project, UCR homicide and clearance data (UCR65_25), murderdata.org.
Download: https://www.murderdata.org/p/data-docs.html

**The Washington Post.** Collected case-level records from 50 large US police departments for its 2018 investigation "Where Killings Go Unsolved." License: CC BY-NC-SA 4.0 (attribution, non-commercial).
Cite as: The Washington Post, Unsolved Homicide Database, github.com/washingtonpost/data-homicides, 2018.

### Two definitions of "cleared"

- **FBI (Series, Murders, What-If tabs):** a case is cleared by an arrest, or by "exceptional means" (for example, the suspect died or prosecutors declined to charge).
- **Washington Post (Map, Model tabs):** a case counts as solved only if it was closed by an arrest.

The two are not interchangeable, so each tab says which one it uses.

### Limits to keep in mind

- **2025 is a partial year.** Its counts are still being reported and will change. It is left out of the highest and lowest clearance rankings.
- **The 2017–2018 swing** (80% clearance, then 40%) looks like a change in how clearances were reported, not in policing.
- **The Post's Dallas file has no victim age, sex or race.** All three read "Unknown" on every row, which limits what the Model tab can learn.
- **The project also used two sources that this dashboard does not display:** the City of Dallas OpenData police incident feed (`qv6i-rri7`), which shows about half the murders the city reports to the FBI, and FRED's Dallas–Fort Worth unemployment rate (`LAUMT481910000000003A`) for the factor analysis. See `reports/factor_writeup.md`.

All analysis is aggregate. No victim names appear in any output.

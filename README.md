# The Dallas Clearance Project

ITSS/OPRE 3312 · Squad gaang

How often does a killing in Dallas end with the case cleared? This repo rebuilds 60 years of Dallas homicide clearance from public data, audits it against the city's own records, tests outside factors, and serves the results as a live dashboard.

**Live dashboard:** http://45.33.11.229:8501 (also http://45-33-11-229.ip.linodeusercontent.com:8501)

<img src="reports/phone_screenshot.png" alt="The dashboard on a phone" width="300">

## Layout

- `src/`: our Python modules, one per step of the pipeline
- `tests/`: pytest tests
- `data/`: raw downloads (gitignored; rebuilt by the scripts)
- `reports/`: everything the dashboard reads: CSVs, the chart, the map, the writeups
- `.streamlit/config.toml`: the dashboard's theme

## Setup from zero

```bash
git clone https://github.com/jpgarnica/gaang.git && cd gaang
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt  # Python 3.11 or newer
cp .env.example .env             # then add your own Dallas OpenData app token
pytest
```

## Reproduce every number

Run from the repo root, in this order:

```bash
python -m src.get_data        # MAP FBI archive + Washington Post file -> data/
python -m src.series          # reports/dallas_series.csv
python -m src.charts          # reports/clearance_trend.png
python -m src.casemap         # reports/dallas_map.html
python -m src.fetch_city      # City of Dallas feed -> data/case.db
python -m src.factor          # DFW unemployment regression (summaries print to the terminal)
python -m src.predict         # reports/feature_importances.csv, model_scores.csv, model_summary.csv
python -m src.highlights      # murders_by_year, clearance_extremes, headline_numbers
python -m src.whatif_data     # DART, home prices, poverty -> whatif_factors, whatif_fits
python -m src.compare         # FBI vs city feed vs Post, by year -> reports/series_compare.csv
python -m src.curfew_data     # city-feed murders by year, night and hour -> reports/murders_by_hour.csv
python -m src.reporting_gap   # reports/reporting_gap.md (+ .csv, summary, top_beats)
python -m src.geography       # reports/map_areas.csv
streamlit run src/app.py      # http://localhost:8501
```

The dashboard reads only committed files in `reports/`, so it also runs on a fresh clone without running the scripts. It never calls an API while running and does not read `data/case.db`; the city-feed numbers it shows come from `reports/reporting_gap*.csv` and `reports/top_beats.csv`.

## Methodology

### Sources
- FBI Uniform Crime Report homicide and clearance counts, 1965–2025, via the Murder Accountability Project (UCR65_25.csv, murderdata.org, accessed 2026-11-11). Agency filter: ORI `TXDPD00`.
- Washington Post Unsolved Homicide Database, Dallas subset, 2007–2017 (1,567 cases), github.com/washingtonpost/data-homicides, accessed 2026-11-11, CC BY-NC-SA 4.0.
- City of Dallas Open Data, Police Incidents (`qv6i-rri7`), murders June 2014–present, fetched 2026-11-17 with filter `offincident like '%MURDER%' OR offincident = 'HOMICIDE'`.
- Factor (week 12): FRED, unemployment rate, Dallas–Fort Worth–Arlington MSA, annual (`LAUMT481910000000003A`), accessed 2026-11-17.
- Outside factors cited in the recommendations: FTA National Transit Database, Complete Monthly Ridership (`8bui-9xvu`, DART = NTD id 60056); FRED house price index for Dallas–Plano–Irving (`ATNHPIUS19124Q`); FRED/Census poverty estimate for Dallas County (`PPAATX48113A156NCEN`). All accessed 2026-12-08.

### Definitions
- **FBI "cleared":** arrest OR exceptional clearance. Used for the FBI line on Series and in `dallas_series.csv`. The city feed's status field (Clear by Arrest, Clear by Exceptional Arrest) gives the same definition for 2014–2025.
- **WaPo "closed by arrest":** arrest only. Used on the Map and Model pages and for the Post line on Series.
- The two are not interchangeable. Where both appear, the axis label or caption says which.

### Known gaps
- 2025 is a partial year in the FBI series. It is marked on every chart and left out of rankings and fits.
- The city's public incident feed shows 51.5% of the murders reported to the FBI over 2015–2024 (37.9–71.3% by year). Candidate explanations: privacy filtering, reclassification after export, one row covering several victims, and the feed being a research copy rather than the system of record. We tested the multiple-victim explanation in part (it cannot close the gap); we could not test the others. Full audit: `reports/reporting_gap.md`.
- FBI records show 46.1% cleared in 2024, but Dallas police [say 79%](https://www.fox4news.com/news/dallas-police-2024-homicide-cases). The department [found errors in its 2020 reporting](https://www.cbsnews.com/texas/news/crime-without-punishment-dallas-forth-worth-homicide-clearance-rate/), so recent FBI clearance rates may be too low.
- The FBI series has a suspicious 2017–2018 swing (79.6% then 39.9% clearance), unexplained. The FBI credits a clearance to the year it happens, even for an older case ([FBI, Offenses Cleared](https://ucr.fbi.gov/crime-in-the-u.s/2016/crime-in-the-u.s.-2016/topic-pages/clearances.pdf)), so it could be a reporting change or a burst of older cases cleared in 2017. The city feed shows 50.0%, 55.5% and 50.0% for 2016–2018, but it starts in 2014 and can't show older cases. See the register of years that need explaining in `reports/reporting_gap.md`.
- WaPo coverage ends early 2017; 2017 has 45 cases. Victim age, sex and race are "Unknown" on every Dallas row, so no demographic breakdown is possible.
- Rows quarantined from the city feed for an impossible service year: 0 in our pull.

## Class deliverables

| Deliverable | Files |
|---|---|
| The Corrected Series | `reports/dallas_series.csv`, this methodology section |
| The Reporting-Gap Audit | `reports/reporting_gap.md`, `reports/reporting_gap.csv` |
| Disparity and Geography | `reports/dallas_map.html`, `reports/clearance_trend.png`, `reports/map_areas.csv` |
| The Factor Analysis | `reports/factor_writeup.md` |
| The Model | `reports/model_notes.md`, `reports/feature_importances.csv`, `reports/model_scores.csv`, `reports/model_summary.csv` |
| The App | `src/app.py`, live at the URL above |

## Deployment

The app runs on a Linode Nanode (Ubuntu 24.04, Dallas) as the systemd service `clearance`, from `/opt/gaang`. To update it:

```bash
ssh root@45.33.11.229
cd /opt/gaang && sudo -u app git pull
sudo -u app .venv/bin/pip install -r requirements.txt   # only if requirements changed
systemctl restart clearance
journalctl -u clearance -n 50                           # if anything looks wrong
```

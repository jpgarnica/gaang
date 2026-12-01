# gaang — The Dallas Clearance Project

ITSS/OPRE 3312 squad repo.

## Layout

- `src/` — our Python modules
- `tests/` — pytest tests
- `data/` — raw input files (gitignored)
- `reports/` — outputs: CSVs, charts, maps

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

## Run the dashboard

From the repo root:

```bash
streamlit run src/app.py         # opens http://localhost:8501
```

The app reads only files committed in `reports/`, so it runs on a fresh clone with nothing in `data/`. It does not use `data/case.db` and never calls the city API.

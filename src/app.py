# src/app.py
# Week 14 lab: Operation Localhost. Run from the repo root: streamlit run src/app.py
# The app computes nothing new: every tab reads a file that weeks 9-13 already committed to reports/.
# data/case.db is NOT used: the four tabs only read reports/, so a fresh clone runs without
# calling the city API. That is our answer to the handout's "fetch on first run or fall back" choice.
from pathlib import Path    # Path builds file paths that work on Windows and on the Linux server
import pandas as pd         # bring in pandas, nicknamed pd
import streamlit as st      # Streamlit turns this script into a web page

ROOT = Path(__file__).resolve().parents[1]   # the repo root: src/app.py -> src/ -> repo root
REPORTS = ROOT / "reports"                   # every file this app reads lives here
APP_NAME = "The Dallas Clearance Project"    # squad: put your chosen app name here; it goes on a real URL next week

st.set_page_config(page_title=APP_NAME, layout="wide")   # browser-tab title, and use the full page width
st.title(APP_NAME)                                        # the big heading at the top of the page
st.caption("Squad gaang · ITSS/OPRE 3312 · Sources: FBI UCR via Murder Accountability Project; "
           "Washington Post")                             # who built it and where the data came from


# --- Loaders: every file read is cached, so the app stays fast when a slider moves ---
@st.cache_data                                            # read once, then serve from memory on every rerun
def load_series() -> pd.DataFrame:
    return pd.read_csv(REPORTS / "dallas_series.csv")     # week 9: year, reported, cleared, clearance


@st.cache_data                                            # same caching for the text files
def load_text(name: str) -> str:
    return (REPORTS / name).read_text(encoding="utf-8")   # week 10 map page, week 13 model notes


@st.cache_data                                            # same caching for the model output
def load_importances() -> pd.Series:
    imp = pd.read_csv(REPORTS / "feature_importances.csv", index_col=0)   # week 13: feature -> importance
    return imp.squeeze("columns")                         # one-column table -> a Series, for the bar chart


@st.cache_data                                            # same caching for the highlights files
def load_report(name: str) -> pd.DataFrame:
    return pd.read_csv(REPORTS / name)                    # highlights.py: murders_by_year, clearance_extremes


s = load_series()                                         # the FBI series, shared by the Series and What-If tabs
lo, hi = int(s.year.min()), int(s.year.max())             # first and last year in the file: 1965, 2025

# Streamlit reruns this whole script top to bottom every time a widget changes.
tab_series, tab_murders, tab_map, tab_whatif, tab_model, tab_sources = st.tabs(   # six tabs across the top
    ["Series", "Murders", "Map", "What-If", "Model", "Data Sources"])

# --- Tab 1: Series (week 9) -- year slider + line chart + the suspicious-year annotation ---
with tab_series:                                          # everything indented here draws inside the Series tab
    years = st.slider("Years", lo, hi, (lo, hi))          # a two-handled slider; starts on the full range
    view = s[s.year.between(*years)].copy()               # keep only the years between the two handles
    view["clearance_pct"] = view.clearance * 100          # 0.94 -> 94.0, so the axis reads in percent
    view["year"] = pd.to_datetime(view.year.astype(str), format="%Y")   # real dates, so the axis says 1990, not 1,990
    st.line_chart(view, x="year", y="clearance_pct",      # one line: clearance % by year
                  x_label="Year",                         # x-axis label
                  y_label="Clearance (%), FBI definition: arrest or exceptional means")   # say which definition
    st.markdown("**Suspicious year:** 2017. Clearance jumps from 50% to 80% in one year, then falls "
                "to 40% in 2018. That looks like a reporting change, not a policing change.")   # our week 9 flag
    st.markdown("**2025 is a partial year.** Its numbers are still being reported and will change.")   # charts.py's note

    # highest and lowest clearance years, ranked by highlights.py (2025 left out as a partial year)
    extremes = load_report("clearance_extremes.csv")      # rank_type, year, reported, cleared, clearance_pct
    highest = extremes[extremes.rank_type == "highest"].drop(columns="rank_type")   # the 5 best years
    lowest = extremes[extremes.rank_type == "lowest"].drop(columns="rank_type")     # the 5 worst years
    st.subheader("Highest and lowest clearance years")
    col_high, col_low = st.columns(2)                     # two side-by-side columns
    table_labels = {                                      # display names for the table headers
        "year": st.column_config.NumberColumn("Year", format="%d"),   # %d: 1971, not 1,971
        "reported": "Reported",
        "cleared": "Cleared",
        "clearance_pct": st.column_config.NumberColumn("Clearance (%)", format="%.1f"),   # 94 -> 94.0
    }
    with col_high:
        top = highest.iloc[0]                             # row 1 = the single highest year
        st.metric(f"Highest clearance ({int(top.year)})", f"{top.clearance_pct}%")   # year in the label
        st.dataframe(highest, hide_index=True, column_config=table_labels)
    with col_low:
        bottom = lowest.iloc[0]                           # row 1 = the single lowest year
        st.metric(f"Lowest clearance ({int(bottom.year)})", f"{bottom.clearance_pct}%")
        st.dataframe(lowest, hide_index=True, column_config=table_labels)
    st.caption("Ranked over 1965–2024. 2025 is left out because it is a partial year. "
               "FBI definition of cleared: arrest or exceptional means.")

# --- Tab 2: Murders -- reported murders each year, split into cleared and not cleared ---
with tab_murders:                                         # everything indented here draws inside the Murders tab
    st.header("Murders reported each year, cleared and not cleared")
    counts = load_report("murders_by_year.csv")           # year, reported, cleared, not_cleared
    span = st.slider("Years", lo, hi, (lo, hi), key="murder_years")   # key: a second "Years" slider needs its own name
    shown = counts[counts.year.between(*span)].copy()     # keep only the years between the two handles
    shown["year"] = shown.year.astype(str)                # text years, so the axis says 1990, not 1,990
    shown = shown.rename(columns={"cleared": "Cleared", "not_cleared": "Not cleared"})   # legend labels
    st.bar_chart(shown, x="year", y=["Cleared", "Not cleared"],   # one bar per year, two stacked pieces
                 stack=True,                              # stacked: the full bar height = murders reported
                 color=["#2e7d32", "#ef6c00"],            # green = cleared, orange = not cleared, like the map
                 x_label="Year", y_label="Murders reported")
    st.caption("Each bar's full height is the murders Dallas PD reported that year. "
               "Source: FBI UCR via Murder Accountability Project. FBI definition of cleared: "
               "arrest or exceptional means. 2025 is a partial year.")

# --- Tab 2: Map (week 10) -- the folium map, embedded as-is ---
with tab_map:                                             # everything indented here draws inside the Map tab
    # The slides use components.html(); Streamlit 1.67 deprecated it in favor of st.iframe, which does the same job.
    st.iframe(load_text("dallas_map.html"), height=600)   # the week 10 map page, shown in a 600px-tall frame
    st.caption("1,567 Dallas homicides, 2007–2017. Orange = open / no arrest; green = closed, with or "
               "without an arrest. Source: Washington Post.")   # what the dots mean and where they came from

# --- Tab 3: What-If (the week 1 pitch) -- counterfactual slider + metric + honesty caption ---
with tab_whatif:                                          # everything indented here draws inside the What-If tab
    st.header("What if Dallas had held a different clearance rate?")   # the question this tab answers
    base = st.slider("Counterfactual clearance %", 30, 90, 62)   # pick a rate from 30% to 90%; starts at 62%
    cf = s.copy()                                         # work on a copy, so the real series is never changed
    cf["cf_cleared"] = cf.reported * base / 100           # cases each year would have cleared at the slider's rate
    extra = (cf.cf_cleared - cf.cleared).clip(lower=0)    # each year's shortfall; years already above the rate count as 0
    st.metric(f"Additional cases that would have been cleared, {lo}–{hi}",   # the label above the big number
              f"{int(extra.sum()):,}")                    # the total, with thousands commas: 1234 -> 1,234
    st.caption("A model, not a promise. It treats the clearance rate as a dial and assumes nothing else "
               "changes. It describes outcomes (what would have happened if outcomes had matched this "
               "rate), not effort: it does not say anyone tried less hard. 'Cleared' uses the FBI "
               "definition (arrest or exceptional means), and 2025 is a partial year.")   # the non-negotiable caption

# --- Tab 4: Model (week 13) -- feature importances + our three careful sentences ---
with tab_model:                                           # everything indented here draws inside the Model tab
    imp = load_importances()                              # tree importances, biggest first
    st.subheader("What the decision tree leaned on")      # small heading above the chart
    st.bar_chart(imp.head(10),                            # one bar per feature, top 10 (we have 4)
                 x_label="Feature",                       # x-axis label
                 y_label="Importance (all bars sum to 1)")   # y-axis label
    st.markdown(load_text("model_notes.md"))              # the test scores, three sentences, and cross-exam notes

# --- Tab 6: Data Sources -- where every number came from ---
with tab_sources:                                         # everything indented here draws inside the Data Sources tab
    st.markdown(load_text("data_sources.md"))             # publishers, citations, definitions, limits

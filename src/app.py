# src/app.py
# The Dallas Clearance Project dashboard. Run from the repo root: streamlit run src/app.py
# The app computes nothing new: every page reads a file that a script in src/ already wrote to
# reports/ (series.py, highlights.py, whatif_data.py, predict.py) plus the written pages (*.md).
# The look lives in .streamlit/config.toml (colors) and src/style.css (fonts, cards).
from pathlib import Path    # Path builds file paths that work on Windows and on the Linux server
import altair as alt        # Altair draws the charts, so they can match the dashboard's colors
import pandas as pd         # bring in pandas, nicknamed pd
import streamlit as st      # Streamlit turns this script into a web page

root = Path(__file__).resolve().parents[1]   # the repo root: src/app.py -> src/ -> repo root
reports = root / "reports"                   # every file this app reads lives here
app_name = "The Dallas Clearance Project"

# the palette, matching style.css
teal, amber, muted, grid_line = "#2EC4B6", "#F6AE2D", "#8FA3BF", "#24364F"

st.set_page_config(page_title=app_name, page_icon="🔎", layout="wide")
css = (root / "src" / "style.css").read_text(encoding="utf-8")   # fonts, cards, tables
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)    # inject it into the page


# --- Loaders: every file read is cached, so the app stays fast when a slider moves ---
@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(reports / name)


@st.cache_data
def load_text(name: str) -> str:
    return (reports / name).read_text(encoding="utf-8")


# --- Small display helpers (layout only, no calculations) ---
def header(eyebrow: str, title: str, lede: str) -> None:
    st.markdown(f'<div class="eyebrow">{eyebrow}</div><div class="page-title">{title}</div>'
                f'<div class="lede">{lede}</div>', unsafe_allow_html=True)


def kpis(cards: list[tuple]) -> None:
    # cards: (label, value, note, color) -> a row of headline-number cards
    html = '<div class="kpi-row">'
    for label, value, note, color in cards:
        html += (f'<div class="kpi {color}"><div class="label">{label}</div>'
                 f'<div class="value">{value}</div><div class="note">{note}</div></div>')
    st.markdown(html + "</div>", unsafe_allow_html=True)


def card(title: str, body: str, tag: str = "", tag_color: str = "") -> None:
    tag_html = f'<div class="tag {tag_color}">{tag}</div>' if tag else ""
    st.markdown(f'<div class="card">{tag_html}<h4>{title}</h4><p>{body}</p></div>',
                unsafe_allow_html=True)


def styled(chart: alt.Chart, height: int = 380) -> alt.Chart:
    # one look for every chart: transparent background, muted axes, faint grid
    return (chart.properties(height=height, background="transparent")
            .configure_view(stroke=None)
            .configure_axis(labelColor=muted, titleColor=muted, gridColor=grid_line,
                            domainColor=grid_line, tickColor=grid_line,
                            labelFont="Inter", titleFont="Inter", titleFontWeight=500)
            .configure_legend(labelColor=muted, titleColor=muted, labelFont="Inter", orient="top")
            .configure_text(font="Inter"))


series = load_csv("dallas_series.csv")                     # year, reported, cleared, clearance
headline = load_csv("headline_numbers.csv").set_index("key").value   # key -> number
lo, hi = int(series.year.min()), int(series.year.max())    # 1965, 2025

# --- Sidebar: brand block + page menu ---
pages = ["Overview", "Clearance", "Murders", "Map", "What-If", "Model",
         "Data Gaps & Cleaning", "Recommendations", "Sources & Research"]
with st.sidebar:
    st.markdown('<div class="brand"><div class="mark">Dallas <span>Clearance</span><br>Project</div>'
                '<div class="sub">Squad gaang · ITSS/OPRE 3312</div></div>', unsafe_allow_html=True)
    page = st.radio("Pages", pages, label_visibility="collapsed")   # page = whichever name is clicked
    st.markdown('<div class="side-note">Data: FBI UCR via Murder Accountability Project, '
                'Washington Post, City of Dallas, FRED, Federal Transit Administration. '
                'Aggregate analysis only; no victim names.</div>', unsafe_allow_html=True)

# only the chosen page's block below runs, so each page draws on its own

# --- Overview: what this is, the headline numbers, how to use it ---
if page == "Overview":
    header("Dallas homicide clearance, 1965–2025", app_name,
           "How often does a killing in Dallas end with the case cleared? This dashboard follows 60 years "
           "of FBI data, maps a decade of cases, tests outside factors, and ends with what we think the "
           "city could track or do differently to lower the homicide rate.")
    year = int(headline["latest_year"])
    kpis([
        (f"Clearance, {year}", f"{headline['latest_clearance_pct']:.1f}%",
         "Share of murders cleared (FBI definition)", ""),
        (f"Murders reported, {year}", f"{int(headline['latest_reported'])}", "Dallas Police Department", "amber"),
        (f"Not cleared, {int(headline['first_year'])}–{year}", f"{int(headline['not_cleared_total']):,}",
         "Murders with no clearance on record", "amber"),
        ("Peak year", f"{int(headline['peak_year'])}", f"{int(headline['peak_reported'])} murders reported", ""),
        ("Missing from the city feed", "~half", "City data vs the FBI count, 2014–2025", "amber"),
    ])
    st.markdown('<div class="callout"><b>The short version:</b> Dallas clears far fewer homicides than it '
                'did in the 1960s and 70s, and the public data has gaps big enough to hide why. Our '
                'recommendations start with fixing what the city tracks. See <b>Recommendations</b> in '
                'the menu.</div>', unsafe_allow_html=True)
    st.markdown("### How this dashboard can be used")
    c1, c2, c3 = st.columns(3)
    with c1:
        card("Residents and reporters", "See whether killings in Dallas get solved, how that has changed "
             "since 1965, and where open cases concentrate on the Map page.", "Understand", "")
    with c2:
        card("City council and DPD", "Use the Data Gaps and Recommendations pages as a checklist of what "
             "to start tracking and publishing, and the What-If page to size the problem.", "Decide", "amber")
    with c3:
        card("Students and researchers", "Every number traces to a script in the public repo. Rerun it, "
             "check our cleaning choices, and pick up a question from Sources & Research.", "Extend", "")

# --- Clearance: the FBI series, with the suspicious years marked ---
if page == "Clearance":
    header("FBI series · 1965–2025", "Homicide clearance rate",
           "The share of murders Dallas police reported as cleared each year, by arrest or by exceptional "
           "means. The axis runs the full 0–100% so dips are not exaggerated.")
    years = st.slider("Years", lo, hi, (lo, hi))
    view = series[series.year.between(*years)].copy()      # keep only the years between the handles
    view["clearance_pct"] = (view.clearance * 100).round(1)
    line = alt.Chart(view).mark_line(color=teal, strokeWidth=2.5, point=alt.OverlayMarkDef(color=teal, size=28)).encode(
        x=alt.X("year:Q", title="Year", axis=alt.Axis(format="d")),
        y=alt.Y("clearance_pct:Q", title="Clearance (%), FBI definition", scale=alt.Scale(domain=[0, 100])),
        tooltip=[alt.Tooltip("year:Q", format="d"), alt.Tooltip("clearance_pct:Q", title="clearance %"),
                 "reported:Q", "cleared:Q"])
    notes = pd.DataFrame([{"year": 2017, "label": "2017–18: reporting swing?"},
                          {"year": 2025, "label": "2025: partial year"}])
    notes = notes[notes.year.between(*years)]               # only annotate years that are on screen
    rules = alt.Chart(notes).mark_rule(color=amber, strokeDash=[4, 4]).encode(x="year:Q")
    labels = alt.Chart(notes).mark_text(color=amber, align="right", dx=-6, y=12, fontSize=12).encode(
        x="year:Q", text="label:N")
    st.altair_chart(styled(line + rules + labels), width="stretch")

    extremes = load_csv("clearance_extremes.csv")          # top and bottom 5 years from highlights.py
    highest = extremes[extremes.rank_type == "highest"].drop(columns="rank_type")
    lowest = extremes[extremes.rank_type == "lowest"].drop(columns="rank_type")
    top, bottom = highest.iloc[0], lowest.iloc[0]
    kpis([(f"Highest clearance · {int(top.year)}", f"{top.clearance_pct}%",
           f"{int(top.cleared)} of {int(top.reported)} murders cleared", ""),
          (f"Lowest clearance · {int(bottom.year)}", f"{bottom.clearance_pct}%",
           f"{int(bottom.cleared)} of {int(bottom.reported)} murders cleared", "amber")])
    table_labels = {"year": st.column_config.NumberColumn("Year", format="%d"), "reported": "Reported",
                    "cleared": "Cleared",
                    "clearance_pct": st.column_config.NumberColumn("Clearance (%)", format="%.1f")}
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Five highest years**")
        st.dataframe(highest, hide_index=True, column_config=table_labels, width="stretch")
    with c2:
        st.markdown("**Five lowest years**")
        st.dataframe(lowest, hide_index=True, column_config=table_labels, width="stretch")
    st.caption("Ranked over 1965–2024; 2025 is left out as a partial year. Source: FBI UCR via "
               "Murder Accountability Project.")

# --- Murders: reported murders each year, split into cleared and not cleared ---
if page == "Murders":
    header("FBI series · 1965–2025", "Murders reported, cleared and not cleared",
           "Each bar is one year's murders reported by Dallas police. Teal is the part that was cleared, "
           "amber the part that was not.")
    counts = load_csv("murders_by_year.csv")               # year, reported, cleared, not_cleared
    span = st.slider("Years", lo, hi, (lo, hi), key="murder_years")
    shown = counts[counts.year.between(*span)]
    long = shown.melt(id_vars="year", value_vars=["cleared", "not_cleared"],   # one row per year per status
                      var_name="status", value_name="murders")
    long["status"] = long.status.map({"cleared": "Cleared", "not_cleared": "Not cleared"})
    bars = alt.Chart(long).mark_bar().encode(
        x=alt.X("year:O", title="Year", axis=alt.Axis(labelAngle=-90, labelOverlap=True)),
        y=alt.Y("murders:Q", title="Murders reported", stack=True),
        color=alt.Color("status:N", title=None,
                        scale=alt.Scale(domain=["Cleared", "Not cleared"], range=[teal, amber])),
        order=alt.Order("status:N", sort="descending"),    # amber at the bottom, so unsolved lines up
        tooltip=["year:O", "status:N", "murders:Q"])
    st.altair_chart(styled(bars, 420), width="stretch")
    st.caption("Source: FBI UCR via Murder Accountability Project. FBI definition of cleared: arrest or "
               "exceptional means. 2025 is a partial year.")

# --- Map: the week 10 folium map ---
if page == "Map":
    header("Washington Post · 2007–2017", "Where Dallas homicides went unsolved",
           "1,567 cases. Orange: open, no arrest. Green: closed, with or without an arrest.")
    st.iframe(load_text("dallas_map.html"), height=620)    # the week 10 map page, shown as-is
    c1, c2 = st.columns(2)
    with c1:
        card("Southeast and south Dallas", "This area has 520 of the 1,567 cases and 35% of all open "
             "cases, with the highest open rate of any area we split out (45.6% vs 43.1% citywide).",
             "Observation 1", "amber")
    with c2:
        card("Volume, not rate", "Every area falls between 39% and 46% open. The orange is thick where "
             "homicides are thick. The Forest Lane / Audelia corridor forms a tight second cluster.",
             "Observation 2", "")

# --- What-If: the clearance dial, then outside factors ---
if page == "What-If":
    header("Scenarios", "What if…",
           "Two ways to explore. First, set Dallas's clearance rate yourself. Second, line Dallas murders "
           "and clearance up against three outside datasets: DART ridership, home prices and poverty.")

    st.markdown("### What if Dallas had held a different clearance rate?")
    base = st.slider("Counterfactual clearance %", 30, 90, 62)
    cf = series.copy()                                     # a copy, so the real series is never changed
    cf["cf_cleared"] = cf.reported * base / 100            # cases each year would have cleared at this rate
    extra = (cf.cf_cleared - cf.cleared).clip(lower=0)     # shortfall per year; years above the rate count 0
    kpis([(f"Additional cases cleared, {lo}–{hi}", f"{int(extra.sum()):,}",
           f"if every year had cleared at least {base}%", "")])
    st.caption("A model, not a promise. It treats the clearance rate as a dial and assumes nothing else "
               "changes. It describes outcomes, not effort. FBI definition of cleared; 2025 is partial.")

    st.markdown("### What moves with Dallas murders?")
    factors = load_csv("whatif_factors.csv")               # year + murders, clearance and three factors
    fits = load_csv("whatif_fits.csv")                     # one fitted line per factor and outcome
    caveats = {   # what each factor can and cannot tell us
        "dart_riders_m": "More DART riders went with fewer murders, and the pattern holds without the "
                         "2020–2021 pandemic years. Both may follow how active the city is; it does not "
                         "show that transit prevents killings.",
        "home_price_index": "Home prices rose almost every year while clearance fell, so any two trending "
                            "series will look linked. The index is not adjusted for inflation. Treat this "
                            "as a warning about trends, not a finding.",
        "poverty_pct": "Dallas County poverty, not city poverty, and one number for 2.6 million people. "
                       "Higher poverty went with fewer murders here, the opposite of most expectations, "
                       "which points to shared trends rather than cause.",
    }
    c1, c2 = st.columns(2)
    with c1:
        factor_label = st.selectbox("Outside factor", fits.factor_label.unique())
    with c2:
        outcome_label = st.radio("Compare it with", fits.outcome_label.unique(), horizontal=True)
    fit = fits[(fits.factor_label == factor_label) & (fits.outcome_label == outcome_label)].iloc[0]
    factor, outcome = fit.factor, fit.outcome
    pts = factors[(factors.year < 2025)].dropna(subset=[factor, outcome])   # the years the fit used

    value = st.slider(f"Set {factor_label}", float(fit.factor_min), float(fit.factor_max),
                      float(pts[factor].iloc[-1]))         # starts at the latest year's value
    fitted = fit.intercept + fit.slope * value             # read the value off the fitted line
    unit = "%" if outcome == "clearance_pct" else " murders"
    kpis([(f"Fitted {outcome_label.lower()}", f"{fitted:.0f}{unit}", f"at {factor_label} = {value:,.1f}", "amber"),
          ("Correlation (r)", f"{fit.r:+.2f}", f"{fit.r_without_2020_2021:+.2f} without 2020–2021", ""),
          ("Strength", f"p = {fit.p:.3f}", f"R² = {fit.r2:.2f}, n = {int(fit.n)} years "
           f"({int(fit.first_year)}–{int(fit.last_year)})", "")])

    line_df = pd.DataFrame({factor: [fit.factor_min, fit.factor_max]})   # two points draw the fitted line
    line_df[outcome] = fit.intercept + fit.slope * line_df[factor]
    dots = alt.Chart(pts).mark_circle(size=80, opacity=0.9).encode(
        x=alt.X(f"{factor}:Q", title=factor_label, scale=alt.Scale(zero=False)),
        y=alt.Y(f"{outcome}:Q", title=outcome_label, scale=alt.Scale(zero=outcome == "clearance_pct")),
        color=alt.Color("year:Q", title="Year", scale=alt.Scale(range=["#1C6E8C", teal, amber]),
                        legend=alt.Legend(format="d")),
        tooltip=[alt.Tooltip("year:Q", format="d"), f"{factor}:Q", f"{outcome}:Q"])
    fit_line = alt.Chart(line_df).mark_line(color=muted, strokeDash=[6, 4]).encode(
        x=f"{factor}:Q", y=f"{outcome}:Q")
    marker = alt.Chart(pd.DataFrame({factor: [value], outcome: [fitted]})).mark_point(
        shape="diamond", size=220, filled=True, color=amber).encode(x=f"{factor}:Q", y=f"{outcome}:Q")
    st.altair_chart(styled(dots + fit_line + marker, 400), width="stretch")
    st.markdown(f'<div class="callout">{caveats[factor]}</div>', unsafe_allow_html=True)
    st.caption("Each dot is one year. The dashed line is a straight-line fit (OLS) and the diamond is your "
               "slider value read off that line. Association, not cause. 2025 is left out as a partial year.")

# --- Model: week 13 ---
if page == "Model":
    header("Washington Post · 2007–2017", "Can we predict which cases go unsolved?",
           "Three models tried, using only when and where each killing happened. None beat a simple guess, "
           "and that is the finding.")
    imp = load_csv("feature_importances.csv")              # feature, importance (from predict.py)
    bars = alt.Chart(imp).mark_bar(color=teal, cornerRadiusEnd=4).encode(
        x=alt.X("importance:Q", title="Importance (all bars sum to 1)"),
        y=alt.Y("feature:N", title=None, sort="-x"),
        tooltip=["feature:N", alt.Tooltip("importance:Q", format=".2f")])
    st.markdown("### What the decision tree leaned on")
    st.altair_chart(styled(bars, 220), width="stretch")
    st.markdown(load_text("model_notes.md"))               # scores, three sentences, cross-exam notes

# --- Data Gaps & Cleaning ---
if page == "Data Gaps & Cleaning":
    header("Method", "Gaps in the public data, and how we cleaned it",
           "What we found missing or inconsistent in the public sources, what we did about it, and the "
           "Python libraries we used.")
    st.markdown(load_text("data_gaps.md"))

# --- Recommendations: the selling point ---
if page == "Recommendations":
    header("What could lower the homicide rate", "If Dallas tracked this, or did this differently…",
           "")
    text = load_text("recommendations.md")
    intro, *sections = text.split("\n## ")                 # the intro, then one block per recommendation
    st.markdown(f'<div class="callout">{intro.strip()}</div>', unsafe_allow_html=True)
    for i, section in enumerate(sections):
        title, body = section.split("\n", 1)               # first line is the heading
        with st.container(key=f"rec_{i}"):                 # each recommendation in its own card (style.css)
            st.markdown(f"#### {title}")
            st.markdown(body)

# --- Sources & Research ---
if page == "Sources & Research":
    header("Sources", "Where the data comes from",
           "Every source, how to cite it, and where this work could go next.")
    st.markdown(load_text("data_sources.md"))
    st.markdown(load_text("further_research.md"))

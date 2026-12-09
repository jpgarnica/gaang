# src/app.py
# The Dallas Clearance Project dashboard. Run from the repo root: streamlit run src/app.py
# Five pages: the four the rubric names (Series, Map, What-If, Model) plus Sources.
# The app computes nothing new: every number comes from a file a script in src/ wrote to reports/.
# It only filters, reshapes and draws. The look lives in .streamlit/config.toml and src/style.css.
from pathlib import Path    # Path builds file paths that work on Windows and on the Linux server
import altair as alt        # Altair draws the charts, so they can match the page's typography
import pandas as pd         # bring in pandas, nicknamed pd
import streamlit as st      # Streamlit turns this script into a web page

root = Path(__file__).resolve().parents[1]   # the repo root: src/app.py -> src/ -> repo root
reports = root / "reports"                   # every file this app reads lives here
app_name = "The Dallas Clearance Project"

# the palette, matching style.css
paper, ink, muted, rule, red = "#F5F1EA", "#171614", "#6E675F", "#E4DDD2", "#A4161A"
source_colors = {"FBI": ink, "City feed": red, "City feed (arrest only)": "#D98A80",
                 "Washington Post": "#B07D2B"}
source_notes = {"FBI": "arrest or exceptional, 1965–2025",
                "City feed": "arrest or exceptional, 2014–2025",
                "City feed (arrest only)": "arrest only, 2014–2025",
                "Washington Post": "arrest only, 2007–2017"}

st.set_page_config(page_title=app_name, page_icon="⚖️", layout="wide")
css = (root / "src" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)    # inject the stylesheet


# --- Loaders: every file read is cached, so the page stays fast when a control moves ---
@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(reports / name)


@st.cache_data
def load_text(name: str) -> str:
    return (reports / name).read_text(encoding="utf-8")


def without_title(text: str) -> str:
    return text.split("\n", 1)[1]            # drop a file's first line ("# Title"); the page has its own


# --- Display helpers (layout only, no calculations) ---
def html(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def header(kicker: str, title: str, dek: str) -> None:
    html(f'<div class="kicker">{kicker}</div><div class="title">{title}</div><div class="dek">{dek}</div>')


def section(number: str, title: str, dek: str = "") -> None:
    html(f'<div class="section"><span class="n">{number}</span><span class="t">{title}</span></div>'
         + (f'<div class="section-dek">{dek}</div>' if dek else ""))


def figures(items: list[tuple]) -> None:
    # items: (number, label, note, red?) -> a strip of big numerals divided by hairlines
    cells = "".join(f'<div class="figure"><div class="num {"red" if hot else ""}">{num}</div>'
                    f'<div class="lab">{lab}</div><div class="fnote">{note}</div></div>'
                    for num, lab, note, hot in items)
    html(f'<div class="figures">{cells}</div>')


def note(text: str) -> None:
    html(f'<div class="note">{text}</div>')


def finding(number: str, title: str, body: str) -> None:
    html(f'<div class="finding"><div class="fn">{number}</div><div><h4>{title}</h4><p>{body}</p></div></div>')


def ruled_table(df: pd.DataFrame, numeric: list[str], highlight_first: bool = False) -> None:
    # a ruled editorial table: numbers right-aligned in monospace, no boxes
    head = "".join(f'<th class="{"num" if c in numeric else ""}">{c}</th>' for c in df.columns)
    body = ""
    for i, row in enumerate(df.itertuples(index=False)):
        cls = ' class="hl"' if highlight_first and i == 0 else ""
        cells = "".join(f'<td class="{"num" if c in numeric else ""}">{v}</td>' for c, v in zip(df.columns, row))
        body += f"<tr{cls}>{cells}</tr>"
    html(f'<table class="ruled"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')


def styled(chart, height: int = 380):
    # one look for every chart: paper background, monospace axes, faint horizontal rules only
    return (chart.properties(height=height, background="transparent")
            .configure_view(stroke=None)
            .configure_axis(labelFont="IBM Plex Mono", titleFont="IBM Plex Mono", labelColor=muted,
                            titleColor=muted, labelFontSize=11, titleFontSize=10, titleFontWeight=400,
                            gridColor=rule, domain=False, ticks=False, labelPadding=6)
            .configure_axisX(grid=False, domain=True, domainColor=ink)
            .configure_legend(orient="top", labelFont="IBM Plex Mono", labelColor=ink, labelFontSize=11,
                              title=None, symbolStrokeWidth=3)
            .configure_text(font="IBM Plex Mono"))


series = load_csv("dallas_series.csv")                     # FBI: year, reported, cleared, clearance
headline = load_csv("headline_numbers.csv").set_index("key").value
gap_summary = load_csv("reporting_gap_summary.csv").set_index("key").value
lo, hi = int(series.year.min()), int(series.year.max())    # 1965, 2025

# --- Sidebar: the index ---
pages = ["Series", "Map", "What-If", "Model", "Sources"]
with st.sidebar:
    html('<div class="brand"><div class="mark">The Dallas<br><em>Clearance</em><br>Project</div>'
         '<div class="sub">Squad gaang · ITSS/OPRE 3312 · 1965–2025</div></div>')
    page = st.radio("Pages", pages, label_visibility="collapsed",
                    format_func=lambda p: f"{pages.index(p) + 1:02d}   {p}")   # "01   Series"
    html('<div class="side-note">Sources: FBI UCR via Murder Accountability Project · Washington Post · '
         'City of Dallas · FRED · Federal Transit Administration.<br><br>Aggregate analysis only. '
         'No victim names.</div>')

# =====================================================================================
# 01 SERIES: the hook, the interactive record, best and worst years, the reporting gap
# =====================================================================================
if page == "Series":
    year = int(headline["latest_year"])
    best = load_csv("clearance_extremes.csv").iloc[0]      # row 1 = the highest clearance year
    header("Case study · Dallas homicide clearance", "How often a killing in Dallas ends with a case cleared",
           "Sixty years of FBI records, set against the city's own data and a decade of Washington Post case "
           "files: what was solved, what wasn't, and how much of the record is missing.")
    html(f'<div class="pull">Dallas cleared <b>{headline["latest_clearance_pct"]:.1f}%</b> of its murders in '
         f'{year}, down from {best.clearance_pct}% in {int(best.year)}. The city\'s own public data holds only '
         f'<b>{gap_summary["full_years_pct"]:.1f}%</b> of the murders it reported to the FBI.</div>')
    figures([(f'{headline["latest_clearance_pct"]:.1f}%', f"Cleared, {year}", "FBI definition", False),
             (f'{int(headline["not_cleared_total"]):,}', f'Never cleared, {int(headline["first_year"])}–{year}',
              "Murders with no clearance on record", True),
             (f'{gap_summary["full_years_pct"]:.1f}%', "In the city's feed", "of FBI-reported murders, 2015–2024",
              True),
             (f'{int(headline["peak_year"])}', "Peak year", f'{int(headline["peak_reported"])} murders reported',
              False)])

    # ---- 01 The record: one chart, any measure, any source, any format ----
    section("01", "The record", "Choose what to measure, which sources to compare and how to draw it. "
            "The FBI and the city feed use the same definition of cleared; the arrest-only lines are stricter.")
    compare = load_csv("series_compare.csv")                # year, source, reported, cleared, not_cleared, ...
    c1, c2 = st.columns([3, 2])
    with c1:
        measure = st.segmented_control("Measure", ["Clearance rate", "Murders reported", "Cleared vs not cleared"],
                                       default="Clearance rate") or "Clearance rate"
    with c2:
        view = st.segmented_control("Format", ["Line", "Bar", "Area"], default="Line") or "Line"
    chosen = st.pills("Sources", list(source_colors), selection_mode="multi", default=["FBI", "City feed"],
                      format_func=lambda s: f"{s} · {source_notes[s]}")
    span = st.slider("Years", lo, hi, (lo, hi))
    if measure == "Murders reported":                       # both city lines count the same murders
        chosen = [s for s in chosen if s != "City feed (arrest only)"]
    data = compare[compare.source.isin(chosen) & compare.year.between(*span)].copy()

    if data.empty:
        note("Pick at least one source with data in these years.")
    elif measure in ("Clearance rate", "Murders reported"):
        field = "clearance_pct" if measure == "Clearance rate" else "reported"
        y_title = "CLEARED (%)" if field == "clearance_pct" else "MURDERS REPORTED"
        y_scale = alt.Scale(domain=[0, 100]) if field == "clearance_pct" else alt.Scale(zero=True)
        source_scale = alt.Scale(domain=list(source_colors), range=list(source_colors.values()))
        color = alt.Color("source:N", scale=source_scale, legend=None)   # lines are labeled directly
        tips = [alt.Tooltip("year:Q", format="d"), "source:N", alt.Tooltip(f"{field}:Q", title=measure.lower()),
                "reported:Q", "cleared:Q"]
        if view == "Bar":
            chart = alt.Chart(data).mark_bar(width={"band": 0.9}).encode(
                x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0, labelOverlap="greedy")),
                xOffset="source:N", y=alt.Y(f"{field}:Q", title=y_title, scale=y_scale),
                color=alt.Color("source:N", scale=source_scale, legend=alt.Legend()), tooltip=tips)
        else:
            x = alt.X("year:Q", title=None, axis=alt.Axis(format="d", tickCount=12))
            base = alt.Chart(data).encode(x=x, y=alt.Y(f"{field}:Q", title=y_title, scale=y_scale), color=color)
            line = base.mark_line(strokeWidth=2.2)
            # hollow markers = partial years (2014 city, 2017 Post, 2025 FBI)
            dots = base.mark_point(filled=True, size=34, strokeWidth=1.4).encode(
                stroke=color, fill=alt.condition("datum.partial", alt.value(paper), color), tooltip=tips)
            chart = line + dots
            if view == "Area":
                chart = base.mark_area(opacity=0.10) + chart
            ends = data.sort_values("year").groupby("source").tail(1)   # label each line at its last year
            chart = chart + alt.Chart(ends).mark_text(align="left", dx=8, fontSize=11).encode(
                x=x, y=f"{field}:Q", text="source:N", color=color)
        if field == "clearance_pct" and "FBI" in chosen and span[0] <= 2017 <= span[1]:
            flag = pd.DataFrame([{"year": 2017.5 if view != "Bar" else 2017, "label": "FBI 2017–18 swing"}])
            x_flag = alt.X("year:Q") if view != "Bar" else alt.X("year:O")
            chart = chart + alt.Chart(flag).mark_rule(color=red, strokeDash=[3, 3]).encode(x=x_flag) \
                + alt.Chart(flag).mark_text(color=red, align="right", dx=-6, y=10, fontSize=11).encode(
                    x=x_flag, text="label:N")
        st.altair_chart(styled(chart, 420), width="stretch")
    else:   # cleared vs not cleared: one small stacked chart per source, on a shared year axis
        for src in chosen:
            part = data[data.source == src]
            if part.empty:
                continue
            long = part.melt(id_vars=["year", "partial"], value_vars=["cleared", "not_cleared"],
                             var_name="status", value_name="murders")
            long["status"] = long.status.map({"cleared": "Cleared", "not_cleared": "Not cleared"})
            colors = alt.Color("status:N", scale=alt.Scale(domain=["Cleared", "Not cleared"],
                                                           range=[source_colors[src], "#E7B8B2"]))
            x = alt.X("year:Q", title=None, scale=alt.Scale(domain=list(span)), axis=alt.Axis(format="d"))
            tips = [alt.Tooltip("year:Q", format="d"), "status:N", "murders:Q"]
            if view == "Line":
                small = alt.Chart(long).mark_line(strokeWidth=2).encode(x=x, y=alt.Y("murders:Q", title=None),
                                                                        color=colors, tooltip=tips)
            elif view == "Area":
                small = alt.Chart(long).mark_area(opacity=0.85).encode(
                    x=x, y=alt.Y("murders:Q", title=None, stack=True), color=colors,
                    order=alt.Order("status:N", sort="descending"), tooltip=tips)
            else:
                small = alt.Chart(long).mark_bar().encode(
                    x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0, labelOverlap="greedy")),
                    y=alt.Y("murders:Q", title=None, stack=True), color=colors,
                    order=alt.Order("status:N", sort="descending"), tooltip=tips)
            html(f'<div class="kicker" style="margin:1rem 0 0 0;color:{source_colors[src]}">{src} · '
                 f'{source_notes[src]}</div>')
            st.altair_chart(styled(small, 200), width="stretch")
    note("<b>How to read it.</b> In line and area views, hollow markers are partial years (the city feed starts June "
         "2014; the Post's 2017 has 45 cases; the FBI's 2025 is still being reported). In bar view, narrow the years "
         "to 2007–2025 to compare sources side by side. The city's clearance is each case's status at "
         "download, so recent years will rise as cases close. The FBI counts a clearance in the year it happens, "
         "even for an older case, which is one reason its rate can run higher.")
    with st.expander("The numbers behind this chart"):
        field = {"Clearance rate": "clearance_pct", "Murders reported": "reported"}.get(measure, "not_cleared")
        table = data.pivot(index="year", columns="source", values=field).reset_index()
        table = table.astype(object).where(table.notna(), "–")
        table["year"] = table.year.astype(int)
        st.caption(f"Values: {'not cleared' if field == 'not_cleared' else measure.lower()}.")
        ruled_table(table.sort_values("year", ascending=False), [c for c in table.columns if c != "year"])
        st.download_button("Download all sources (CSV)", load_text("series_compare.csv"), "series_compare.csv",
                           "text/csv")

    # ---- 02 Best and worst years ----
    section("02", "Best and worst years", "FBI definition, ranked over 1965–2024. 2025 is left out as a partial year.")
    extremes = load_csv("clearance_extremes.csv")
    cols = {"year": "Year", "reported": "Reported", "cleared": "Cleared", "clearance_pct": "Cleared %"}
    c1, c2 = st.columns(2)
    for col, kind, label in ((c1, "highest", "Highest"), (c2, "lowest", "Lowest")):
        rows = extremes[extremes.rank_type == kind].drop(columns="rank_type").rename(columns=cols)
        with col:
            figures([(f'{rows.iloc[0]["Cleared %"]}%', f"{label} · {int(rows.iloc[0].Year)}",
                      f'{int(rows.iloc[0].Cleared)} of {int(rows.iloc[0].Reported)} cleared', kind == "lowest")])
            ruled_table(rows, ["Reported", "Cleared", "Cleared %"], highlight_first=True)

    # ---- 03 The reporting gap ----
    section("03", "The reporting gap", "What Dallas told the FBI against what its own public feed shows. "
            "Switch the chart above to Murders reported to see it year by year.")
    parts = without_title(load_text("reporting_gap.md")).split("\n## ")   # intro, comparison, register
    figures([(f'{gap_summary["full_years_pct"]:.1f}%', "Feed vs FBI, 2015–2024", "share of murders present", True),
             (f'{gap_summary["min_pct"]:.0f}–{gap_summary["max_pct"]:.0f}%', "Range by year", "2014–2025", False),
             (f'{int(gap_summary["quarantined_rows"])}', "Rows quarantined", "impossible service years", False)])
    st.markdown("### " + parts[2])                           # the suspicious-year register
    with st.expander("Year-by-year comparison, explanations and what we could test"):
        st.markdown(parts[0])
        st.markdown("### " + parts[1])

# =====================================================================================
# 02 MAP
# =====================================================================================
if page == "Map":
    header("Washington Post · 2007–2017", "Where Dallas homicides went unsolved",
           "1,567 cases. Red marks a case still open with no arrest; gray marks a case closed, with or without "
           "an arrest.")
    st.iframe(load_text("dallas_map.html"), height=620)
    areas = load_csv("map_areas.csv").set_index("area")   # from geography.py
    se, city, ne = (areas.loc["Southeast and south Dallas"], areas.loc["Citywide"],
                    areas.loc["Northeast: Forest Lane / Audelia corridor"])
    rates = areas.drop("Citywide").open_pct
    section("01", "Where the open cases cluster")
    finding("1", "Southeast and south Dallas", f"{int(se.cases)} of the {int(city.cases):,} cases and "
            f"{se.share_of_all_open:.0f}% of all open cases, with the highest open rate of any area we split out "
            f"({se.open_pct}% vs {city.open_pct}% citywide).")
    finding("2", "Volume, not rate", f"Every area falls between {rates.min():.0f}% and {rates.max():.0f}% open. "
            f"The red is thick where homicides are thick. The Forest Lane / Audelia corridor forms a tight second "
            f"cluster ({int(ne.cases)} cases, {ne.open_pct}% open).")
    table = areas.reset_index().rename(columns={"area": "Area", "cases": "Cases", "open_cases": "Open",
                                                "open_pct": "Open %", "share_of_all_open": "Share of all open %"})
    ruled_table(table, ["Cases", "Open", "Open %", "Share of all open %"])
    note("Areas are our own latitude/longitude boxes (<code>src/geography.py</code>), not city boundaries. "
         "No demographic breakdown is possible: the Post's Dallas file lists victim age, sex and race as "
         "\"Unknown\" on every row.")

# =====================================================================================
# 03 WHAT-IF: the dial, outside factors, the pre-registered factor, the recommendations
# =====================================================================================
if page == "What-If":
    header("Scenarios", "What if…", "Set Dallas's clearance rate yourself, test what moves with murders, and read "
           "what we think the city could track or do differently to lower the homicide rate.")

    section("01", "What if Dallas had held a different clearance rate?")
    base = st.slider("Counterfactual clearance %", 30, 90, 62)
    cf = series.copy()                                     # a copy, so the real series is never changed
    cf["cf_cleared"] = cf.reported * base / 100            # cases each year would have cleared at this rate
    extra = (cf.cf_cleared - cf.cleared).clip(lower=0)     # shortfall per year; years above the rate count 0
    figures([(f"{int(extra.sum()):,}", f"Additional cases cleared, {lo}–{hi}",
              f"if every year had cleared at least {base}%", True)])
    note("<b>A model, not a promise.</b> It treats the clearance rate as a dial and assumes nothing else changes. "
         "It describes outcomes, not effort: it does not say anyone tried less hard. FBI definition of cleared; "
         "2025 is a partial year.")

    section("02", "What moves with Dallas murders?", "Three outside datasets, each lined up with Dallas murders "
            "and clearance year by year: DART ridership, home prices and poverty.")
    factors = load_csv("whatif_factors.csv")
    fits = load_csv("whatif_fits.csv")
    caveats = {
        "dart_riders_m": "More DART riders went with fewer murders, and the pattern holds without the 2020–2021 "
                         "pandemic years. Both may follow how active the city is; it does not show that transit "
                         "prevents killings.",
        "home_price_index": "Home prices rose almost every year while clearance fell, so any two trending series "
                            "will look linked. The index is not adjusted for inflation. Treat this as a warning "
                            "about trends, not a finding.",
        "poverty_pct": "Dallas County poverty, not city poverty, and one number for 2.6 million people. Higher "
                       "poverty went with fewer murders here, the opposite of most expectations, which points to "
                       "shared trends rather than cause.",
    }
    c1, c2 = st.columns(2)
    with c1:
        factor_label = st.selectbox("Outside factor", fits.factor_label.unique())
    with c2:
        outcome_label = st.segmented_control("Compare it with", list(fits.outcome_label.unique()),
                                             default=fits.outcome_label.iloc[0]) or fits.outcome_label.iloc[0]
    fit = fits[(fits.factor_label == factor_label) & (fits.outcome_label == outcome_label)].iloc[0]
    factor, outcome = fit.factor, fit.outcome
    pts = factors[factors.year < 2025].dropna(subset=[factor, outcome])
    value = st.slider(f"Set {factor_label}", float(fit.factor_min), float(fit.factor_max), float(pts[factor].iloc[-1]))
    fitted = fit.intercept + fit.slope * value             # read the value off the fitted line
    unit = "%" if outcome == "clearance_pct" else ""
    figures([(f"{fitted:.0f}{unit}", f"Fitted {outcome_label.lower()}", f"at {factor_label} = {value:,.1f}", True),
             (f"{fit.r:+.2f}", "Correlation r", f"{fit.r_without_2020_2021:+.2f} without 2020–2021", False),
             (f"{fit.p:.3f}", "p-value", f"R² {fit.r2:.2f} · n = {int(fit.n)} years ({int(fit.first_year)}–"
              f"{int(fit.last_year)})", False)])
    line_df = pd.DataFrame({factor: [fit.factor_min, fit.factor_max]})
    line_df[outcome] = fit.intercept + fit.slope * line_df[factor]
    dots = alt.Chart(pts).mark_circle(size=90, opacity=0.95, stroke=ink, strokeWidth=0.6).encode(
        x=alt.X(f"{factor}:Q", title=factor_label.upper(), scale=alt.Scale(zero=False)),
        y=alt.Y(f"{outcome}:Q", title=outcome_label.upper(), scale=alt.Scale(zero=outcome == "clearance_pct")),
        color=alt.Color("year:Q", scale=alt.Scale(range=["#EADFCB", ink]), legend=alt.Legend(format="d", title=None)),
        tooltip=[alt.Tooltip("year:Q", format="d"), f"{factor}:Q", f"{outcome}:Q"])
    labels = alt.Chart(pts[pts.year.isin([pts.year.min(), 2020, pts.year.max()])]).mark_text(
        dx=9, align="left", fontSize=10, color=muted).encode(x=f"{factor}:Q", y=f"{outcome}:Q",
                                                            text=alt.Text("year:Q", format="d"))
    fit_line = alt.Chart(line_df).mark_line(color=red, strokeDash=[5, 4], strokeWidth=1.5).encode(
        x=f"{factor}:Q", y=f"{outcome}:Q")
    marker = alt.Chart(pd.DataFrame({factor: [value], outcome: [fitted]})).mark_point(
        shape="diamond", size=240, filled=True, color=red).encode(x=f"{factor}:Q", y=f"{outcome}:Q")
    st.altair_chart(styled(dots + labels + fit_line + marker, 400), width="stretch")
    note(f"<b>Read with care.</b> {caveats[factor]} Each dot is one year (darker = later); the dashed line is a "
         "straight-line fit and the diamond is your slider value. 2025 is left out as a partial year.")

    section("03", "The factor we pre-registered", "Week 12: our squad locked one hypothesis before seeing the data.")
    writeup = load_text("factor_writeup.md")
    verdict = writeup.split("## Verdict")[1].split("\n## ")[0].strip()   # the verdict paragraph, as written
    html(f'<div class="pull" style="font-size:1.25rem">{verdict}</div>')
    with st.expander("Read the full factor writeup"):
        st.markdown(without_title(writeup))

    section("04", "What could lower the homicide rate", "If Dallas tracked this, or did this differently.")
    intro, *recs = load_text("recommendations.md").split("\n## ")
    note(intro.strip())
    for i, rec in enumerate(recs):
        title, body = rec.split("\n", 1)
        number, title = title.split(". ", 1)
        with st.container(key=f"rec_{i}"):
            html(f'<div class="rec-title"><span>{int(number):02d}</span>{title}</div>')
            st.markdown(body)

# =====================================================================================
# 04 MODEL
# =====================================================================================
if page == "Model":
    header("Washington Post · 2007–2017", "Can the case details predict which killings go unsolved?",
           "Three models, trained on 75% of the cases and graded on the 25% they never saw. None beat a simple "
           "guess, and that is the finding.")
    section("01", "What the decision tree leaned on")
    imp = load_csv("feature_importances.csv")
    imp["feature"] = imp.feature.map({"lon": "Longitude", "lat": "Latitude", "year": "Year",
                                      "month": "Month"}).fillna(imp.feature)   # readable names for the chart
    bars = alt.Chart(imp).mark_bar(color=ink, height=18).encode(
        x=alt.X("importance:Q", title="SHARE OF THE TREE'S DECISIONS", axis=alt.Axis(format=".0%")),
        y=alt.Y("feature:N", title=None, sort="-x"),
        tooltip=["feature:N", alt.Tooltip("importance:Q", format=".2f")])
    values = bars.mark_text(align="left", dx=6, fontSize=11, color=ink).encode(text=alt.Text("importance:Q", format=".2f"))
    st.altair_chart(styled(bars + values, 200), width="stretch")
    section("02", "Scores and what they mean")
    st.markdown(without_title(load_text("model_notes.md")))

# =====================================================================================
# 05 SOURCES: sources, gaps and cleaning, how to use it, further research, reproduce
# =====================================================================================
if page == "Sources":
    header("Method", "Sources, cleaning and what comes next",
           "Where every number comes from, what was wrong with the public data and how we fixed it, and where "
           "this work could go from here.")
    section("01", "Sources")
    st.markdown(without_title(load_text("data_sources.md")))
    section("02", "Gaps in the data, and how we cleaned it")
    st.markdown(load_text("data_gaps.md"))
    section("03", "How this dashboard can be used")
    finding("1", "Residents and reporters", "See whether killings in Dallas get solved, how that has changed since "
            "1965, and where open cases concentrate on the Map page.")
    finding("2", "City council and DPD", "Use the reporting-gap audit and the recommendations as a checklist of "
            "what to start tracking and publishing, and the What-If page to size the problem.")
    finding("3", "Students and researchers", "Every number traces to a script in the public repo. Rerun it, check "
            "our cleaning choices, and pick up a question from the list below.")
    section("04", "Room for further research")
    st.markdown(without_title(load_text("further_research.md")))
    section("05", "Reproduce every number")
    st.code("python -m src.get_data && python -m src.series && python -m src.charts\n"
            "python -m src.casemap && python -m src.fetch_city && python -m src.factor && python -m src.predict\n"
            "python -m src.highlights && python -m src.whatif_data && python -m src.compare\n"
            "python -m src.reporting_gap && python -m src.geography\n"
            "streamlit run src/app.py", language="bash")

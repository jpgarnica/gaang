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
source_notes = {"FBI": "all clearances, 1965–2025",
                "City feed": "all clearances, 2014–2025",
                "City feed (arrest only)": "arrests only, 2014–2025",
                "Washington Post": "arrests only, 2007–2017"}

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
            "The FBI and the city count a case as cleared the same way. The arrests-only lines are stricter: "
            "they count a case only if someone was arrested.")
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
    note("<b>How to read it.</b> Hollow markers are incomplete years: the city feed starts in June 2014, the Post "
         "has only 45 cases for 2017, and the FBI's 2025 count is still coming in. In bar view, narrow the years to "
         "2007–2025 to compare sources side by side. The city shows each case as it stands today, so recent years "
         "will rise as more cases are solved. The FBI credits a solved case to the year it was solved, even if the "
         "killing was years earlier, so its past years don't change later. That is one reason its rate can run "
         "higher, and why a burst of old cases closed in one year can make that year spike.")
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
    section("03", "The reporting gap", "Dallas reports its murder count to the FBI every year. The city also "
            "posts its police records online for anyone to use (the \"City feed\" in the chart above). Both should "
            "list the same murders. They don't: the public records are missing about half of them.")
    parts = without_title(load_text("reporting_gap.md")).split("\n## ")   # intro, comparison, register
    figures([(f'{gap_summary["full_years_pct"]:.1f}%', "Share in the public records",
              "of the murders Dallas reported to the FBI, 2015–2024", True),
             (f'{int(gap_summary["full_years_missing"]):,}', "Murders missing",
              "reported to the FBI but not in the public records, 2015–2024", True),
             (f'{gap_summary["min_pct"]:.0f}–{gap_summary["max_pct"]:.0f}%', "Worst and best year",
              "the share changes a lot from year to year", False)])

    # one pair of bars per year: gray = what Dallas reported to the FBI, red = what the public records show
    gap = load_csv("reporting_gap.csv")                      # year, fbi_reported, city_feed, missing_from_feed
    bars = gap.melt(id_vars=["year", "missing_from_feed"], value_vars=["fbi_reported", "city_feed"],
                    var_name="count", value_name="murders")
    bars["count"] = bars["count"].map({"fbi_reported": "Reported to the FBI", "city_feed": "In the public records"})
    gap_chart = alt.Chart(bars).mark_bar(width={"band": 0.7}).encode(
        x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("murders:Q", title="MURDERS", stack=None),   # bars overlap: red sits in front of gray
        color=alt.Color("count:N", scale=alt.Scale(domain=["Reported to the FBI", "In the public records"],
                                                   range=["#CFC6B8", red]), legend=alt.Legend()),
        order=alt.Order("count:N", sort="descending"),
        tooltip=[alt.Tooltip("year:O"), "count:N", "murders:Q",
                 alt.Tooltip("missing_from_feed:Q", title="missing")])
    st.altair_chart(styled(gap_chart, 300), width="stretch")
    note("<b>How to read it.</b> The gray bar is every murder Dallas reported to the FBI that year. The red bar is "
         "how many of them show up in the city's public records. The gray above the red is murders the public can't "
         "see. Anyone counting murders from the public records, such as a reporter or a neighborhood group, sees "
         "about half of them. 2014 is a partial year (the public records start in June), and the FBI's 2025 count is "
         "still coming in.")
    with st.expander("Why might the public records be missing murders?"):
        st.markdown("**Possible reasons.**" + parts[1].split("**Possible reasons.**")[1])

    # ---- 04 The FBI years that need explaining ----
    section("04", "Years in the FBI numbers that need explaining", "Years where Dallas's FBI clearance rate jumps or "
            "drops in a way the record alone can't explain. Keep them in mind when reading the clearance chart in section 01.")
    st.markdown(parts[2].split("\n", 1)[1])                  # the register table, without its heading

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
    finding("2", "More killings, not worse odds", f"Every area leaves between {rates.min():.0f}% and {rates.max():.0f}% "
            f"of its cases open. The red is thickest where the most killings happen. The Forest Lane / Audelia corridor forms a tight second "
            f"cluster ({int(ne.cases)} cases, {ne.open_pct}% open).")
    table = areas.reset_index().rename(columns={"area": "Area", "cases": "Cases", "open_cases": "Open",
                                                "open_pct": "Open %", "share_of_all_open": "Share of all open %"})
    ruled_table(table, ["Cases", "Open", "Open %", "Share of all open %"])
    note("The areas are rough boxes we drew on the map (<code>src/geography.py</code>), not official city "
         "boundaries. We can't break this down by age, sex or race: the Post's Dallas file lists all three as "
         "\"Unknown\" on every case.")

# =====================================================================================
# 03 WHAT-IF: a nighttime curfew, then the recommendations
# =====================================================================================
if page == "What-If":
    header("Scenarios", "What if Dallas had a nighttime curfew?",
           "Pick the hours and the nights. The page counts how many Dallas murders happened inside that window, "
           "then lets you set how many of them a curfew might prevent.")

    section("01", "Set the curfew", "City of Dallas police incident feed, 2015–2025 (full years), by the hour "
            "each killing began.")
    by_hour = load_csv("murders_by_hour.csv")             # year, night, hour, murders (from curfew_data.py)
    unknown = int(load_csv("curfew_notes.csv").value[0])  # murders with no usable time, left out
    nights_all = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    hours = list(range(24))


    def clock(h: int) -> str:
        return f"{12 if h % 12 == 0 else h % 12} {'am' if h < 12 else 'pm'}"   # 0 -> "12 am", 23 -> "11 pm"


    c1, c2 = st.columns(2)
    with c1:
        start = st.selectbox("Curfew starts", hours, index=23, format_func=clock)
    with c2:
        end = st.selectbox("Curfew ends", hours, index=6, format_func=clock)
    nights = st.pills("Nights it applies", nights_all, selection_mode="multi", default=nights_all,
                      format_func=lambda d: f"{d} night")
    prevent = st.slider("Share of curfew-hour murders a curfew might prevent (%)", 0, 100, 10)

    # the hours inside the curfew; an overnight curfew wraps past midnight (11 pm-6 am = 23, 0, 1 ... 5)
    if start == end:
        window = []                                        # no curfew at all
    elif start < end:
        window = list(range(start, end))
    else:
        window = list(range(start, 24)) + list(range(0, end))

    years = by_hour.year.nunique()                         # 11 full years
    total = by_hour.murders.sum()                          # every murder with a known time
    inside = by_hour[by_hour.hour.isin(window) & by_hour.night.isin(nights)].murders.sum()
    per_year = inside / years
    prevented = per_year * prevent / 100

    if not window or not nights:
        note("Pick a start time different from the end time, and at least one night.")
    figures([(f"{inside:,}", f"Murders in curfew hours, 2015–2025", f"{clock(start)} to {clock(end)}", True),
             (f"{100 * inside / total:.1f}%", "Share of all murders", f"of {total:,} with a known time", False),
             (f"{per_year:.1f}", "Per year, on average", f"over {years} years", False),
             (f"{prevented:.1f}", "Murders prevented per year", f"if a curfew stopped {prevent}% of them", True)])

    # one bar per hour of the day, curfew hours in red
    chart_data = by_hour[by_hour.night.isin(nights)].groupby("hour", as_index=False).murders.sum()
    chart_data["label"] = chart_data.hour.map(clock)
    chart_data["in curfew"] = chart_data.hour.isin(window)
    bars = alt.Chart(chart_data).mark_bar(width={"band": 0.8}).encode(
        x=alt.X("label:N", title=None, sort=[clock(h) for h in hours], axis=alt.Axis(labelAngle=-45)),
        y=alt.Y("murders:Q", title="MURDERS, 2015–2025"),
        color=alt.condition("datum['in curfew']", alt.value(red), alt.value("#CFC6B8")),
        tooltip=[alt.Tooltip("label:N", title="hour"), "murders:Q"])
    st.altair_chart(styled(bars, 340), width="stretch")
    note("<b>A model, not a promise.</b> The prevention slider is an assumption, not a measured effect. It treats "
         "every curfew-hour murder as equally preventable and assumes nothing else changes; in reality some violence "
         "would move to other hours or indoors. The curfew applies to everyone, since the city data has no ages. "
         f"Counts come from the city's public feed, which holds about half the murders Dallas reports to the FBI, so "
         f"true numbers are higher. Times are when the offense began; {unknown} murders recorded at exactly "
         "12:00 am (an unknown time) are left out. A 2 am killing counts toward the night before.")

    section("02", "What could lower the homicide rate", "If Dallas tracked this, or did this differently.")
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
    header("Washington Post · 2007–2017", "Can a computer predict which killings go unsolved?",
           "We built three models that learn from past cases. Each studied three-quarters of the cases, then "
           "guessed the outcome of the rest. None did better than simply guessing that every case was solved, "
           "and that is the finding.")
    section("01", "What the decision tree paid attention to", "The tree had four facts about each case. This is how "
            "much it relied on each one. Longitude is east–west position; latitude is north–south.")
    imp = load_csv("feature_importances.csv")
    imp["feature"] = imp.feature.map({"lon": "Longitude", "lat": "Latitude", "year": "Year",
                                      "month": "Month"}).fillna(imp.feature)   # readable names for the chart
    bars = alt.Chart(imp).mark_bar(color=ink, height=18).encode(
        x=alt.X("importance:Q", title="HOW MUCH THE TREE RELIED ON IT", axis=alt.Axis(format=".0%")),
        y=alt.Y("feature:N", title=None, sort="-x"),
        tooltip=["feature:N", alt.Tooltip("importance:Q", format=".0%")])
    values = bars.mark_text(align="left", dx=6, fontSize=11, color=ink).encode(text=alt.Text("importance:Q", format=".0%"))
    st.altair_chart(styled(bars + values, 200), width="stretch")
    section("02", "How well they did")
    st.markdown(without_title(load_text("model_notes.md")))

# =====================================================================================
# 05 SOURCES: sources, gaps and cleaning, how to use it, further research, reproduce
# =====================================================================================
if page == "Sources":
    header("Method", "Sources, cleaning and what comes next",
           "Where every number comes from, what was wrong with the public data and how we fixed it, and what "
           "to study next.")
    section("01", "Sources")
    st.markdown(without_title(load_text("data_sources.md")))
    section("02", "Gaps in the data, and how we cleaned it")
    st.markdown(load_text("data_gaps.md"))
    section("03", "How this dashboard can be used")
    finding("1", "Residents and reporters", "See whether killings in Dallas get solved, how that has changed since "
            "1965, and where open cases concentrate on the Map page.")
    finding("2", "City council and DPD", "Use the reporting-gap audit and the recommendations as a checklist of "
            "what to start tracking and publishing, and the What-If page to test a curfew idea before debating it.")
    finding("3", "Students and researchers", "Every number traces to a script in the public repo. Rerun it, check "
            "our cleaning choices, and pick up a question from the list below.")
    section("04", "Room for further research")
    st.markdown(without_title(load_text("further_research.md")))
    section("05", "Reproduce every number")
    st.code("python -m src.get_data && python -m src.series && python -m src.charts\n"
            "python -m src.casemap && python -m src.fetch_city && python -m src.factor && python -m src.predict\n"
            "python -m src.highlights && python -m src.whatif_data && python -m src.compare\n"
            "python -m src.curfew_data\n"
            "python -m src.reporting_gap && python -m src.geography\n"
            "streamlit run src/app.py", language="bash")

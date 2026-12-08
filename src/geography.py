# src/geography.py
# Finals deliverable support: where open (no-arrest) cases concentrate on the week 10 map.
# The dashboard's two map observations read their numbers from reports/map_areas.csv.
# Run after python -m src.get_data:  python -m src.geography
import pandas as pd   # bring in pandas, nicknamed pd

w = pd.read_csv("data/wapo_dallas.csv")                   # 1,567 cases, 2007-2017
w["open"] = w.disposition == "Open/No arrest"             # the orange dots on the map


# Five rough areas, drawn as latitude/longitude boxes around downtown (32.77, -96.80).
# These are our own boxes for describing the map, not official city boundaries.
def area(row) -> str:
    if 32.89 <= row.lat <= 32.94 and -96.76 <= row.lon <= -96.70:
        return "Northeast: Forest Lane / Audelia corridor"
    if row.lat < 32.77 and row.lon > -96.80:
        return "Southeast and south Dallas"
    if row.lat < 32.77:
        return "Oak Cliff and southwest"
    if row.lat >= 32.86 and row.lon < -96.76:
        return "North and northwest"
    return "Central, east and other"


w["area"] = w.apply(area, axis=1)                         # label every case with its area
areas = w.groupby("area").agg(cases=("uid", "count"), open_cases=("open", "sum"))
areas["open_pct"] = (100 * areas.open_cases / areas.cases).round(1)              # open rate in the area
areas["share_of_all_open"] = (100 * areas.open_cases / areas.open_cases.sum()).round(1)   # its slice of all open
areas = areas.sort_values("open_cases", ascending=False).reset_index()
citywide = pd.DataFrame([{"area": "Citywide", "cases": len(w), "open_cases": int(w.open.sum()),
                          "open_pct": round(100 * w.open.mean(), 1), "share_of_all_open": 100.0}])
areas = pd.concat([areas, citywide], ignore_index=True)   # citywide row last, for comparison
areas.to_csv("reports/map_areas.csv", index=False)        # the Map page reads this
print(areas.to_string(index=False))

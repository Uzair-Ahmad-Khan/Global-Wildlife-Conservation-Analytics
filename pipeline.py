"""Clean and validate the CSVs, then export Excel, SQL inserts and dashboard data."""
import json, sys
import pandas as pd
from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

RISK = {"LC": 1, "NT": 2, "VU": 3, "EN": 4, "CR": 5, "EW": 6, "EX": 7}

sp = pd.read_csv("data/species.csv", dtype={"iucn_year": "Int64"})
pop = pd.read_csv("data/population.csv").drop_duplicates(["species_id", "year", "scope"])
assert sp.iucn_code.isin(RISK).all(), "Unknown IUCN code"
assert pop[["year", "estimate", "source", "url"]].notna().all().all(), "Every estimate needs a year and source"
assert pop.species_id.isin(sp.id).all(), "Population row without a species"
sp["risk_score"] = sp.iucn_code.map(RISK)
pop = pop.sort_values(["species_id", "year"])

if "--gbif" in sys.argv:  # occurrence records show distribution data, NOT population
    import requests
    def records(name):
        m = requests.get("https://api.gbif.org/v1/species/match", params={"name": name}, timeout=30).json()
        r = requests.get("https://api.gbif.org/v1/occurrence/search",
                         params={"taxonKey": m["usageKey"], "limit": 0}, timeout=30)
        return r.json()["count"]
    sp["gbif_records"] = sp.scientific_name.map(records)

def clean(df):
    return json.loads(df.to_json(orient="records"))

import re
from pathlib import Path
page = Path("dashboard/index.html")
payload = json.dumps({"species": clean(sp), "population": clean(pop)})
page.write_text(re.sub(r"/\*DATA\*/.*?/\*END\*/", lambda m: "/*DATA*/" + payload + "/*END*/", page.read_text(encoding="utf-8")), encoding="utf-8")

def sql(v):
    return "NULL" if v is None else "'" + str(v).replace("'", "''") + "'"
with open("sql/data.sql", "w") as f:
    for table, df in (("species", sp.drop(columns=["risk_score", "gbif_records"], errors="ignore")), ("population", pop)):
        for row in clean(df):
            f.write(f"INSERT INTO {table} ({','.join(row)}) VALUES ({','.join(map(sql, row.values()))});\n")

path = "reports/wildlife_report.xlsx"
with pd.ExcelWriter(path, engine="openpyxl") as w:
    sp.to_excel(w, sheet_name="Species", index=False)
    pop.to_excel(w, sheet_name="Population", index=False)
wb = load_workbook(path)
s = wb.create_sheet("Summary", 0)
s.append(["IUCN category", "Species count"])
col = chr(65 + list(sp.columns).index("iucn_code"))
for i, code in enumerate(RISK, start=2):
    s.append([code, f"=COUNTIF(Species!${col}$2:${col}$1000,A{i})"])
chart = BarChart()
chart.title = "Species by IUCN category"
chart.add_data(Reference(s, min_col=2, min_row=1, max_row=8), titles_from_data=True)
chart.set_categories(Reference(s, min_col=1, min_row=2, max_row=8))
chart.legend = None
chart.roundedCorners = False
chart.title.overlay = False
chart.x_axis.delete = chart.y_axis.delete = False
s.add_chart(chart, "D2")
for ws in wb:
    ws.freeze_panes = "A2"
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name="Arial", bold=c.row == 1, color="FFFFFF" if c.row == 1 else "000000")
            if c.row == 1: c.fill = PatternFill("solid", fgColor="14453D")
    for column in ws.columns:
        ws.column_dimensions[column[0].column_letter].width = min(45, max(len(str(c.value or "")) for c in column) + 3)
wb.save(path)
print(f"OK: {len(sp)} species, {len(pop)} population records")

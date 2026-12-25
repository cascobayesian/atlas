#!/usr/bin/env python3
"""Spain census overlay for the country page: assets/countries/<key>_us.json (see build_country_us.py).

Units are the 36,459 secciones censales of the July 2023 Congreso election (data/<key>/data.json, written on the HPC by
Spain/code/14_atlas_export.R). Measures are matched by sección code in Spain/code/07_census.R (data/census_secc.csv):
INE Censo 2021 "Indicadores para secciones censales" (population, 65+, foreign nationals, born abroad, higher education
among 16+, unemployment among the active) and INE's Atlas de distribución de renta de los hogares (net mean income per
person, 2023, else 2022 or 2021). The census publishes shares, not counts, so each topic is a two-way split. Secciones
whose code is not in the 2021 census have no data (gray).

    python3 scripts/build_country_us_spain.py [key ...]      (default: spain)
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def spain(key):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["cusec"].zfill(10): r for r in read_csv(os.path.join(C, "Spain", "data", "census_secc.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]

    def two(k, t, a, b, colours, col):
        return dict(k=k, t=t, cats=[[a[0], a[1], colours[0]], [b[0], b[1], colours[1]]]), (k, col, a[0], b[0])
    spec = [
        two("birth", "Place of birth (2021)", ("spain", "Born in Spain"), ("abroad", "Born abroad"), ("#CFCAC0", "#1D4580"), "born_abroad"),
        two("nation", "Nationality (2021)", ("es", "Spanish"), ("foreign", "Foreign"), ("#CFCAC0", "#B2182B"), "foreign"),
        two("age", "Age (2021)", ("u65", "Under 65"), ("o65", "65 and over"), ("#CFCAC0", "#A6611A"), "age65"),
        two("education", "Education, residents 16+ (2021)", ("other", "Below higher education"), ("higher", "Higher education"), ("#CFCAC0", "#1F78B4"), "higher_ed"),
        two("labour", "Labour force (2021)", ("emp", "Employed"), ("unemp", "Unemployed"), ("#CFCAC0", "#B2182B"), "unemp"),
    ]
    topics = [s[0] for s in spec]

    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {}
        for k, col, a, b in (s[1] for s in spec):
            x = num(r.get(col))
            if x is None or not 0 <= x <= 100: continue
            o[k] = {a: 100 - x, b: x}
        return o

    vals = {"income": [None if r is None or num(r.get("income")) is None else round(num(r["income"])) for r in R],
            "abroad": [None if r is None or num(r.get("born_abroad")) is None else round(num(r["born_abroad"]), 1) for r in R],
            "higher": [None if r is None or num(r.get("higher_ed")) is None else round(num(r["higher_ed"]), 1) for r in R]}
    VIRIDIS = ["#440154", "#3B528B", "#21908C", "#5DC863", "#D8E219"]
    MAGMA = ["#2C115F", "#721F81", "#B73779", "#F1605D", "#FCA636"]
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="abroad", t="Born abroad", kind="val", rank=True, lo=0, hi=100, stops=MAGMA, suffix="%",
             ticks=[3.0, 5.0, 8.0, 12.0, 16.0, 22.0, 30.0],
             h="Residents born outside Spain (2021), coloured by rank among the secciones", tip="<b>{v}%</b> of residents born abroad"),
        dict(k="higher", t="Higher education", kind="val", rank=True, lo=0, hi=100, stops=VIRIDIS, suffix="%",
             ticks=[10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0],
             h="Residents 16+ with higher (tertiary) education (2021), coloured by rank among the secciones",
             tip="<b>{v}%</b> of residents 16+ with higher education"),
        dict(k="age65", t="Aged 65 and over", kind="ramp", topic="age", cats=["o65"], max=40, stops=RB_RAMP,
             h="Residents aged 65 and over (2021)", tip="of residents 65 or older"),
        dict(k="unemp", t="Unemployment", kind="ramp", topic="labour", cats=["unemp"], max=30, stops=RB_RAMP,
             h="Unemployed, share of the active population (2021)", tip="of the active population unemployed"),
        dict(k="income", t="Income per person", kind="val", rank=True, lo=0, hi=100, stops=RB_RAMP, prefix="€", suffix="",
             ticks=[9000.0, 11000.0, 13000.0, 15000.0, 18000.0, 22000.0],
             h="Net mean income per person (INE ADRH, 2023 or the latest year), coloured by rank among the secciones",
             tip="<b>€{v}</b> net income per person"),
    ]
    note = ("Congreso candidature votes by sección censal (Ministerio del Interior) on the July 2023 secciones; birthplace, nationality, age, "
            "education and labour force from INE&rsquo;s Censo 2021 indicators for secciones censales, income from INE&rsquo;s Atlas de "
            "distribución de renta de los hogares, matched by sección code; shares are population-weighted over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Gray: no census data for the sección (its code is not in the 2021 census).",
          vals=vals, cols=3)


if __name__ == "__main__":
    for k in sys.argv[1:] or ["spain"]:
        spain(k)

#!/usr/bin/env python3
"""Finland census overlay for the country page: assets/countries/finland_us.json (see build_country_us.py).

Units are the 293 mainland municipalities of the 2023 division (data/finland/data.json; Åland not fitted). The table
data/atlas_census_fi.csv in the Finland project is written by code/atlas_export_finland.R from:
  population and age groups on 31 December 2023 (geo.stat.fi vaestoalue:kunta_vaki2023);
  language (Swedish- and foreign-language speakers), religious community and foreign background, 2023
  (Statistics Finland StatFin vaerak 11ra; data/demog_municipal_2023.csv, code/05_demog_table.R);
  education of residents 15+ (Kuntien avainluvut 2023 release, values for 2022).
Pertunmaa (merged into Mäntyharju in 2026) is missing from the 2026-division table 11ra: no language, religion or
background for it (age and education are there).

    python3 scripts/build_country_us_finland.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Finland")


def finland():
    key = "finland"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["join_id"]: r for r in read_csv(os.path.join(P, "data/atlas_census_fi.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]

    topics = [
        dict(k="language", t="Language (2023)", cats=[["fi", "Finnish or Sami", "#CFCAC0"], ["sv", "Swedish", "#1F78B4"],
                                                      ["xx", "Foreign language", "#F2A900"]]),
        dict(k="religion", t="Religious community (2023)", cats=[["luth", "Evangelical Lutheran", "#5E91CC"],
                                                                ["oth", "Other religious community", "#8E6BB8"],
                                                                ["none", "None", "#CFCAC0"]]),
        dict(k="education", t="Highest education, residents 15+ (2022)", cats=[[c, l, col] for (c, l), col in zip(
            [("basic", "Basic or none"), ("sec", "Upper secondary"), ("ter", "Tertiary")], ramp(3))]),
        dict(k="background", t="Background (2023)", cats=[["fin", "Finnish background", "#CFCAC0"],
                                                          ["for", "Foreign background", "#1D4580"]]),
        dict(k="age", t="Age (31 December 2023)", cats=[["a0", "Under 15", "#9ECAE1"], ["a15", "15&ndash;64", "#CFCAC0"],
                                                        ["a65", "65 and over", "#8C510A"]]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: num(r[c])
        o = {}
        sv, xx = f("swedish_pct"), f("foreign_lang_pct")
        if None not in (sv, xx):
            o["language"] = composition(r, [("fi", lambda r: 100 - sv - xx), ("sv", lambda r: sv), ("xx", lambda r: xx)])
        o["religion"] = composition(r, [("luth", lambda r: f("lutheran_pct")), ("oth", lambda r: f("other_relig_pct")),
                                        ("none", lambda r: f("no_relig_pct"))])
        us, te = f("upper_sec_pct"), f("tertiary_pct")                       # upper_sec_pct = at least upper secondary
        if None not in (us, te):
            o["education"] = composition(r, [("basic", lambda r: 100 - us), ("sec", lambda r: us - te), ("ter", lambda r: te)])
        if f("foreign_bg_pct") is not None:
            o["background"] = dict(fin=100 - f("foreign_bg_pct"), **{"for": f("foreign_bg_pct")})
        o["age"] = composition(r, [("a0", lambda r: f("a0_14")), ("a15", lambda r: f("a15_64")), ("a65", lambda r: f("a65"))])
        return {k: x for k, x in o.items() if x is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="religion", t="Religion", kind="mix", topic="religion", colors=["#F2C200", "#8E3BB8", "#5E91CC"], relative=1,
             h="Religious community, against Finland as a whole",
             note="Colours mix Evangelical Lutheran members, other religious communities and the unaffiliated, each weighed against its national share (2023)."),
        dict(k="swedish", t="Swedish speakers", kind="ramp", topic="language", cats=["sv"], max=60, stops=RB_RAMP,
             h="Residents whose registered language is Swedish (2023)", tip="of residents Swedish-speaking"),
        dict(k="tertiary", t="Tertiary education", kind="ramp", topic="education", cats=["ter"], max=40, stops=RB_RAMP,
             h="Tertiary qualification, residents 15+ (2022)", tip="of residents 15+ with a tertiary qualification"),
    ]
    note = ("Eduskunta party votes from Statistics Finland (StatFin 13sw), moved onto the 2023 municipalities; age and residents from "
            "Statistics Finland&rsquo;s population on 31 December 2023 (geo.stat.fi); language, religious community and foreign background from "
            "StatFin 11ra (2023); education from the municipal key figures (Kuntien avainluvut, 2022 values), summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Gray: no data (Pertunmaa has no 2023 language, religion or background figures in the 2026-division tables).")


if __name__ == "__main__":
    finland()

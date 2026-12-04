#!/usr/bin/env python3
"""Japan's census overlay for the country page: assets/countries/japan_us.json, in the design of build_country_us.py's
canada() / germany(). Reads the 2020 census counts per model location written by the Japan project's
model/atlas_export_atlas_panel.R (data/jp_census2020_atlas_topics.csv), in data/japan/data.json order.

    python3 scripts/build_country_us_japan.py          (from the atlas repo)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


SH_LO, SH_HI, SH_TICKS = 1, 100, [1, 3, 10, 30, 100]   # shrines / temples per 10,000 residents


def japan():
    key = "japan"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["location_id"]: r for r in read_csv(os.path.join(C, "Japan/data/jp_census2020_atlas_topics.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]
    topics = [
        dict(k="age", t="Age (residents 15 and over)", cats=[["a15_39", "15–39", "#8FB8D6"], ["a40_64", "40–64", "#4A8CC2"], ["a65", "65 and over", "#1D4F91"]]),
        dict(k="educ", t="Last school completed (25 and over)", cats=[["ed_basic", "Elementary or junior high", "#E3ECF5"], ["ed_high", "High school", "#A9BCD6"],
                                                                     ["ed_junior", "Junior college or kōsen", "#5E7FAE"], ["ed_univ", "University or graduate school", "#1D4580"]]),
        dict(k="industry", t="Industry of the employed", cats=[["primary", "Farming, forestry, fishing", "#33A02C"], ["secondary", "Manufacturing, construction, mining", "#E31A1C"],
                                                               ["tertiary", "Services", "#1F78B4"]]),
        dict(k="nation", t="Nationality", cats=[["jp", "Japanese", "#CFCAC0"], ["foreign", "Foreign nationals", "#1D4580"]]),
    ]
    parts = {T["k"]: [(c[0], (lambda k: lambda r: num(r[k]))(c[0])) for c in T["cats"]] for T in topics if T["k"] != "nation"}

    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        tot, fo = num(r["nat_total"]), num(r["foreign"])
        if tot and fo is not None: o["nation"] = dict(jp=100 * (tot - fo) / tot, foreign=100 * fo / tot)
        return {k: x for k, x in o.items() if x is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        # services left out of the colours: grey near Japan's shares, green where farming stands out (three times the national
        # share or more), red where industry does (a fifth above or more), brown where both; deeper the further above
        dict(k="industry", t="Industry", kind="excess", topic="industry", cats=["primary", "secondary"], lo=[3.0, 1.2], hi=[10.0, 1.7],
             colors=dict(base="#cfcfcf", a="#2E9E3A", b="#D7301F", both="#8C5A2B"),
             h="Farming and industry against Japan as a whole (services left out)",
             labels=["Near the Japanese average", "Farming, forestry, fishing above average", "Manufacturing, construction, mining above average", "Both above average"]),
        dict(k="educ", t="University degree", kind="ramp", topic="educ", cats=["ed_univ"], max=45, stops=RB_RAMP,
             h="Residents 25 and over whose last school was a university or graduate school", tip="of residents 25+ with a university degree"),
        dict(k="age", t="Aged 65 and over", kind="ramp", topic="age", cats=["a65"], max=60, stops=RB_RAMP,
             h="Residents aged 65 and over, as a share of those 15 and over", tip="of residents 15+ aged 65 and over"),
        # shrine and temple symbols of the GSI base map (Japan project's model/gsi_worship.R, model/shrines.R), per 10,000 residents, log scale
        dict(k="shinto", t="Shinto shrines", kind="val", lo=SH_LO, hi=SH_HI, log=True, stops=RB_RAMP, ticks=SH_TICKS,
             h="Shinto shrines (jinja) per 10,000 residents (GSI base map, log scale)", tip="<b>{v}</b> Shinto shrines per 10,000 residents"),
        dict(k="buddhist", t="Buddhist temples", kind="val", lo=SH_LO, hi=SH_HI, log=True, stops=RB_RAMP, ticks=SH_TICKS,
             h="Buddhist temples (tera) per 10,000 residents (GSI base map, log scale)", tip="<b>{v}</b> Buddhist temples per 10,000 residents"),
    ]
    sh = {r["location_id"]: r for r in read_csv(os.path.join(C, "Japan/data/jp_shrines_temples_gsi_locations.csv"))}
    rate = lambda k: [None if sh.get(i) is None or num(sh[i][k + "_per10k"]) is None else round(num(sh[i][k + "_per10k"]), 1) for i in ids]
    vals = dict(shinto=rate("shinto"), buddhist=rate("buddhist"))
    note = ("PR votes from the Ministry of Internal Affairs and Communications&rsquo; municipal returns; age, education, industry and nationality "
            "from the 2020 census (e-Stat municipality tables; &ldquo;not stated&rdquo; and unclassifiable left out); Shinto shrines and "
            "Buddhist temples are the 神社 and 寺院 symbols of the GSI base map (国土地理院 vector tiles), counted per 10,000 residents of 2020, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Gray: no data (Futaba, Fukushima, had no residents in 2020).", vals=vals)


if __name__ == "__main__":
    japan()

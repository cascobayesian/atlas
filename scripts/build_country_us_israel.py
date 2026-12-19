#!/usr/bin/env python3
"""Israel census overlay for the country pages: assets/countries/<key>_us.json (see build_country_us.py), for every Israel key
whose data bundle exists (israel = K21-K25 3% fit; israel_1pct, israel_all, israel_all_1pct its variants).

Units are 2011 CBS statistical areas (data/<key>/data.json, units.id = sa2011). Measures from
Israel/realign_2011/output/final_datasets/il_sa2011_demographics.csv (scripts/09_demographics.R): 2022 census by SA via the
data.gov.il datastore (religion and religiosity are the shares of residents living in census units of each majority religion /
modal household religiosity; Jewish origin by continent; academic degree; born abroad), and the CBS 2019 socio-economic index
(SAs in municipalities and local councils only). Residents: GHSL 2020 (as data.json).

    python3 scripts/build_country_us_israel.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

REL = [["jewish", "Jewish", "#1D4F91"], ["muslim", "Muslim", "#2E9E3A"], ["christian", "Christian", "#8E3BB8"],
       ["druze", "Druze", "#E6AB02"], ["other", "Other or unclassified", "#9A9A9A"]]
RLG = [["haredi", "Haredi", "#111111"], ["religious", "Religious", "#7B5E3B"], ["traditional", "Traditional", "#D9A441"],
       ["secular", "Secular", "#8FB8D6"], ["other", "Other or unknown", "#CFCAC0"]]
ORIG = [["israel", "Israel (2nd generation)", "#CFCAC0"], ["asia", "Asia", "#E4572E"], ["africa", "Africa", "#F3A712"],
        ["europe", "Europe", "#1D4F91"], ["america", "America, Oceania", "#4A8CC2"]]
SRC = os.path.join(C, "Israel/realign_2011/output/final_datasets/il_sa2011_demographics.csv")


def israel(key):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    pop = [p or 0 for p in D["units"]["pop"]]
    dm = {r["sa2011"]: r for r in read_csv(SRC)}
    R = [dm.get(i) for i in ids]
    topics = [
        dict(k="religion", t="Religion, 2022 census", cats=REL),
        dict(k="religiosity", t="Religiosity, 2022 census", cats=RLG),
        dict(k="origin", t="Origin of Jewish residents, 2022 census", cats=ORIG),
        dict(k="education", t="Education, 2022 census", cats=[["noacad", "No academic degree", "#CFCAC0"], ["acad", "Academic degree", "#1D4F91"]]),
        dict(k="born", t="Birthplace of Jewish residents", cats=[["il", "Born in Israel", "#CFCAC0"], ["abroad", "Born abroad", "#1D4F91"]]),
    ]

    def norm(d):
        s = sum(d.values())
        return {k: 100 * x / s for k, x in d.items()} if s > 0 else None

    def comp(i):
        r = R[i]
        if r is None: return {}
        g = lambda c: num(r.get(c))
        o = {}
        rel = [g("relmaj_%s_share" % c) for c in ("jewish", "muslim", "christian", "druze", "other")]
        if None not in rel: o["religion"] = norm(dict(zip(("jewish", "muslim", "christian", "druze", "other"), rel)))
        rg = [g("religiosity_%s_share" % c) for c in ("haredi", "religious", "traditional", "secular", "other")]
        if None not in rg: o["religiosity"] = norm(dict(zip(("haredi", "religious", "traditional", "secular", "other"), rg)))
        og = [g("orig_%s_pct" % c) for c in ("israel", "asia", "africa", "europe", "america")]
        if None not in og: o["origin"] = norm(dict(zip(("israel", "asia", "africa", "europe", "america"), og)))
        if g("acad_pct") is not None: o["education"] = dict(acad=g("acad_pct"), noacad=100 - g("acad_pct"))
        if g("jews_born_abroad_pct") is not None: o["born"] = dict(abroad=g("jews_born_abroad_pct"), il=100 - g("jews_born_abroad_pct"))
        return {k: x for k, x in o.items() if x is not None}

    panels = [   # two rows of three
        dict(k="nonjew", t="Arab and Druze areas", kind="ramp", topic="religion", cats=["muslim", "christian", "druze"], max=100, stops=RB_RAMP,
             h="Residents in census units of Muslim, Christian or Druze majority, 2022", tip="in Muslim, Christian or Druze-majority census units"),
        dict(k="haredi", t="Haredi", kind="ramp", topic="religiosity", cats=["haredi"], max=100, stops=RB_RAMP,
             h="Residents in census units whose households are mostly Haredi, 2022", tip="in mostly Haredi census units"),
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="mizrahi", t="Mizrahi origin", kind="ramp", topic="origin", cats=["asia", "africa"], max=60, stops=RB_RAMP,
             h="Jewish residents of Asian or African origin, 2022 census", tip="of Jewish residents of Asian or African origin"),
        dict(k="acad", t="Academic degree", kind="ramp", topic="education", cats=["acad"], max=60, stops=RB_RAMP,
             h="Residents with an academic degree, 2022 census", tip="with an academic degree"),
        dict(k="se", t="Socio-economic index", kind="val", lo=-2, hi=2, stops=RB_RAMP, ticks=[-2, -1, 0, 1, 2],
             h="CBS socio-economic index 2019 (SAs of municipalities and local councils; grey: regional councils)",
             tip="<b>{v}</b> on the CBS 2019 socio-economic index"),
    ]
    vals = dict(se=[None if r is None or num(r.get("se_index_2019")) is None else round(num(r["se_index_2019"]), 2) for r in R])
    note = ("Knesset votes from the Central Elections Committee&rsquo;s ballot-box results (the Yoavfried/israel-election-map data release), moved onto the "
            "2011 statistical areas; religion, religiosity, origin, education and birthplace from the 2022 census by statistical area (CBS, via data.gov.il; "
            "religion and religiosity are shares of residents living in census units of each majority religion or modal household religiosity), and the "
            "CBS 2019 socio-economic index, summed over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too.", vals=vals, cols=3)


VARIANT = {   # key: (K, data, why) -- the page records of the second fits, reached by the buttons of assets/country.js VARIANTS
    "israel_1pct": (19, "2,873 statistical areas (2011), five Knesset elections April 2019–2022",
                    "K = 19, the 1% rule taken strictly (every K up to 19 has all blocs at 1% of areas or more; best of 10 starts)"),
    "israel_all": (11, "3,072 statistical areas (2011), ten Knesset elections 2006–2026 (2026 uncertified)",
                   "K = 11 by the 3% rule (best of 10 starts at each K = 2–30)"),
    "israel_all_1pct": (15, "3,072 statistical areas (2011), ten Knesset elections 2006–2026 (2026 uncertified)",
                        "K = 15, the 1% rule taken strictly (best of 10 starts at each K = 2–30)"),
}


def variant_pages():
    c = json.load(open(os.path.join(REPO, "assets", "countries", "israel.json"), encoding="utf-8"))
    for key, (k, data, why) in VARIANT.items():
        if not os.path.exists(os.path.join(REPO, "data", key, "data.json")): continue
        v = dict(key=key, title=c["title"], k=k, kShade=c.get("kShade", 4), model=c["model"], data=data, why=why, unit=c["unit"], panels=True)
        json.dump(v, open(os.path.join(REPO, "assets", "countries", f"{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    keys = sys.argv[1:] or [k for k in ("israel", "israel_1pct", "israel_all", "israel_all_1pct")
                            if os.path.exists(os.path.join(REPO, "data", k, "data.json"))]
    for k in keys:
        israel(k)
    if os.path.exists(os.path.join(REPO, "assets", "countries", "israel.json")):
        variant_pages()

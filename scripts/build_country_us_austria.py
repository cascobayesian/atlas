#!/usr/bin/env python3
"""Austria census overlay for the country page: assets/countries/austria_us.json (see build_country_us.py).

Units are the 2,114 Gemeinden of the 1 January 2026 map, Vienna as its 23 districts (data/austria/data.json). Measures come
from Statistik Austria open data, put on the 2026 map by model/census_gem2026.R in the Austria project
(data/national/census_gem2026.csv):
  population and age groups on 1 January 2026 (OGD_bevstandjbab2002_BevStand_2026);
  foreign citizens, unemployment rate (15+) and highest completed education (15+) from the Abgestimmte Erwerbsstatistik,
  reference date 31 October 2024 (OGDEXT_AEST_GEMTAB_1).

    python3 scripts/build_country_us_austria.py [key ...]   (default: austria and every variant whose data/<key>/ exists)

Variants (assets/country.js VARIANTS; records written here, not on the globe): austria_k10 = the earlier hand-picked K = 10,
austria_1pct = the 1% rule (K = 25).
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Austria")


def austria(key):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["gkz"]: r for r in read_csv(os.path.join(P, "data/national/census_gem2026.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]
    vienna = sum(num(r["pop"]) for i, r in zip(ids, R) if r and i.startswith("9"))   # Vienna's districts are one city

    SIZES = [(1000, "lt1k", "Under 1,000"), (3000, "k1", "1,000&ndash;2,999"), (10000, "k3", "3,000&ndash;9,999"),
             (50000, "k10", "10,000&ndash;49,999"), (float("inf"), "k50", "50,000 and over")]
    topics = [
        dict(k="age", t="Age (1 January 2026)", cats=[["a0", "Under 15", "#9ECAE1"], ["a15", "15&ndash;64", "#CFCAC0"], ["a65", "65 and over", "#8C510A"]]),
        dict(k="citizen", t="Citizenship (2024)", cats=[["at", "Austrian", "#CFCAC0"], ["foreign", "Foreign", "#1D4580"]]),
        dict(k="education", t="Highest education, residents 15+ (2024)", cats=[[c, l, col] for (c, l), col in zip(
            [("comp", "Compulsory school or none"), ("sec", "Apprenticeship, vocational or upper secondary"),
             ("ter", "University, college or academy")], ramp(3))]),
        dict(k="unemp", t="Labour force, 15+ (2024)", cats=[["emp", "Employed", "#CFCAC0"], ["unemp", "Unemployed", "#B2182B"]]),
        dict(k="size", t="Size of municipality", cats=[[c, l, col] for (_, c, l), col in zip(SIZES, ramp(5))]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: num(r[c])
        o = {}
        o["age"] = composition(r, [("a0", lambda r: f("a0_14")), ("a15", lambda r: f("a15_64")), ("a65", lambda r: f("a65"))])
        if f("foreign_pct") is not None: o["citizen"] = dict(at=100 - f("foreign_pct"), foreign=f("foreign_pct"))
        if None not in (f("edu_sec_pct"), f("edu_ter_pct")):
            o["education"] = composition(r, [("comp", lambda r: 100 - f("edu_sec_pct") - f("edu_ter_pct")),
                                             ("sec", lambda r: f("edu_sec_pct")), ("ter", lambda r: f("edu_ter_pct"))])
        if f("unemp_pct") is not None: o["unemp"] = dict(emp=100 - f("unemp_pct"), unemp=f("unemp_pct"))
        s = vienna if ids[i].startswith("9") else f("pop")
        if s:
            j = next(j for j, (lim, _, _) in enumerate(SIZES) if s < lim)
            o["size"] = {c: (100 if q == j else 0) for q, (_, c, _) in enumerate(SIZES)}
        return {k: x for k, x in o.items() if x is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="education", t="Education", kind="mix", topic="education", colors=["#B2182B", "#CFCAC0", "#1D4F91"], relative=1,
             h="Highest education, against Austria as a whole",
             note="Colours mix compulsory schooling, apprenticeship or secondary, and university or college, each weighed against its national share (residents 15+, 2024)."),
        dict(k="foreign", t="Foreign citizens", kind="ramp", topic="citizen", cats=["foreign"], max=40, stops=RB_RAMP,
             h="Residents without Austrian citizenship (31 October 2024)", tip="of residents foreign citizens"),
        dict(k="fpo", t="FPÖ vote", kind="keep"),
    ]
    note = ("Nationalrat list votes from the BMI&rsquo;s final results by Gemeinde, moved onto the 1 January 2026 Gemeinden (Vienna as its 23 districts); "
            "age and residents from Statistik Austria&rsquo;s population on 1 January 2026; citizenship, education and unemployment from the "
            "Abgestimmte Erwerbsstatistik (Statistik Austria, 31 October 2024), summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Vienna counts as one city of over 50,000 for municipality size. Gray: no data.")


VARIANTS = {
    "austria_k10": (10, "K = 10, the earlier hand-picked fit (from fits at K = 5, 10 and 15; ten starts each), kept beside the 3% rule's K = 8: "
                        "its 30-unit big-cities bloc merges into the western-towns bloc at K = 8 (ARI 0.64). Draft bloc names"),
    "austria_1pct": (25, "K = 25 by the 1% rule on a K = 2–35 sweep (ten starts each; K = 21–35 on moosehead, the better of the two sweeps at each K): "
                         "every K up to 25 keeps all blocs at 1% of Gemeinden or more (smallest 23, 1.1%: the big cities, inner Vienna with Graz, "
                         "Linz and Innsbruck, holds at 22–23 Gemeinden from K = 19 on); at K = 26 the smallest bloc falls to 16 (0.8%). Only one of "
                         "the ten K = 25 starts reaches the best fit, so the bloc boundaries are provisional. Draft bloc names"),
}


def page(key):
    """Variant record (as norway_1pct.json): the Austria record's model and data, this fit's K and why."""
    c = json.load(open(os.path.join(REPO, "assets", "countries", "austria.json"), encoding="utf-8"))
    k, why = VARIANTS[key]
    r = dict(key=key, title="Austria", k=k, kShade=c.get("kShade", 5), model=c["model"], data=c["data"], why=why, unit="municipalities", panels=True)
    json.dump(r, open(os.path.join(REPO, "assets", "countries", key + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    keys = sys.argv[1:] or ["austria"] + [k for k in VARIANTS if os.path.exists(os.path.join(REPO, "data", k, "data.json"))]
    for key in keys:
        austria(key)
        if key in VARIANTS: page(key)

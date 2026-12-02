#!/usr/bin/env python3
"""Hong Kong census overlay for the country page: assets/countries/hong_kong_us.json (see build_country_us.py).

Units are the 452 District Council constituency areas (DCCAs) of 2019 (data/hong_kong/data.json). Every measure is from the
2021 Population Census tabulated by 2019 DCCA (C&SD, DCCA_21C), so no allocation is needed; counts per DCCA are written by
Hong.Kong/code/atlas_export_hong_kong.R to Hong.Kong/data/census_atlas_dcca.csv. The census has no religion question.

    python3 scripts/build_country_us_hong_kong.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Hong.Kong")


def hong_kong():
    key = "hong_kong"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["dcca"]: r for r in read_csv(os.path.join(P, "data/census_atlas_dcca.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]

    topics = [
        dict(k="eth", t="Ethnicity (2021)", cats=[["chinese", "Chinese", "#CFCAC0"], ["filipino", "Filipino", "#1F78B4"],
                                                  ["indonesian", "Indonesian", "#33A02C"], ["white", "White", "#E31A1C"],
                                                  ["other", "Other (incl. South Asian)", "#F2C200"]]),
        dict(k="birth", t="Place of birth (2021)", cats=[["hk", "Hong Kong", "#CFCAC0"], ["mainland", "Mainland China, Macao or Taiwan", "#B2182B"],
                                                         ["elsewhere", "Elsewhere", "#1D4580"]]),
        dict(k="edu", t="Education, residents 15+ (2021)", cats=[[c, l, col] for (c, l), col in zip(
            [("prim", "Primary or less"), ("lowsec", "Lower secondary"), ("uppsec", "Upper secondary"),
             ("postsec", "Post-secondary diploma or sub-degree"), ("degree", "Degree")], ramp(5))]),
        dict(k="inc", t="Monthly household income, HK$ (households, 2021)", cats=[[c, l, col] for (c, l), col in zip(
            [("lt10", "Under 10,000"), ("k10", "10,000&ndash;19,999"), ("k20", "20,000&ndash;29,999"), ("k30", "30,000&ndash;39,999"),
             ("k40", "40,000&ndash;59,999"), ("k60", "60,000 and over")], ramp(6))]),
        dict(k="housing", t="Type of housing (2021)", cats=[["prh", "Public rental housing", "#B2182B"], ["hos", "Subsidised sale flats", "#F2C200"],
                                                            ["private", "Private permanent housing", "#1D4580"], ["other", "Non-domestic or temporary", "#CFCAC0"]]),
    ]
    g = lambda *cols: (lambda r: sum(num(r[c]) for c in cols) if all(num(r.get(c)) is not None for c in cols) else None)
    parts = {
        "eth": [("chinese", g("eth_chinese")), ("filipino", g("eth_filipino")), ("indonesian", g("eth_indonesian")),
                ("white", g("eth_white")), ("other", g("eth_other"))],
        "birth": [("hk", g("birth_hk")), ("mainland", g("birth_mainland")), ("elsewhere", g("birth_elsewhere"))],
        "edu": [("prim", g("edu_none", "edu_primary")), ("lowsec", g("edu_lowsec")), ("uppsec", g("edu_uppsec")),
                ("postsec", g("edu_diploma", "edu_subdeg")), ("degree", g("edu_degree"))],
        "inc": [("lt10", g("inc_i0", "inc_i6")), ("k10", g("inc_i10")), ("k20", g("inc_i20")), ("k30", g("inc_i30")),
                ("k40", g("inc_i40")), ("k60", g("inc_i60"))],
        "housing": [("prh", g("housing_prh")), ("hos", g("housing_hos")), ("private", g("housing_private")),
                    ("other", g("housing_nondom", "housing_temp"))],
    }

    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="mainland", t="Born in mainland China", kind="ramp", topic="birth", cats=["mainland"], max=50, stops=RB_RAMP,
             h="Residents born in mainland China, Macao or Taiwan (2021)", tip="born in mainland China, Macao or Taiwan"),
        dict(k="degree", t="Degree", kind="ramp", topic="edu", cats=["degree"], max=50, stops=RB_RAMP,
             h="Residents 15+ with a degree (2021)", tip="of residents 15+ with a degree"),
        dict(k="nonchinese", t="Non-Chinese residents", kind="ramp", topic="eth", cats=["filipino", "indonesian", "white", "other"], max=30, stops=RB_RAMP,
             h="Residents not of Chinese ethnicity (2021)", tip="of residents not Chinese (many are live-in domestic helpers)"),
    ]
    note = ("LegCo geographical-constituency votes from the REO&rsquo;s counting-station results, summed onto the 2019 District Council constituency areas; "
            "ethnicity, place of birth, education, household income and housing from the 2021 Population Census tabulated by 2019 constituency area (C&amp;SD), "
            "summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Density is residents per km&sup2; of land (country parks included). Filipino and Indonesian residents are mostly live-in foreign domestic helpers. "
          "The census asks no religion question. Gray: no data.")


if __name__ == "__main__":
    hong_kong()

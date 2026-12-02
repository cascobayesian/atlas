#!/usr/bin/env python3
"""Ghana's census overlay for the country page (assets/countries/ghana_us.json), in the design of the US state panels;
see build_country_us.py (canada(), germany()) for the format.  Reads data/ghana/{data,demog,profile}.json (written by
Ghana/code/atlas_export_ghana.R) and Ghana/data/gh_census21_units.csv (2021 PHC, GSS StatsBank district and sub-metro
tables carried to the 275 constituencies by the area share of each district-constituency piece).

    python3 scripts/build_country_us_ghana.py
"""
import json, os
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def ghana():
    key = "ghana"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["join_id"]: r for r in read_csv(os.path.join(C, "Ghana/data/gh_census21_units.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    ETHC = [["akan", "Akan", "#E6A117"], ["ewe", "Ewe", "#1F78B4"], ["ga", "Ga-Dangme", "#E31A1C"], ["guan", "Guan", "#8E6BB8"],
            ["mole", "Mole-Dagbani", "#33A02C"], ["grusi", "Grusi", "#00A9A5"], ["gurma", "Gurma", "#A6611A"],
            ["mande", "Mande", "#C86B98"], ["oth", "Other", "#B5B1A7"]]
    topics = [
        dict(k="ethnicity", t="Ethnicity, Ghanaians by birth (2021)", cats=ETHC),
        dict(k="religion", t="Religion (2021)", cats=[
            ["pent", "Pentecostal or Charismatic", "#8FB8D6"], ["cath", "Catholic", "#1D4F91"], ["ochr", "Other Christian", "#CFCAC0"],
            ["isl", "Islam", "#1A8A3A"], ["trad", "Traditionalist", "#A6611A"], ["none", "Other or none", "#B5B1A7"]]),
        dict(k="education", t="Highest level attained, residents 25+ (2021)", cats=[[c, l, col] for (c, l), col in zip(
            [("low", "Below secondary"), ("sec", "Secondary (SSS/SHS)"), ("tert", "Tertiary")], ramp(3))]),
        dict(k="locality", t="Locality (2021)", cats=[["rural", "Rural", "#E3ECF5"], ["urban", "Urban", "#1D4580"]]),
        dict(k="poverty", t="Multidimensional poverty (2021)", cats=[["np", "Not poor", "#E3ECF5"], ["poor", "Multidimensionally poor", "#B2182B"]]),
    ]
    I = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else sum(num(r[x]) for x in c))
    rest = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else max(0.0, 100 - sum(num(r[x]) for x in c)))
    ETH = ("eth_akan_pct", "eth_ewe_pct", "eth_ga_dangme_pct", "eth_guan_pct", "eth_mole_dagbani_pct", "eth_grusi_pct", "eth_gurma_pct", "eth_mande_pct")
    parts = {
        "ethnicity": [(c[0], I(x)) for c, x in zip(ETHC[:-1], ETH)] + [("oth", rest(*ETH))],
        "religion": [("pent", I("pentecostal_pct")), ("cath", I("catholic_pct")),
                     ("ochr", lambda r: None if any(num(r.get(x)) is None for x in ("christian_pct", "pentecostal_pct", "catholic_pct"))
                      else max(0.0, num(r["christian_pct"]) - num(r["pentecostal_pct"]) - num(r["catholic_pct"]))),
                     ("isl", I("muslim_pct")), ("trad", I("traditional_pct")), ("none", rest("christian_pct", "muslim_pct", "traditional_pct"))],
        "education": [("low", rest("secondary25_pct", "tertiary25_pct")), ("sec", I("secondary25_pct")), ("tert", I("tertiary25_pct"))],
        "locality": [("rural", rest("urban_pct")), ("urban", I("urban_pct"))],
        "poverty": [("np", rest("mpi_poor_pct")), ("poor", I("mpi_poor_pct"))],
    }

    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="ethnicity", t="Ethnicity", kind="mix", topic="ethnicity", colors=[c[2] for c in ETHC],
             h="Ethnicity, Ghanaians by birth (2021 census)", note="Colours mix in proportion to each group&rsquo;s share of Ghanaians by birth (2021 census)."),
        dict(k="muslim", t="Muslim", kind="ramp", topic="religion", cats=["isl"], max=80, stops=RB_RAMP,
             h="Muslim share of residents (2021 census)", tip="Muslim"),
        dict(k="poor", t="Multidimensionally poor", kind="ramp", topic="poverty", cats=["poor"], max=60, stops=RB_RAMP,
             h="Multidimensionally poor, incidence H (2021 census)", tip="multidimensionally poor"),
    ]
    note = ("Presidential votes by constituency from the SAGE Ghana bundle (Electoral Commission returns); ethnicity, religion, education, "
            "locality and multidimensional poverty from the 2021 Population and Housing Census (GSS StatsBank district and sub-metro tables, "
            "carried to constituencies by area; constituencies inside one metropolitan district share its values), summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Census figures are district-level (2021), carried to constituencies by area, so the constituencies of Accra, Kumasi, Tamale, "
          "Sekondi-Takoradi, Cape Coast and Tema take their district&rsquo;s values.")


if __name__ == "__main__":
    ghana()

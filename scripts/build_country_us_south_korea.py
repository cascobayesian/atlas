#!/usr/bin/env python3
"""South Korea's census overlay for the country page (assets/countries/south_korea_us.json), in the design of the US state
panels; see build_country_us.py (canada(), germany()) for the format.  Reads data/south_korea/{data,demog,profile}.json and
South.Korea/output/census_topics_dong.csv, both written by South.Korea/code/atlas_export_south_korea.R: resident registration
population by age and households by size (MOIS, 31 May 2025) and registered foreigners (Ministry of Justice, 30 June 2025),
all by eup/myeon/dong, as joined to the 3,554 dongs of the 1 April 2025 map in the first pass (South.Korea/code/05_demog.R).
Education, income and religion are not published below the sigungu.  Weights: residents plus registered foreigners.

    python3 scripts/build_country_us_south_korea.py
"""
import json, os
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def south_korea():
    key = "south_korea"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["adm_cd"]: r for r in read_csv(os.path.join(C, "South.Korea/output/census_topics_dong.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    topics = [
        dict(k="nation", t="Nationality, residents (resident registration May 2025; registered foreigners June 2025)", cats=[
            ["korean", "Korean citizens (registered residents)", "#CFCAC0"], ["foreign", "Registered foreigners", "#1F78B4"]]),
        dict(k="age", t="Age, registered residents (May 2025)", cats=[
            ["a2039", "Aged 20&ndash;39", "#1F78B4"], ["rest", "Under 20 or 40&ndash;64", "#CFCAC0"], ["a65", "Aged 65 and over", "#E07B00"]]),
        dict(k="hh", t="Household size, registered households (May 2025)", cats=[
            ["single", "One person", "#E07B00"], ["multi", "Two or more people", "#CFCAC0"]]),
    ]
    # first-pass age counts per dong are 65+ and 20-39 only, so the age topic is those two and the remainder
    I = lambda f: (lambda r: f(*(num(r.get(x)) for x in ("pop", "foreign", "a65", "a2039", "hh", "hh1"))) if r else None)
    safe = lambda g: (lambda *a: None if any(x is None for x in a) else g(*a))
    parts = {
        "nation": [("korean", I(safe(lambda p, f, a, y, h, s: p))), ("foreign", I(safe(lambda p, f, a, y, h, s: f)))],
        "age": [("a2039", I(safe(lambda p, f, a, y, h, s: y))), ("rest", I(safe(lambda p, f, a, y, h, s: p - a - y))),
                ("a65", I(safe(lambda p, f, a, y, h, s: a)))],
        "hh": [("single", I(safe(lambda p, f, a, y, h, s: s))), ("multi", I(safe(lambda p, f, a, y, h, s: h - s)))],
    }
    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="foreign", t="Registered foreigners", kind="ramp", topic="nation", cats=["foreign"], max=12, stops=RB_RAMP,
             h="Registered foreigners, % of residents (Ministry of Justice, June 2025)", tip="registered foreigners"),
        dict(k="age65", t="Aged 65 and over", kind="ramp", topic="age", cats=["a65"], max=50, stops=RB_RAMP,
             h="Aged 65 and over, % of registered residents (MOIS, May 2025)", tip="aged 65 and over"),
        dict(k="age2039", t="Aged 20&ndash;39", kind="ramp", topic="age", cats=["a2039"], max=35, stops=RB_RAMP,
             h="Aged 20&ndash;39, % of registered residents (MOIS, May 2025)", tip="aged 20&ndash;39"),
    ]
    note = ("Presidential votes from the National Election Commission on the 2025 eup/myeon/dong; residents by age and households by size "
            "from the resident registration (MOIS, 31 May 2025) and registered foreigners from the Ministry of Justice (30 June 2025), "
            "all by eup/myeon/dong. Education, income and religion are not published below the sigungu. Weighted by residents plus "
            "registered foreigners, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above (axes standardised for "
          "display, since PC1 holds 90% of the inertia). Hover a bloc in the list to bring it forward here too. Measures are by "
          "eup/myeon/dong (2025); density counts residents plus registered foreigners per km&sup2; of the whole dong. 29 dongs renamed after "
          "April 2025 have no census figures (grey); dongs missing from the foreigners table count as 0 foreigners.")


if __name__ == "__main__":
    south_korea()

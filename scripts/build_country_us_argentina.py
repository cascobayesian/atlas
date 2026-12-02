#!/usr/bin/env python3
"""Argentina's census overlay for the country page (assets/countries/argentina_us.json), in the design of the US state panels;
see build_country_us.py (canada(), germany()) for the format.  Reads data/argentina/{data,demog,profile}.json (written by
Argentina/code/atlas_export_argentina.R) and Argentina/dmm/census_circuits.csv: INDEC Censo 2022 REDATAM tabulations by radio
censal, areal-weighted to the 2025 electoral circuits by Argentina/code/11_census.R (the first pass's demog.gif variables).
The 108 circuits without a polygon have no census values.  Weights are the circuits' 2022 residents.
The census asks no religion or income question, and the radio-level extract has no ethnicity counts: education, birthplace,
unmet basic needs (NBI, the standard poverty measure, in place of income), health coverage and age are used.

    python3 scripts/build_country_us_argentina.py
"""
import json, os
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def argentina():
    key = "argentina"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["join_id"]: r for r in read_csv(os.path.join(C, "Argentina/dmm/census_circuits.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    blue = ramp(2)
    topics = [
        dict(k="education", t="Education: university degree completed (2022 census)", cats=[
            ["below", "No university degree", blue[0]], ["univ", "University degree", blue[1]]]),
        dict(k="birth", t="Place of birth (2022 census)", cats=[
            ["prov", "This province", "#CFCAC0"], ["othprov", "Another province", "#F2C200"], ["abroad", "Abroad", "#1F78B4"]]),
        dict(k="nbi", t="Households with unmet basic needs (NBI, 2022 census)", cats=[
            ["ok", "Basic needs met", "#E3ECF5"], ["nbi", "Unmet basic needs", "#B2182B"]]),
        dict(k="cover", t="Health coverage (2022 census)", cats=[
            ["cov", "Obra social, prepaga or state plan", "#E3ECF5"], ["none", "No health coverage", "#1D4580"]]),
        dict(k="age", t="Age (2022 census)", cats=[["u65", "Under 65", "#E3ECF5"], ["o65", "65 and over", "#1D4580"]]),
    ]
    I = lambda c: (lambda r: num(r.get(c)))
    rest = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else max(0.0, 100 - sum(num(r[x]) for x in c)))
    parts = {
        "education": [("below", rest("univ")), ("univ", I("univ"))],
        "birth": [("prov", rest("foreign", "othprov")), ("othprov", I("othprov")), ("abroad", I("foreign"))],
        "nbi": [("ok", rest("nbi")), ("nbi", I("nbi"))],
        "cover": [("cov", rest("nocover")), ("none", I("nocover"))],
        "age": [("u65", rest("age65")), ("o65", I("age65"))],
    }
    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="univ", t="University degree", kind="ramp", topic="education", cats=["univ"], max=25, stops=RB_RAMP,
             h="University degree completed, % of persons with a known level of education (2022 census)", tip="with a university degree"),
        dict(k="abroad", t="Born abroad", kind="ramp", topic="birth", cats=["abroad"], max=15, stops=RB_RAMP,
             h="Born in another country, % of residents (2022 census)", tip="born abroad"),
        dict(k="nbi", t="Unmet basic needs", kind="ramp", topic="nbi", cats=["nbi"], max=25, stops=RB_RAMP,
             h="Households with unmet basic needs (NBI), % (2022 census; the census asks no income question)", tip="of households with unmet basic needs"),
    ]
    note = ("Chamber of Deputies votes from DINE&rsquo;s provisional mesa-level count, moved onto the 2025 electoral circuits; education, birthplace, "
            "unmet basic needs, health coverage and age from INDEC&rsquo;s 2022 census, tabulated by radio censal and areal-weighted to the circuit "
            "polygons (the census asks no religion or income question; NBI stands in for income). Weighted by 2022 residents, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Census measures are areal-weighted from 2022 census radios to each circuit; density uses the whole circuit area, uninhabited land included. "
          "Gray: the 108 circuits without a polygon (no census values).")


if __name__ == "__main__":
    argentina()

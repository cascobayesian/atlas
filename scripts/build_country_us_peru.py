#!/usr/bin/env python3
"""Peru's census overlay for the country page (assets/countries/peru_us.json), in the design of the US state panels;
see build_country_us.py (canada(), germany()) for the format.  Reads data/peru/{data,demog,profile}.json and
Peru/data/census_topics_district.csv, both written by Peru/code/atlas_export_peru.R: INEI Censos Nacionales 2017 (REDATAM,
full-population base CPV2017DI) frequencies by district, grouped, as joined to the 1,874 districts of 2021 in the first pass
(Peru/code/05_census.R), and the PNUD/INEI 2017 household income per capita by district.  Weights are 2017 population.

    python3 scripts/build_country_us_peru.py
"""
import json, os
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def peru():
    key = "peru"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["ubigeo"]: r for r in read_csv(os.path.join(C, "Peru/data/census_topics_district.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    edu = ramp(6)
    topics = [
        dict(k="ethnic", t="Ethnic self-identification, residents 12+ (2017 census)", cats=[
            ["quechua", "Quechua", "#B2182B"], ["aymara", "Aymara", "#7B3294"], ["amazon", "Amazonian or other Indigenous people", "#1B9E77"],
            ["afro", "Afro-Peruvian", "#E6AB02"], ["mestizo", "Mestizo", "#CFCAC0"], ["white", "White, Nikkei, Tusán or other", "#1F78B4"]]),
        dict(k="tongue", t="Mother tongue, residents 3+ (2017 census)", cats=[
            ["spanish", "Spanish", "#CFCAC0"], ["quechua", "Quechua", "#B2182B"], ["aymara", "Aymara", "#7B3294"],
            ["native", "Amazonian or other native language", "#1B9E77"], ["other", "Foreign or sign language", "#1F78B4"]]),
        dict(k="religion", t="Religion, residents 12+ (2017 census)", cats=[
            ["catholic", "Catholic", "#CFCAC0"], ["evang", "Evangelical", "#1F78B4"],
            ["christian", "Other Christian (Adventist, Jehovah&rsquo;s Witness, Mormon, Christian)", "#8E6BB8"],
            ["none", "None", "#F2C200"], ["other", "Other religion", "#E07B00"]]),
        dict(k="education", t="Highest level of education, residents 3+ (2017 census)", cats=[[c, l, col] for (c, l), col in zip(
            [("none", "None or pre-school"), ("prim", "Primary"), ("sec", "Secondary"), ("tech", "Higher, non-university"),
             ("uniinc", "University, incomplete"), ("uni", "University degree")], edu)]),
        dict(k="birth", t="Mother&rsquo;s residence at birth (2017 census)", cats=[
            ["dept", "This department", "#CFCAC0"], ["other", "Another department", "#F2C200"], ["abroad", "Abroad", "#1F78B4"]]),
    ]
    I = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else sum(num(r[x]) for x in c))
    parts = {
        "ethnic": [(c, I("e_" + c)) for c in ("quechua", "aymara", "amazon", "afro", "mestizo", "white")],
        "tongue": [(c, I("l_" + c)) for c in ("spanish", "quechua", "aymara", "native", "other")],
        "religion": [(c, I("r_" + c)) for c in ("catholic", "evang", "christian", "none", "other")],
        "education": [(c, I("d_" + c)) for c in ("none", "prim", "sec", "tech", "uniinc", "uni")],
        "birth": [(c, I("b_" + c)) for c in ("dept", "other", "abroad")],
    }
    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    inc = []
    for r in R:
        x = num(r.get("irpc_17")) if r else None
        inc.append(None if x is None or x <= 0 else int(round(x)))
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="ethnic", t="Ethnic self-identification", kind="mix", topic="ethnic",
             colors=["#E31A1C", "#7B3294", "#00A65A", "#FFB000", "#D9D4C7", "#1F78B4"],
             h="Ethnic self-identification, residents 12+ (2017 census)",
             note="Colours mix in proportion to each group&rsquo;s share (2017 census)."),
        dict(k="univ", t="University degree", kind="ramp", topic="education", cats=["uni"], max=25, stops=RB_RAMP,
             h="University degree completed (incl. master&rsquo;s or doctorate), % of residents 3+ (2017 census)", tip="with a university degree"),
        dict(k="income", t="Household income", kind="val", lo=250, hi=1500, log=True, stops=RB_RAMP, prefix="S/ ",
             ticks=[300, 500, 800, 1500], h="Household income per capita (soles a month, log scale; PNUD 2017)",
             tip="<b>S/ {v}</b> household income per capita a month"),
    ]
    note = ("Presidential first-round votes from ONPE&rsquo;s mesa-level open data on the 2021 districts; ethnic self-identification, mother tongue, "
            "religion, education and mother&rsquo;s residence at birth from INEI&rsquo;s 2017 census (REDATAM, full-population base CPV2017DI) by "
            "district; household income per capita from PNUD&rsquo;s 2017 district human development index. Weighted by 2017 population, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Census measures are by district (2017); density uses the whole district area (INEI 2025 limits), uninhabited land included. "
          "&ldquo;Not known&rdquo; answers are left out of the shares.", vals=dict(income=inc))


if __name__ == "__main__":
    peru()

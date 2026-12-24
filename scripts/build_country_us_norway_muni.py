#!/usr/bin/env python3
"""Norway, mixed units (the Norway page, norway = 3% rule K = 13, and its variant norway_1pct = 1% rule K = 19): census overlays
assets/countries/<key>_us.json and the page records assets/countries/<key>.json. Copy of build_country_us_norway.py.
The earlier polling-district fit (K = 7) stays as the variant norway_krets (records copied from the old norway.json / norway_us.json).

Units: the 2025 municipalities, except Oslo, Bergen, Stavanger and Trondheim, split into their 2025 polling districts
(534 areas; Countries/Norway/muni, data/norway*/data.json). Measures as below, from Countries/Norway/muni/data/demog_units.csv.

    python3 scripts/build_country_us_norway_muni.py

Original docstring:

Units are the 1,618 stemmekretser (polling districts) of 2025 (data/norway/data.json). Measures are those the first pass
joined to kretser (Countries/Norway/code/06_demog.R -> data/demog_units.csv); every measure except density is by
municipality (SSB StatBank, 2025 municipality codes), so each krets carries its municipality's value:
  Church of Norway members, % of inhabitants, 2025 (12025);
  immigrants and Norwegian-born to immigrant parents, % of population, 1 January 2025, all backgrounds and those with a
  background outside EU/EFTA/UK/North America/Oceania (09817);
  higher education (short + long), % of persons 16+, 2025 (09429);
  median household income after tax, NOK, 2024 (06944).
Density (persons per km2 over the krets's populated 250 m cells, SSB grid 2025) is krets level and comes from data.json.

    python3 scripts/build_country_us_norway.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Norway", "muni")


def norway(key):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["tid"]: r for r in read_csv(os.path.join(P, "data/demog_units.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]

    INC = [(600000, "i0", "Under NOK 600,000"), (650000, "i1", "NOK 600,000&ndash;649,999"), (700000, "i2", "NOK 650,000&ndash;699,999"),
           (750000, "i3", "NOK 700,000&ndash;749,999"), (float("inf"), "i4", "NOK 750,000 and over")]
    topics = [
        dict(k="church", t="Church of Norway membership (municipality, 2025)", cats=[["mem", "Members", "#7B3294"], ["non", "Not members", "#CFCAC0"]]),
        dict(k="origin", t="Immigrant background (municipality, 2025)", cats=[
            ["none", "No immigrant background", "#CFCAC0"], ["west", "Immigrant background: EU/EFTA, UK, N. America, Oceania", "#4A8CC2"],
            ["other", "Immigrant background: elsewhere", "#B2182B"]]),
        dict(k="edu", t="Education, persons 16+ (municipality, 2025)", cats=[["low", "No higher education", "#CFCAC0"], ["high", "Higher education", "#1D4F91"]]),
        dict(k="income", t="Median household income after tax (2024; municipality, in the four cities delområde)", cats=[[c, l, col] for (_, c, l), col in zip(INC, ramp(5))]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: num(r[c])
        o = {}
        if f("church") is not None: o["church"] = dict(mem=f("church"), non=100 - f("church"))
        if None not in (f("immig"), f("immig_ive")):
            o["origin"] = composition(r, [("none", lambda r: 100 - f("immig")), ("west", lambda r: f("immig") - f("immig_ive")),
                                          ("other", lambda r: f("immig_ive"))])
        if f("higher") is not None: o["edu"] = dict(low=100 - f("higher"), high=f("higher"))
        x = f("inc_loc")
        if x is not None:
            j = next(j for j, (lim, _, _) in enumerate(INC) if x < lim)
            o["income"] = {c: (100 if q == j else 0) for q, (_, c, _) in enumerate(INC)}
        return {k: v for k, v in o.items() if v is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="church", t="Church of Norway", kind="ramp", topic="church", cats=["mem"], max=90, stops=RB_RAMP,
             h="Church of Norway members, % of inhabitants (municipality, 2025)", tip="of inhabitants Church of Norway members (municipality)"),
        dict(k="origin", t="Immigrant background", kind="ramp", topic="origin", cats=["west", "other"], max=40, stops=RB_RAMP,
             h="Immigrants and Norwegian-born to immigrant parents (municipality, 2025)", tip="of residents with an immigrant background (municipality)"),
        dict(k="edu", t="Higher education", kind="ramp", topic="edu", cats=["high"], max=60, stops=RB_RAMP,
             h="Higher education, persons 16+ (municipality, 2025)", tip="of persons 16+ with higher education (municipality)"),
        # second row: immigrant background by country group and income, as values (kind "val"; shares too small for whole percents)
        dict(k="euuk", t="Background: Nordics, EU/EFTA, UK", kind="val", lo=0, hi=15, stops=RB_RAMP, suffix="%", ticks=[0, 5, 10, 15],
             h="Immigrants and Norwegian-born to immigrant parents with a background in the Nordic countries, EU/EFTA or the UK, % of residents (municipality, 2025)",
             tip="<b>{v}%</b> of residents with a Nordic, EU/EFTA or UK background (municipality)"),
        dict(k="na", t="Background: North America", kind="val", lo=0, hi=0.6, stops=RB_RAMP, suffix="%", ticks=[0, 0.2, 0.4, 0.6],
             h="Immigrants and Norwegian-born to immigrant parents with a background in the USA or Canada, % of residents (municipality, 2025)",
             tip="<b>{v}%</b> of residents with a US or Canadian background (municipality)"),
        dict(k="oce", t="Background: Oceania", kind="val", lo=0, hi=0.2, stops=RB_RAMP, suffix="%", ticks=[0, 0.1, 0.2],
             h="Immigrants and Norwegian-born to immigrant parents with a background in Australia or New Zealand, % of residents (municipality, 2025); "
               "in most municipalities only a handful of people, so the map is noisy",
             tip="<b>{v}%</b> of residents with an Australian or New Zealand background (municipality)"),
        dict(k="inc", t="Median household income", kind="val", lo=500000, hi=900000, stops=RB_RAMP, ticks=[500000, 700000, 900000],
             h="Median household income after tax, NOK, 2024 (municipality; in the four cities by delområde)",
             tip="NOK <b>{v}</b> median household income after tax (2024)"),
        # third row: labour market and income distribution (SSB; bydel in the four cities except unemployment)
        dict(k="unemp", t="Unemployment", kind="val", lo=0, hi=3, stops=RB_RAMP, suffix="%", ticks=[0, 1, 2, 3],
             h="Registered unemployed, % of the labour force 15&ndash;74, 2025 (municipality)", tip="<b>{v}%</b> of the labour force registered unemployed (municipality, 2025)"),
        dict(k="renter", t="Renters", kind="val", lo=10, hi=50, stops=RB_RAMP, suffix="%", ticks=[10, 20, 30, 40, 50],
             h="Tenant households, % of households, 2025 (municipality; in the four cities by bydel)", tip="<b>{v}%</b> of households renting (2025)"),
        dict(k="lowinc", t="Low income", kind="val", lo=5, hi=20, stops=RB_RAMP, suffix="%", ticks=[5, 10, 15, 20],
             h="Persons in households below 60% of the national median income (EU scale), %, 2024 (municipality; in the four cities by bydel)",
             tip="<b>{v}%</b> of persons in low-income households (2024)"),
        dict(k="gini", t="Income inequality", kind="val", lo=0.18, hi=0.34, stops=RB_RAMP, ticks=[0.18, 0.22, 0.26, 0.30, 0.34],
             h="Gini coefficient of household equivalent income (EU scale), 2024 (municipality; in the four cities by bydel)",
             tip="Gini <b>{v}</b> (2024)"),
        # fourth row: industry of employed residents (SSB 13472, by place of residence, 4th quarter 2025, municipality)
        dict(k="ind_mc", t="Manufacturing and construction", kind="val", lo=10, hi=40, stops=RB_RAMP, suffix="%", ticks=[10, 20, 30, 40],
             h="Employed residents 15&ndash;74 in mining, manufacturing, energy and construction (SIC 05&ndash;43), % of employed, 2025 (municipality)",
             tip="<b>{v}%</b> of employed residents in manufacturing, energy and construction (municipality, 2025)"),
        dict(k="ind_ps", t="Private services", kind="val", lo=15, hi=50, stops=RB_RAMP, suffix="%", ticks=[15, 25, 35, 45],
             h="Employed residents 15&ndash;74 in trade, transport, hospitality, information, finance, real estate and business services (SIC 45&ndash;82), % of employed, 2025 (municipality)",
             tip="<b>{v}%</b> of employed residents in private services (municipality, 2025)"),
        dict(k="ind_pub", t="Public administration, education, health", kind="val", lo=25, hi=50, stops=RB_RAMP, suffix="%", ticks=[25, 30, 35, 40, 45, 50],
             h="Employed residents 15&ndash;74 in public administration, education, and health and social work (SIC 84&ndash;88), % of employed, 2025 (municipality)",
             tip="<b>{v}%</b> of employed residents in public administration, education or health (municipality, 2025)"),
    ]
    fv = lambda c: [None if r is None or num(r.get(c)) is None else round(num(r[c]), 2 if c != "inc_loc" else 0) for r in R]
    fv3 = lambda c: [None if r is None or num(r.get(c)) is None else round(num(r[c]), 3) for r in R]
    vals = dict(euuk=fv("imm_euuk"), na=fv("imm_na"), oce=fv("imm_oce"), inc=fv("inc_loc"),
                ind_mc=fv("ind_indu"), ind_ps=fv("ind_trade"),
                ind_pub=[None if r is None or None in (num(r.get("ind_pubadm")), num(r.get("ind_educ")), num(r.get("ind_health"))) else
                         round(num(r["ind_pubadm"]) + num(r["ind_educ"]) + num(r["ind_health"]), 2) for r in R],
                unemp=fv("unemp"), renter=fv("renter"), lowinc=fv("lowinc"), gini=fv3("gini"))
    note = ("Storting votes from Valgdirektoratet, carried onto the 2025 municipalities (polling districts in Oslo, Bergen, Stavanger and Trondheim); residents from the SSB 250 m "
            "population grid (2025); Church of Norway membership (12025), immigrant background (09817), education (09429) and median "
            "household income after tax (06944) from SSB StatBank by municipality; immigrant background split by country group "
            "(Nordic, EU/EFTA and UK; USA and Canada; Australia and New Zealand) from the country counts of 09817; registered unemployment (13563), employed residents by industry (13472), "
            "tenure (14891), low income (06947) and the Gini coefficient (09114), by bydel and (income) delområde in Oslo, Bergen, Stavanger and Trondheim, "
            "carried onto polling districts through the grunnkretser (SSB 04362 residents, KLASS grunnkrets-bydel key, Geonorge grunnkrets map), each city polling district taking its municipality&rsquo;s value, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Density is by area (residents per km&sup2; of populated 250 m grid cells); church, immigrant background (all and by country group), education, "
          "unemployment and industry are municipal values, the same for every polling district of Oslo, Bergen, Stavanger and Trondheim; "
          "income (by delområde), renters, low income and inequality (by bydel) vary within those cities, averaged over the grunnkretser of each polling district. Gray: no data.", vals=vals)


DATA = ("534 areas of 2025: each municipality whole, except Oslo, Bergen, Stavanger and Trondheim, split into their 181 polling districts "
        "(stemmekretser). Storting elections 2013, 2017, 2021 and 2025 (Valgdirektoratet results; earlier elections carried onto the 2025 areas through "
        "the SSB 250 m population grid and Kartverket's 2015, 2017 and 2021 maps), parties with at least 1% of the national vote plus Other. Only the four "
        "cities published polling-district results in every election, so elsewhere the municipality is the unit and 2013 is no longer missing; an area is "
        "missing for an election only where an earlier municipality's total was split between 2025 areas (7 areas in 2013, 4 in 2017)")
MODEL = "Dirichlet-multinomial mixture (coarsened likelihood, zeta = 0.5)"
WHY = {"norway": "K = 13 by the 3% rule on the coarsened (zeta = 0.5) sweep, K = 2–20 with ten starts each: the largest K whose smallest bloc "
                      "holds at least 3% of the 534 areas (19 areas, 3.6%; K = 14 drops to 2.996%); two of ten starts reach the best fit, so the bloc "
                      "boundaries are provisional. Bloc names are drafts; the globe still shades the K = 5 blocs of the first polling-district pass",
       "norway_1pct": "K = 19 by the 1% rule on the coarsened (zeta = 0.5) sweep: the largest K whose smallest bloc holds at least 1% of the 534 areas "
                           "(12 areas, 2.2%; K = 20 drops to 0.4%); only one of ten starts reaches the best fit, so the bloc boundaries are provisional. "
                           "Bloc names are drafts"}


def page(key, k):
    """Page record. norway: the existing record (globe fields, figures) with the fit's K, data and why replaced;
    norway_1pct: a variant record (as croatia_1pct.json), reached by the buttons in assets/country.js VARIANTS, not on the globe."""
    p = os.path.join(REPO, "assets", "countries", "norway.json")
    c = json.load(open(p, encoding="utf-8"))
    if key == "norway": c.update(k=k, model=MODEL, data=DATA, why=WHY[key], unit="areas", panels=True)
    else: c = dict(key=key, title="Norway", k=k, kShade=c.get("kShade", 5), model=MODEL, data=DATA, why=WHY[key], unit="areas", panels=True)
    json.dump(c, open(os.path.join(REPO, "assets", "countries", key + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    for key, k in (("norway", 13), ("norway_1pct", 19)):
        norway(key)
        page(key, k)

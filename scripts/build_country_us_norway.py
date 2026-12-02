#!/usr/bin/env python3
"""Norway census overlay for the country page: assets/countries/norway_us.json (see build_country_us.py).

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

P = os.path.join(C, "Norway")


def norway():
    key = "norway"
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
        dict(k="income", t="Median household income after tax (municipality, 2024)", cats=[[c, l, col] for (_, c, l), col in zip(INC, ramp(5))]),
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
        x = f("income")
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
    ]
    note = ("Storting votes from Valgdirektoratet by stemmekrets, carried onto the 2025 polling districts; residents from the SSB 250 m "
            "population grid (2025); Church of Norway membership (12025), immigrant background (09817), education (09429) and median "
            "household income after tax (06944) from SSB StatBank by municipality, each polling district taking its municipality&rsquo;s value, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Density is by polling district (residents per km&sup2; of populated 250 m grid cells); church, immigrant background and education "
          "are municipal values given to every polling district in the municipality. Gray: no data.")


if __name__ == "__main__":
    norway()

#!/usr/bin/env python3
"""Georgia's (the country's) census overlay for the country page (assets/countries/georgia_us.json), in the design of the US
state panels; see build_country_us.py (canada(), germany()) for the format.  Reads data/georgia/{data,demog,profile}.json and
Georgia/data/atlas_census_units.csv (both written by Georgia/code/atlas_export_georgia.R): the 14 November 2024 census by
self-governed unit (municipality; Tbilisi as one city), joined to the 2,819 polling locations.

    python3 scripts/build_country_us_georgia.py
"""
import json, os
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def georgia():
    key = "georgia"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["loc"]: r for r in read_csv(os.path.join(C, "Georgia/data/atlas_census_units.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]       # 2024 registered voters (the census is by municipality only)
    topics = [
        dict(k="ethnicity", t="Ethnicity, of those stating one (2024, municipality)", cats=[
            ["ka", "Georgian", "#CFCAC0"], ["az", "Azerbaijani", "#1B9E3A"], ["hy", "Armenian", "#F07D1A"], ["ru", "Russian", "#1F78B4"],
            ["oth", "Other (Ossetian, Yazidi, Ukrainian&hellip;)", "#7B3294"]]),
        dict(k="religion", t="Religion, of those stating one (2024, municipality)", cats=[
            ["orth", "Orthodox", "#CFCAC0"], ["mus", "Muslim", "#1B9E3A"], ["arm", "Armenian Apostolic", "#F07D1A"], ["cath", "Catholic", "#F2C200"],
            ["oth", "Other or none", "#1F78B4"]]),
        dict(k="education", t="Education, residents 10+ (2024, municipality)", cats=[[c, l, col] for (c, l), col in zip(
            [("prim", "Primary or less"), ("basic", "Basic general"), ("sec", "Complete secondary"), ("prof", "Professional"), ("high", "Higher education")], ramp(5))]),
        dict(k="settle", t="Settlement type (2024, municipality)", cats=[["urban", "Urban", "#1D4580"], ["rural", "Rural", "#9BC48A"]]),
        dict(k="immig", t="Immigrants: previous residence abroad (2024, municipality)", cats=[["local", "Not an immigrant", "#E3ECF5"], ["imm", "Immigrant", "#1D4580"]]),
    ]
    I = lambda c: (lambda r: num(r.get(c)))
    parts = {
        "ethnicity": [("ka", I("eth_ka")), ("az", I("eth_az")), ("hy", I("eth_hy")), ("ru", I("eth_ru")), ("oth", I("eth_oth"))],
        "religion": [("orth", I("rel_orth")), ("mus", I("rel_mus")), ("arm", I("rel_arm")), ("cath", I("rel_cath")), ("oth", I("rel_oth"))],
        "education": [("prim", I("edu_prim")), ("basic", I("edu_basic")), ("sec", I("edu_sec")), ("prof", I("edu_prof")), ("high", I("edu_high"))],
        "settle": [("urban", I("urban")), ("rural", I("rural"))],
        "immig": [("local", I("local")), ("imm", I("immigrants"))],
    }
    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Density (registered voters)", kind="dens", stops=NC_RAMP),
        dict(k="ethnicity", t="Ethnicity", kind="mix", topic="ethnicity", colors=["#D9D4CA", "#1B9E3A", "#F07D1A", "#1F78B4", "#7B3294"],
             h="Ethnicity (2024 census, municipality)", note="Colours mix in proportion to each group&rsquo;s share of those stating an ethnicity (2024 census)."),
        dict(k="muslim", t="Muslim", kind="ramp", topic="religion", cats=["mus"], max=60, stops=RB_RAMP,
             h="Muslim, of those stating a religion (2024 census, municipality)", tip="Muslim (municipality)"),
        dict(k="high", t="Higher education", kind="ramp", topic="education", cats=["high"], max=45, stops=RB_RAMP,
             h="Higher education, residents 10+ (2024 census, municipality)", tip="with higher education (municipality)"),
    ]
    note = ("Parliamentary party-list votes from the CEC&rsquo;s precinct results as cleaned by the Georgia Elections Data Archive (GEDA), carried onto the "
            "2024 polling locations; ethnicity, religion, education, settlement type and immigrants from the 14 November 2024 census (Geostat) by "
            "self-governed unit (municipality; Tbilisi as one city), so every polling location takes its municipality&rsquo;s values; weighted by "
            "2024 registered voters, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Density is 2024 registered voters per km&sup2; of each polling location&rsquo;s cell; the census measures are by municipality (Tbilisi as one city), "
          "so all polling locations in a municipality share a value.")


if __name__ == "__main__":
    georgia()

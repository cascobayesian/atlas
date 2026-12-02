#!/usr/bin/env python3
"""Denmark's census overlay for the country page (assets/countries/denmark_us.json), in the design of the US state panels;
see build_country_us.py (canada(), germany()) for the format.  Reads data/denmark/{data,demog,profile}.json and
Denmark/data/census_atlas.csv (both written by Denmark/code/atlas_export_denmark.R: Statistics Denmark register counts per
2024 polling district from Valgdatabasen's Befolkningsstatistik, 1 January 2020) and Denmark/data/demog_units.csv (mean
household income, code/07_demog.R).

    python3 scripts/build_country_us_denmark.py
"""
import json, os
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def denmark():
    key = "denmark"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["unit"]: r for r in read_csv(os.path.join(C, "Denmark/data/census_atlas.csv"))}
    R = [rows.get(i) for i in ids]
    dem = {r["unit"]: r for r in read_csv(os.path.join(C, "Denmark/data/demog_units.csv"))}
    pop = [p or 0 for p in G["pop"]]
    topics = [
        dict(k="origin", t="Origin (2020)", cats=[
            ["dk", "Danish origin", "#CFCAC0"], ["west", "Western immigrants &amp; descendants", "#1F78B4"],
            ["nonwest", "Non-Western immigrants &amp; descendants", "#F07D1A"]]),
        dict(k="church", t="Church of Denmark (2020)", cats=[["mem", "Member", "#C8102E"], ["non", "Not a member", "#CFCAC0"]]),
        dict(k="education", t="Highest education, residents 25+ (2020)", cats=[[c, l, col] for (c, l), col in zip(
            [("basic", "Primary school"), ("upsec", "Upper secondary"), ("voc", "Vocational"),
             ("shortmed", "Short or medium higher"), ("long", "Long higher (master&rsquo;s or more)")], ramp(5))]),
        dict(k="income", t="Household gross income (2020)", cats=[[c, l, col] for (c, l), col in zip(
            [("lt200", "Under DKK 200,000"), ("m200", "DKK 200,000&ndash;399,999"), ("m400", "DKK 400,000&ndash;749,999"),
             ("p750", "DKK 750,000 or more")], ramp(4))]),
        dict(k="tenure", t="Housing tenure, residents (2020)", cats=[
            ["own", "Owner-occupied", "#1D4580"], ["coop", "Cooperative (andel)", "#6FA0CC"], ["social", "Social housing (almen)", "#F07D1A"],
            ["private", "Private rental", "#F2C200"], ["other", "Other", "#CFCAC0"]]),
    ]
    I = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else sum(num(r[x]) for x in c))
    parts = {
        "origin": [("dk", I("dk")), ("west", I("west")), ("nonwest", I("nonwest"))],
        "church": [("mem", I("church")), ("non", I("nochurch"))],
        "education": [("basic", I("ed_basic")), ("upsec", I("ed_upsec")), ("voc", I("ed_voc")), ("shortmed", I("ed_shortmed")), ("long", I("ed_long"))],
        "income": [("lt200", I("inc_lt200")), ("m200", I("inc_200_399")), ("m400", I("inc_400_749")), ("p750", I("inc_750p"))],
        "tenure": [("own", I("ten_own")), ("coop", I("ten_coop")), ("social", I("ten_social")), ("private", I("ten_private")), ("other", I("ten_other"))],
    }

    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}

    inc = []
    for i, u in enumerate(ids):
        x = num(dem[u]["income"]) if u in dem and pop[i] else None
        inc.append(None if x is None or x <= 0 else int(round(x)))
    rp = lambda k, t, topic, cats, mx, h, tip: dict(k=k, t=t, kind="ramp", topic=topic, cats=cats, max=mx, stops=RB_RAMP, h=h, tip=tip)
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        rp("nonwest", "Non-Western origin", "origin", ["nonwest"], 20, "Non-Western immigrants and descendants, share of residents (2020)",
           "of residents of non-Western origin"),
        rp("higher", "Higher education", "education", ["shortmed", "long"], 60, "Higher education (short, medium or long), residents 25+ (2020)",
           "of residents 25+ with higher education"),
        dict(k="income", t="Household income", kind="val", lo=350, hi=1500, log=True, stops=RB_RAMP, prefix="",
             ticks=[400, 600, 1000, 1500], h="Mean household gross income (DKK 1,000, log scale, 2020)",
             tip="<b>DKK {v},000</b> mean household gross income"),
    ]
    note = ("Folketing votes from Statistics Denmark&rsquo;s Valgdatabasen on the 2024 polling districts; origin, Church of Denmark membership, "
            "education, household income and housing tenure from DST&rsquo;s registers (1 January 2020) as Valgdatabasen recomputes them onto the "
            "2024 districts, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Non-Western origin follows DST&rsquo;s regions roughly (Asia &amp; Oceania includes a few Western countries). "
          "Gray: no population statistics (14 small districts, Christiansø among them).", vals=dict(income=inc))


if __name__ == "__main__":
    denmark()

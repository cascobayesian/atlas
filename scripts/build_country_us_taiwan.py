#!/usr/bin/env python3
"""Taiwan's census overlay for the country page (assets/countries/taiwan_us.json), in the design of the US state panels; see
build_country_us.py (canada(), germany()) for the format.  Reads data/taiwan/{data,demog,profile}.json (written by
Taiwan/code/atlas_export_taiwan.R) and Taiwan/data/tw_village_demog.csv (Taiwan/code/05_demog.R), all by village (村里) of the
NLSC 2023-09-28 map, joined by MOI code (= VILLCODE) in the first pass, income by name:
  indigenous residents (lowland + mountain), % of residents, household registration December 2023 (MOI, data.gov.tw 77145);
  bachelor's degree or higher, % of residents aged 25+, 2023 (MOI, data.gov.tw 117988);
  aged 65 and over, % of residents, December 2023 (MOI, data.gov.tw 77132);
  median consolidated income per tax unit, NT$1,000, tax year 2023 (Fiscal Information Agency, data.gov.tw 103066).
Religion, immigrant background and Hakka/mainlander origin are not published by village.  Weights: registered residents.

    python3 scripts/build_country_us_taiwan.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def taiwan():
    key = "taiwan"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["VILLCODE"].zfill(11): r for r in read_csv(os.path.join(C, "Taiwan/data/tw_village_demog.csv"))}
    R = [rows.get(i) for i in ids]
    assert sum(r is not None for r in R) == len(ids), "villages without a demographics row"
    pop = [p or 0 for p in D["units"]["pop"]]

    INC = [(400, "i0", "Under NT$400,000"), (450, "i1", "NT$400,000&ndash;449,999"), (500, "i2", "NT$450,000&ndash;499,999"),
           (600, "i3", "NT$500,000&ndash;599,999"), (float("inf"), "i4", "NT$600,000 and over")]
    topics = [
        dict(k="indig", t="Indigenous status, registered residents (December 2023)", cats=[
            ["non", "Not indigenous", "#CFCAC0"], ["indig", "Indigenous (lowland or mountain)", "#00A9A5"]]),
        dict(k="edu", t="Education, residents aged 25+ (2023)", cats=[
            ["low", "Below a bachelor&rsquo;s degree", "#CFCAC0"], ["univ", "Bachelor&rsquo;s degree or higher", "#1D4F91"]]),
        dict(k="age", t="Age, registered residents (December 2023)", cats=[
            ["u65", "Under 65", "#CFCAC0"], ["a65", "Aged 65 and over", "#E07B00"]]),
        dict(k="income", t="Village median income per tax unit (tax year 2023; residents by their village&rsquo;s band)",
             cats=[[c, l, col] for (_, c, l), col in zip(INC, ramp(5))]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: num(r.get(c))
        o = {}
        if f("indigenous") is not None: o["indig"] = dict(non=100 - f("indigenous"), indig=f("indigenous"))
        if f("university") is not None: o["edu"] = dict(low=100 - f("university"), univ=f("university"))
        if f("age65") is not None: o["age"] = dict(u65=100 - f("age65"), a65=f("age65"))
        x = f("income")
        if x is not None:
            j = next(j for j, (lim, _, _) in enumerate(INC) if x < lim)
            o["income"] = {c: (100 if q == j else 0) for q, (_, c, _) in enumerate(INC)}
        return o

    inc = [num(r.get("income")) if r else None for r in R]
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="indig", t="Indigenous residents", kind="ramp", topic="indig", cats=["indig"], max=40, stops=RB_RAMP,
             h="Indigenous residents (lowland and mountain), % of registered residents (MOI, December 2023)", tip="indigenous residents"),
        dict(k="univ", t="University degree", kind="ramp", topic="edu", cats=["univ"], max=60, stops=RB_RAMP,
             h="Bachelor&rsquo;s degree or higher, % of residents aged 25+ (MOI, 2023)", tip="of residents 25+ with a bachelor&rsquo;s degree or higher"),
        dict(k="income", t="Median income", kind="val", lo=300, hi=900, log=True, stops=RB_RAMP, prefix="",
             ticks=[300, 400, 500, 700, 900], h="Median consolidated income per tax unit (NT$1,000, log scale, tax year 2023, FIA)",
             tip="<b>NT${v},000</b> median income per tax unit"),
    ]
    note = ("Legislative Yuan party-list votes from the Central Election Commission on the 7,747 villages of the 2023 map; indigenous status "
            "(data.gov.tw 77145) and age (77132) from the household registration (MOI, December 2023), education of residents aged 25+ "
            "(117988, 2023) and median consolidated income per tax unit (Fiscal Information Agency, tax year 2023, 103066), all by village. "
            "The income topic places each village&rsquo;s residents in the band of its median. Weighted by registered residents, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above (axes rescaled for display; "
          "PC1 holds 62.5% of the trace). Hover a bloc in the list to bring it forward here too. All measures are by village; density counts "
          "registered residents per km&sup2; of the whole village (MOI, December 2023). Gray: no figure (26 villages have no FIA income row). "
          "Religion, immigrant background and Hakka or mainlander origin are not published by village.", vals=dict(income=inc))


if __name__ == "__main__":
    taiwan()

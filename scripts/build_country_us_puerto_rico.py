#!/usr/bin/env python3
"""Puerto Rico census overlay for the country page: assets/countries/puerto_rico_us.json (see build_country_us.py).

Units are the 114 precincts of the 2024 map (data/puerto_rico/data.json). Measures are those of the first pass,
Puerto.Rico/data/pr_demographics_prec2024.csv (code/02_build.R), all averaged over each precinct by Census 2020 block population:
  race alone (White, Black, Some other race, Two or more races): Census 2020 PL 94-171, by block;
  bachelor's degree or higher and per-capita income: ACS 2018-22 5-year, by block group;
  place of birth (born in the 50 states, foreign-born): ACS 2018-22 5-year, by tract (given to the tract's blocks).
Religion is not collected by the Census or the ACS.

    python3 scripts/build_country_us_puerto_rico.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Puerto.Rico")


def puerto_rico():
    key = "puerto_rico"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["prec"]: r for r in read_csv(os.path.join(P, "data/pr_demographics_prec2024.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]

    INC = [(10000, "i0", "Under $10,000"), (12500, "i10", "$10,000&ndash;12,499"), (15000, "i12", "$12,500&ndash;14,999"),
           (20000, "i15", "$15,000&ndash;19,999"), (float("inf"), "i20", "$20,000 and over")]
    topics = [
        dict(k="race", t="Race (Census 2020)", cats=[
            ["white", "White alone", "#E31A1C"], ["black", "Black alone", "#1F78B4"], ["other", "Some other race alone", "#F2C200"],
            ["two", "Two or more races", "#33A02C"], ["rest", "American Indian, Asian and other", "#B5B1A7"]]),
        dict(k="education", t="Education (ACS 2018&ndash;22)", cats=[
            ["lt_ba", "Below a bachelor&rsquo;s degree", "#CFCAC0"], ["ba", "Bachelor&rsquo;s degree or higher", "#1D4580"]]),
        dict(k="birth", t="Place of birth (ACS 2018&ndash;22)", cats=[
            ["pr", "Born in Puerto Rico or abroad to U.S. parents", "#CFCAC0"], ["us", "Born in the 50 states", "#6FA0CC"],
            ["foreign", "Foreign-born", "#8C510A"]]),
        dict(k="income", t="Per-capita income of the precinct (ACS 2018&ndash;22)", cats=[[c, l, col] for (_, c, l), col in zip(INC, ramp(5))]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: num(r[c])
        o = {}
        o["race"] = composition(r, [("white", lambda r: f("white")), ("black", lambda r: f("black")), ("other", lambda r: f("other_race")),
                                    ("two", lambda r: f("two_plus")),
                                    ("rest", lambda r: max(0.0, 1 - f("white") - f("black") - f("other_race") - f("two_plus")))])
        if f("ba_plus") is not None: o["education"] = dict(lt_ba=100 * (1 - f("ba_plus")), ba=100 * f("ba_plus"))
        if None not in (f("born_us_states"), f("foreign_born")):
            o["birth"] = composition(r, [("pr", lambda r: 1 - f("born_us_states") - f("foreign_born")),
                                         ("us", lambda r: f("born_us_states")), ("foreign", lambda r: f("foreign_born"))])
        x = f("pc_income")
        if x is not None:
            j = next(j for j, (lim, _, _) in enumerate(INC) if x < lim)
            o["income"] = {c: (100 if q == j else 0) for q, (_, c, _) in enumerate(INC)}
        return {k: x for k, x in o.items() if x is not None}

    inc = [None if r is None or num(r["pc_income"]) is None else int(round(num(r["pc_income"]), -1)) for r in R]
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="race", t="Race", kind="mix", topic="race", relative=1,
             h="Race, against Puerto Rico as a whole",
             note="Colours mix White alone, Black alone, Some other race, Two or more races and the rest, each weighed against its island-wide share (Census 2020)."),
        dict(k="ba", t="Bachelor&rsquo;s or higher", kind="ramp", topic="education", cats=["ba"], max=50, stops=RB_RAMP,
             h="Bachelor&rsquo;s degree or higher (ACS 2018&ndash;22, block groups)", tip="with a bachelor&rsquo;s degree or higher"),
        dict(k="income", t="Income", kind="val", lo=8000, hi=32000, log=True, stops=RB_RAMP, prefix="$",
             ticks=[8000, 12000, 16000, 24000, 32000], h="Per-capita income (ACS 2018&ndash;22, block groups; log scale)",
             tip="<b>${v}</b> per-capita income"),
    ]
    note = ("Governor votes from the CEE&rsquo;s Escrutinio General on the 114 precincts of the 2024 map; race from the Census 2020 "
            "PL 94-171 blocks; education and per-capita income from ACS 2018&ndash;22 block groups and place of birth from ACS tracts, "
            "given to their Census 2020 blocks and averaged over each precinct by block population (education over all residents, not "
            "only those 25+), summed over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Education and income are ACS 2018&ndash;22 block-group estimates and place of birth tract estimates, averaged over each "
          "precinct by Census 2020 block population. Religion is not collected by the Census. Gray: no data.", vals=dict(income=inc))


if __name__ == "__main__":
    puerto_rico()

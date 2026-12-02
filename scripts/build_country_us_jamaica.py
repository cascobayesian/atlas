#!/usr/bin/env python3
"""Jamaica census overlay for the country page: assets/countries/jamaica_us.json (see build_country_us.py).

Units are the 6,229 polling divisions of the 2025 map (data/jamaica/data.json). Census measures are those the first pass
joined to divisions (Jamaica/code/07_geometry_census.R -> work/panel/census_pd.csv):
  residents, density and urban share: STATIN 2022 census enumeration districts (population and urban/rural class),
    split to divisions by area share (no finer population layer exists);
  education: STATIN 2011 census, highest attainment of the population 3+, by PARISH only (14 values); every division
    takes its parish's shares.
Religion, ethnicity, birthplace and income are not published below parish (or were not obtained), so they are absent.

    python3 scripts/build_country_us_jamaica.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Jamaica")


def jamaica():
    key = "jamaica"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {"%02d_%03d" % (int(r["const_no"]), int(r["pd"])): r for r in read_csv(os.path.join(P, "work/panel/census_pd.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]

    topics = [
        dict(k="education", t="Highest education, population 3+ (2011, parish)", cats=[[c, l, col] for (c, l), col in zip(
            [("below", "Below secondary"), ("sec", "Secondary"), ("ter", "University or other tertiary")], ramp(3))]),
        dict(k="urban", t="Urban or rural (2022 census districts)", cats=[["rural", "Rural", "#CFCAC0"], ["urban", "Urban", "#1D4580"]]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: num(r[c])
        o = {}
        if None not in (f("secondary_plus_pct"), f("tertiary_pct")):
            o["education"] = composition(r, [("below", lambda r: 100 - f("secondary_plus_pct")),
                                             ("sec", lambda r: f("secondary_plus_pct") - f("tertiary_pct")),
                                             ("ter", lambda r: f("tertiary_pct"))])
        if f("urban_pct") is not None and (f("pop") or 0) > 0:
            o["urban"] = dict(rural=100 - f("urban_pct"), urban=f("urban_pct"))
        return {k: x for k, x in o.items() if x is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="tertiary", t="Tertiary education", kind="ramp", topic="education", cats=["ter"], max=17, stops=RB_RAMP,
             h="Population 3+ with university or other tertiary education (2011 census, by parish: 14 values)",
             tip="with tertiary education (parish)"),
        dict(k="urban", t="Urban share", kind="ramp", topic="urban", cats=["urban"], max=100, stops=RB_RAMP,
             h="Residents in urban enumeration districts (2022 census, areal-weighted)", tip="of residents urban"),
        dict(k="jlp", t="JLP vote", kind="keep"),
    ]
    note = ("General-election votes from the ECJ&rsquo;s box-by-box results, carried onto the 2025 polling divisions; residents and the "
            "urban share from STATIN&rsquo;s 2022 census enumeration districts, split to divisions by area; education from the 2011 "
            "census by parish only (each division takes its parish&rsquo;s shares). Religion, ethnicity, birthplace and income are not "
            "published below parish. Summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Education is known only by parish, so divisions in one parish share a colour. Gray: no data.")


if __name__ == "__main__":
    jamaica()

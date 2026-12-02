#!/usr/bin/env python3
"""Australia census overlay for the country page: assets/countries/australia_us.json (see build_country_us.py).

Units are the 60,524 2021 ASGS Statistical Area 1s (SA1) with 2025 House votes, in data/australia/data.json.
Census: ABS 2021 Census General Community Profile at SA1 (tables G01, G02, G14, G33, G49B), the same units as the votes,
as counts in Australia/data/atlas_census_sa1.csv (written by Australia/code/atlas_export_australia.R). Five topics:
religion, Aboriginal and Torres Strait Islander status, birthplace, highest non-school qualification (15+) and weekly
household income. Four demographic PCAs: density, bachelor's degree or higher, born overseas, Indigenous share.

    python3 scripts/build_country_us_australia.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

REL = [["none", "No religion or secular beliefs", "#CFCAC0"], ["catholic", "Catholic", "#7B3294"], ["anglican", "Anglican", "#C2A5CF"],
       ["othchr", "Other Christian", "#4E79A7"], ["islam", "Islam", "#2E9E3A"], ["other", "Buddhism, Hinduism, Judaism and other", "#F28E2B"]]
IND = [["nonindig", "Non-Indigenous (or not stated)", "#CFCAC0"], ["indig", "Aboriginal and/or Torres Strait Islander", "#C0392B"]]
BORN = [["au", "Born in Australia", "#CFCAC0"], ["os", "Born overseas", "#1D4F91"]]
EDU = [[c, l, col] for (c, l), col in zip(
    [("none", "No non-school qualification"), ("cert", "Certificate"), ("dip", "Advanced diploma or diploma"),
     ("bachelor", "Bachelor&rsquo;s degree"), ("post", "Graduate diploma, certificate or postgraduate degree")], ramp(5))]
INC = [[c, l, col] for (c, l), col in zip(
    [("lt650", "Under $650 a week"), ("lt1250", "$650&ndash;1,249"), ("lt2000", "$1,250&ndash;1,999"),
     ("lt3000", "$2,000&ndash;2,999"), ("ge3000", "$3,000 or more")], ramp(5))]


def australia():
    key = "australia"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    pop = [p or 0 for p in D["units"]["pop"]]
    rows = {r["sa1"]: r for r in read_csv(os.path.join(C, "Australia/data/atlas_census_sa1.csv"))}
    R = [rows.get(i) for i in ids]
    topics = [
        dict(k="religion", t="Religious affiliation, 2021 Census", cats=REL),
        dict(k="indigenous", t="Aboriginal and Torres Strait Islander status, 2021 Census", cats=IND),
        dict(k="born", t="Birthplace, 2021 Census", cats=BORN),
        dict(k="education", t="Highest non-school qualification, residents 15+", cats=EDU),
        dict(k="income", t="Weekly household income (households stating all incomes)", cats=INC),
    ]
    S = lambda *cs: (lambda r: sum(num(r[c]) or 0 for c in cs))
    parts = dict(
        religion=[("none", S("rel_none")), ("catholic", S("rel_catholic")), ("anglican", S("rel_anglican")),
                  ("othchr", S("rel_othchr")), ("islam", S("rel_islam")), ("other", S("rel_other"))],
        indigenous=[("nonindig", S("nonindig")), ("indig", S("indig"))],
        born=[("au", S("born_au")), ("os", S("born_os"))],
        education=[("none", S("q_none")), ("cert", S("q_cert")), ("dip", S("q_dip")), ("bachelor", S("q_bach")), ("post", S("q_post"))],
        income=[("lt650", S("hi_lt650")), ("lt1250", S("hi_lt1250")), ("lt2000", S("hi_lt2000")), ("lt3000", S("hi_lt3000")),
                ("ge3000", S("hi_ge3000"))],
    )

    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}

    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="degree", t="Bachelor&rsquo;s degree", kind="ramp", topic="education", cats=["bachelor", "post"], max=50, stops=RB_RAMP,
             h="Bachelor&rsquo;s degree or higher, residents 15+ (2021 Census)", tip="of residents 15+ with a bachelor&rsquo;s degree or higher"),
        dict(k="born", t="Born overseas", kind="ramp", topic="born", cats=["os"], max=60, stops=RB_RAMP,
             h="Born overseas, residents stating a birthplace (2021 Census)", tip="born overseas"),
        dict(k="indig", t="Indigenous", kind="ramp", topic="indigenous", cats=["indig"], max=25, stops=RB_RAMP,
             h="Aboriginal and/or Torres Strait Islander residents (2021 Census)", tip="Aboriginal and/or Torres Strait Islander"),
    ]
    note = ("House first preferences from the AEC, split from polling places and declaration vote types over SA1s with the AEC "
            "votes-by-SA1 files (SA1 shares are modelled, not counted); religion, Indigenous status, birthplace, qualifications and "
            "household income from the ABS 2021 Census General Community Profile at SA1 (the same units; ABS cell perturbation adds "
            "small random noise to small SA1s; not stated excluded), summed over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. Gray: no data.")


if __name__ == "__main__":
    australia()

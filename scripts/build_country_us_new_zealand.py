#!/usr/bin/env python3
"""New Zealand census overlay for the country page: assets/countries/new_zealand_us.json (see build_country_us.py).

Units are the 1,563 statistical areas (SA2 2023) with an Election Day voting place in 2023, in data/new_zealand/data.json.
Census: Stats NZ 2023 Census totals by topic for individuals by SA2 (parts 1 and 2), the same units as the votes, as
counts in New.Zealand/data/atlas_census_sa2.csv (written by New.Zealand/code/atlas_export_new_zealand.R). Five topics:
ethnicity (responses: people may give several, so the shares are of all ethnic responses), religion, highest
qualification (15+), birthplace and personal income (15+). Four demographic PCAs: density, ethnicity, bachelor's degree
or higher, median personal income.

    python3 scripts/build_country_us_new_zealand.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

ETH = [["european", "European", "#CFCAC0"], ["maori", "Māori", "#C0392B"], ["pacific", "Pacific Peoples", "#1F78B4"],
       ["asian", "Asian", "#F2C200"], ["other", "Middle Eastern, Latin American, African and other", "#8E6BB8"]]
REL = [["none", "No religion", "#CFCAC0"], ["christian", "Christian", "#7B3294"], ["hindu", "Hindu", "#F28E2B"],
       ["muslim", "Muslim", "#2E9E3A"], ["other", "Buddhist, Māori and other religions", "#1F78B4"]]
EDU = [[c, l, col] for (c, l), col in zip(
    [("none", "No qualification"), ("school", "School qualification"), ("cert", "Post-school certificate or diploma"),
     ("bachelor", "Bachelor&rsquo;s degree"), ("post", "Postgraduate degree")], ramp(5))]
INC = [[c, l, col] for (c, l), col in zip(
    [("lt20", "$20,000 or less"), ("lt50", "$20,001&ndash;50,000"), ("lt100", "$50,001&ndash;100,000"), ("ge100", "Over $100,000")], ramp(4))]


def new_zealand():
    key = "new_zealand"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    pop = [p or 0 for p in D["units"]["pop"]]
    rows = {r["sa2"]: r for r in read_csv(os.path.join(C, "New.Zealand/data/atlas_census_sa2.csv"))}
    R = [rows.get(i) for i in ids]
    topics = [
        dict(k="ethnicity", t="Ethnicity (share of ethnic responses), 2023 Census", cats=ETH),
        dict(k="religion", t="Religious affiliation, 2023 Census", cats=REL),
        dict(k="education", t="Highest qualification, residents 15+", cats=EDU),
        dict(k="born", t="Birthplace, 2023 Census", cats=[["nz", "Born in New Zealand", "#CFCAC0"], ["overseas", "Born overseas", "#1D4F91"]]),
        dict(k="income", t="Personal income, residents 15+", cats=INC),
    ]
    S = lambda *cs: (lambda r: sum(num(r[c]) or 0 for c in cs))    # suppressed cells count as 0
    parts = dict(
        ethnicity=[("european", S("eth_european")), ("maori", S("eth_maori")), ("pacific", S("eth_pacific")),
                   ("asian", S("eth_asian")), ("other", S("eth_melaa", "eth_other"))],
        religion=[("none", S("rel_none")), ("christian", S("rel_christian")), ("hindu", S("rel_hindu")), ("muslim", S("rel_muslim")),
                  ("other", S("rel_buddhist", "rel_jewish", "rel_maori", "rel_spiritual", "rel_other"))],
        education=[("none", S("edu_none")), ("school", S("edu_l1", "edu_l2", "edu_l3", "edu_overseas_sec")),
                   ("cert", S("edu_l4", "edu_l5", "edu_l6")), ("bachelor", S("edu_bachelor")),
                   ("post", S("edu_honours", "edu_masters", "edu_doctorate"))],
        born=[("nz", S("born_nz")), ("overseas", S("born_overseas"))],
        income=[("lt20", S("inc_0_10k", "inc_10_20k")), ("lt50", S("inc_20_30k", "inc_30_50k")),
                ("lt100", S("inc_50_70k", "inc_70_100k")), ("ge100", S("inc_100k_plus"))],
    )

    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}

    inc = [num(r["inc_median"]) if r else None for r in R]
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="ethnicity", t="Ethnicity", kind="mix", topic="ethnicity", colors=["#CFCAC0", "#E31A1C", "#1F78B4", "#F2C200", "#8E6BB8"],
             h="Ethnicity, 2023 Census (colours mixed by share of ethnic responses)"),
        dict(k="degree", t="Bachelor&rsquo;s degree", kind="ramp", topic="education", cats=["bachelor", "post"], max=50, stops=RB_RAMP,
             h="Bachelor&rsquo;s degree or higher, residents 15+", tip="of residents 15+ with a bachelor&rsquo;s degree or higher"),
        dict(k="income", t="Median income", kind="val", lo=25000, hi=65000, stops=RB_RAMP, prefix="$",
             ticks=[30000, 40000, 50000, 60000], h="Median personal income, residents 15+ (2023 Census)",
             tip="<b>${v}</b> median personal income"),
    ]
    note = ("Party votes at Election Day voting places (Electoral Commission), each place assigned to the 2023 SA2 that contains it; "
            "ethnicity, religion, qualifications, birthplace and income from the 2023 Census (Stats NZ, by SA2, the same units; "
            "people may give several ethnicities, so ethnicity is shown as shares of ethnic responses), summed over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. Gray: no data.",
          vals=dict(income=inc))


if __name__ == "__main__":
    new_zealand()

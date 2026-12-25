#!/usr/bin/env python3
"""North Macedonia's census overlay for the country page (assets/countries/macedonia_us.json); DRAFT, local only.
Reads data/macedonia/{data,demog,profile}.json (Macedonia/model/atlas_export_mk.R) and
Macedonia/output/census/census2021_station.csv (2021 census ethnicity by settlement, MakStat T1503P21, carried to each
2024 polling station through its settlement: code/32_census_station.py).

    python3 scripts/build_country_us_macedonia.py [key]
"""
import json, os, sys
from build_country_us import build, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def macedonia(key="macedonia"):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["station"]: r for r in read_csv(os.path.join(C, "Macedonia/output/census/census2021_station.csv")) if r["match"] != "none"}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    ETHC = ["#C0392B", "#1F5FA8", "#2E8B57", "#E3A21A", "#7B3294", "#B8B0A2"]
    topics = [dict(k="ethnicity", t="Ethnicity of the settlement (2021 census)", cats=[
        ["mac", "Macedonian", ETHC[0]], ["alb", "Albanian", ETHC[1]], ["tur", "Turkish", ETHC[2]], ["roma", "Roma", ETHC[3]],
        ["ser", "Serb, Vlach or Bosniak", ETHC[4]], ["oth", "Other, undeclared or not recorded", ETHC[5]]])]
    I = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else sum(num(r[x]) for x in c))
    parts = {"ethnicity": [("mac", I("eth_macedonians")), ("alb", I("eth_albanians")), ("tur", I("eth_turks")), ("roma", I("eth_roma")),
                           ("ser", I("eth_serbs", "eth_vlachs", "eth_bosniaks")),
                           ("oth", I("eth_other", "eth_undeclared", "eth_unknown", "eth_persons"))]}
    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="ethnicity", t="Ethnicity", kind="mix", topic="ethnicity", colors=ETHC, h="Ethnicity of the settlement (2021 census)",
             note="Colours mix in proportion to each group&rsquo;s share of the residents of the station&rsquo;s settlement, 2021 census. "
                  "Stations in the same town share its mix."),
        dict(k="alb", t="Albanian", kind="ramp", topic="ethnicity", cats=["alb"], max=100, stops=RB_RAMP,
             h="Albanian residents of the settlement (2021 census)", tip="Albanian"),
        dict(k="trroma", t="Turkish and Roma", kind="ramp", topic="ethnicity", cats=["tur", "roma"], max=50, stops=RB_RAMP,
             h="Turkish and Roma residents of the settlement (2021 census)", tip="Turkish or Roma"),
    ]
    note = ("Parliamentary votes from the State Election Commission&rsquo;s polling-station results; ethnicity of the station&rsquo;s settlement "
            "(2021 census, State Statistical Office, MakStat table T1503P21; 7% of residents were counted from administrative sources with no "
            "ethnicity, shown as not recorded). Weighted by estimated residents, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too.")


WHY = {
    "macedonia": "DRAFT. K = 9 by the 3% rule on the K = 2–35 sweep (ten starts each): every K up to 9 keeps all blocs at 3% of stations "
                 "or more (smallest 173, 5.0%); at K = 10 the smallest bloc (Kumanovo, ZNAM) falls to 82 (2.4%). Five of the ten K = 9 starts "
                 "reach the best fit. Bloc names are unconfirmed drafts",
    "macedonia_1pct": "DRAFT. K = 14 by the strict 1% rule on the K = 2–35 sweep: every K up to 14 keeps all blocs at 1% of stations or more "
                      "(smallest 38, 1.1%: Šuto Orizari); at K = 15 the smallest falls to 34 (0.98%). Only one of the ten K = 14 starts reaches "
                      "the best fit, so the bloc boundaries are provisional. Bloc names are unconfirmed drafts",
}


def page(key, k):
    r = dict(key=key, title="North Macedonia", k=str(k), kShade="5", model="Dirichlet-multinomial mixture",
             data="3,463 polling stations (2024; 2016 stations linked by number and settlement), parliamentary elections 2016 and 2024, "
                  "votes by list (lists under 1% folded into Other); no station boundaries are published, so stations are drawn as Voronoi cells",
             why=WHY[key],
             unit="polling stations", panels=True)
    json.dump(r, open(os.path.join(REPO, "assets", "countries", key + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    for key in sys.argv[1:] or [k for k in WHY if os.path.exists(os.path.join(REPO, "data", k, "data.json"))]:
        macedonia(key)
        page(key, len(json.load(open(os.path.join(REPO, "data", key, "data.json")))["blocs"]))

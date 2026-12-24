#!/usr/bin/env python3
"""Bosnia and Herzegovina's census overlay for the country page (assets/countries/bosnia_us.json), in the design of the US
state panels; see build_country_us.py (canada(), germany()) for the format.  Reads data/bosnia/{data,demog,profile}.json
(written by Bosnia/hor_panel/model/atlas_export_stations.R) and Bosnia/hor_panel/output/census/census2013_station.csv
(2013 census by municipality: BHAS final results, and BHAS Book 8 for migration; built by scripts/09_census_2013.py and
model/census_covariates.R).  The 2013 census used the same 142 municipalities as the units, so the match is one-to-one.

    python3 scripts/build_country_us_bosnia.py               (bosnia, and bosnia_1pct when data/bosnia_1pct exists)
    python3 scripts/build_country_us_bosnia.py bosnia_1pct

Variants (assets/country.js VARIANTS; records written here, not on the globe): bosnia_1pct = the 1% rule (K = 16),
exported by K=16 ATLAS_KEY=bosnia_1pct Rscript model/atlas_export_stations.R.
"""
import json, os, sys
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def bosnia(key="bosnia", stations=True):
    """stations=True (the atlas entry since 2026-12-17): the 4,857 polling stations of data/bosnia (written by
    Bosnia/hor_panel/model/atlas_export_stations.R), each carrying its municipality's census figures, except ethnicity,
    which is its settlement's where the station name matched a settlement (census2013_station.csv).
    stations=False: the 142 municipalities of the retired municipal page (atlas_export_atlas_panel.R)."""
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    if stations:
        rows = {}
        for r in read_csv(os.path.join(C, "Bosnia/hor_panel/output/census/census2013_station.csv")):
            o = {k[5:]: x for k, x in r.items() if k.startswith("muni_")}             # municipal figures, unprefixed
            if r["settlement_match"] != "town":                                       # a matched settlement: its ethnicity
                for g in ("bosniak", "croat", "serb", "other", "undeclared"): o["eth_" + g] = r["set_" + g]
            rows[r["station_code"]] = o
    else:
        rows = {r["muni_code"]: r for r in read_csv(os.path.join(C, "Bosnia/hor_panel/output/census/census2013_municipal.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    ETHC = ["#2E8B3E", "#1F78B4", "#C0392B", "#B8B0A2"]
    topics = [
        dict(k="ethnicity", t="Ethnicity of the settlement (2013 census; the municipality where no settlement matched)" if stations else "Ethnicity (2013 census)", cats=[
            ["bos", "Bosniak", ETHC[0]], ["cro", "Croat", ETHC[1]], ["ser", "Serb", ETHC[2]], ["oth", "Other, undeclared or no answer", ETHC[3]]]),
        dict(k="religion", t="Religion (2013 census)", cats=[
            ["islam", "Islam", "#2E8B3E"], ["cath", "Catholic", "#1F78B4"], ["orth", "Orthodox", "#C0392B"],
            ["none", "Agnostic or atheist", "#7B3294"], ["oth", "Other, undeclared or no answer", "#B8B0A2"]]),
        dict(k="language", t="Mother tongue (2013 census)", cats=[
            ["bos", "Bosnian", "#2E8B3E"], ["cro", "Croatian", "#1F78B4"], ["ser", "Serbian", "#C0392B"], ["oth", "Other or no answer", "#B8B0A2"]]),
        dict(k="education", t="Education, residents 15+ (2013 census)", cats=[[c, l, col] for (c, l), col in zip(
            [("none", "None or incomplete primary"), ("prim", "Primary"), ("sec", "Secondary"), ("tert", "Higher or university")], ramp(4))]),
        dict(k="migration", t="Where residents came from (2013 census)", cats=[[c, l, col] for (c, l), col in zip(
            [("same", "Same place since birth"), ("muni", "Moved within the municipality"), ("ent", "From elsewhere in the same entity"),
             ("other", "From the other entity"), ("abroad", "From abroad"), ("unk", "Moved, origin not stated")], ramp(6))]),
    ]
    I = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else sum(num(r[x]) for x in c))
    MIG = ("mig_from_same_muni", "mig_from_other_muni_same_entity", "mig_from_other_entity", "mig_from_abroad")
    parts = {
        "ethnicity": [("bos", I("eth_bosniak")), ("cro", I("eth_croat")), ("ser", I("eth_serb")), ("oth", I("eth_other", "eth_undeclared"))],
        "religion": [("islam", I("rel_islam")), ("cath", I("rel_catholic")), ("orth", I("rel_orthodox")), ("none", I("rel_none")),
                     ("oth", I("rel_undeclared", "rel_other"))],
        "language": [("bos", I("lang_bosnian")), ("cro", I("lang_croatian")), ("ser", I("lang_serbian")), ("oth", I("lang_other"))],
        "education": [("none", I("edu_none_or_incomplete_primary")), ("prim", I("edu_primary")), ("sec", I("edu_secondary")), ("tert", I("edu_tertiary"))],
        "migration": [("same", I("mig_same_place_since_birth")), ("muni", I("mig_from_same_muni")), ("ent", I("mig_from_other_muni_same_entity")),
                      ("other", I("mig_from_other_entity")), ("abroad", I("mig_from_abroad")),
                      ("unk", lambda r: None if any(num(r.get(x)) is None for x in MIG + ("mig_migrated_total",))
                       else max(0.0, num(r["mig_migrated_total"]) - sum(num(r[x]) for x in MIG)))],
    }
    def comp(i):
        r = R[i]
        if r is None: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="ethnicity", t="Ethnicity", kind="mix", topic="ethnicity", colors=ETHC,
             h="Ethnicity (2013 census)", note=("Colours mix in proportion to each group&rsquo;s share of the residents of the station&rsquo;s settlement "
             "(its municipality&rsquo;s where the station name matched no settlement), 2013 census." if stations else
             "Colours mix in proportion to each group&rsquo;s share of the municipality&rsquo;s residents (2013 census).")),
        dict(k="tert", t="Higher education", kind="ramp", topic="education", cats=["tert"], max=25, stops=RB_RAMP,
             h="Residents 15+ with higher or university education (2013 census)", tip="with higher or university education"),
        dict(k="other", t="From the other entity", kind="ramp", topic="migration", cats=["other"], max=25, stops=RB_RAMP,
             h="Residents who moved from the other entity (2013 census)", tip="moved from the other entity"),
    ]
    note = ("House of Representatives votes from CIK BiH&rsquo;s polling-station results, summed to the 142 municipalities; ethnicity, religion, "
            "mother tongue and education from the 2013 census final results and migration from its Book 8 (Agency for Statistics of BiH), "
            "by municipality, weighted by 2013 residents, summed over")
    if stations:
        note = ("House of Representatives votes from CIK BiH&rsquo;s polling-station results; ethnicity of the station&rsquo;s settlement (2013 census, "
                "settlement matched by station name; the municipality&rsquo;s where none matched, about two in five stations); religion, mother tongue, "
                "education and migration by municipality (every station carries its municipality&rsquo;s figures). Agency for Statistics of BiH. "
                "Weighted by estimated residents, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Census figures are the Agency for Statistics&rsquo; (BHAS); Republika Srpska&rsquo;s institute does not accept them and publishes its own ethnicity counts, "
          "with fewer residents and, in some municipalities, a lower Bosniak share.")


VARIANTS = {
    "bosnia_1pct": (16, "K = 16 by the 1% rule on the K = 2–20 sweep (ten starts each): every K up to 16 keeps all blocs at 1% of "
                        "stations or more (smallest 101, 2.1%: Zenica); at K = 17 the smallest bloc falls to 46 (0.95%). Only one of the "
                        "K = 16 starts reaches the best fit, so the bloc boundaries are provisional. Draft bloc names"),
}


def page(key):
    """Variant record (as austria_1pct.json): the Bosnia record's model and data, this fit's K and why."""
    c = json.load(open(os.path.join(REPO, "assets", "countries", "bosnia.json"), encoding="utf-8"))
    k, why = VARIANTS[key]
    r = dict(key=key, title=c["title"], k=k, kShade=c.get("kShade", 5), model=c["model"], data=c["data"], why=why,
             unit="polling stations", panels=True)
    json.dump(r, open(os.path.join(REPO, "assets", "countries", key + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    keys = sys.argv[1:] or ["bosnia"] + [k for k in VARIANTS if os.path.exists(os.path.join(REPO, "data", k, "data.json"))]
    for key in keys:
        bosnia(key)
        if key in VARIANTS: page(key)

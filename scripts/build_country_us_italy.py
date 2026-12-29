#!/usr/bin/env python3
"""Italy's census overlay for the country page (assets/countries/italy_us.json), in the design of the US state panels;
see build_country_us.py (canada(), germany()) for the format.  Reads data/italy/{data,demog,profile}.json (written by
Italy/code/atlas_export_italy.R) and Italy/data/demog_2022.csv (Italy/code/04_demog.R: ISTAT residents and foreign
residents 1 Jan 2022; 2011 census sections aggregated to the 2022 comuni for tertiary degree and unemployment; MEF IRPEF
taxable income, tax year 2022).  Italy's census collects no religion or ethnicity.

    python3 scripts/build_country_us_italy.py               (italy, and each variant whose data/<key> exists)
    python3 scripts/build_country_us_italy.py italy_1pct

The main page (italy) is a 2% rule, K = 15: K=15 Rscript code/atlas_export_italy.R.  Variants (assets/country.js VARIANTS;
records written here, not on the globe): italy_1pct = the 1% rule (K = 17), K=17 ATLAS_KEY=italy_1pct Rscript code/atlas_export_italy.R;
italy_3pct = the 3% rule (K = 3), K=3 ATLAS_KEY=italy_3pct Rscript code/atlas_export_italy.R.
"""
import json, os, sys
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


def italy(key="italy"):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["code"]: r for r in read_csv(os.path.join(C, "Italy/data/demog_2022.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in G["pop"]]
    topics = [
        dict(k="citizen", t="Citizenship, residents (2022)", cats=[
            ["it", "Italian citizens", "#CFCAC0"], ["for", "Foreign residents", "#F07D1A"]]),
        dict(k="education", t="Tertiary degree, residents 6+ (2011 census)", cats=[
            ["nodeg", "No tertiary degree", "#CFCAC0"], ["deg", "Tertiary degree", "#1D4580"]]),
        dict(k="labour", t="Labour force (2011 census)", cats=[
            ["emp", "Employed or seeking a first job", "#CFCAC0"], ["unemp", "Unemployed after a previous job", "#B2182B"]]),
    ]
    P = lambda c: (lambda r: num(r.get(c)))
    Q = lambda c: (lambda r: None if num(r.get(c)) is None else 100 - num(r[c]))
    parts = {
        "citizen": [("it", Q("foreign_pct")), ("for", P("foreign_pct"))],
        "education": [("nodeg", Q("degree_pct")), ("deg", P("degree_pct"))],
        "labour": [("emp", Q("unemp_pct")), ("unemp", P("unemp_pct"))],
    }

    def comp(i):
        r = R[i]
        if r is None or not pop[i]: return {}
        o = {k: composition(r, p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}

    inc = []
    for i, u in enumerate(ids):
        x = num(rows[u]["income"]) if u in rows and pop[i] else None
        inc.append(None if x is None or x <= 0 else int(round(x)))
    rp = lambda k, t, topic, cats, mx, h, tip: dict(k=k, t=t, kind="ramp", topic=topic, cats=cats, max=mx, stops=RB_RAMP, h=h, tip=tip)
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        rp("foreign", "Foreign residents", "citizen", ["for"], 20, "Foreign residents, share of residents (1 January 2022)",
           "of residents are foreign citizens"),
        rp("degree", "Tertiary degree", "education", ["deg"], 20, "Residents 6+ with a tertiary degree (2011 census)",
           "of residents 6+ with a tertiary degree (2011)"),
        dict(k="income", t="Taxable income", kind="val", lo=13000, hi=28000, log=False, stops=RB_RAMP, prefix="&euro;",
             ticks=[13000, 18000, 23000, 28000], h="Mean taxable income per taxpayer (IRPEF, tax year 2022)",
             tip="<b>&euro;{v}</b> mean taxable income per taxpayer"),
    ]
    note = ("Chamber list votes from Eligendo on the 2022 comuni; residents and foreign residents from ISTAT (1 January 2022); tertiary "
            "degree (residents 6+) and unemployment (ISTAT P62/P60: people out of work and seeking a new job, as a share of the labour force; first-job seekers are not counted as unemployed) from the 2011 census, summed from census sections onto the 2022 comuni; "
            "mean taxable income per taxpayer from the MEF IRPEF returns for 2022 (comuni merged in 2023&ndash;24 take the merged comune&rsquo;s "
            "value). Italy collects no religion or ethnicity. Averages weighted by residents, summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Education and unemployment are from the 2011 census (the last with comune-level detail used here); income is per taxpayer, "
          "not per household. Italy collects no religion or ethnicity.", vals=dict(income=inc))


VARIANTS = {
    "italy_1pct": (17, "K = 17 by the 1% rule on the K = 2&ndash;20 sweep (ten starts each, &zeta; = 1, on moosehead): every K up to 17 keeps all blocs at 1% of "
                       "comuni or more (smallest 155, 2.0%: Trentino); at K = 18 the smallest bloc falls to 78 (0.99%). Only one of the ten K = 17 starts "
                       "reaches the best fit, so the finer splits are provisional. Draft bloc names"),
    "italy_3pct": (3, "K = 3 by the 3% rule on the K = 2&ndash;20 sweep (ten starts each, &zeta; = 1, on moosehead): from K = 4 on, the Alpine autonomist "
                      "bloc of South Tyrol and Valle d&rsquo;Aosta (184 comuni, 2.3%) stays under 3% at every K, so this one small region caps the 3% rule. "
                      "3 of 10 K = 3 starts reach the best fit. At this K the autonomist comuni and Florence sit in the South and islands bloc. Draft bloc names"),
}


def page(key):
    """Variant record (as bosnia_1pct.json): the Italy record's model and data, this fit's K and why."""
    c = json.load(open(os.path.join(REPO, "assets", "countries", "italy.json"), encoding="utf-8"))
    k, why = VARIANTS[key]
    r = dict(key=key, title=c["title"], k=k, kShade=c.get("kShade", 5), model=c["model"], data=c["data"], why=why,
             unit="comuni", panels=True)
    json.dump(r, open(os.path.join(REPO, "assets", "countries", key + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    keys = sys.argv[1:] or ["italy"] + [k for k in VARIANTS if os.path.exists(os.path.join(REPO, "data", k, "data.json"))]
    for key in keys:
        italy(key)
        if key in VARIANTS: page(key)

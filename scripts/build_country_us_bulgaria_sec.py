#!/usr/bin/env python3
"""Census overlay for the DRAFT Bulgaria polling-section page (assets/countries/bulgaria_sec_us.json), in the design of the US
state panels; see build_country_us.py for the format.  Reads data/bulgaria_sec/{data,demog,profile}.json (written by
Bulgaria/model/atlas_export_sections.R), Bulgaria/data/parliament_section_2021_2026.csv (section -> municipality) and
Bulgaria/data/census2021_municipality.csv (NSI 2021 census, Infostat; code/census_2021.py).

Ethnic group, mother tongue, religion and education are published by NSI only down to the municipality, so EVERY SECTION TAKES
ITS MUNICIPALITY'S VALUE; the Demographics tab opens with a notice saying so (banner).  Ethnic group, mother tongue and religion
are shares of the residents who answered the (voluntary) question with a group; education is of residents 7+ who have left or
are in school (children not yet at school excluded).  Density (demog.json dens) is the municipality's residents per km2.
Weights: 2026 valid votes.

    python3 scripts/build_country_us_bulgaria_sec.py [key]      (default bulgaria_sec)
"""
import json, os, sys
from build_country_us import build, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

B = os.path.join(C, "Bulgaria")


def bulgaria_sec(key="bulgaria_sec"):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    sec = {r["section"]: r["obshtina"] for r in read_csv(os.path.join(B, "data/parliament_section_2021_2026.csv"))}
    cen = {r["obshtina"]: r for r in read_csv(os.path.join(B, "data/census2021_municipality.csv"))}
    R = [cen.get(sec.get(i)) for i in ids]
    assert all(r is not None for r in R), "a section without its municipality's census row"
    pop = [p or 0 for p in G["pop"]]

    topics = [
        dict(k="ethnic", t="Ethnic group, municipality (2021 census; of those answering)", cats=[
            ["bg", "Bulgarian", "#CFCAC0"], ["tr", "Turkish", "#C0392B"], ["roma", "Roma", "#F07D1A"], ["oth", "Other", "#7B3294"]]),
        dict(k="tongue", t="Mother tongue, municipality (2021 census; of those answering)", cats=[
            ["bg", "Bulgarian", "#CFCAC0"], ["tr", "Turkish", "#C0392B"], ["rom", "Romani", "#F07D1A"], ["oth", "Other", "#7B3294"]]),
        dict(k="religion", t="Religion, municipality (2021 census; of those answering)", cats=[
            ["chr", "Christian", "#CFCAC0"], ["mus", "Muslim", "#33A02C"], ["oth", "Other (incl. Jewish)", "#F2C200"], ["none", "No religion", "#1F78B4"]]),
        dict(k="education", t="Education, residents 7+, municipality (2021 census)", cats=[
            ["prim", "Primary or less", "#E3ECF5"], ["lsec", "Lower secondary", "#A9C3E0"], ["usec", "Upper secondary", "#5C88BF"], ["tert", "Tertiary", "#1D4580"]]),
    ]
    I = lambda c: (lambda r: num(r.get(c)))
    S = lambda *c: (lambda r: None if any(num(r.get(x)) is None for x in c) else sum(num(r[x]) for x in c))
    parts = {
        "ethnic": [("bg", I("eth_bulgarian")), ("tr", I("eth_turkish")), ("roma", I("eth_roma")), ("oth", I("eth_other"))],
        "tongue": [("bg", I("lang_bulgarian")), ("tr", I("lang_turkish")), ("rom", I("lang_romani")), ("oth", I("lang_other"))],
        "religion": [("chr", I("rel_christian")), ("mus", I("rel_muslim")), ("oth", S("rel_jewish", "rel_other")), ("none", I("rel_none"))],
        "education": [("prim", I("edu_primary_or_less")), ("lsec", I("edu_lower_secondary")), ("usec", I("edu_upper_secondary")), ("tert", I("edu_tertiary"))],
    }
    comps = [{k: composition(r, p) for k, p in parts.items()} for r in R]
    comp = lambda i: {k: x for k, x in comps[i].items() if x is not None}
    usec = [round(c["education"]["usec"], 1) if c.get("education") else None for c in comps]

    rp = lambda k, t, topic, cat, mx, h, tip: dict(k=k, t=t, kind="ramp", topic=topic, cats=[cat], max=mx, stops=RB_RAMP, h=h, tip=tip)
    # Roma / Romani: most municipalities have a few percent, a handful 20-35%, so a log scale (0.5% to 30%) for contrast
    lg = lambda k, t, h, tip: dict(k=k, t=t, kind="val", log=True, lo=0.5, hi=30, ticks=[1, 2, 5, 10, 30], suffix="%", stops=RB_RAMP, h=h, tip=tip)
    share_of = lambda topic, cat: [round(c[topic][cat], 1) if c.get(topic) else None for c in comps]
    panels = [
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="usec", t="Upper secondary education", kind="val", lo=30, hi=70, ticks=[30, 40, 50, 60, 70], suffix="%", stops=RB_RAMP,
             h="Upper secondary as highest level, residents 7+ (municipality, 2021)", tip="<b>{v}%</b> upper secondary (municipality)"),
        rp("eth_bg", "Bulgarian (ethnic group)", "ethnic", "bg", 100, "Bulgarian ethnic group, % of those answering (municipality, 2021)", "Bulgarian (municipality)"),
        rp("eth_tr", "Turkish (ethnic group)", "ethnic", "tr", 80, "Turkish ethnic group, % of those answering (municipality, 2021)", "Turkish (municipality)"),
        lg("eth_roma", "Roma (ethnic group)", "Roma ethnic group, % of those answering (municipality, 2021; log scale)", "<b>{v}%</b> Roma (municipality)"),
        rp("rel_chr", "Christian", "religion", "chr", 100, "Christian, % of those answering (municipality, 2021)", "Christian (municipality)"),
        rp("rel_mus", "Muslim", "religion", "mus", 100, "Muslim, % of those answering (municipality, 2021)", "Muslim (municipality)"),
        rp("lang_bg", "Bulgarian (mother tongue)", "tongue", "bg", 100, "Bulgarian mother tongue, % of those answering (municipality, 2021)", "Bulgarian mother tongue (municipality)"),
        rp("lang_tr", "Turkish (mother tongue)", "tongue", "tr", 80, "Turkish mother tongue, % of those answering (municipality, 2021)", "Turkish mother tongue (municipality)"),
        lg("lang_rom", "Romani (mother tongue)", "Romani mother tongue, % of those answering (municipality, 2021; log scale)", "<b>{v}%</b> Romani mother tongue (municipality)"),
    ]
    vals = {"usec": usec, "eth_roma": share_of("ethnic", "roma"), "lang_rom": share_of("tongue", "rom")}
    note = ("National Assembly votes from CIK&rsquo;s section results, moved onto the 2026 polling sections; ethnic group, mother tongue, "
            "religion and education from the 2021 census (NSI), by municipality, so every section takes its municipality&rsquo;s values; "
            "weighted by 2026 valid votes, summed over")
    banner = ("<b>Municipal census values.</b> The 2021 census publishes ethnic group, mother tongue, religion and education only down to the "
              "municipality, so every polling section here shows its <b>municipality&rsquo;s</b> value: all the sections of a municipality share one "
              "colour, and differences within a municipality (a Turkish or Roma quarter of a mixed town, for instance) are not visible. "
              "Population density is also the municipality&rsquo;s (2021 residents per km&sup2;). Ethnic group, mother tongue and religion are shares "
              "of the residents who answered these voluntary questions; education is of residents aged 7 and over.")
    build(key, ids, pop, topics, comp, panels, note, banner, vals=vals, cols=5)
    f = os.path.join(REPO, "assets", "countries", f"{key}_us.json")
    o = json.load(open(f, encoding="utf-8")); o["banner"] = banner
    json.dump(o, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    bulgaria_sec(*(sys.argv[1:2] or []))

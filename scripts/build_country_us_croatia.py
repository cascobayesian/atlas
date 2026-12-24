#!/usr/bin/env python3
"""Croatia census overlay for the country page: assets/countries/croatia_us.json (see build_country_us.py).

Since 2026-12-24 the default page (key croatia) is the fit on 3,059 JMS units (Croatia/model/atlas_export_jms.R); the
polling-station fit moved to key croatia_ps (its 1% fit stays croatia_1pct). Units here are the rows of data/<key>/data.json
(units.mun = each unit's municipality). Each
station carries its municipality's 2021 census composition; residents are the municipal population shared out by 2024
registered voters (Croatia/model/atlas_export_stations.R). Measures from the 2021 census
(DZS, by town/municipality) in Croatia/data/municipal_covariates_2021.csv (Croatia/code/covariates_build.R): ethnicity,
religion, education (15+), age and birthplace; density from the same file. Twelve demographic PCAs, three to a row:
ethnic minorities, not religious, density; tertiary education, age 65+, born abroad; secondary education, employment rate
20-64, accommodation and food (NKD section I); mother tongue not Croatian, children per woman 45+, development index 2024
(the last six as kind "val" panels from the same file).

    python3 scripts/build_country_us_croatia.py
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

ETH = [["croat", "Croat", "#CFCAC0"], ["serb", "Serb", "#1F5FB4"], ["other", "Other minority", "#2E9E3A"],
       ["nd", "Not declared or unknown", "#8C8C8C"]]
REL = [["catholic", "Catholic", "#CFCAC0"], ["orthodox", "Orthodox", "#8E3BB8"], ["muslim", "Muslim", "#2E9E3A"],
       ["none", "Not religious, agnostic", "#3D7FD0"], ["other", "Other or not declared", "#9A9A9A"]]


DIALECTS = [   # the dialect map's classes and colours (Croatia/code/dialect_units.R)
    ["d1", "Kajkavian: zagorsko-međimurski i goranski", "#9FD156"], ["d2", "Kajkavian: križevačko-podravski i turopoljsko-posavski", "#75B374"],
    ["d3", "Kajkavian: prigorski i donjosutlanski", "#F3F13F"], ["d4", "Chakavian: sjevernočakavski i buzetski", "#70A5D7"],
    ["d5", "Chakavian: srednjočakavski", "#1B6AD3"], ["d6", "Chakavian: jugozapadni istarski, južnočakavski i lastovski", "#7867A9"],
    ["d7", "Shtokavian: novoštokavski ikavski", "#FF3D00"], ["d8", "Shtokavian: novoštokavski ijekavski (s perojskim)", "#FEBD3B"],
    ["d9", "Shtokavian: novoštokavski ekavski", "#B71C1C"], ["d10", "Shtokavian: slavonski", "#F7A8D0"]]


def dialect_shares(ids):
    """{d1..d10: percent} per unit from Croatia/data/dialect_jms_units.csv (shares of the unit's area by dialect; a unit too
    small to read takes its nearest class whole); station keys go through Croatia/model/jms_fits/station_to_unit.csv."""
    rows = {r["unit_id"]: r for r in read_csv(os.path.join(C, "Croatia/data/dialect_jms_units.csv"))}
    def one(r):
        sh = {f"d{j}": num(r.get(f"s{j}")) or 0.0 for j in range(1, 11)}
        if sum(sh.values()) <= 0:
            k = r.get("dialect_k")
            if not k or k == "NA": return None
            sh = {f"d{j}": 100.0 if str(j) == str(int(float(k))) else 0.0 for j in range(1, 11)}
        t = sum(sh.values()); return {c: 100 * v / t for c, v in sh.items()}
    unit = {u: one(r) for u, r in rows.items()}
    if ids and ids[0] in unit: return [unit.get(i) for i in ids]
    st = {r["place_id"]: r["unit_id"] for r in read_csv(os.path.join(C, "Croatia/model/jms_fits/station_to_unit.csv"))}
    return [unit.get(st.get(i)) for i in ids]


def croatia(key="croatia"):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    pop = [p or 0 for p in D["units"]["pop"]]
    mun = D["units"]["mun"]
    cv = {r["municipality_id"]: r for r in read_csv(os.path.join(C, "Croatia/data/municipal_covariates_2021.csv"))}
    topics = [
        dict(k="ethnicity", t="Ethnicity, 2021 census", cats=ETH),
        dict(k="religion", t="Religion, 2021 census", cats=REL),
        dict(k="education", t="Education, residents 15+", cats=[[c, l, col] for (c, l), col in zip(
            [("primary", "Primary or less"), ("secondary", "Secondary"), ("tertiary", "Higher education")], ramp(3))]),
        dict(k="age", t="Age, 2021 census", cats=[["under65", "Under 65", "#CFCAC0"], ["over65", "65 and over", "#1D4F91"]]),
        dict(k="born", t="Birthplace, 2021 census", cats=[["hr", "Born in Croatia", "#CFCAC0"], ["abroad", "Born abroad", "#1D4F91"]]),
        dict(k="dialect", t="Dialect area", cats=DIALECTS),
    ]
    dia = dialect_shares(ids)

    def comp(i):
        r = cv.get(mun[i])
        if r is None: return {}
        g = lambda k: num(r.get(k)) or 0.0
        croat, serb = g("eth_croats_pct"), g("eth_serbs_pct")
        nd = g("eth_not_declared_pct") + g("eth_unknown_pct") + g("eth_not_classified_pct")
        cath, orth, mus = g("rel_catholics_pct"), g("rel_orthodox_pct"), g("rel_muslims_pct")
        none = g("rel_not_religious_and_atheists_pct") + g("rel_agnostics_and_sceptics_pct")
        sec, ter = g("edu_secondary_pct"), g("edu_tertiary_pct")
        o = dict(ethnicity=dict(croat=croat, serb=serb, nd=nd, other=max(0.0, 100 - croat - serb - nd)),
                 religion=dict(catholic=cath, orthodox=orth, muslim=mus, none=none, other=max(0.0, 100 - cath - orth - mus - none)),
                 education=dict(primary=max(0.0, 100 - sec - ter), secondary=sec, tertiary=ter),
                 age=dict(under65=100 - g("age_65_plus_pct"), over65=g("age_65_plus_pct")),
                 born=dict(hr=100 - g("born_abroad_pct"), abroad=g("born_abroad_pct")))
        if dia[i] is not None: o["dialect"] = dia[i]
        return o

    panels = [   # dialect first; then rows of three: ethnicity, religion, density; tertiary education, age 65+, born abroad
        dict(k="dialect", t="Dialect", kind="mix", topic="dialect", largest=True,
             h="Largest dialect area"),
        dict(k="ethnicity", t="Ethnic minorities", kind="ramp", topic="ethnicity", cats=["serb", "other", "nd"], max=30, stops=RB_RAMP,
             h="Not declaring Croat ethnicity, 2021 census", tip="not declaring Croat ethnicity"),
        dict(k="religion", t="Not religious", kind="ramp", topic="religion", cats=["none"], max=20, stops=RB_RAMP,
             h="Not religious or agnostic, 2021 census", tip="not religious or agnostic"),
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="edu", t="Higher education", kind="ramp", topic="education", cats=["tertiary"], max=40, stops=RB_RAMP,
             h="Higher education, residents 15+", tip="of residents 15+ with higher education"),
        dict(k="age", t="Aged 65 and over", kind="ramp", topic="age", cats=["over65"], max=40, stops=RB_RAMP,
             h="Aged 65 and over, 2021", tip="aged 65 and over"),
        dict(k="born", t="Born abroad", kind="ramp", topic="born", cats=["abroad"], max=30, stops=RB_RAMP,
             h="Born abroad, 2021 census", tip="born abroad (2021)"),
        # third and fourth rows: measures that are not topics of the profiles (kind "val", values per station from its municipality)
        dict(k="sec", t="Secondary education", kind="val", lo=40, hi=70, stops=RB_RAMP, suffix="%", ticks=[40, 50, 60, 70],
             h="Secondary education, residents 15+", tip="<b>{v}%</b> of residents 15+ with secondary education"),
        dict(k="empl", t="Employment rate", kind="val", lo=45, hi=80, stops=RB_RAMP, suffix="%", ticks=[50, 60, 70, 80],
             h="Employed, residents 20&ndash;64, 2021 census", tip="<b>{v}%</b> of residents 20&ndash;64 employed"),
        dict(k="tourism", t="Accommodation and food", kind="val", lo=0, hi=30, stops=RB_RAMP, suffix="%", ticks=[0, 10, 20, 30],
             h="Employed in accommodation and food service (NKD section I)", tip="<b>{v}%</b> of employed residents in accommodation and food service"),
        dict(k="lang", t="Mother tongue", kind="val", lo=0, hi=30, stops=RB_RAMP, suffix="%", ticks=[0, 10, 20, 30],
             h="Mother tongue other than Croatian, 2021 census", tip="<b>{v}%</b> with a mother tongue other than Croatian"),
        dict(k="fert", t="Fertility", kind="val", lo=1.6, hi=2.8, stops=RB_RAMP, ticks=[1.6, 2.0, 2.4, 2.8],
             h="Live-born children per woman aged 45+, 2021 census", tip="<b>{v}</b> live-born children per woman aged 45+"),
        dict(k="dev", t="Development index", kind="val", lo=80, hi=115, stops=RB_RAMP, ticks=[80, 90, 100, 110],
             h="Development index 2024 (national average of towns and municipalities = 100)", tip="<b>{v}</b> on the 2024 development index (average = 100)"),
    ]
    def per_station(f, nd=1):
        out = []
        for m in mun:
            r = cv.get(m); x = None if r is None else f(r)
            out.append(None if x is None else round(x, nd))
        return out
    col = lambda c: (lambda r: num(r.get(c)))
    vals = dict(sec=per_station(col("edu_secondary_pct")), empl=per_station(col("employment_rate_20_64")),
                tourism=per_station(col("ind_i_accommodation_food_pct")),
                lang=per_station(lambda r: None if num(r.get("lang_croatian_pct")) is None else max(0.0, 100 - num(r["lang_croatian_pct"]))),
                fert=per_station(col("children_per_woman_45plus"), 2), dev=per_station(col("dev_index_2024")))
    note = ("Sabor votes (the blocs) and presidential votes (shown for comparison) from the State Electoral Commission (DIP) open data, by 2024 polling station; ethnicity, religion, "
            "education, age, birthplace, employment, industry, mother tongue and fertility from the 2021 census, dialect areas read off a map of Croatian dialects (Croatia/dialect_map.jpeg, georeferenced; Croatia/code/dialect_units.R: the share of each unit of local self-government in each dialect area, a polling station taking its unit&rsquo;s) and the development index from the "
            "Ministry of Regional Development&rsquo;s 2024 classification (by town and municipality: every station carries its "
            "municipality&rsquo;s figures, so composition does not vary within a municipality), summed over")
    build(key, ids, pop, topics, comp, panels, note, "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too.",
          vals=vals, cols=3)


def variant_page():
    """assets/countries/croatia_1pct.json: the page record of the 1% fit (K = 24, Sabor-only), reached by the "1%" button on Croatia's page
    (assets/country.js VARIANTS); the same as croatia.json (scripts/build_country_pages.py) but for its key, K and rule."""
    c = json.load(open(os.path.join(REPO, "assets", "countries", "croatia_ps.json"), encoding="utf-8"))
    c = dict(key="croatia_1pct", title=c["title"], k=24, kShade=c.get("kShade", 4), model=c["model"], data=c["data"],
             why="K = 24, the 1% rule taken strictly (every K up to 24 has all blocs at 1% of stations or more; only 1 of 10 starts reaches the best fit)",
             unit=c["unit"], panels=True)
    json.dump(c, open(os.path.join(REPO, "assets", "countries", "croatia_1pct.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def jms_page():
    """assets/countries/croatia.json: the default page, the fit on JMS units (Croatia/model/atlas_export_jms.R with
    ATLAS_KEY=croatia). Run after scripts/build_country_pages.py, which would otherwise leave a polling-station record there.
    The polling-station page (croatia_ps.json) is a frozen copy of the earlier croatia.json."""
    c = json.load(open(os.path.join(REPO, "assets", "countries", "croatia_ps.json"), encoding="utf-8"))
    D = json.load(open(os.path.join(REPO, "data", "croatia", "data.json"), encoding="utf-8"))
    n = len(D["units"]["id"]); k = len(D["blocs"]); mn = min(b["n"] for b in D["blocs"])
    c = dict(key="croatia", title=c["title"], k=k, kShade=c.get("kShade", 4), model=c["model"],
             data=(f"{n:,} units of local self-government (JMS register, 2021: mjesni odbori, gradski kotari and gradske četvrti; "
                   "units without a polling station merged into a neighbour; municipalities without JMS units whole), votes summed over "
                   "their 2024 polling stations; Sabor elections 2015, 2016, 2020 and 2024 (IDS counted in Other); the presidential rounds "
                   "of 2014, 2019 and 2024 are shown beside them but not fitted"),
             why=(f"K = {k}, the 3% rule taken strictly (every K up to {k} has all blocs at 3% of units or more; K = 2–40, 10 starts "
                  f"each); the smallest bloc holds {mn} units ({100 * mn / n:.1f}%). The 1% rule, taken the same way, gives K = 26"),
             unit="local units", panels=True)
    json.dump(c, open(os.path.join(REPO, "assets", "countries", "croatia.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    keys = sys.argv[1:] or ["croatia", "croatia_ps", "croatia_1pct"]
    for k in keys:
        croatia(k)
    if "croatia_1pct" in keys: variant_page()
    if "croatia" in keys: jms_page()

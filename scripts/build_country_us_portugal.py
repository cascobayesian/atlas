#!/usr/bin/env python3
"""Portugal census overlay for the country page: assets/countries/<key>_us.json (see build_country_us.py).

Units are the 3,092 parishes (freguesias) of the CAOP 2024 map (data/<key>/data.json). Measures are INE's Censos 2021
(definitive results), "Ficheiro Síntese" by statistical section (mapas.ine.pt, 2021FicheiroSintese/FS2021SeccaoTot.zip),
taken at the parish totals by Portugal/code/07_census_parish.R (data/pt_census2021_parish.csv). The 2021 parishes are the
CAOP 2024 parishes one to one (same codes), so nothing is reallocated.

    python3 scripts/build_country_us_portugal.py [key ...]      (default: portugal, and portugal_1pct if its data exist)
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_country_us import build, ramp, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C

P = os.path.join(C, "Portugal")


def portugal(key):
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["dicofre"].zfill(6): r for r in read_csv(os.path.join(P, "data/pt_census2021_parish.csv"))}
    R = [rows.get(i) for i in ids]
    pop = [p or 0 for p in D["units"]["pop"]]
    g = lambda r, c: num(r[c])

    edu_cols = ramp(4)
    topics = [
        dict(k="education", t="Highest education completed, all residents (2021)", cats=[
            ["none", "None", edu_cols[0]], ["basic", "Basic (1st&ndash;3rd cycle)", edu_cols[1]],
            ["sec", "Secondary or post-secondary", edu_cols[2]], ["higher", "Higher education", edu_cols[3]]]),
        dict(k="nation", t="Nationality (2021)", cats=[["pt", "Portuguese", "#CFCAC0"], ["foreign", "Foreign", "#1D4580"]]),
        dict(k="activity", t="Economic activity, residents 15+ (2021)", cats=[
            ["emp", "Employed", "#1D4F91"], ["unemp", "Unemployed", "#B2182B"], ["student", "Student", "#8FB8D6"],
            ["retired", "Retired", "#A6611A"], ["home", "Homemaker", "#E4A07F"], ["other", "Other inactive", "#CFCAC0"]]),
        dict(k="sector", t="Sector of employment, employed residents (2021)", cats=[
            ["prim", "Primary (farming, fishing)", "#33A02C"], ["sec", "Secondary (industry, construction)", "#A6611A"],
            ["ter", "Tertiary (services)", "#1F78B4"]]),
        dict(k="tenure", t="Housing tenure, homes of usual residence (2021)", cats=[
            ["own", "Owner-occupied", "#CFCAC0"], ["rent", "Rented", "#1D4F91"], ["other", "Other", "#E4A07F"]]),
    ]

    def comp(i):
        r = R[i]
        if r is None: return {}
        f = lambda c: g(r, c)
        o = {}
        o["education"] = composition(r, [
            ("none", lambda r: f("N_INDIVIDUO_ENSINCOMP_NENHUM")),
            ("basic", lambda r: f("N_INDIVIDUO_ENSINCOMP_1BAS") + f("N_INDIVIDUO_ENSINCOMP_2BAS") + f("N_INDIVIDUO_ENSINCOMP_3BAS")),
            ("sec", lambda r: f("N_INDIVIDUO_ENSINCOMP_SEC_E_POSSEC")), ("higher", lambda r: f("N_INDIVIDUO_ENSINCOMP_SUP"))])
        o["nation"] = composition(r, [("pt", lambda r: f("N_INDIVIDUOS") - f("N_INDIVIDUOS_NAC_ESTRANGEIRA")),
                                      ("foreign", lambda r: f("N_INDIVIDUOS_NAC_ESTRANGEIRA"))])
        p15 = f("N_INDIVIDUOS") - f("N_INDIVIDUOS_0A14")
        unemp = f("N_INDIVIDUOS_DESEMPREGADOS_1EMP") + f("N_INDIVIDUOS_DESEMPREGADOS_NOVOEMP")
        named = f("N_INDIVIDUOS_EMPREGADOS") + unemp + f("N_INDIVIDUOS_ESTUDANTES") + f("N_INDIVIDUOS_REFORMADOS") + f("N_INDIVIDUOS_DOMESTICOS")
        o["activity"] = composition(r, [
            ("emp", lambda r: f("N_INDIVIDUOS_EMPREGADOS")), ("unemp", lambda r: unemp),
            ("student", lambda r: f("N_INDIVIDUOS_ESTUDANTES")), ("retired", lambda r: f("N_INDIVIDUOS_REFORMADOS")),
            ("home", lambda r: f("N_INDIVIDUOS_DOMESTICOS")), ("other", lambda r: max(0.0, p15 - named))])
        o["sector"] = composition(r, [("prim", lambda r: f("N_INDIVIDUOS_EMPREG_SECT_PRIM")),
                                      ("sec", lambda r: f("N_INDIVIDUOS_EMPREG_SECT_SEC")),
                                      ("ter", lambda r: f("N_INDIVIDUOS_EMPREG_SECT_TERC"))])
        o["tenure"] = composition(r, [("own", lambda r: f("N_RHABITUAL_PROP_OCUP")), ("rent", lambda r: f("N_RHABITUAL_ARRENDADOS")),
                                      ("other", lambda r: f("N_RHABITUAL_OCUPADOS_OUTR_SITUACAO"))])
        return {k: x for k, x in o.items() if x is not None}

    def hh(r):
        if r is None: return None
        h = g(r, "N_AGREGADOS_DOMESTICOS_PRIVADOS")
        return round(g(r, "N_INDIVIDUOS") / h, 2) if h else None

    def share(r, num_cols, den):
        if r is None: return None
        d = den(r)
        return round(100 * sum(g(r, c) for c in num_cols) / d, 1) if d > 0 else None
    pop_r = lambda r: g(r, "N_INDIVIDUOS")
    emp_r = lambda r: g(r, "N_INDIVIDUOS_EMPREG_SECT_PRIM") + g(r, "N_INDIVIDUOS_EMPREG_SECT_SEC") + g(r, "N_INDIVIDUOS_EMPREG_SECT_TERC")
    vals = {"hhsize": [hh(r) for r in R],
            "secondary": [share(r, ["N_INDIVIDUO_ENSINCOMP_SEC_E_POSSEC"], pop_r) for r in R],
            "foreign": [share(r, ["N_INDIVIDUOS_NAC_ESTRANGEIRA"], pop_r) for r in R],
            "s_prim": [share(r, ["N_INDIVIDUOS_EMPREG_SECT_PRIM"], emp_r) for r in R],
            "s_sec": [share(r, ["N_INDIVIDUOS_EMPREG_SECT_SEC"], emp_r) for r in R],
            "s_ter": [share(r, ["N_INDIVIDUOS_EMPREG_SECT_TERC"], emp_r) for r in R]}

    VIRIDIS = ["#440154", "#3B528B", "#21908C", "#5DC863", "#D8E219"]     # multi-hue, even in lightness: the middle reads
    MAGMA = ["#2C115F", "#721F81", "#B73779", "#F1605D", "#FCA636"]       # same, a second family for the second share
    pct_ticks = lambda xs: [float(x) for x in xs]
    panels = [
        # row 1
        dict(k="dens", t="Population density", kind="dens", stops=NC_RAMP),
        dict(k="foreign", t="Foreign nationals", kind="val", rank=True, lo=0, hi=100, stops=MAGMA, suffix="%",
             ticks=pct_ticks([0.5, 1, 2, 3, 5, 8, 12, 20]),
             h="Residents of foreign nationality (2021), coloured by rank among the parishes", tip="<b>{v}%</b> of residents foreign nationals"),
        dict(k="secondary", t="Secondary education", kind="val", rank=True, lo=0, hi=100, stops=VIRIDIS, suffix="%",
             ticks=pct_ticks([10, 13, 15, 17, 19, 21, 23, 26]),
             h="Secondary or post-secondary as highest level completed, all residents (2021), coloured by rank among the parishes",
             tip="<b>{v}%</b> of residents with secondary or post-secondary as their highest level"),
        # row 2
        dict(k="renter", t="Renters", kind="ramp", topic="tenure", cats=["rent"], max=40, stops=RB_RAMP,
             h="Homes of usual residence that are rented (2021)", tip="of homes rented"),
        dict(k="hhsize", t="Household size", kind="val", lo=2.0, hi=3.0, log=False, stops=RB_RAMP, prefix="",
             ticks=[2.0, 2.25, 2.5, 2.75, 3.0], h="Average household size (residents per private household, 2021)",
             tip="<b>{v}</b> residents per private household"),
        dict(k="employed", t="Employment", kind="ramp", topic="activity", cats=["emp"], max=60, stops=RB_RAMP,
             h="Employed, as a share of residents 15+ (2021)", tip="of residents 15+ employed"),
        # row 3: the sectors one by one, share of employed residents
        dict(k="s_prim", t="Primary sector", kind="val", lo=0, hi=40, stops=RB_RAMP, suffix="%", ticks=[0, 10, 20, 30, 40],
             h="Employed in farming, forestry and fishing, share of employed residents (2021)", tip="<b>{v}%</b> of employed residents in the primary sector"),
        dict(k="s_sec", t="Secondary sector", kind="val", lo=0, hi=60, stops=RB_RAMP, suffix="%", ticks=[0, 15, 30, 45, 60],
             h="Employed in industry and construction, share of employed residents (2021)", tip="<b>{v}%</b> of employed residents in the secondary sector"),
        dict(k="s_ter", t="Tertiary sector", kind="val", lo=30, hi=90, stops=RB_RAMP, suffix="%", ticks=[30, 45, 60, 75, 90],
             h="Employed in services, share of employed residents (2021)", tip="<b>{v}%</b> of employed residents in services"),
    ]
    note = ("Legislative list votes from the Interior Ministry&rsquo;s (SGMAI) results by parish on the CAOP 2024 parishes; education, nationality, "
            "economic activity, sector, housing tenure and households from INE&rsquo;s Censos 2021 (definitive), summary file by statistical "
            "section, taken at the parish totals (the 2021 parishes are the 2024 parishes); education is the highest level completed by all "
            "residents, children included, summed over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. "
          "Household size counts all residents (people in institutions included) over private households. Gray: no data.",
          vals=vals, cols=3)


if __name__ == "__main__":
    keys = sys.argv[1:] or [k for k in ("portugal", "portugal_1pct") if os.path.exists(os.path.join(REPO, "data", k, "data.json"))]
    for k in keys:
        portugal(k)

#!/usr/bin/env python3
"""Turkey's census overlay for the country page (assets/countries/turkey_us.json), in the design of the US state panels; see
build_country_us.py (canada(), germany()) for the format.  Reads data/turkey/{data,demog,profile}.json, written by
Turkey/code/atlas_export_turkey.R, and Turkey/dmm/census_ilce.csv (Turkey/code/05_demog.R), as joined to the 973 districts of
2023 in the first pass:
  district level  registered voters 2023 per km² (YSK; density) and the SEGE-2022 socio-economic development score, in its six official tiers
                  (Sanayi ve Teknoloji Bakanlığı; a 56-variable composite, the stand-in for income)
  province level  (TÜİK ADNKS 2023 via the Nüfus İstatistikleri Portalı, given to every district of the province)
                  educational attainment (6+), residents by province of birth (Kurdish-majority provinces, an ethnicity
                  proxy; born in another province or abroad), foreign nationals resident.
No religion data: Turkey publishes none.  District populations exist only in TÜİK's MEDAS query system, so the weights are
registered voters 2023.

    python3 scripts/build_country_us_turkey.py
"""
import json, os
from build_country_us import build, composition, RB_RAMP, NC_RAMP, read_csv, num, REPO, C


SEGE_CUT = [1.632, 0.396, -0.173, -0.493, -0.824]         # official SEGE-2022 tier bounds (report, Tablo 12): 67/173/175/215/222/121 districts
SEGE_COL = list(reversed(RB_RAMP))                         # tier 1 blue ... tier 6 red, as the other panels (red low, blue high)


def turkey():
    key = "turkey"
    D = json.load(open(os.path.join(REPO, "data", key, "data.json"), encoding="utf-8"))
    G = json.load(open(os.path.join(REPO, "data", key, "demog.json"), encoding="utf-8"))
    ids = D["units"]["id"]
    rows = {r["ilce_ID"]: r for r in read_csv(os.path.join(C, "Turkey/dmm/census_ilce.csv"))}
    R = [rows.get(i) for i in ids]
    assert all(r is not None for r in R)
    pop = [p or 0 for p in G["pop"]]
    topics = [
        dict(k="edu", t="Education, residents 6+ (province, TÜİK 2023)", cats=[
            ["illit", "Cannot read or write", "#B2182B"], ["mid", "Literate, no university degree", "#CFCAC0"],
            ["univ", "University degree", "#1F78B4"]]),
        dict(k="kurd", t="Born in a Kurdish-majority province, residents (province, TÜİK 2023)", cats=[
            ["kurd", "Born in one of the 15 Kurdish-majority provinces", "#3E9A3C"], ["rest", "Born elsewhere", "#CFCAC0"]]),
        dict(k="birth", t="Province of birth, residents (province, TÜİK 2023)", cats=[
            ["same", "Born in the province of residence", "#CFCAC0"], ["other", "Born in another province or abroad", "#E07B00"]]),
        dict(k="sege", t="SEGE-2022 development tier (district)", cats=[
            ["t1", "Tier 1 (most developed)", SEGE_COL[0]], ["t2", "Tier 2", SEGE_COL[1]], ["t3", "Tier 3", SEGE_COL[2]],
            ["t4", "Tier 4", SEGE_COL[3]], ["t5", "Tier 5", SEGE_COL[4]], ["t6", "Tier 6 (least developed)", SEGE_COL[5]]]),
        dict(k="nation", t="Nationality, residents (province, TÜİK 2023)", cats=[
            ["citizen", "Turkish citizens", "#CFCAC0"], ["foreign", "Foreign nationals (residence permits)", "#1F78B4"]]),
    ]
    g = lambda c: (lambda r: num(r.get(c)))
    tier = lambda x: None if x is None else 1 + sum(x < c for c in SEGE_CUT)
    parts = {
        "sege": [(f"t{k}", (lambda k: lambda r: None if num(r.get("sege")) is None else float(tier(num(r["sege"])) == k))(k)) for k in range(1, 7)],
        "edu": [("illit", g("illit")), ("mid", lambda r: None if num(r["univ"]) is None or num(r["illit"]) is None
                                         else 100 - num(r["univ"]) - num(r["illit"])), ("univ", g("univ"))],
        "kurd": [("kurd", g("kurd_birth")), ("rest", lambda r: None if num(r["kurd_birth"]) is None else 100 - num(r["kurd_birth"]))],
        "birth": [("same", lambda r: None if num(r["born_other"]) is None else 100 - num(r["born_other"])), ("other", g("born_other"))],
        "nation": [("citizen", lambda r: None if num(r["foreign"]) is None else 100 - num(r["foreign"])), ("foreign", g("foreign"))],
    }
    def comp(i):
        o = {k: composition(R[i], p) for k, p in parts.items()}
        return {k: x for k, x in o.items() if x is not None}
    panels = [
        dict(k="dens", t="Density (registered voters)", kind="dens", stops=NC_RAMP),
        dict(k="kurd", t="Born in Kurdish-majority provinces", kind="ramp", topic="kurd", cats=["kurd"], max=80, stops=RB_RAMP,
             h="Born in one of the 15 Kurdish-majority provinces, % of residents (province level, TÜİK 2023; an ethnicity proxy)",
             tip="born in Kurdish-majority provinces (province)"),
        dict(k="univ", t="University degree", kind="ramp", topic="edu", cats=["univ"], max=28, stops=RB_RAMP,
             h="University degree, % of residents 6+ (province level, TÜİK 2023)", tip="with a university degree (province)"),
        dict(k="sege", t="Development tier (SEGE-2022)", kind="mix", topic="sege", largest=True,
             h="SEGE-2022 socio-economic development tier of the district (Sanayi ve Teknoloji Bakanlığı; 6 official tiers by index score)"),
    ]
    note = ("Parliamentary votes from the YSK results portal on the 973 districts of 2023. By district: SEGE-2022 development tier "
            "(Sanayi ve Teknoloji Bakanlığı). By province, given to each of its districts: education, province of birth and foreign "
            "residents (TÜİK ADNKS 2023). Kurdish-majority provinces (Mutlu 1996) are a proxy only: Turkey publishes no ethnicity, "
            "mother-tongue or religion data. Weighted by registered voters 2023, summed over")
    build(key, ids, pop, topics, comp, panels, note,
          "The same points and the same turning view as the PCA above. Hover a bloc in the list to bring it forward here too. Density "
          "(registered voters 2023 per km&sup2;) and the SEGE-2022 tier are by district; university graduates and birth in the 15 Kurdish-majority "
          "provinces are province figures (TÜİK 2023) given to every district of the province. No religion data: Turkey publishes none.",
          )


if __name__ == "__main__":
    turkey()

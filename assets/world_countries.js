// The countries on the world globe, shared by world.html and the front page (index.html).

// Countries with a finished fit but no interactive panels yet: the bloc map at the chosen K and a PCA figure if one exists.
// name = Natural Earth name; figures in assets/world/, copied from Teaching/Country.Politics/Countries/<country>/.
const FITTED = [
  { name: "Austria", key: "austria", title: "Austria", k: 10, k4: "assets/world_k4/austria.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "2,114 Gemeinden (2026 map; Vienna as its 23 districts), Nationalrat elections 2017, 2019 and 2024, list votes with postal ballots allocated; Vienna separately: 1,504 polling districts (2025 Gemeinderat map), Gemeinderat 2015, 2020, 2025 and Nationalrat 2013, 2017, 2019, 2024 in one joint fit",
    why: "K = 10, from fits at K = 5, 10 and 15 (ten starts each; BIC 351,673, 342,556 and 338,286); the globe shades the national K = 5 blocs",
    figs: [
      ["map.png", "Bloc map, K = 10, Gemeinden. Legend: bloc, Gemeinden, 2024 electorate, largest Gemeinde, and the bloc's mean list shares in each election. Blocs numbered by 2024 FPÖ share."],
      ["pca.gif", "Rotating principal coordinates (Jensen-Shannon distance) of the Gemeinden's 2017, 2019 and 2024 vote shares, coloured by the K = 10 blocs."],
      ["vienna_map.png", "Vienna: joint K = 10 bloc map of the 1,504 polling districts (Gemeinderat and Nationalrat elections fitted together). Legend: bloc, polling districts, and the fitted shares of its top two parties in the 2025 Gemeinderat and 2024 Nationalrat elections."],
      ["vienna_pca.gif", "Vienna: rotating principal coordinates (Jensen-Shannon distance) of the polling districts, Gemeinderat elections on the left and Nationalrat elections on the right, both coloured by the joint K = 10 blocs."]] },
  { name: "Bosnia and Herz.", key: "bosnia", title: "Bosnia and Herzegovina", k: 8, k4: "assets/world_k4/bosnia.json", model: "Dirichlet-multinomial mixture",
    data: "142 municipalities, House of Representatives elections 2010–2026, votes by party family",
    why: "K = 8 has the lowest BIC of K = 5–10", pca: true },
  { name: "Brazil", key: "brazil", title: "Brazil", k: 15, k4: "assets/world_k4/brazil.json", model: "Dirichlet-multinomial mixture",
    data: "93,725 polling places of 2026 (2018 and 2022 results placed on 2026 places), presidential first rounds 2018, 2022 and 2026, candidates with at least 1% nationally plus Other and Blank",
    why: "K = 15 (ten EM starts; one reaches the best fit; every bloc holds at least 3% of polling places, the smallest 3.1%; larger K not yet fitted); the globe shades four groups of the K = 15 blocs along the PT–PL spectrum (blocs 1–4, 5–7, 8–11, 12–15), each municipality taking the group with most of its 2026 votes",
    figs: [
      ["map.png", "Bloc map, K = 15: the Voronoi catchments of the 2026 polling places, clipped to the state outlines, filled with their bloc's colour. Blocs numbered by 2026 PT minus PL share, most PT first; the names are drafts."],
      ["pca.gif", "Rotating Jensen–Shannon principal coordinates (landmark MDS) of the polling places' first-round vote shares 2018–2026, coloured by the K = 15 blocs. PC1 (71%) runs from PT to PL; PC2 (9%) is the Missão vote of 2026; PC3 (3%) blank votes."]] },
  { name: "Bulgaria", key: "bulgaria", title: "Bulgaria", k: 10, k4: "assets/world_k4/bulgaria.json", model: "Dirichlet-multinomial mixture",
    data: "265 municipalities, 11 parliamentary elections 2013–2026",
    why: "K = 10 has the best BIC of K = 2–10 and passes the 3% rule (BIC still falling)", pca: false },
  { name: "Colombia", key: "colombia", title: "Colombia", k: 19, k4: "assets/world_k4/colombia.json", model: "Dirichlet-multinomial mixture",
    data: "municipalities, Senate national-constituency votes 2018–2026",
    why: "K = 19, the fit carried through to profiles and PCA (BIC still falling at K = 30)", pca: true },
  { name: "Croatia", key: "croatia", title: "Croatia", k: 13, k4: "assets/world_k4/croatia.json", model: "Dirichlet-multinomial mixture",
    data: "6,793 polling stations (2024; 2015–2020 results placed on 2024 stations), Sabor elections 2015, 2016, 2020 and 2024", why: "K = 13, the 3% rule (largest K at which every bloc holds at least 3% of stations)", pca: true },
  { name: "Czechia", key: "czechia", title: "Czechia", k: 10, k4: "assets/world_k4/czechia.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "14,711 polling districts (2025 map; 2017 and 2021 districts carried onto it by an address-point crosswalk), Chamber of Deputies elections 2017, 2021 and 2025, parties with at least 1% plus Other (the two smallest folded into Other, and in 2021 every party below the 5% threshold: Přísaha, ČSSD and KSČM)",
    why: "K = 10, against K = 5 (only these two fitted; BIC 1,957,638 and 1,985,116); 3 of 8 K = 10 starts reach the same best fit (a 4th agrees to ARI 0.996), and 1 of 6 K = 5 starts (the other five reach a near-tie that agrees only partly, ARI 0.55); the globe shades the K = 5 blocs, each municipality (city district in the statutory cities) taking the bloc of most of its 2025 voters",
    figs: [
      ["map.png", "Bloc map, K = 10, drawn on the 2025 polling districts, with Prague, Brno and Ostrava insets. Legend: bloc, polling districts and mean 2025 ANO and SPOLU shares. Bloc numbers carried over from the earlier fit, which kept 2021 Přísaha, ČSSD and KSČM separate; bloc 2 (ANO-leaning mayors&rsquo; towns, Středočeský and Liberecký) is new and the earlier bloc 2 (rural left remnant) is gone. The names are drafts."],
      ["pca.gif", "Rotating principal components (Hellinger-transformed shares) of the districts' 2017, 2021 and 2025 vote shares, coloured by the K = 10 blocs. PC1 (40%) runs from SPOLU, ODS and TOP 09 to ANO."],
      ["demog.gif", "Demographics: the same turning PCA in six panels, coloured by the K = 10 blocs and by five 2021 census measures in sextiles (dark = high): university degree, unemployment, Roman Catholic, Moravian nationality and moving in within the past year. The census publishes these by municipality and city district, so districts in one municipality share a value. Education follows PC1 (r = −0.72); Catholicism (r = 0.70) and Moravian identity (0.50) follow PC2."]] },
  { name: "Hungary", key: "hungary", title: "Hungary", k: 15, k4: "assets/world_k4/hungary.json", model: "Dirichlet-multinomial mixture",
    data: "3,177 settlements, parliamentary elections 2014–2026",
    why: "K = 15, the largest fitted (BIC still falling at K = 15)", pca: true },
  { name: "India", key: "india", title: "India", k: 16, k4: "assets/world_k4/india.json", model: "Dirichlet-multinomial mixture",
    data: "assembly-constituency segments, Lok Sabha general elections 2009–2024",
    why: "K = 16 has the lowest BIC of K = 2–16", pca: false },
  { name: "Israel", key: "israel", title: "Israel", k: 12, k4: "assets/world_k4/israel.json", model: "Dirichlet-multinomial mixture",
    data: "2,873 statistical areas (2011), five Knesset elections April 2019–2022",
    why: "K = 12 by the 3% rule (draft fit)", pca: true },
  { name: "Japan", key: "japan", title: "Japan", k: 11, k4: "assets/world_k4/japan.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "1,887 municipalities, Tokyo special wards and designated-city wards, House of Representatives party-list (PR) votes 2012–2026 (six elections), party families with at least 2% of the national PR vote",
    why: "K = 11 by the 3% rule (every bloc at least 3% of locations; K = 12 is the first to fail; 3 starts per K for K = 2–20, 2 of 3 reach the best fit at K = 11; BIC still falling at K = 20); the globe shades the K = 5 blocs (provincial west, metropolitan and industrial belt, the north, Kinai, Osaka)",
    figs: [
      ["map.png", "Bloc map, K = 11, with each bloc's name and the evidence behind it: its geography, 2020 census profile, vote history 2012–2026 and the historical provinces and domains it covers. Blocs numbered by mean 2026 PR LDP share, highest first; the names are interpretations."],
      ["pca.gif", "Rotating Jensen–Shannon principal coordinates of the locations' PR vote shares, coloured by the K = 11 blocs. PC1 (32%) runs from Ishin's Osaka and Kinai to the rural north and southwest; it is the rural–urban axis (population density r = −0.65, farm workers 0.60, university graduates −0.56). Click for the demographic panels.",
        { open: "demog.gif", cap: "Demographics: the same turning PCA in seven panels, coloured by the K = 11 blocs and by six 2020 census measures (red below the median, blue above): population density, foreign nationals, married, employed, agriculture and forestry, and university graduates. Census tables by municipality and ward." }]] },
  { name: "Netherlands", key: "netherlands", title: "Netherlands", k: 15, k4: "assets/world_k4/netherlands.json", model: "Dirichlet-multinomial mixture",
    data: "342 municipalities, Tweede Kamer elections 2010–2025", why: "K = 15", pca: true },
  { name: "Poland", key: "poland", title: "Poland", k: 10, k4: "assets/world_k4/poland.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "29,790 polling districts (2025 map; earlier districts carried onto it by an address-point crosswalk), Sejm elections 2019 and 2023, votes for PiS, KO, Lewica, PSL / Trzecia Droga and Other (Konfederacja, German Minority and minor lists)",
    why: "K = 10, against K = 5 (only these two fitted, five starts each; BIC 2,082,589 and 2,116,238); all five K = 5 starts reach the same partition, but only one of five K = 10 starts reaches the best fit, so the smaller K = 10 blocs are provisional; the globe shades the K = 5 blocs, each gmina taking the bloc of most of its 2023 voters",
    figs: [
      ["map.png", "Bloc map, K = 10, drawn on the 2025 polling districts (each 250 m cell takes the district of its nearest address point). Legend: mean 2023 shares of each bloc and its number of districts. Blocs numbered by 2023 PiS share, lowest first."],
      ["pca.gif", "Rotating principal coordinates (Jensen-Shannon distance) of the districts' 2019 and 2023 vote shares, coloured by the K = 10 blocs; dot area proportional to 2025 residents. Landmark classical scaling (3,000 random landmarks)."],
      ["heat.json", "List vote shares in 2019 and 2023 (columns), one row per polling district, grouped by K = 10 bloc and ordered by 2023 PiS share. Hover for a district's share, click to pin it; hover the bloc bar for the bloc's averages."]] },
  { name: "Romania", key: "romania", title: "Romania", k: 10, k4: "assets/world_k4/romania.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "3,186 communes and towns (Bucharest by sector), Chamber of Deputies elections 2016, 2020 and 2024",
    why: "K = 10, against K = 5 (only these two fitted; BIC 620,768 and 631,301); the globe shades the K = 5 blocs",
    figs: [
      ["map.png", "Bloc map, K = 10. Bucharest's sectors are drawn as schematic wedges in the inset."],
      ["map_k5.png", "Bloc map, K = 5."],
      ["pca.gif", "Rotating principal coordinates (Jensen-Shannon distance) of the communes and towns, coloured by the K = 5 and K = 10 blocs."],
      ["census_k10.png", "Census profile of the K = 10 blocs: ethnicity, religion, age, education, birthplace, emigration and housing (2021 and 2011 censuses), bloc means weighted by electorate."],
      ["census_k5.png", "Census profile of the K = 5 blocs."],
      ["heatmap.png", "Chamber of Deputies list vote shares, 2016, 2020 and 2024, one row per commune or town."]] },
  { name: "Serbia", key: "serbia", title: "Serbia", k: 10, k4: "assets/world_k4/serbia.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "8,270 polling stations of 2026 (Serbia and Kosovo), National Assembly elections 2020, 2022, 2023 and 2026 re-expressed on the 2026 stations, each election's lists with at least 1% plus Other (2026: Studentska lista, SNS, SPS, Other)",
    why: "K = 10, against K = 5 (only these two fitted, ten starts each; BIC 1,672,514 and 1,721,155); all K = 5 starts that reach the best fit give the same partition, but only one of ten K = 10 starts reaches the best fit, so the boundaries between neighbouring SNS-leaning K = 10 blocs are provisional; the globe shades the K = 5 blocs (central Serbia, the SNS south and east, the towns, Belgrade and Novi Sad, the minority areas), each municipality taking the bloc of most of its 2026 voters",
    figs: [
      ["map.png", "Bloc map, K = 10: each municipality coloured by the bloc whose stations cast most of its 2026 votes, paler where its stations are spread over more blocs (effective number of blocs); dots are the polling stations in their own bloc's colour, placed at their settlement. Inset: central Belgrade. Blocs numbered by 2026 SNS share, lowest first."],
      ["pca.gif", "Rotating principal components of the stations' 39 list shares, 2020–2026, coloured by the K = 10 blocs. PC1 (44%) runs from the opposition (SPN 2023, UZPS 2022, Studentska lista 2026) to SNS; PC2 (26%) separates the Bosniak and Albanian lists; PC3 (11%) is the Hungarian SVM vote. Click for the demographic panels.",
        { open: "demog.gif", cap: "Demographics: the same turning PCA in nine panels, coloured by the K = 10 blocs, by municipal measures (2022 census ethnicity, religion, mother tongue, tertiary education and unemployment; 2025 net wages; the 2014 development group) and by the station's own 2026 Studentska lista share. Each station takes its municipality's value; sextiles of stations, dark = high." }]] },
  { name: "Slovakia", key: "slovakia", title: "Slovakia", k: 10, k4: "assets/world_k4/slovakia.json", kShade: 5, model: "Dirichlet-multinomial mixture",
    data: "4,137 stable units (polling districts, pooled districts and municipalities), National Council elections 2016, 2020 and 2023",
    why: "K = 10, against K = 5 (only these two fitted, three starts each; BIC 928,858 and 956,392); the globe shades the K = 5 blocs",
    figs: [
      ["map.png", "Bloc map, K = 10, drawn on municipalities: a municipality split into several units takes the bloc of most of its 2023 voters (black outline where its units fall in more than one bloc). Insets: Bratislava and Košice city districts."],
      ["pca.gif", "Rotating principal components of the units' 2016–2023 vote shares, coloured by the K = 10 blocs; dot area proportional to 2023 voters."],
      ["heatmap.png", "Party vote shares in each election (columns), one row per unit, grouped by K = 10 bloc."]] },
  { name: "Switzerland", key: "switzerland", title: "Switzerland", k: 15, k4: "assets/world_k4/switzerland.json", model: "beta-binomial mixture",
    data: "communes, national referendums 2012–2025", why: "K = 15 at ζ = 1, every bloc at least 3% of communes", pca: true }
];

// US states with statewide blocs in the atlas (data/places.json); cities and counties elsewhere are on the US page
const US_STATES = ["California", "Washington", "Utah", "Colorado", "Massachusetts", "Maine", "New Mexico", "Florida", "Louisiana",
  "Alabama", "Michigan", "Ohio", "Maryland", "Georgia", "Wisconsin", "North Carolina"];
// from the folders in Teaching/Country.Politics/Countries: data pulled or maps made, but no bloc fit
const STARTED = [
  { name: "Botswana", note: "parliamentary results by constituency, with current and historical constituency maps" },
  { name: "France", note: "2022 presidential results by commune, 2024 legislative maps, Paris polling stations" },
  { name: "Ghana", note: "parliamentary results by constituency, with constituency maps" },
  { name: "Mexico", note: "work begun" },
  { name: "Slovenia", note: "polling stations matched to the 212 current municipalities, 2002–2026" },
  { name: "Turkey", note: "work begun" },
  { name: "South Africa", note: "work begun" },
  { name: "Kenya", note: "work begun" },
  { name: "Nigeria", note: "work begun" }
];
const CANADA = { name: "Canada", key: "canada", title: "Canada", k: 15, k4: "assets/world_k4/canada.json", model: "Dirichlet-multinomial mixture",
  data: "70,644 polling divisions, federal elections 2015–2025; full interactive panels",
  open: () => window.atlasOpen ? window.atlasOpen("canada") : (location.search = "?place=canada") };
// Germany: full interactive panels (Germany/realign_2025/model/atlas_export_de.R); the globe shades its K = 5 blocs
const GERMANY = { name: "Germany", key: "germany", title: "Germany", k: 10, k4: "assets/world_k4/germany.json", kShade: 5, model: "Dirichlet-multinomial mixture",
  data: "10,754 municipalities, Bundestag elections 2017–2025; full interactive panels",
  open: () => window.atlasOpen ? window.atlasOpen("germany") : (location.search = "?place=germany") };
const PANELS = [CANADA, GERMANY];   // countries with the full interactive panels

const GRADES = [
  { g: 4, name: "Excellent: ready to go", text: "Polling-station or municipal results for many elections, machine-readable, with boundaries." },
  { g: 3, name: "Good", text: "Fine-grained or constituency results with gaps: fewer elections, missing boundaries or awkward formats." },
  { g: 2, name: "Limited", text: "Coarse units, few elections, or results only in scanned documents." },
  { g: 1, name: "Poor: not usable", text: "National totals only, or records too scattered or unreliable to use." }
];

// Cities in the urban atlas (cities.html?place=<key>), drawn on the front-page globe as circled dots; lon/lat of the city
// centre (Minneapolis–St. Paul between the two, South Florida at Miami, Phoenix & Tucson at Phoenix)
const CITIES = [
  ["portland", "Portland", -122.68, 45.52], ["sf", "San Francisco", -122.42, 37.77], ["seattle", "Seattle", -122.33, 47.61],
  ["la_county", "Los Angeles", -118.24, 34.05], ["san_diego", "San Diego", -117.16, 32.72], ["slc", "Salt Lake City", -111.89, 40.76],
  ["phoenix_tucson", "Phoenix & Tucson", -112.07, 33.45], ["denver", "Denver", -104.99, 39.74], ["austin", "Austin", -97.74, 30.27],
  ["dallas", "Dallas", -96.80, 32.78], ["msp", "Minneapolis–St. Paul", -93.17, 44.96], ["new_orleans", "New Orleans", -90.07, 29.95],
  ["chicago", "Chicago", -87.63, 41.88], ["atlanta", "Atlanta", -84.39, 33.75], ["detroit", "Detroit", -83.05, 42.33],
  ["columbus", "Columbus", -83.00, 39.96], ["charlotte", "Charlotte", -80.84, 35.23], ["south_florida", "South Florida", -80.19, 25.76],
  ["dc", "Washington, DC", -77.04, 38.91], ["philadelphia", "Philadelphia", -75.17, 39.95], ["nyc", "New York City", -74.00, 40.71],
  ["boston", "Boston", -71.06, 42.36], ["toronto", "Toronto", -79.38, 43.65], ["ottawa_gatineau", "Ottawa–Gatineau", -75.70, 45.42],
  ["montreal", "Montréal", -73.57, 45.50], ["quebec_city", "Québec City", -71.21, 46.81], ["vancouver", "Vancouver", -123.12, 49.28],
  ["calgary", "Calgary", -114.07, 51.05], ["edmonton", "Edmonton", -113.49, 53.55], ["winnipeg", "Winnipeg", -97.14, 49.90],
  ["paris", "Paris", 2.35, 48.86], ["marseille", "Marseille", 5.37, 43.30], ["lyon", "Lyon", 4.84, 45.76], ["nice", "Nice", 7.27, 43.70],
  ["nantes", "Nantes", -1.55, 47.22], ["montpellier", "Montpellier", 3.88, 43.61], ["strasbourg", "Strasbourg", 7.75, 48.58],
  ["vienna", "Vienna", 16.37, 48.21], ["baltimore", "Baltimore", -76.61, 39.29], ["cleveland", "Cleveland", -81.69, 41.50],
  ["cincinnati", "Cincinnati", -84.51, 39.10], ["milwaukee", "Milwaukee", -87.91, 43.04], ["madison", "Madison", -89.40, 43.07],
  ["raleigh", "Raleigh", -78.64, 35.78], ["hamilton", "Hamilton", -79.87, 43.26], ["sao_paulo", "São Paulo", -46.63, -23.55],
  ["rio", "Rio de Janeiro", -43.20, -22.91], ["brasilia", "Brasília", -47.88, -15.79], ["manaus", "Manaus", -60.02, -3.12],
  ["prague", "Prague", 14.45, 50.07], ["belgrade", "Belgrade", 20.44, 44.76], ["zagreb", "Zagreb", 15.99, 45.81]
].map(([key, title, lon, lat]) => ({ key, title, lon, lat }));

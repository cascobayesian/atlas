// A country's page (country.html?c=<key>), in the night style of the front page, laid out as Canada's panel: a row of
// four tiles (rotating PCA, the blocs, the bloc map, the heatmap); a click on a tile opens it below the row with more:
// the demographic PCA, the full bloc table (top lists of each election), further maps, the full-size heatmap.
// Data: assets/countries/<key>.json (scripts/build_country_pages.py); figures in assets/world/.
(() => {
  const key = new URLSearchParams(location.search).get("c");
  const $ = id => document.getElementById(id);
  const esc = t => String(t ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const pct = x => x == null ? "" : (100 * x < 1 ? (100 * x).toFixed(1) : Math.round(100 * x)) + "%";
  const lum = c => { const n = parseInt(c.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255].map(v => (v / 255) ** 2.2).reduce((s, x, i) => s + [0.2126, 0.7152, 0.0722][i] * x, 0); };
  const badge = b => b.colour ? `<span class="badge" style="background:${b.colour};color:${lum(b.colour) > 0.3 ? "#111" : "#fff"}">${b.b}</span>`
    : `<span class="badge" style="background:#1d2b39;color:#eef1f4">${b.b}</span>`;
  const cap = t => t ? t.charAt(0).toUpperCase() + t.slice(1) : t;
  const elLabel = e => String(e).replace(/^[A-Z]+(?=\d{4}$)/, "");          // "S2024" -> "2024", "PR2026" -> "2026"
  if (!key || !/^[a-z0-9_]+$/.test(key)) { $("c-title").textContent = "No country chosen"; $("c-sub").innerHTML = `Pick one on the <a href="./">globe</a>.`; return; }

  // a country with the full interactive panels: the design of the US state panels (us.html?place=nc), run by assets/atlas.js
  // on data/<key>/ with the census topics and demographic PCAs of assets/countries/<key>_us.json (scripts/build_country_us.py)
  const loadCSS = href => new Promise(ok => { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = href; l.onload = ok; l.onerror = ok; document.head.appendChild(l); });
  const loadJS = src => new Promise((ok, no) => { const t = document.createElement("script"); t.src = src; t.onload = ok; t.onerror = () => no(new Error(src)); document.body.appendChild(t); });
  // pages with a second fit: a button beside Hi-contrast switches between them (pressed on the alternative)
  // Croatia: the default page is the fit on JMS units (mjesni odbori etc., K = 13); polling stations at 3% (K = 12, croatia_ps) and 1% (K = 24)
  const HR_PS = { to: "croatia_ps", label: "Stations", on: false, tip: "Show the polling-station blocs (6,793 stations, K = 12, 3% rule)" };
  const HR_BACK = { to: "croatia", label: "Stations", on: true, tip: "Back to the units of local self-government (3,059 units, K = 13, 3% rule)" };
  const VARIANTS = { croatia: HR_PS,
    // Bulgaria: the default page is the 12,228 polling sections of April 2026, 2021–2026 elections, 3% rule K = 14, 1% rule K = 33; municipalities 2013–2026 (K = 11)
    bulgaria: [{ to: "bulgaria_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 33, the largest K up to which every bloc holds at least 1% of sections" }, { to: "bulgaria_muni", label: "Municipalities", on: false, tip: "Show the municipal blocs (265 municipalities, 2013–2026 elections, K = 11)" }],
    bulgaria_1pct: [{ to: "bulgaria", label: "1%", on: true, tip: "Back to the 3% blocs: K = 14, the largest K up to which every bloc holds at least 3% of sections" }, { to: "bulgaria_muni", label: "Municipalities", on: false, tip: "Show the municipal blocs (265 municipalities, 2013–2026 elections, K = 11)" }],
    bulgaria_muni: { to: "bulgaria", label: "Municipalities", on: true, tip: "Back to the polling-section blocs (12,228 sections, 2021–2026 elections, K = 14, 3% rule)" },
    croatia_ps: [{ to: "croatia_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 24, the largest K up to which every bloc holds at least 1% of stations" }, HR_BACK],
    // North Macedonia (DRAFT): polling stations, 3% rule K = 9 and strict 1% rule K = 14
    macedonia: { to: "macedonia_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 14, the largest K before the first K whose smallest bloc falls under 1% of stations" },
    macedonia_1pct: { to: "macedonia", label: "1%", on: true, tip: "Back to the 3% blocs: K = 9, the largest K up to which every bloc holds at least 3% of stations" },
    croatia_1pct: [{ to: "croatia_ps", label: "1%", on: true, tip: "Back to the 3% blocs: K = 12, the largest K up to which every bloc holds at least 3% of stations" }, HR_BACK],
    portugal: { to: "portugal_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 29, the largest K up to which every bloc holds at least 1% of parishes" },
    // Norway: the 2025 municipalities, with Oslo, Bergen, Stavanger and Trondheim by polling district, 3% (K = 13) and 1% (K = 19)
    norway: { to: "norway_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 19, the largest K whose smallest bloc holds at least 1% of the 534 areas" },
    norway_1pct: { to: "norway", label: "1%", on: true, tip: "Back to the 3% blocs: K = 13" },
    // Bosnia and Herzegovina: polling stations, 3% rule K = 11, 1% rule K = 16
    bosnia: { to: "bosnia_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 16, the largest K up to which every bloc holds at least 1% of stations" },
    bosnia_1pct: { to: "bosnia", label: "1%", on: true, tip: "Back to the 3% blocs: K = 11, the largest K up to which every bloc holds at least 3% of stations" },
    // Italy: comuni; main page 2% rule K = 15, with the 1% rule (K = 17) and the 3% rule (K = 3, capped by the 2.3% Alpine autonomist bloc) as buttons
    italy: [{ to: "italy_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 17, the largest K up to which every bloc holds at least 1% of comuni" },
            { to: "italy_3pct", label: "3%", on: false, tip: "Show the 3% blocs: K = 3, the largest K up to which every bloc holds at least 3% of comuni" }],
    italy_1pct: [{ to: "italy", label: "1%", on: true, tip: "Back to the 2% blocs: K = 15, the largest K up to which every bloc holds at least 2% of comuni" },
                 { to: "italy_3pct", label: "3%", on: false, tip: "Show the 3% blocs: K = 3" }],
    italy_3pct: [{ to: "italy_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 17" },
                 { to: "italy", label: "3%", on: true, tip: "Back to the 2% blocs: K = 15, the largest K up to which every bloc holds at least 2% of comuni" }],
    // Austria: 3% rule K = 8, 1% rule K = 25
    austria: { to: "austria_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 25, the largest K up to which every bloc holds at least 1% of municipalities" },
    austria_1pct: { to: "austria", label: "1%", on: true, tip: "Back to the 3% blocs: K = 8, the largest K up to which every bloc holds at least 3% of municipalities" },
    // Hungary: settlements, 3% rule K = 9, 1% rule K = 24 (strict readings, K = 2–35 sweep)
    hungary: { to: "hungary_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 24, the largest K up to which every bloc holds at least 1% of settlements" },
    hungary_1pct: { to: "hungary", label: "1%", on: true, tip: "Back to the 3% blocs: K = 9, the largest K up to which every bloc holds at least 3% of settlements" },
    // Serbia: polling stations, 3% rule K = 8, 1% rule K = 22 (strict readings)
    serbia: { to: "serbia_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 22, the largest K up to which every bloc holds at least 1% of stations" },
    serbia_1pct: { to: "serbia", label: "1%", on: true, tip: "Back to the 3% blocs: K = 8, the largest K up to which every bloc holds at least 3% of stations" },
    portugal_1pct: { to: "portugal", label: "1%", on: true, tip: "Back to the 3% blocs: K = 10, the largest K up to which every bloc holds at least 3% of parishes" },
    // Israel: two buttons, the 1% rule and the 2006–2026 elections, each pressed on the pages it shows
    israel: [{ to: "israel_1pct", label: "1%", on: false, tip: "Show the 1% blocs: K = 19 on the 2019–2022 elections" },
             { to: "israel_all", label: "2006–26", on: false, tip: "Show the blocs of all ten elections, 2006–2026 (K = 11, 3% rule)" }],
    israel_1pct: [{ to: "israel", label: "1%", on: true, tip: "Back to the 3% blocs: K = 14 on the 2019–2022 elections" },
                  { to: "israel_all_1pct", label: "2006–26", on: false, tip: "Show the 1% blocs of all ten elections, 2006–2026 (K = 15)" }],
    israel_all: [{ to: "israel_all_1pct", label: "1%", on: false, tip: "Show the 1% blocs of all ten elections (K = 15)" },
                 { to: "israel", label: "2006–26", on: true, tip: "Back to the 2019–2022 elections (K = 14, 3% rule)" }],
    israel_all_1pct: [{ to: "israel_all", label: "1%", on: true, tip: "Back to the 3% blocs of all ten elections (K = 11)" },
                      { to: "israel_1pct", label: "2006–26", on: true, tip: "Back to the 2019–2022 elections (K = 19, 1% rule)" }] };
  const LANGS = { japan: { code: "ja", label: "日本語", file: "assets/i18n_ja.js" } };   // pages with a translation
  // a note under the title, shown from the start while the data load (pages with very many units)
  const NOTICES = { brazil: "Brazil is divided into about 94,000 polling places, so the maps, the PCA and the other panels may take a while to load and can be slow to respond, especially on phones and older computers." };
// an animated figure: the .gif names in the data are played as the looping .mp4 beside it (scripts/gif2mp4.sh)
  const anim = (src, alt, extra = "") => (src = atlasData(src)) && /\.gif$/.test(src) ? `<video src="${src.replace(/\.gif$/, ".mp4")}" autoplay loop muted playsinline aria-label="${alt}"${extra}></video>`
    : `<img src="${src}" alt="${alt}" loading="lazy"${extra}>`;
  function panelPage(C) {
    document.title = `${C.title} · Atlas of Voting Blocs`;
    document.body.classList.add("light");
    document.querySelector(".ng-head").outerHTML = `<header class="site-head"><div class="wrap"><a class="site-name" href="./">Atlas of Voting Blocs</a>` +
      `<nav class="site-nav" aria-label="Sections"><a href="./">Countries</a><a href="cities.html">Cities</a><a href="talks/nyc-blocs/">Voting Bloc Explainer</a></nav>` +
      `<a class="site-home" href="https://cascobayesian.github.io/">Jack O&rsquo;Brien &middot; Bowdoin College</a></div></header>`;
    const main = document.querySelector("main"); main.className = "wrap";
    ["c-title", "c-sub", "c-why", "c-panels", "c-row", "c-detail"].forEach(id => $(id).hidden = true);
    main.insertAdjacentHTML("beforeend", `<div id="ap-mount"></div>`);
    const V = "?v=79";
    return Promise.all(["https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/4.7.1/maplibre-gl.css", "assets/bloc_profiles.css" + V, "assets/atlas.css" + V,
      "assets/site.css" + V, "assets/country_panel.css" + V].map(loadCSS))
      .then(() => loadJS("https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/4.7.1/maplibre-gl.js"))
      .then(() => loadJS("https://unpkg.com/pmtiles@3.2.1/dist/pmtiles.js"))
      .then(() => loadJS("assets/panel.js" + V)).then(() => { if (NOTICES[C.key]) $("ap-head").insertAdjacentHTML("afterend",
        `<p class="ap-notice" role="note" style="margin:.4rem 0 .9rem;padding:.55rem .8rem;border-left:3px solid #c98a00;background:#fff7e0;color:#4a3b00;font-size:.92rem">${esc(NOTICES[C.key])}</p>`); })
      .then(() => loadJS("assets/high_contrast.js" + V))
      .then(() => { const A = VARIANTS[C.key]; if (!A) return;      // a second fit of the same data (Croatia: the 1% rule's K = 24 beside the 3% rule's K = 12)
        let at = document.getElementById("ap-hc");                    // one button, or several in order (Israel: 1% rule; 2006–2026 elections)
        for (const a of [].concat(A)) { const u = new URL(location.href); u.searchParams.set("c", a.to);
          at.insertAdjacentHTML("afterend", `<a class="ap-hc ap-variant" href="${u.search}" role="button" aria-pressed="${a.on}" title="${esc(a.tip)}">${esc(a.label)}</a>`);
          at = at.nextElementSibling; } })
      .then(() => { const L = LANGS[C.key]; if (!L) return;           // a second language: a button to switch, and the translation
        const on = new URLSearchParams(location.search).get("lang") === L.code, u = new URL(location.href);
        if (on) u.searchParams.delete("lang"); else u.searchParams.set("lang", L.code);
        const hc = document.querySelector(".ap-head-btns");
        hc.insertAdjacentHTML("beforebegin", `<a class="ap-lang" href="${u.search}" lang="${on ? "en" : L.code}">${on ? "English" : L.label}</a>`);
        return on ? loadJS(L.file + V) : null; })
      .then(() => { const ap = $("ap"); ap.dataset.place = C.key; if (C.model) ap.dataset.model = C.model; if (C.why) ap.dataset.why = C.why;
        if (C.state) ap.dataset.state = "1"; else ap.dataset.over = `assets/countries/${C.key}_us.json` + V; return loadJS("assets/atlas.js" + V); });
  }

  // a US state (or any place with a data bundle but no country file) opens on its data bundle, with its own census panels
  const asState = () => fetch(atlasData(`data/${key}/data.json`)).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(D => ({ key, title: D.title, panels: true, state: true }));
  // the country file is version-tagged: a page switched to the panels must not be served stale
  fetch(`assets/countries/${key}.json?v=50`).then(r => r.ok ? r.json() : asState()).then(C => {
    if (C.panels) return panelPage(C);
    document.title = `${C.title} · Atlas of Voting Blocs`;
    $("c-title").textContent = C.title;
    $("c-sub").textContent = `${C.k} voting blocs from a ${C.model || "mixture model"} of ${C.data}.`;
    $("c-why").textContent = C.why ? C.why.charAt(0).toUpperCase() + C.why.slice(1) + "." : "";
    if (C.panels) $("c-panels").innerHTML = `<a class="panels-btn" href="world.html?place=${C.key}">Open the full interactive panels &rarr;</a>`;
    const B = C.blocs, last = B ? B.elections[B.elections.length - 1] : null;

    // ---- the four tiles
    const tiles = [
      { id: "pca", title: "Rotating PCA", sub: C.demog_list ? `+ ${C.demog_list.length} demographic views` : C.demog ? "+ demographics" : "", ok: !!C.pca,
        body: () => `<div class="pic dark">${anim(C.pca.src, `${esc(C.title)}: rotating principal components coloured by bloc`)}</div>` },
      { id: "blocs", title: "Blocs", sub: B ? `${B.blocs.length} blocs` : "", ok: !!B,
        body: () => `<ul class="blist">${B.blocs.map(b => `<li>${badge(b)}<span><span class="nm">${esc(cap(b.name) || "Bloc " + b.b)}</span>` +
          `${b.share != null ? ` <span class="tp" style="display:inline">· ${pct(b.share)} of ${esc(C.unit)}</span>` : ""}` +
          `<span class="tp">${esc(elLabel(last))}: ${(b.top[last] || []).slice(0, 2).map(([l, s]) => `${esc(l)} ${pct(s)}`).join(", ")}</span></span></li>`).join("")}</ul>` },
      { id: "map", title: "Map", sub: C.more_maps.length ? `+ ${C.more_maps.length} more` : "", ok: !!C.map,
        body: () => `<div class="pic"><img src="${atlasData(C.map.src)}" alt="${esc(C.title)}: bloc map" loading="lazy"></div>` },
      { id: "heat", title: "Heatmap", sub: "", ok: !!C.heat,
        body: () => C.heat.src ? `<div class="pic"><img src="${atlasData(C.heat.src)}" alt="${esc(C.title)}: heatmap of vote shares by unit" loading="lazy"></div>`
          : `<div class="pic"><span style="color:#333;font-size:.9rem;padding:1rem;text-align:center">Interactive heatmap: one row per ${esc(C.unit.replace(/s$/, ""))}, grouped by bloc.</span></div>` }
    ];
    $("c-row").innerHTML = tiles.map(t => `<button type="button" class="tile" data-id="${t.id}" aria-expanded="false" aria-controls="c-detail"${t.ok ? "" : " disabled"}>` +
      `<h2>${t.title}<small>${esc(t.sub)}</small></h2>` +
      (t.ok ? t.body() + `<span class="open-tag">Click to open &darr;</span>` : `<div class="none">Not yet in the atlas for ${esc(C.title)}.</div>`) + `</button>`).join("");

    // ---- the expanded view below the row: one at a time
    const fig = (f, dark) => `<figure><div class="frame"${dark ? ' style="background:#0a1018"' : ""}>${anim(f.src, esc(f.cap))}</div><figcaption>${esc(f.cap)}</figcaption></figure>`;
    const detail = {
      pca: () => fig(C.pca, true) + (C.demog ? `<h3 style="margin-top:.4rem">Demographics</h3>` + fig(C.demog) : "") +
        (C.demog_list ? `<h3 style="margin-top:.4rem">Demographics</h3><p class="note" style="margin:-.3rem 0 .8rem">${esc(C.demog_note)}</p>` +
          `<div class="gal">${C.demog_list.map(f => `<figure><div class="frame" style="background:#0a1018">${anim(f.src, esc(f.title))}</div>` +
            `<figcaption><b style="color:#eef1f4">${esc(f.title)}.</b> ${esc(f.cap)}</figcaption></figure>`).join("")}</div>` : ""),
      blocs: () => `<div class="btable-wrap"><table class="btable"><thead><tr><th>Bloc</th><th>Name</th><th class="num">${esc(C.unit)}</th><th class="num">Share</th>` +
        B.elections.map(e => `<th>${esc(elLabel(e))}: top lists</th>`).join("") + `</tr></thead><tbody>` +
        B.blocs.map(b => `<tr><td>${badge(b)}</td><td>${esc(cap(b.name) || "—")}</td><td class="num">${b.n != null ? Number(b.n).toLocaleString() : ""}</td><td class="num">${pct(b.share)}</td>` +
          B.elections.map(e => `<td class="top">${(b.top[e] || []).slice(0, 3).map(([l, s], i) => i ? `${esc(l)} ${pct(s)}` : `<b>${esc(l)} ${pct(s)}</b>`).join("<br>")}</td>`).join("") + `</tr>`).join("") +
        `</tbody></table></div><p class="note">Each bloc's mean vote shares (its fitted profile) in each election, top three lists. Blocs numbered as on the map` +
        `${B.blocs.some(b => b.colour) ? ", in the map's colours" : ""}; ${B.blocs.some(b => b.name) ? "names are interpretations." : "unnamed blocs are numbered."}</p>`,
      map: () => fig(C.map) + C.more_maps.map(f => fig(f)).join(""),
      heat: () => C.heat.src ? fig(C.heat) + `<p class="note"><a href="${atlasData(C.heat.src)}" target="_blank" rel="noopener">Open the heatmap full size</a></p>`
        : `<div class="heatbox"><div class="wm-heat" id="c-heat"></div></div><p class="note">${esc(C.heat.cap)}</p>`
    };
    const title = { pca: "Rotating PCA", blocs: "The blocs", map: "Bloc map", heat: "Heatmap" };
    const box = $("c-detail"); let open = null;
    const show = id => {
      document.querySelectorAll(".tile").forEach(t => t.setAttribute("aria-expanded", t.dataset.id === id));
      if (!id) { box.hidden = true; open = null; return; }
      box.innerHTML = `<h3>${title[id]}<button type="button" aria-label="Close">Close &times;</button></h3>` + detail[id]();
      box.querySelector("h3 button").addEventListener("click", () => show(null));
      if (id === "heat" && C.heat.json && window.worldHeat) window.worldHeat($("c-heat"), C.heat.json);
      box.hidden = false; open = id; box.scrollIntoView({ behavior: "smooth", block: "start" });
    };
    $("c-row").addEventListener("click", e => { const t = e.target.closest(".tile"); if (!t || t.disabled) return; show(open === t.dataset.id ? null : t.dataset.id); });
  }).catch(err => { $("c-title").textContent = "Country not found"; $("c-sub").innerHTML = `<span class="err">No atlas page for “${esc(key)}”.</span> Back to the <a href="./">globe</a>.`; });
})();

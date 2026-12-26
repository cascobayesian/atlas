// DRAFT: the 2025 NYC Democratic mayoral primary against the draft blocs (primary.json, code/atlas/drafts/nyc_2pct_z1_primary.R)
(() => {
  const btns = document.querySelector(".ap-head-btns"); if (!btns) return;
  const btn = document.createElement("button"); btn.type = "button"; btn.className = "ap-method-btn"; btn.id = "ap-primary-btn";
  btn.setAttribute("aria-haspopup", "dialog"); btn.textContent = "2025 mayoral primary"; btn.style.gridColumn = "1 / -1";
  btns.appendChild(btn);
  const dlg = document.createElement("dialog"); dlg.className = "ap-big ap-method"; dlg.id = "ap-primary"; dlg.style.width = "min(64rem, 96vw)"; dlg.style.maxWidth = "96vw";
  dlg.innerHTML = `<header><h2>2025 Democratic mayoral primary &middot; New York City (draft blocs)</h2><button type="button" class="ap-big-close" aria-label="Close">&times;</button></header><div class="ap-method-body"></div>`;
  document.body.appendChild(dlg);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const pc = x => x == null ? "&ndash;" : Math.round(100 * x) + "%", r2 = x => x == null ? "&ndash;" : x.toFixed(2);
  const lum = c => { const n = parseInt(c.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255].map(v => (v / 255) ** 2.2).reduce((s, x, i) => s + [0.2126, 0.7152, 0.0722][i] * x, 0); };
  // the scatter, after Aaron's figures (code/nyc_primary_2025_paper_figure.R: EDs and blocs against the normal vote;
  // _slide_figure.R: blocs against the 2024 Trump vote): final-round Mamdani share, labelled bloc points, 50% line
  const NS = "http://www.w3.org/2000/svg";
  const el = (tag, at, parent) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; };
  const shade = (c, f) => "#" + [1, 3, 5].map(o => Math.round(parseInt(c.slice(o, o + 2), 16) * f).toString(16).padStart(2, "0")).join("");
  function drawScatter(host, S, col, name, unitName, mode) {
    host.innerHTML = "";
    const W = 900, H = 540, m = { l: 62, r: 24, t: 16, b: 56 }, pw = W - m.l - m.r, ph = H - m.t - m.b;
    const NV = mode === "normal", key = NV ? "x" : "t", X0 = NV ? 15 : 0, X1 = NV ? 100 : 95;
    const sx = v => m.l + pw * (v - X0) / (X1 - X0), sy = v => m.t + ph * (1 - v / 100);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", role: "img", style: "font-family:inherit;display:block" }, host);
    const ticks = NV ? [20, 40, 60, 80, 100] : [0, 15, 30, 45, 60, 75, 90];
    ticks.forEach(v => { el("line", { x1: sx(v), x2: sx(v), y1: m.t + ph, y2: m.t + ph + 5, stroke: "#999" }, svg);
      el("text", { x: sx(v), y: m.t + ph + 20, "text-anchor": "middle", "font-size": 13, fill: "#444" }, svg).textContent = v; });
    [0, 25, 50, 75, 100].forEach(v => { el("text", { x: m.l - 10, y: sy(v) + 4, "text-anchor": "end", "font-size": 13, fill: "#444" }, svg).textContent = v; });
    el("text", { x: m.l + pw, y: H - 10, "text-anchor": "end", "font-size": 14, fill: "#222" }, svg).textContent =
      NV ? "Normal vote (mean Democratic two-party share, %)" : "Trump vote, 2024 (%)";
    el("text", { x: 16, y: m.t + ph / 2, "text-anchor": "middle", "font-size": 14, fill: "#222", transform: `rotate(-90 16 ${m.t + ph / 2})` }, svg).textContent = "Mamdani, final round (%)";
    el("line", { x1: m.l, x2: m.l + pw, y1: sy(50), y2: sy(50), stroke: "#aaa", "stroke-dasharray": "4 4" }, svg);
    el("text", { x: m.l + pw, y: sy(50) - 6, "text-anchor": "end", "font-size": 12, fill: "#999" }, svg).textContent = "wins";
    el("text", { x: m.l + pw, y: sy(50) + 15, "text-anchor": "end", "font-size": 12, fill: "#999" }, svg).textContent = "loses";
    const dots = el("g", {}, svg), dotsByBloc = {};
    S.u.forEach((u, i) => { const c = el("circle", { cx: sx(S[key][i]).toFixed(1), cy: sy(S.y[i]).toFixed(1), r: 1.7, fill: col[S.b[i]], "fill-opacity": 0.45 }, dots);
      el("title", {}, c).textContent = `${unitName[u]}\n${name[S.b[i]]} (bloc ${S.b[i]})\nMamdani ${S.y[i]}% · ${NV ? "normal vote " + S.x[i] : "Trump 2024 " + S.t[i]}%`;
      (dotsByBloc[S.b[i]] = dotsByBloc[S.b[i]] || []).push(c); });
    const focus = b => Object.entries(dotsByBloc).forEach(([k, cs]) => cs.forEach(c => c.setAttribute("fill-opacity", b == null ? 0.45 : +k === b ? 0.8 : 0.06)));
    // labels: greedy placement around each bloc point, avoiding other labels and points (widths estimated from the text)
    const pts = S.blocs.map(p => ({ ...p, px: sx(p[key]), py: sy(p.y) })), boxes = pts.map(p => ({ x0: p.px - 9, x1: p.px + 9, y0: p.py - 9, y1: p.py + 9 }));
    boxes.push({ x0: m.l + pw - 44, x1: m.l + pw, y0: sy(50) - 20, y1: sy(50) + 20 });   // "wins" / "loses"
    const ctx = document.createElement("canvas").getContext("2d"); ctx.font = `600 13px ${getComputedStyle(host).fontFamily}`;
    const tw = t => ctx.measureText(t).width + 4;
    const hit = (a, b) => a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;
    const order = pts.map((p, i) => i).sort((a, b) => pts[b].py - pts[a].py);
    const lab = {};
    order.forEach(i => { const p = pts[i], txt = name[p.b], w = tw(txt), h = 16;
      const cand = [[12, -h / 2, "start"], [-12, -h / 2, "end"], [-w / 2, -h - 10, "middle"], [-w / 2, 10, "middle"], [12, -h - 6, "start"], [-12, -h - 6, "end"],
                    [12, 6, "start"], [-12, 6, "end"], [-w / 2, -h - 26, "middle"], [-w / 2, 26, "middle"], [24, -h - 20, "start"], [-24, -h - 20, "end"], [24, 20, "start"], [-24, 20, "end"],
                    [-24, -h - 40, "end"], [-24, 40, "end"], [-w / 2, -h - 44, "middle"], [-w / 2, 44, "middle"], [-40, -h - 60, "end"], [-40, 60, "end"]];
      let best = null, bestN = Infinity;   // the first free spot; else the in-bounds spot with fewest overlaps
      for (const [dx, dy, an] of cand) { const x0 = an === "start" ? p.px + dx : an === "end" ? p.px + dx - w : p.px + dx, bx = { x0, x1: x0 + w, y0: p.py + dy, y1: p.py + dy + h };
        if (bx.x0 < m.l || bx.x1 > W - 4 || bx.y0 < 2 || bx.y1 > m.t + ph) continue;
        const n = boxes.filter(o => hit(bx, o)).length; if (n < bestN) { best = { bx, an }; bestN = n; } if (!n) break; }
      if (!best) { const x0 = Math.min(p.px + 12, W - 4 - w); best = { bx: { x0, x1: x0 + w, y0: p.py - h / 2, y1: p.py + h / 2 }, an: "start" }; }
      boxes.push(best.bx); lab[i] = best; });
    pts.forEach((p, i) => { const g = el("g", { style: "cursor:default" }, svg), c = col[p.b], dark = lum(c) > 0.45 ? shade(c, 0.62) : c, L = lab[i];
      const far = Math.hypot((L.bx.x0 + L.bx.x1) / 2 - p.px, (L.bx.y0 + L.bx.y1) / 2 - p.py) > 60;
      if (far) el("line", { x1: p.px, y1: p.py, x2: L.an === "end" ? L.bx.x1 : L.an === "start" ? L.bx.x0 : (L.bx.x0 + L.bx.x1) / 2, y2: (L.bx.y0 + L.bx.y1) / 2, stroke: dark, "stroke-width": 0.8 }, g);
      el("circle", { cx: p.px, cy: p.py, r: 7.5, fill: c, stroke: "#fff", "stroke-width": 2 }, g);
      const t = el("text", { x: L.an === "start" ? L.bx.x0 : L.an === "end" ? L.bx.x1 : (L.bx.x0 + L.bx.x1) / 2, y: L.bx.y1 - 4, "text-anchor": L.an, "font-size": 13, "font-weight": 600,
        fill: dark, stroke: "#fff", "stroke-width": 3, "paint-order": "stroke", "stroke-linejoin": "round" }, g);
      t.textContent = name[p.b];
      el("title", {}, g).textContent = `${name[p.b]} (bloc ${p.b})\nMamdani ${p.y.toFixed(0)}% · normal vote ${p.x.toFixed(0)}% · Trump 2024 ${p.t.toFixed(0)}%`;
      g.addEventListener("mouseenter", () => focus(p.b)); g.addEventListener("mouseleave", () => focus(null)); });
  }
  const base = "nyc_2pct_z1/";
  Promise.all([fetch(base + "primary.json").then(r => r.json()), fetch(base + "data.json").then(r => r.json())]).then(([P, D]) => {
    const col = window.atlasHighContrast(D), name = Object.fromEntries(D.blocs.map(b => [b.b, b.name]));
    const O = P.outcomes, CAND = ["#5B2C83", "#5B2C83", "#C77B00", "#1B7F6B"];
    const cell = (v, c) => `<td style="padding:.2rem .4rem;min-width:5.5rem"><div style="display:flex;align-items:center;gap:.35rem"><span style="display:inline-block;height:.7rem;width:${Math.round(60 * (v || 0))}px;background:${c};border-radius:2px"></span>${pc(v)}</div></td>`;
    const th = s => `<th style="text-align:left;padding:.25rem .4rem;font-weight:600;border-bottom:1px solid #ccc">${s}</th>`;
    const td = s => `<td style="padding:.2rem .4rem">${s}</td>`;
    const mx = Math.max(...P.blocs.map(b => b.turnout));
    dlg.querySelector(".ap-method-body").innerHTML =
      `<p>An out-of-sample check. The ${D.blocs.length} blocs were fitted only to the city&rsquo;s ${D.n_q} ballot measures, 2014&ndash;2024; ` +
      `the June 2025 primary came later and played no part. ${P.eds.toLocaleString("en-US")} election districts, ` +
      `${P.ballots.toLocaleString("en-US")} ballots with a mayoral choice (cast vote records by ED).</p>` +
      `<h3>Mamdani&rsquo;s final-round share by bloc</h3>` +
      `<div class="pr-mode" role="group" aria-label="Horizontal axis" style="display:flex;gap:.4rem;margin:.2rem 0 .4rem">` +
      `<button type="button" class="ap-method-btn" data-mode="normal" aria-pressed="true">Against the normal vote</button>` +
      `<button type="button" class="ap-method-btn" data-mode="trump" aria-pressed="false">Against the 2024 Trump vote</button></div>` +
      `<div class="pr-scatter"></div>` +
      `<p class="ap-note">Small dots: the ${P.scatter.u.length.toLocaleString("en-US")} election districts with final-round ballots; large dots: each bloc&rsquo;s pooled share. ` +
      `Hover a bloc to bring its districts forward, or a district for its name. After the paper&rsquo;s figure for the nine stepping-stone blocs.</p>` +
      `<h3>How much of each result the blocs explain</h3>` +
      `<table style="border-collapse:collapse;font-size:.9rem;width:100%"><thead><tr>${th("Result")}${th("Citywide")}${th("Normal vote")}${th(`${P.k} normal-vote bins`)}${th(`${P.k} blocs`)}${th("Blocs added to normal vote")}</tr></thead><tbody>` +
      O.map(o => `<tr>${td(esc(o.l))}${td(pc(o.share))}${td(r2(o.r2_linear))}${td(r2(o.r2_bins))}${td(`<b>${r2(o.r2_blocs)}</b>`)}${td("+" + r2(o.gain))}</tr>`).join("") + `</tbody></table>` +
      `<p class="ap-note">Ballot-weighted adjusted R&sup2; across EDs. Normal vote: each ED&rsquo;s mean Democratic two-party share in the presidential and Senate races; ` +
      `the bins cut it into ${P.k} equal groups, the same degrees of freedom as the blocs. Last column: R&sup2; of normal vote + blocs minus normal vote alone.</p>` +
      `<h3>Results by bloc</h3>` +
      `<table style="border-collapse:collapse;font-size:.88rem;width:100%"><thead><tr>${th("Bloc")}${O.map(o => th(esc(o.short))).join("")}${th("Turnout")}</tr></thead><tbody>` +
      P.blocs.map(b => `<tr><td style="padding:.2rem .4rem;white-space:nowrap"><span style="display:inline-flex;align-items:center;justify-content:center;width:1.3rem;height:1.3rem;border-radius:50%;font-size:.72rem;font-weight:600;margin-right:.4rem;background:${col[b.b]};color:${lum(col[b.b]) > 0.32 ? "#111" : "#fff"}">${b.b}</span>${esc(name[b.b])}</td>` +
        O.map((o, j) => cell(b.s[o.k], CAND[j])).join("") +
        `<td style="padding:.2rem .4rem"><div style="display:flex;align-items:center;gap:.35rem"><span style="display:inline-block;height:.7rem;width:${Math.round(60 * b.turnout / mx)}px;background:#888;border-radius:2px"></span>${b.turnout.toFixed(2)}</div></td></tr>`).join("") +
      `<tr style="border-top:1px solid #ccc"><td style="padding:.2rem .4rem"><b>New York City</b></td>${O.map((o, j) => cell(o.share, CAND[j])).join("")}${td(P.city_turnout.toFixed(2))}</tr></tbody></table>` +
      `<p class="ap-note">Mamdani, final round: his share of the last ranked-choice round against Cuomo. The other columns are first choices among ballots with a mayoral choice ` +
      `(candidates with at least 5% citywide). Turnout: primary ballots with a mayoral choice per Harris vote in November 2024 (Democratic primary voters relative to the general-election Democratic vote).</p>`;
    const unitName = D.units.name, host = dlg.querySelector(".pr-scatter");
    const draw = mode => { drawScatter(host, P.scatter, col, name, unitName, mode);
      dlg.querySelectorAll(".pr-mode button").forEach(b => { const on = b.dataset.mode === mode; b.setAttribute("aria-pressed", on); b.style.background = on ? "var(--accent)" : ""; b.style.color = on ? "#fff" : ""; }); };
    dlg.querySelectorAll(".pr-mode button").forEach(b => b.addEventListener("click", () => draw(b.dataset.mode)));
    draw("normal");
  }).catch(e => { dlg.querySelector(".ap-method-body").innerHTML = `<p>Could not load the primary results (${esc(e.message)}).</p>`; });
  btn.addEventListener("click", () => dlg.showModal());
  dlg.querySelector(".ap-big-close").addEventListener("click", () => dlg.close());
  dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
})();

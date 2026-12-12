#!/usr/bin/env python3
"""Build the landing page (index.html) and versions.json from the data files.

Usage: python3 scripts/build_site.py     (run from the repository root, after network_stats.py)
Every number on the landing page is read from data/statistics.json, so the page cannot drift from the data.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "data/statistics.json").read_text())
V3 = json.loads((ROOT / "data/v3.1_maxwell_to_qed_network.json").read_text())
REPO = "https://github.com/tahmeedhossain/GEN_epistemic_evolution"
# companion page update-rules/ (a copy of GEN_Physics out/stories/em_qed/): counts read from its data
UR = json.loads((ROOT / "update-rules/data.json").read_text(encoding="utf-8"))
ur = {t: sum(1 for r in UR if r["_"] == t) for t in ("node", "edge", "event")}

v1, v2, v3 = S["v1"], S["v2"], S["v3"]
last1 = v1["by_stage"][-1]
d12 = S["diff_v1_to_v2"]
d31 = S["diff_v3.0_to_v3.1"]
part2_first = next(s["first_paragraph"] for s in V3["sections"] if s["part"])
tc = lambda d: f'{d["observable"]} observables, {d["model"]} models, {d["state"]} states'
k3 = v3["route_kinds"]

# ---------------------------------------------------------------- dots for the hero strip
dots = [{"id": n["id"], "l": n["label"], "t": n["type"][0].upper(), "q": n["era"] == "quantum",
         "p": n["first_paragraph"], "s": n["section"]} for n in V3["nodes"]]
sections = [{"i": s["index"], "n": s["short"], "y": s["years"], "p": s["first_paragraph"]} for s in V3["sections"]]
strip = json.dumps({"P": v3["paragraphs"], "split": part2_first, "dots": dots, "sections": sections}, ensure_ascii=False)

VERSIONS = [
    {"id": "v3.1", "name": "Maxwell to QED, corrected", "path": "v3.1/", "latest": True, "time_axis": "paragraph",
     "data": "data/v3.1_maxwell_to_qed_network.json", "sections": v3["sections"], "paragraphs": v3["paragraphs"],
     "nodes": v3["nodes"], "routes": v3["routes"]},
    {"id": "v3.0", "name": "Maxwell to QED", "path": "v3.0/", "time_axis": "paragraph",
     "data": "data/v3.0_maxwell_to_qed_network.json", "sections": v3["sections"], "paragraphs": v3["paragraphs"],
     "nodes": v3["nodes"], "routes": v3["routes"]},
    {"id": "v2.0", "name": "Historical reader", "path": "v2.0/", "time_axis": "paragraph",
     "data": "data/v2.0_history_network.json", "sections": v2["sections"], "paragraphs": v2["paragraphs"],
     "nodes": v2["nodes"], "routes": v2["routes"]},
    {"id": "v1.1", "name": "Coloured logic edges", "path": "v1.1/", "time_axis": "stage",
     "data": "data/v1_concept_network.json", "sections": v1["stages"], "nodes": v1["nodes"], "routes": v1["routes"]},
    {"id": "v1.0", "name": "Gate-node network", "path": "v1.0/", "time_axis": "stage",
     "data": "data/v1_concept_network.json", "sections": v1["stages"], "nodes": v1["nodes"], "routes": v1["routes"],
     "gates": v1["gates"]},
]
(ROOT / "versions.json").write_text(json.dumps({"latest": "v3.1", "versions": VERSIONS}, indent=1) + "\n")

relabels = len(d12["nodes_relabelled"])

PAGE = r"""<!DOCTYPE html>
<html lang="en" data-gen-version="">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Electromagnetism as a growing network, from Coulomb to QED</title>
<meta name="description" content="A historical note on electromagnetism paired with a network of observables, models and states that grows as you read, from Coulomb's law to quantum electrodynamics. Four versions, data and paper.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Instrument+Sans:wght@400;500;600&family=STIX+Two+Text&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#EEF1F4; --panel:#FFFFFF; --ink:#17202B; --muted:#566270; --line:#CDD4DC;
  --obs:#A86C12; --model:#6D45B8; --state:#0D7F72; --and:#1F6CD0; --or:#C42A72; --qnode:#E0531A; --qor:#C98E00; --fail:#8D96A3;
  --serif:"Newsreader", Georgia, "Times New Roman", serif;
  --sans:"Instrument Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
  --math:"STIX Two Text", "Cambria Math", "Times New Roman", serif;
  color-scheme:light;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#121A23; --panel:#1A2430; --ink:#E4E9EE; --muted:#97A3B1; --line:#2D3947;
    --obs:#E2A64A; --model:#B49AF0; --state:#41C3AF; --and:#5EA3F5; --or:#F06AA8; --qnode:#FF8A5B; --qor:#F2C14E; --fail:#7A8594;
    color-scheme:dark;
  }
}
:root[data-theme="dark"]{
  --bg:#121A23; --panel:#1A2430; --ink:#E4E9EE; --muted:#97A3B1; --line:#2D3947;
  --obs:#E2A64A; --model:#B49AF0; --state:#41C3AF; --and:#5EA3F5; --or:#F06AA8; --qnode:#FF8A5B; --qor:#F2C14E; --fail:#7A8594;
  color-scheme:dark;
}
*,*::before,*::after{box-sizing:border-box}
html{scroll-padding-top:72px}
body{margin:0; background:var(--bg); color:var(--ink); font-family:var(--serif); font-size:18px; line-height:1.62;
  padding-top:env(safe-area-inset-top,0px); padding-bottom:env(safe-area-inset-bottom,0px)}
a{color:var(--and); text-underline-offset:3px; text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
a:focus-visible, button:focus-visible, select:focus-visible{outline:2px solid var(--and); outline-offset:2px; border-radius:3px}
.wrap{max-width:1120px; margin:0 auto; padding:0 24px}
.measure{max-width:66ch}

/* header */
.top{position:sticky; top:0; z-index:20; background:color-mix(in srgb,var(--bg) 92%,transparent); backdrop-filter:blur(6px); border-bottom:1px solid var(--line)}
.top .wrap{display:flex; align-items:center; gap:10px 20px; min-height:56px; flex-wrap:wrap; padding-top:6px; padding-bottom:6px}
.mark{font-family:var(--sans); font-weight:600; font-size:.92rem; color:var(--ink); text-decoration:none; margin-right:auto; line-height:1.2}
.mark small{display:block; font-weight:400; color:var(--muted); font-size:.78rem}
.nav{display:flex; gap:4px 16px; align-items:center; flex-wrap:wrap; font-family:var(--sans); font-size:.86rem}
.nav a{color:var(--ink); text-decoration:none}
.nav a:hover{text-decoration:underline}
.theme{font-family:var(--sans); font-size:.8rem; border:1px solid var(--line); background:var(--panel); color:var(--ink); padding:5px 9px; border-radius:7px; cursor:pointer}

/* hero */
.hero{padding:64px 0 22px}
h1{font-weight:600; font-size:3rem; line-height:1.06; letter-spacing:-.012em; margin:0 0 20px; max-width:19ch; font-variation-settings:"opsz" 72}
.lede{font-size:1.2rem; line-height:1.55; color:var(--ink); margin:0 0 26px; max-width:60ch}
.actions{display:flex; gap:12px; flex-wrap:wrap; align-items:center; font-family:var(--sans)}
.btn{display:inline-block; font-family:var(--sans); font-size:.95rem; font-weight:600; text-decoration:none; padding:10px 16px; border-radius:9px; border:1px solid var(--ink); color:var(--bg); background:var(--ink)}
.btn:hover{background:color-mix(in srgb,var(--ink) 86%,var(--and))}
.btn.quiet{background:transparent; color:var(--ink); border-color:var(--line)}
.btn.quiet:hover{border-color:var(--ink); background:transparent}

/* strip */
.strip{margin:44px 0 12px}
.strip-frame{background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:18px 18px 8px; overflow-x:auto}
.strip svg{display:block; width:100%; min-width:760px; height:auto}
.strip .lane{font-family:var(--sans); font-size:13px; font-weight:600}
.strip .part{font-family:var(--sans); font-size:12.5px; fill:var(--muted)}
.strip .secno{font-family:var(--sans); font-size:10.5px; fill:var(--muted); text-anchor:middle}
.strip .tick{stroke:var(--line)}
.strip .base{stroke:var(--line)}
.strip .planck{stroke:var(--qnode); stroke-width:1.6; stroke-dasharray:5 4}
.strip .planck-l{font-family:var(--serif); font-style:italic; font-size:13px; fill:var(--qnode)}
.strip .qband{fill:color-mix(in srgb,var(--qnode) 6%,transparent)}
.strip circle.d{transition:r .12s}
.strip g.dot{cursor:default}
.strip g.dot:hover circle.d{r:6}
.caption{font-family:var(--sans); font-size:.86rem; color:var(--muted); margin:12px 2px 0; max-width:96ch; line-height:1.5}
.tip{position:fixed; pointer-events:none; z-index:30; background:var(--panel); color:var(--ink); border:1px solid var(--line); border-radius:8px; padding:6px 9px; font-family:var(--sans); font-size:.8rem; line-height:1.35; box-shadow:0 6px 18px rgba(15,25,40,.14); max-width:260px; opacity:0; transition:opacity .1s}
.tip b{font-weight:600}
@media (prefers-reduced-motion: no-preference){
  .strip g.dot{opacity:0; animation:pop .45s ease-out forwards}
  @keyframes pop{from{opacity:0; transform:translateY(5px)} to{opacity:1; transform:none}}
}

/* sections */
main section{padding:34px 0 10px}
h2{font-size:1.85rem; line-height:1.15; font-weight:600; margin:0 0 14px; letter-spacing:-.005em}
h3{font-size:1.32rem; line-height:1.2; font-weight:600; margin:0}
h4{font-family:var(--sans); font-size:.86rem; font-weight:600; margin:14px 0 2px; color:var(--ink)}
p{margin:0 0 14px}
.muted{color:var(--muted)}

/* glossary */
.gloss{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px 40px; margin-top:8px}
.gl{display:grid; grid-template-columns:44px 1fr; gap:12px; align-items:start}
.gl svg{width:44px; height:34px}
.gl b{font-family:var(--sans); font-size:.95rem; display:block; margin-bottom:2px}
.gl p{margin:0; font-size:1rem; line-height:1.5}

/* versions */
.versions{position:relative; margin-top:12px}
.ver{display:grid; grid-template-columns:96px minmax(0,1fr); gap:0 24px; position:relative; padding-bottom:30px}
.ver::before{content:""; position:absolute; left:47px; top:46px; bottom:0; width:2px; background:var(--line)}
.ver:last-child::before{display:none}
.vmark{width:96px; height:46px; display:grid; place-items:center; font-family:var(--sans); font-weight:600; font-size:1.02rem; border:2px solid var(--line); border-radius:12px; background:var(--panel); position:relative; z-index:1}
.ver.latest .vmark{border-color:var(--ink)}
.vbody{padding-top:8px; max-width:70ch}
.vhead{display:flex; flex-wrap:wrap; gap:6px 12px; align-items:baseline}
.pill{font-family:var(--sans); font-size:.74rem; font-weight:600; padding:2px 9px; border-radius:999px; background:color-mix(in srgb,var(--state) 16%,transparent)}
.facts{display:flex; flex-wrap:wrap; gap:6px 22px; margin:10px 0 4px; padding:0; list-style:none; font-family:var(--sans); font-size:.86rem; color:var(--muted)}
.facts b{color:var(--ink); font-weight:600}
.vbody p{font-size:1.02rem}
.vact{display:flex; gap:12px 18px; flex-wrap:wrap; align-items:center; font-family:var(--sans); font-size:.92rem; margin-top:6px}
.vact .btn{font-size:.88rem; padding:7px 13px}
.fixes{margin:4px 0 12px; padding-left:20px; font-size:1.02rem}
.fixes li{margin:0 0 6px}

/* switching */
.how{display:grid; grid-template-columns:minmax(0,1fr) 340px; gap:28px; align-items:start}
.how ul{margin:0; padding-left:20px}
.how li{margin:0 0 10px}
.mock{background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:12px; font-family:var(--sans); font-size:.8rem}
.mock .mbtn{display:inline-flex; gap:6px; align-items:center; border:1px solid var(--line); border-radius:7px; padding:4px 8px}
.mock .mlist{margin-top:8px; border:1px solid var(--line); border-radius:9px; padding:4px}
.mock .mi{padding:6px 8px; border-radius:6px; display:flex; gap:8px}
.mock .mi.cur{background:color-mix(in srgb,var(--and) 10%,transparent)}
.mock .mi b{min-width:32px}
.mock .mi span{color:var(--muted)}
code{font-family:var(--sans); font-size:.9em; background:color-mix(in srgb,var(--ink) 7%,transparent); padding:1px 5px; border-radius:5px}

/* aims & files */
.aims{display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:26px; margin-top:6px}
.aims h3{font-size:1.12rem; margin-bottom:6px}
.aims p{font-size:1rem; line-height:1.55}
.files{width:100%; border-collapse:collapse; font-family:var(--sans); font-size:.9rem; margin-top:4px}
.files td{padding:9px 10px 9px 0; border-top:1px solid var(--line); vertical-align:top}
.files td:first-child{white-space:nowrap; padding-right:22px}
footer{margin-top:40px; border-top:1px solid var(--line); padding:22px 0 40px; font-family:var(--sans); font-size:.84rem; color:var(--muted)}
footer p{margin:0 0 6px}

@media (max-width: 860px){
  .top{position:static}
  html{scroll-padding-top:12px}
  body{font-size:17px}
  .hero{padding-top:40px}
  h1{font-size:2.25rem}
  .lede{font-size:1.08rem}
  .gloss, .aims{grid-template-columns:1fr}
  .how{grid-template-columns:1fr}
  .ver{grid-template-columns:64px minmax(0,1fr); gap:0 14px}
  .vmark{width:64px; height:40px; font-size:.92rem}
  .ver::before{left:31px; top:40px}
  .wrap{padding:0 16px}
}
</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="mark" href="./">Great Epistemic Network<small>Electromagnetism as a growing network</small></a>
    <nav class="nav" aria-label="Site">
      <a href="latest/">Latest version</a>
      <a href="update-rules/">Update rules</a>
      <a href="compare.html">Compare</a>
      <a href="paper/main.pdf">Paper</a>
      <a href="#files">Data</a>
      <a href="__REPO__">GitHub</a>
      <span id="gen-version"></span>
      <button class="theme" id="theme" type="button" aria-label="Switch between light and dark">Theme</button>
    </nav>
  </div>
</header>

<main>
  <div class="wrap">
    <section class="hero" aria-labelledby="t">
      <h1 id="t">Electromagnetism as a network that grows while you read</h1>
      <p class="lede">A historical note runs from rubbed amber to quantum electrodynamics. Beside it, a network of what is measured (observables), the laws and mathematical structures used (models) and the mathematical form of a system's state (states) grows with the text: each idea appears at the paragraph that introduces it, and each link appears where the text explains it.</p>
      <div class="actions">
        <a class="btn" href="latest/">Read the latest version, v3.1</a>
        <a class="btn quiet" href="#versions">See how the versions differ</a>
        <a class="btn quiet" href="update-rules/">Replay the update rules</a>
      </div>
    </section>

    <figure class="strip" aria-labelledby="stripcap">
      <div class="strip-frame"><svg id="strip" viewBox="0 0 1040 330" role="img" aria-label="Dot chart of where each of the __N3__ nodes first appears in the note, by node type, with Part II starting at Planck's quantum of action."></svg></div>
      <figcaption class="caption" id="stripcap">Where each idea first appears in v3.1. Every dot is one of the __N3__ nodes, placed at the paragraph that introduces it; rows separate observables, models and states, and a ringed dot is a quantum concept (__Q3__ of them). The dashed line is Planck's quantum of action, where Part II begins. Numbers under the axis are the __S3__ sections.</figcaption>
    </figure>
    <div class="tip" id="tip" role="presentation"></div>

    <section aria-labelledby="h-what">
      <h2 id="h-what">What the network contains</h2>
      <p class="measure">The same three kinds of node run through every version, and the logic between them is the same: a route lists inputs that are needed together, and a node with several routes can be reached in any one of those ways.</p>
      <div class="gloss">
        <div class="gl"><svg viewBox="0 0 44 34" aria-hidden="true"><circle cx="22" cy="17" r="10" fill="color-mix(in srgb,var(--obs) 18%,var(--panel))" stroke="var(--obs)" stroke-width="2.2"/><circle cx="22" cy="17" r="14.5" fill="none" stroke="var(--obs)" stroke-width="1.2" stroke-dasharray="3 3"/></svg>
          <div><b>Observables</b><p>Quantities you can measure, such as charge, force, voltage or a spectral line. A dashed ring marks one built from other observables, like the field E = F/q.</p></div></div>
        <div class="gl"><svg viewBox="0 0 44 34" aria-hidden="true"><rect x="9" y="7" width="26" height="20" rx="4" fill="color-mix(in srgb,var(--model) 18%,var(--panel))" stroke="var(--model)" stroke-width="2.2"/></svg>
          <div><b>Models</b><p>Laws and mathematical structures, each listed with its properties: the cross product is anticommutative and non-associative, gauge transformations commute, Lorentz boosts do not.</p></div></div>
        <div class="gl"><svg viewBox="0 0 44 34" aria-hidden="true"><path d="M6 17 L13 6 H31 L38 17 L31 28 H13 Z" fill="color-mix(in srgb,var(--state) 18%,var(--panel))" stroke="var(--state)" stroke-width="2.2"/></svg>
          <div><b>States</b><p>The mathematical form of a system's state: a configuration of charges, a field on space, a point in phase space, a vector in Hilbert space or Fock space.</p></div></div>
        <div class="gl"><svg viewBox="0 0 44 34" aria-hidden="true"><path d="M3 6 Q18 7 25 17 M3 28 Q18 27 25 17" fill="none" stroke="var(--and)" stroke-width="2"/><circle cx="25" cy="17" r="3" fill="var(--and)"/><path d="M25 17 H40" stroke="var(--or)" stroke-width="2.4"/></svg>
          <div><b>Routes</b><p>Blue edges meeting at a dot are inputs needed together (AND). A magenta arrow is one of several alternative routes into the same node (OR): the force on a charge, for example, follows from Coulomb's law, from the Lorentz force law, from the Maxwell stress tensor or from an action principle.</p></div></div>
        <div class="gl"><svg viewBox="0 0 44 34" aria-hidden="true"><circle cx="22" cy="17" r="13.5" fill="none" stroke="var(--qnode)" stroke-width="2.4"/><circle cx="22" cy="17" r="8.5" fill="color-mix(in srgb,var(--obs) 22%,var(--panel))" stroke="var(--obs)" stroke-width="2"/></svg>
          <div><b>Quantum concepts (v3.0)</b><p>A vermilion ring marks a quantum node. Quantum routes are vermilion (AND) and gold (OR).</p></div></div>
        <div class="gl"><svg viewBox="0 0 44 34" aria-hidden="true"><defs><linearGradient id="gq" x1="0" x2="1"><stop offset="0" stop-color="var(--and)"/><stop offset="1" stop-color="var(--qnode)"/></linearGradient></defs><path d="M3 11 H40" stroke="url(#gq)" stroke-width="3"/><path d="M3 24 H40" stroke="var(--fail)" stroke-width="2.4" stroke-dasharray="4 3"/></svg>
          <div><b>Crossing the boundary (v3.0)</b><p>Gradient edges run between the eras: classical inputs feeding a quantum result (quantization), or quantum structure giving a classical result back (classical limit). Broken grey routes marked ✕ are predictions that failed.</p></div></div>
      </div>
    </section>

    <section id="versions" aria-labelledby="h-ver">
      <h2 id="h-ver">Versions and what changed</h2>
      <p class="measure">Five versions are published, newest first. Each keeps its own address and stays available, so you can open any of them, link to it, or set two side by side.</p>
      <div class="versions">

        <article class="ver latest" id="v3.1">
          <div class="vmark">v3.1</div>
          <div class="vbody">
            <div class="vhead"><h3>Maxwell to QED, corrected</h3><span class="pill">latest</span></div>
            <ul class="facts"><li>Network identical to v3.0</li><li><b>__PC31__</b> paragraphs and <b>__NC31__</b> node descriptions corrected</li></ul>
            <h4>What changed</h4>
            <p>Only the text. While checking the note against its sources and against its own network for the paper, five statements turned out to be wrong, unsupported or inconsistent with the graph, and v3.1 corrects them:</p>
            <ul class="fixes">
              <li>Section 21 and the Lamb shift node: Lamb and Retherford's 1947 measurement gave about 1000 MHz. The 1058 MHz quoted in v3.0 is the value from later, more precise measurements.</li>
              <li>Section 10: Riemann's 1858 work on the propagation of electrical action was a paper, published in 1867, not a lecture.</li>
              <li>Section 2: Stephen Gray's 1729 line was packthread; v3.0 called it a damp thread.</li>
              <li>Section 4: v3.0 credited Gauss and Green with computing the work needed to assemble a charge distribution. The attribution could not be confirmed, so the sentence now states the result without it.</li>
              <li>Speed of light node: its description said two independent routes lead to it, but the network draws only one, the prediction from Maxwell's equations. The description now says so.</li>
            </ul>
            <h4>Why</h4>
            <p>Earlier versions stay exactly as published, so these corrections appear only here. v2.0 still contains the four Part I statements above.</p>
            <div class="vact"><a class="btn" href="v3.1/">Open v3.1</a><a href="compare.html?a=v3.0&amp;b=v3.1">Compare with v3.0</a></div>
          </div>
        </article>

        <article class="ver" id="v3.0">
          <div class="vmark">v3.0</div>
          <div class="vbody">
            <div class="vhead"><h3>Maxwell to QED</h3></div>
            <ul class="facts"><li><b>__S3__</b> sections, <b>__P3__</b> paragraphs</li><li><b>__N3__</b> nodes, __Q3__ of them quantum</li><li><b>__R3__</b> routes</li><li><b>__OR3__</b> nodes with alternatives</li></ul>
            <h4>What changed</h4>
            <p>Part II adds eight sections and __P3II__ paragraphs, from blackbody radiation to QED as a gauge theory: __NADD23__ new nodes (__QADD__ of them quantum) and __RADD23__ new routes. Part I is unchanged, so v3.0 extends v2.0 without altering it. The colours now mark the move from classical to quantum: quantum nodes carry a vermilion ring; __KQZ__ quantization routes are drawn as blue-to-vermilion gradients and __KCL__ classical-limit routes as vermilion-to-blue; __KF__ predictions that failed (the ultraviolet catastrophe, the collapsing classical atom, the classical photoelectric effect, and Dirac's values for the Lamb shift and the magnetic moment) are broken grey routes. Once Part II begins, the canvas splits at a line marked "Planck, 1900". New controls: Emphasize quantum, Follow and Whole network.</p>
            <h4>Why</h4>
            <p>To show the quantum transition as structure: which classical ingredients the quantum theory takes over, where it hands classical results back, and which predictions forced the change.</p>
            <div class="vact"><a class="btn" href="v3.0/">Open v3.0</a><a href="compare.html?a=v2.0&amp;b=v3.0">Compare with v2.0</a></div>
          </div>
        </article>

        <article class="ver" id="v2.0">
          <div class="vmark">v2.0</div>
          <div class="vbody">
            <div class="vhead"><h3>Historical reader</h3></div>
            <ul class="facts"><li><b>__S2__</b> sections, <b>__P2__</b> paragraphs</li><li><b>__N2__</b> nodes</li><li><b>__R2__</b> routes</li><li><b>__OR2__</b> nodes with alternatives</li></ul>
            <h4>What changed</h4>
            <p>The eight-stage concept note became a 15-section history, from amber and lodestone to the Aharonov–Bohm effect. Reading now drives the network: a node appears at the paragraph that first mentions it, and a route at the paragraph that describes it, or when its last node appears. Terms in the text link to their nodes, and a node's card lists every paragraph that discusses it. The content changed too: __NADD12__ nodes added (additivity and conservation of charge, resistance, Ohm's law), __RADD12__ routes added (force on a current element, resistance, local Ohm's law, Minkowski's field tensor, invariants by contraction), __RCH12__ routes rewired and __RELAB12__ nodes renamed to match the text. Logic stays on coloured edges, as in v1.1.</p>
            <h4>Why</h4>
            <p>To tie the growth of the network to the order of discovery rather than to the order of a textbook.</p>
            <div class="vact"><a class="btn" href="v2.0/">Open v2.0</a><a href="compare.html?a=v1.1&amp;b=v2.0">Compare with v1.1</a></div>
          </div>
        </article>

        <article class="ver" id="v1.1">
          <div class="vmark">v1.1</div>
          <div class="vbody">
            <div class="vhead"><h3>Coloured logic edges</h3></div>
            <ul class="facts"><li><b>__ST1__</b> stages</li><li><b>__N1__</b> nodes</li><li><b>__R1__</b> routes</li><li><b>__OR1__</b> nodes with alternatives</li></ul>
            <h4>What changed</h4>
            <p>Same note, stages, nodes and routes as v1.0; only the drawing of the logic changed. The __G1__ gate nodes are gone: inputs needed together are blue edges that meet at a dot, and alternatives are magenta arrows. Models turned from indigo to violet so they are not confused with blue edges, and edges no longer take the colour of the node they leave. At the last stage the canvas shows __N1__ nodes instead of __EL1__ elements, and __SEG1__ edge segments with __JD1__ junction dots instead of __E1__ edges. One behaviour differs: v1.0 shows an OR gate as soon as the first of its routes appears, while v1.1 marks a route as an alternative only once a second route into the same node is visible.</p>
            <h4>Why</h4>
            <p>In v1.0 the gates outnumbered the physics nodes (__G1__ to __N1__ at the last stage), which made the graph hard to read.</p>
            <div class="vact"><a class="btn" href="v1.1/">Open v1.1</a><a href="compare.html?a=v1.0&amp;b=v1.1">Compare with v1.0</a></div>
          </div>
        </article>

        <article class="ver" id="v1.0">
          <div class="vmark">v1.0</div>
          <div class="vbody">
            <div class="vhead"><h3>Gate-node network</h3></div>
            <ul class="facts"><li><b>__ST1__</b> stages</li><li><b>__N1__</b> nodes</li><li><b>__AG1__</b> AND gates, <b>__OG1__</b> OR gates</li><li><b>__E1__</b> edges</li></ul>
            <h4>What it is</h4>
            <p>The first version: an eight-stage concept note, from electrostatics to the covariant and geometric form, with __N1__ nodes (__TC1__). Logic is drawn as separate nodes, AND gates for inputs needed together and OR gates for alternatives, and every edge takes the colour of the node it leaves. Press Next stage to add the observables, models and states of the next part of the note.</p>
            <h4>Known issue, kept as published</h4>
            <p>v1.0 adds each link from an AND gate to an OR gate twice, once as the gate's output and once as the OR gate's input. The two copies overlap exactly, so the drawing looks right, but the edge counter reads __E1C__ at the last stage instead of __E1__.</p>
            <div class="vact"><a class="btn" href="v1.0/">Open v1.0</a></div>
          </div>
        </article>

      </div>
    </section>

    <section id="rules" aria-labelledby="h-rules">
      <h2 id="h-rules">The same history, one update rule at a time</h2>
      <p class="measure">A companion page replays the electromagnetism-to-QED part of <a href="https://tahmeedhossain.github.io/GEN_Physics/">GEN_Physics</a>, the project's complete network of physics, year by year. Every node and edge that changes in a year carries a tag naming the update rule that made it, one of 24 rules of method: record an observation, select a problem, abduce a model, construct or restructure a state space, predict, corroborate, refute, retire, reduce, cluster. Predictions stay dotted until they are observed, and a side panel lists each year's events by rule. Its graph is GEN_Physics's own selection (__URN__ nodes, __URE__ edges, __URV__ rule events), not the network of the reader above, whose routes carry no rule labels.</p>
      <div class="actions"><a class="btn" href="update-rules/">Open the rule replay</a></div>
    </section>

    <section aria-labelledby="h-switch">
      <h2 id="h-switch">Switching between versions</h2>
      <div class="how">
        <ul class="measure">
          <li>Every page has a <b>Version</b> button in its header. It lists all versions with a one-line summary of each; choose one to open it.</li>
          <li>Each version keeps its own address, so a link to one version always opens that version: <code>v1.0/</code>, <code>v1.1/</code>, <code>v2.0/</code>, <code>v3.0/</code> and <code>v3.1/</code>. The address <code>latest/</code> always opens the newest.</li>
          <li>Earlier versions show a notice at the top with a link to the newest one. You can hide it for the rest of your visit.</li>
          <li><a href="compare.html">Compare versions</a> sets any two versions side by side, for example v1.0 and v1.1 at the same stage, or v2.0 and v3.0 at the start of Part II.</li>
          <li>Each version's network is also published as data, so differences between versions can be checked item by item (see <a href="#files">paper, data and code</a>).</li>
        </ul>
        <div class="mock" aria-hidden="true">
          <span class="mbtn">Version <b>v1.1</b> earlier ▾</span>
          <div class="mlist">
            <div class="mi"><b>v3.1</b><span>Maxwell to QED, corrected</span></div>
            <div class="mi"><b>v3.0</b><span>Maxwell to QED</span></div>
            <div class="mi"><b>v2.0</b><span>Historical reader</span></div>
            <div class="mi cur"><b>v1.1</b><span>Coloured logic edges</span></div>
            <div class="mi"><b>v1.0</b><span>Gate-node network</span></div>
          </div>
        </div>
      </div>
    </section>

    <section aria-labelledby="h-why">
      <h2 id="h-why">Why build this</h2>
      <p class="measure">This repository belongs to the Great Epistemic Network project, which has three aims.</p>
      <div class="aims">
        <div><h3>Generate research ideas automatically</h3><p>Once a field is written as typed nodes and routes, its gaps can be listed by a program: nodes with a single route, nodes nothing derives, failed predictions, links nobody has drawn. For the settled physics in this release, that list checks the note rather than setting an agenda; the same method is applied to open questions in the releases on <a href="https://tahmeedhossain.github.io/GEN_GPT_Level/">quantum foundations</a> and <a href="https://tahmeedhossain.github.io/GEN_QRT_Level/">quantum resource theories</a>.</p></div>
        <div><h3>Make reviewing a field easy</h3><p>Every node and route has a stable identifier, a written description and the paragraph that introduces it, so a reviewer can point to the exact claim they question. Versions are kept, so every change can be traced.</p></div>
        <div><h3>See a field through its review</h3><p>The network is the review. Reading the history and watching the graph grow are one activity, and the graph at any paragraph shows what was known at that point in the story.</p></div>
      </div>
    </section>

    <section id="files" aria-labelledby="h-files">
      <h2 id="h-files">Paper, data and code</h2>
      <table class="files">
        <tr><td><a href="paper/main.pdf">Paper (PDF)</a></td><td>Describes the network schema, the rule that ties the network to the text, the four versions, the classical-to-quantum classification and the statistics quoted on this page. The LaTeX source is in <a href="__REPO__/tree/main/paper">paper/</a>.</td></tr>
        <tr><td><a href="data/v3.1_maxwell_to_qed_network.json">v3.1 data</a></td><td>__N3__ nodes, __R3__ routes, __P3__ paragraphs with the nodes each one mentions, and every description shown in the reader. The <a href="data/v3.0_maxwell_to_qed_network.json">v3.0 data</a> differ only in the corrected text.</td></tr>
        <tr><td><a href="data/v2.0_history_network.json">v2.0 data</a></td><td>__N2__ nodes, __R2__ routes, __P2__ paragraphs.</td></tr>
        <tr><td><a href="data/v1_concept_network.json">v1.0 and v1.1 data</a></td><td>__N1__ nodes, __G1__ gates (v1.0) and the same logic as __R1__ routes (v1.1), indexed by stage.</td></tr>
        <tr><td><a href="data/statistics.json">Statistics</a></td><td>Growth curves, route kinds, failed predictions, and the differences between versions.</td></tr>
        <tr><td><a href="versions.json">versions.json</a></td><td>The list of versions, their addresses and their data files.</td></tr>
        <tr><td><a href="update-rules/">update-rules/</a></td><td>The rule replay and its <a href="update-rules/data.json">data</a>: a copy of GEN_Physics <code>out/stories/em_qed/</code>, built there by <code>src/export_story_em_qed.py</code> from the network's own data.</td></tr>
        <tr><td><a href="__REPO__/tree/main/scripts">scripts/</a></td><td>Extract the data from the pages, compute the statistics, draw the figures and rebuild this page.</td></tr>
      </table>
    </section>
  </div>
</main>

<footer>
  <div class="wrap">
    <p>Text, data and figures: CC BY 4.0. Code: MIT. Cite with the metadata in <a href="__REPO__/blob/main/CITATION.cff">CITATION.cff</a>.</p>
    <p>Prepared with AI assistance (Claude, Anthropic); the author is responsible for the content. Source on <a href="__REPO__">GitHub</a>.</p>
  </div>
</footer>

<script>
const STRIP = __STRIP__;
(function(){
  const svg = document.getElementById("strip"), NS = "http://www.w3.org/2000/svg";
  const W = 1040, L = 108, R = 12, laneH = 78, top = 38;
  const lanes = [["O","Observables","--obs"],["M","Models","--model"],["S","States","--state"]];
  const x = p => L + (p + 0.5) * (W - L - R) / STRIP.P;
  const mk = (tag, a, parent) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); (parent||svg).appendChild(e); return e; };
  const xs = x(STRIP.split) - (W - L - R) / STRIP.P / 2;
  mk("rect", {class:"qband", x:xs, y:top-8, width:W-R-xs, height:laneH*3+8});
  mk("text", {class:"part", x:L, y:18}).textContent = "Part I: the classical theory";
  mk("text", {class:"part", x:xs + 8, y:18}).textContent = "Part II: toward quantum electrodynamics";
  lanes.forEach(([t,name,v],i) => {
    const y0 = top + laneH*(i+1) - 12;
    mk("line", {class:"base", x1:L, x2:W-R, y1:y0+6, y2:y0+6});
    const lt = mk("text", {class:"lane", x:0, y:y0}); lt.textContent = name; lt.style.fill = `var(${v})`;
  });
  const axisY = top + laneH*3 + 4;
  STRIP.sections.forEach(s => {
    const sx = x(s.p) - (W - L - R) / STRIP.P / 2;
    mk("line", {class:"tick", x1:sx, x2:sx, y1:axisY, y2:axisY+7});
    const nxt = STRIP.sections.find(t => t.i === s.i + 1);
    const ex = nxt ? x(nxt.p) - (W - L - R) / STRIP.P / 2 : W - R;
    mk("text", {class:"secno", x:(sx+ex)/2, y:axisY+20}).textContent = s.i;
  });
  mk("line", {class:"planck", x1:xs, x2:xs, y1:top-14, y2:axisY+8});
  mk("text", {class:"planck-l", x:xs + 8, y:top + 6}).textContent = "Planck, 1900";
  const stack = {};
  const tip = document.getElementById("tip");
  const secName = Object.fromEntries(STRIP.sections.map(s => [s.i, s]));
  const typeName = {O:"Observable", M:"Model", S:"State"};
  STRIP.dots.slice().sort((a,b) => a.p - b.p).forEach((d, n) => {
    const li = lanes.findIndex(l => l[0] === d.t), v = lanes[li][2];
    const key = d.t + d.p; const k = stack[key] = (stack[key] || 0) + 1;
    const cy = top + laneH*(li+1) - 12 - (k-1)*10;
    const g = mk("g", {class:"dot"});
    g.style.animationDelay = (n * 11) + "ms";
    if (d.q) mk("circle", {cx:x(d.p), cy, r:5.6, fill:"none", stroke:"var(--qnode)", "stroke-width":1.6}, g);
    mk("circle", {class:"d", cx:x(d.p), cy, r:3.6, fill:`var(${v})`}, g);
    g.addEventListener("mouseenter", e => {
      const s = secName[d.s];
      tip.innerHTML = `<b>${d.l}</b><br>${typeName[d.t]}${d.q ? ", quantum" : ""}. First appears in section ${d.s}, ${s.n} (${s.y}).`;
      tip.style.opacity = 1;
    });
    g.addEventListener("mousemove", e => { tip.style.left = Math.min(e.clientX + 14, innerWidth - 270) + "px"; tip.style.top = (e.clientY + 14) + "px"; });
    g.addEventListener("mouseleave", () => { tip.style.opacity = 0; });
  });
})();
document.getElementById("theme").onclick = () => {
  const r = document.documentElement;
  const dark = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  r.dataset.theme = dark ? "light" : "dark";
};
</script>
<script src="assets/versions.js"></script>
</body>
</html>
"""

rep = {
    "__REPO__": REPO,
    "__STRIP__": strip,
    "__PC31__": len(d31["paragraphs_changed"]), "__NC31__": len(d31["node_descriptions_changed"]),
    "__N3__": v3["nodes"], "__Q3__": v3["node_era"]["quantum"], "__S3__": v3["sections"], "__P3__": v3["paragraphs"],
    "__R3__": v3["routes"], "__OR3__": v3["or_nodes_final"], "__P3II__": v3["paragraphs"] - part2_first,
    "__NADD23__": len(S["diff_v2_to_v3"]["nodes_added"]), "__RADD23__": len(S["diff_v2_to_v3"]["routes_added"]),
    "__QADD__": v3["node_era"]["quantum"],
    "__KQZ__": k3["quantization"], "__KCL__": k3["classical_limit"], "__KF__": k3["failed"],
    "__S2__": v2["sections"], "__P2__": v2["paragraphs"], "__N2__": v2["nodes"], "__R2__": v2["routes"], "__OR2__": v2["or_nodes_final"],
    "__NADD12__": len(d12["nodes_added"]), "__RADD12__": len(d12["routes_added"]),
    "__RCH12__": len(d12["routes_with_changed_inputs_or_target"]), "__RELAB12__": relabels,
    "__ST1__": v1["stages"], "__N1__": v1["nodes"], "__R1__": v1["routes"], "__OR1__": last1["edge_encoding"]["or_targets"],
    "__G1__": v1["gates"], "__AG1__": v1["and_gates"], "__OG1__": v1["or_gates"], "__E1__": last1["gate_encoding"]["edges_distinct"], "__E1C__": last1["gate_encoding"]["edges_counter_on_page"],
    "__EL1__": last1["gate_encoding"]["drawn_elements"], "__SEG1__": last1["edge_encoding"]["edge_segments"],
    "__JD1__": last1["edge_encoding"]["junction_dots"], "__TC1__": tc(v1["node_types"]),
    "__URN__": ur["node"], "__URE__": ur["edge"], "__URV__": ur["event"],
}
html = PAGE
for k in sorted(rep, key=len, reverse=True):
    html = html.replace(k, str(rep[k]))
assert "__" not in html.replace("__proto__", ""), [l for l in html.splitlines() if "__" in l][:5]
(ROOT / "index.html").write_text(html)
print("index.html written;", len(html), "bytes")

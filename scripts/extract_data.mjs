// Extract the network data embedded in each version's page and write it to data/*.json.
// Usage: node scripts/extract_data.mjs        (run from the repository root)
//
// The pages keep their content (STAGES, NODES, GATES) in plain JavaScript literals at the top of
// the page script. This script evaluates only that content block in an isolated context and then
// recomputes every derived quantity the pages compute at run time (appearance step of each node
// and route, route kind, OR multiplicity), so the JSON is an exact, inspectable copy of what the
// pages display.
import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const TYPE = { O: "observable", M: "model", S: "state" };

function contentBlock(html, endMarker) {
  const start = html.indexOf("const STAGES = [");
  const end = html.indexOf(endMarker);
  if (start < 0 || end < 0 || end <= start) throw new Error("content block not found");
  return html.slice(start, end);
}
function evalContent(code) {
  const ctx = {};
  vm.createContext(ctx);
  vm.runInContext(code + "\n;globalThis.__out = {STAGES, NODES, GATES};", ctx);
  return JSON.parse(JSON.stringify(ctx.__out));
}
const plain = s => s.replace(/<<\w+>>/g, "").replace(/\[\[(\w+)(?:\|([^\]]+))?\]\]/g, (m, id, t) => t || id);

/* ---------- v1.0 / v1.1: stage-indexed concept note (same content, two encodings) ---------- */
function extractV1() {
  const html = fs.readFileSync(path.join(ROOT, "v1.1/index.html"), "utf8");
  const { STAGES, NODES, GATES } = evalContent(contentBlock(html, "/* ===================== MODEL"));
  const byId = Object.fromEntries([...NODES, ...GATES].map(x => [x.id, x]));
  const memo = {};
  const stageOf = id => {
    if (memo[id] != null) return memo[id];
    const x = byId[id];
    let s;
    if (!x.L) s = x.s;
    else if (x.L === "AND") {
      s = Math.max(...x.in.map(i => stageOf(i[0])));
      if (!byId[x.out].L) s = Math.max(s, byId[x.out].s);
    } else {
      s = Math.min(...x.in.map(stageOf));
      if (!byId[x.out].L) s = Math.max(s, byId[x.out].s);
    }
    return (memo[id] = s);
  };
  const gates = GATES.map(g => ({
    id: g.id, logic: g.L, output: g.out, title: g.title, formula: g.d || null,
    inputs: g.L === "AND" ? g.in.map(([n, role]) => ({ node: n, role })) : g.in.map(gid => ({ gate: gid })),
    stage: stageOf(g.id)
  }));
  // coloured-edge encoding: every AND gate is one route; an OR gate is implicit in route multiplicity
  const routes = GATES.filter(g => g.L === "AND").map(g => {
    let target = g.out, viaOr = null;
    if (byId[target].L) { viaOr = target; target = byId[target].out; }
    return {
      id: g.id, target, via_or_gate: viaOr, title: g.title, formula: g.d || null,
      inputs: g.in.map(([n, role]) => ({ node: n, role })),
      logic: g.in.length > 1 ? "AND" : "single",
      stage: Math.max(byId[target].s, ...g.in.map(([n]) => byId[n].s))
    };
  });
  return {
    schema: "gen-epistemic-network/1",
    version: ["v1.0", "v1.1"],
    title: "Classical electromagnetism as a growing network (concept note)",
    time_axis: "stage",
    sections: STAGES.map((s, i) => ({ index: i + 1, title: s.title, paragraphs: s.note, equations: s.eqs })),
    nodes: NODES.map(n => ({
      id: n.id, type: TYPE[n.t], era: "classical", symbol: n.sym.replace("_", ""), label: n.label,
      derived: !!n.derived, description: n.d, math_structure: n.math || null, properties: n.props || null, stage: n.s
    })),
    gates, routes
  };
}

/* ---------- v2.0 / v3.0: paragraph-indexed historical note ---------- */
function extractHistory(file, versionId, title) {
  const html = fs.readFileSync(path.join(ROOT, file), "utf8");
  const { STAGES, NODES, GATES } = evalContent(contentBlock(html, "/* ===================== DERIVED STRUCTURE"));
  const byId = Object.fromEntries(NODES.map(n => [n.id, n]));
  const paras = [];
  STAGES.forEach((st, si) => st.paras.forEach(raw => {
    const refs = [...raw.matchAll(/\[\[(\w+)/g)].map(m => m[1]);
    const marks = [...raw.matchAll(/<<(\w+)>>/g)].map(m => m[1]);
    paras.push({ index: paras.length, section: si + 1, text: plain(raw), nodes_mentioned: [...new Set(refs)], routes_marked: marks });
  }));
  const mentions = {};
  paras.forEach(p => p.nodes_mentioned.forEach(id => (mentions[id] ||= []).push(p.index)));
  const markAt = {};
  paras.forEach(p => p.routes_marked.forEach(g => { if (markAt[g] == null) markAt[g] = p.index; }));
  NODES.forEach(n => { n.step = mentions[n.id] ? mentions[n.id][0] : paras.length - 1; n.sec = paras[n.step].section; });
  const quantum = id => !!byId[id].q;
  const routes = GATES.map(g => {
    const step = Math.max(byId[g.out].step, ...g.in.map(([n]) => byId[n].step), markAt[g.id] ?? -1);
    const anyC = g.in.some(([n]) => !quantum(n)), anyQ = g.in.some(([n]) => quantum(n));
    const kind = g.fail ? "failed" : quantum(g.out) ? (anyC ? "quantization" : "quantum") : (anyQ ? "classical_limit" : "classical");
    return {
      id: g.id, target: g.out, title: g.title, formula: g.d || null,
      inputs: g.in.map(([n, role]) => ({ node: n, role })),
      logic: g.in.length > 1 ? "AND" : "single", failed: !!g.fail, kind,
      text_marker_paragraph: markAt[g.id] ?? null, appears_at_paragraph: step, section: paras[step].section
    };
  });
  return {
    schema: "gen-epistemic-network/1",
    version: versionId, title, time_axis: "paragraph",
    sections: STAGES.map((s, i) => ({
      index: i + 1, part: s.part || null, years: s.years, short: s.short, title: s.title,
      first_paragraph: paras.findIndex(p => p.section === i + 1), equations: s.eqs
    })),
    paragraphs: paras,
    nodes: NODES.map(n => ({
      id: n.id, type: TYPE[n.t], era: n.q ? "quantum" : "classical", symbol: n.sym.replace("_", ""), label: n.label,
      derived: !!n.derived, description: n.d, math_structure: n.math || null, properties: n.props || null,
      first_paragraph: n.step, section: n.sec, mentioned_in: mentions[n.id] || []
    })),
    routes
  };
}

const out = {
  "data/v1_concept_network.json": extractV1(),
  "data/v2.0_history_network.json": extractHistory("v2.0/index.html", "v2.0", "Classical electromagnetism: a history in a growing network"),
  "data/v3.0_maxwell_to_qed_network.json": extractHistory("v3.0/index.html", "v3.0", "From Maxwell to QED: a history in a growing network"),
  "data/v3.1_maxwell_to_qed_network.json": extractHistory("v3.1/index.html", "v3.1", "From Maxwell to QED: a history in a growing network")
};
for (const [f, d] of Object.entries(out)) {
  fs.writeFileSync(path.join(ROOT, f), JSON.stringify(d, null, 1) + "\n");
  console.log(f, "nodes", d.nodes.length, "routes", d.routes.length, d.gates ? "gates " + d.gates.length : "", "sections", d.sections.length, d.paragraphs ? "paragraphs " + d.paragraphs.length : "");
}

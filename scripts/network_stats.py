#!/usr/bin/env python3
"""Compute the statistics quoted in the paper and on the landing page.

Usage: python3 scripts/network_stats.py      (run from the repository root, after extract_data.mjs)
Writes data/statistics.json and prints a readable summary.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
v1 = json.loads((D / "v1_concept_network.json").read_text())
v2 = json.loads((D / "v2.0_history_network.json").read_text())
v30 = json.loads((D / "v3.0_maxwell_to_qed_network.json").read_text())
v3 = json.loads((D / "v3.1_maxwell_to_qed_network.json").read_text())   # latest; same structure as v3.0


def type_counts(nodes):
    c = Counter(n["type"] for n in nodes)
    return {"observable": c["observable"], "model": c["model"], "state": c["state"]}


# ---------------------------------------------------------------- v1: two encodings, stage by stage
def v1_encodings(d):
    nodes = {n["id"]: n for n in d["nodes"]}
    gates = {g["id"]: g for g in d["gates"]}
    stage_of = {**{k: v["stage"] for k, v in nodes.items()}, **{k: v["stage"] for k, v in gates.items()}}
    # gate-node encoding (v1.0): links exactly as the page builds them
    links = []
    for g in d["gates"]:
        if g["logic"] == "AND":
            links += [(i["node"], g["id"]) for i in g["inputs"]]
        else:
            links += [(i["gate"], g["id"]) for i in g["inputs"]]
        links.append((g["id"], g["output"]))
    rows = []
    n_stages = len(d["sections"])
    for s in range(1, n_stages + 1):
        vis_nodes = [k for k, v in nodes.items() if v["stage"] <= s]
        vis_gates = [k for k, v in gates.items() if v["stage"] <= s]
        vis_links = [l for l in links if max(stage_of[l[0]], stage_of[l[1]]) <= s]
        # The v1.0 page adds each AND->OR link twice (as the AND gate's output and as the OR gate's
        # input), so its on-screen counter counts those links twice; keep both numbers.
        distinct = set(vis_links)
        or_gates_single = [k for k in vis_gates if gates[k]["logic"] == "OR"
                           and sum(1 for i in gates[k]["inputs"] if gates[i["gate"]]["stage"] <= s) == 1]
        # coloured-edge encoding (v1.1)
        routes = [r for r in d["routes"] if r["stage"] <= s]
        per_target = Counter(r["target"] for r in routes)
        segments = sum(len(r["inputs"]) + (1 if len(r["inputs"]) > 1 else 0) for r in routes)
        rows.append({
            "stage": s,
            "nodes": len(vis_nodes),
            "gate_encoding": {"gates": len(vis_gates), "and_gates": sum(1 for k in vis_gates if gates[k]["logic"] == "AND"),
                              "or_gates": sum(1 for k in vis_gates if gates[k]["logic"] == "OR"),
                              "or_gates_with_one_visible_route": len(or_gates_single),
                              "edges_counter_on_page": len(vis_links), "edges_distinct": len(distinct),
                              "drawn_elements": len(vis_nodes) + len(vis_gates)},
            "edge_encoding": {"routes": len(routes), "or_targets": sum(1 for v in per_target.values() if v > 1),
                              "edge_segments": segments, "junction_dots": sum(1 for r in routes if len(r["inputs"]) > 1),
                              "drawn_elements": len(vis_nodes)},
        })
    return rows


# ---------------------------------------------------------------- v2 / v3: paragraph-indexed
def history_stats(d):
    nodes = {n["id"]: n for n in d["nodes"]}
    routes = d["routes"]
    P = len(d["paragraphs"])
    out = {"sections": len(d["sections"]), "paragraphs": P, "nodes": len(nodes), "routes": len(routes),
           "node_types": type_counts(d["nodes"])}
    out["node_era"] = dict(Counter(n["era"] for n in d["nodes"]))
    out["node_types_by_era"] = {e: type_counts([n for n in d["nodes"] if n["era"] == e]) for e in out["node_era"]}
    out["route_kinds"] = dict(Counter(r["kind"] for r in routes))
    out["route_logic"] = dict(Counter(r["logic"] for r in routes))
    out["inputs_per_route"] = dict(sorted(Counter(len(r["inputs"]) for r in routes).items()))
    out["mean_inputs_per_route"] = round(sum(len(r["inputs"]) for r in routes) / len(routes), 3)
    out["derived_observables"] = sum(1 for n in d["nodes"] if n["type"] == "observable" and n["derived"])

    working = defaultdict(list)
    failed = defaultdict(list)
    for r in routes:
        (failed if r["failed"] else working)[r["target"]].append(r)
    out["or_nodes_final"] = sum(1 for v in working.values() if len(v) > 1)
    out["single_route_nodes_final"] = sum(1 for v in working.values() if len(v) == 1)
    # how the three node types combine in working routes (the schema's premise: models act on states to give observables)
    W = [r for r in routes if not r["failed"]]
    tset = lambda r: {nodes[i["node"]]["type"] for i in r["inputs"]}
    out["working_routes"] = len(W)
    out["working_route_targets"] = type_counts([nodes[r["target"]] for r in W])
    out["working_routes_with_model_and_state"] = sum(1 for r in W if {"model", "state"} <= tset(r))
    out["working_routes_with_model"] = sum(1 for r in W if "model" in tset(r))
    out["routes_into_observables_with_model_and_state"] = sum(1 for r in W if nodes[r["target"]]["type"] == "observable" and {"model", "state"} <= tset(r))
    out["max_working_routes"] = max(len(v) for v in working.values())
    out["most_derivable"] = sorted(
        [{"id": k, "label": nodes[k]["label"], "working_routes": len(v), "route_ids": [r["id"] for r in v]}
         for k, v in working.items() if len(v) > 2], key=lambda x: (-x["working_routes"], x["label"]))
    produced = set(working) | set(failed)
    prim = [n for n in d["nodes"] if n["id"] not in working]
    out["primitive_nodes_final"] = {"count": len(prim), "by_type": type_counts(prim),
                                    "ids": [n["id"] for n in prim]}
    # forward chaining from the primitive nodes over working routes (Horn-clause closure)
    reach, grew = {n["id"] for n in prim}, True
    while grew:
        grew = False
        for r in routes:
            if not r["failed"] and r["target"] not in reach and all(i["node"] in reach for i in r["inputs"]):
                reach.add(r["target"]); grew = True
    out["closure_from_primitives"] = {"reached": len(reach), "unreached": sorted(set(nodes) - reach)}
    used = Counter(i["node"] for r in routes if not r["failed"] for i in r["inputs"])
    out["hubs"] = [{"id": k, "label": nodes[k]["label"], "type": nodes[k]["type"], "era": nodes[k]["era"],
                    "used_in_routes": v} for k, v in used.most_common(12)]
    out["unused_nodes"] = sorted(k for k in nodes if used[k] == 0)
    out["unused_nodes_by_type"] = type_counts([nodes[k] for k in out["unused_nodes"]])
    out["hub_types_top5"] = [h["type"] for h in out["hubs"][:5]]

    # failures and their resolution
    fails = []
    for r in routes:
        if not r["failed"]:
            continue
        t = r["target"]
        later = [w for w in working[t] if w["appears_at_paragraph"] >= r["appears_at_paragraph"]]
        earlier = [w for w in working[t] if w["appears_at_paragraph"] < r["appears_at_paragraph"]]
        first = min(later, key=lambda w: w["appears_at_paragraph"]) if later else None
        fails.append({"failed_route": r["id"], "title": r["title"], "target": t, "target_label": nodes[t]["label"],
                      "failed_at_paragraph": r["appears_at_paragraph"], "failed_in_section": r["section"],
                      "working_route_before": [w["id"] for w in earlier],
                      "first_working_route_after": first["id"] if first else None,
                      "resolved_at_paragraph": first["appears_at_paragraph"] if first else None,
                      "resolved_in_section": first["section"] if first else None,
                      "latency_paragraphs": (first["appears_at_paragraph"] - r["appears_at_paragraph"]) if first else None})
    out["failed_routes"] = fails

    def listing(kind):
        return [{"id": r["id"], "title": r["title"], "target": r["target"], "target_label": nodes[r["target"]]["label"],
                 "classical_inputs": [i["node"] for i in r["inputs"] if nodes[i["node"]]["era"] == "classical"],
                 "quantum_inputs": [i["node"] for i in r["inputs"] if nodes[i["node"]]["era"] == "quantum"],
                 "section": r["section"]} for r in routes if r["kind"] == kind]
    out["quantization_routes"] = listing("quantization")
    out["classical_limit_routes"] = listing("classical_limit")
    # which classical nodes feed the quantum side, by type
    feeders = Counter()
    for r in routes:
        if r["kind"] == "quantization":
            for i in r["inputs"]:
                if nodes[i["node"]]["era"] == "classical":
                    feeders[i["node"]] += 1
    out["classical_feeders_of_quantization"] = {
        "distinct_nodes": len(feeders),
        "by_type": type_counts([nodes[k] for k in feeders]),
        "ranked": [{"id": k, "label": nodes[k]["label"], "type": nodes[k]["type"], "routes": v} for k, v in feeders.most_common()]}
    out["classical_limit_targets"] = sorted({r["target"] for r in routes if r["kind"] == "classical_limit"})

    # marker lag: a route appears later than the paragraph that describes it
    out["marker_lag"] = [{"id": r["id"], "marker": r["text_marker_paragraph"], "appears": r["appears_at_paragraph"]}
                         for r in routes if r["text_marker_paragraph"] is not None and r["appears_at_paragraph"] > r["text_marker_paragraph"]]
    out["routes_with_text_marker"] = sum(1 for r in routes if r["text_marker_paragraph"] is not None)

    # look-back: how many sections back the oldest input of a route was introduced
    back = []
    for r in routes:
        oldest = min(nodes[i["node"]]["section"] for i in r["inputs"])
        back.append(r["section"] - oldest)
    out["lookback_sections"] = {"mean": round(sum(back) / len(back), 2), "max": max(back),
                                "share_reaching_back_5_or_more": round(sum(1 for b in back if b >= 5) / len(back), 3)}

    # per-section introduction table
    sec_rows = []
    for s in d["sections"]:
        i = s["index"]
        sec_rows.append({"section": i, "short": s["short"], "years": s["years"],
                         "new_nodes": sum(1 for n in d["nodes"] if n["section"] == i),
                         "new_quantum_nodes": sum(1 for n in d["nodes"] if n["section"] == i and n["era"] == "quantum"),
                         "new_routes": sum(1 for r in routes if r["section"] == i),
                         "new_routes_into_earlier_nodes": sum(1 for r in routes if r["section"] == i and nodes[r["target"]]["section"] < i)})
    out["per_section"] = sec_rows

    # growth curves over reading position
    curve = []
    for k in range(P):
        vis = [n for n in d["nodes"] if n["first_paragraph"] <= k]
        rv = [r for r in routes if r["appears_at_paragraph"] <= k]
        wk = Counter(r["target"] for r in rv if not r["failed"])
        curve.append({"paragraph": k, "section": d["paragraphs"][k]["section"],
                      "nodes": len(vis), **{f"nodes_{t}": c for t, c in type_counts(vis).items()},
                      "nodes_quantum": sum(1 for n in vis if n["era"] == "quantum"),
                      "routes": len(rv), **{f"routes_{kk}": c for kk, c in Counter(r["kind"] for r in rv).items()},
                      "or_nodes": sum(1 for v in wk.values() if v > 1)})
    out["growth"] = curve
    return out


def text_diff(a, b):
    """Changes that leave the structure alone: paragraph text and node/route descriptions."""
    struct = lambda d: ([(n["id"], n["type"], n["era"], n["first_paragraph"]) for n in d["nodes"]],
                        [(r["id"], r["target"], tuple(i["node"] for i in r["inputs"]), r["kind"], r["appears_at_paragraph"]) for r in d["routes"]])
    assert struct(a) == struct(b), "v3.0 and v3.1 must have the same network structure"
    paras = [{"paragraph": x["index"], "section": x["section"]} for x, y in zip(a["paragraphs"], b["paragraphs"]) if x["text"] != y["text"]]
    nodes = [n["id"] for n, m in zip(a["nodes"], b["nodes"]) if n["description"] != m["description"]]
    routes = [r["id"] for r, t in zip(a["routes"], b["routes"]) if r["formula"] != t["formula"] or [i["role"] for i in r["inputs"]] != [i["role"] for i in t["inputs"]]]
    return {"structure_identical": True, "paragraphs_changed": paras, "node_descriptions_changed": nodes, "routes_changed": routes}


def diff(a, b):
    an, bn = {n["id"]: n for n in a["nodes"]}, {n["id"]: n for n in b["nodes"]}
    ar, br = {r["id"]: r for r in a["routes"]}, {r["id"]: r for r in b["routes"]}
    changed_inputs = sorted(k for k in set(ar) & set(br)
                            if sorted(i["node"] for i in ar[k]["inputs"]) != sorted(i["node"] for i in br[k]["inputs"])
                            or ar[k]["target"] != br[k]["target"])
    relabelled = sorted(k for k in set(an) & set(bn) if an[k]["label"] != bn[k]["label"])
    return {"nodes_added": sorted(set(bn) - set(an)), "nodes_removed": sorted(set(an) - set(bn)),
            "nodes_relabelled": [{"id": k, "from": an[k]["label"], "to": bn[k]["label"]} for k in relabelled],
            "routes_added": sorted(set(br) - set(ar)), "routes_removed": sorted(set(ar) - set(br)),
            "routes_with_changed_inputs_or_target": changed_inputs}


stats = {
    "v1": {"nodes": len(v1["nodes"]), "node_types": type_counts(v1["nodes"]), "routes": len(v1["routes"]),
           "gates": len(v1["gates"]), "and_gates": sum(1 for g in v1["gates"] if g["logic"] == "AND"),
           "or_gates": sum(1 for g in v1["gates"] if g["logic"] == "OR"), "stages": len(v1["sections"]),
           "by_stage": v1_encodings(v1)},
    "v2": history_stats(v2),
    "v3": history_stats(v3),
    "diff_v1_to_v2": diff(v1, v2),
    "diff_v2_to_v3": diff(v2, v30),
    "diff_v3.0_to_v3.1": text_diff(v30, v3),
}
(D / "statistics.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n")

# ---------------------------------------------------------------- readable summary
s1 = stats["v1"]
print("v1:", s1["nodes"], s1["node_types"], "routes", s1["routes"], "gates", s1["gates"], s1["and_gates"], s1["or_gates"])
for row in s1["by_stage"]:
    print("  stage", row["stage"], "nodes", row["nodes"], "| gates", row["gate_encoding"], "| edges-enc", row["edge_encoding"])
for v in ("v2", "v3"):
    s = stats[v]
    print(f"\n{v}: sections {s['sections']} paragraphs {s['paragraphs']} nodes {s['nodes']} {s['node_types']} era {s['node_era']}")
    print("  types by era", s["node_types_by_era"])
    print("  routes", s["routes"], s["route_kinds"], s["route_logic"], "inputs/route", s["inputs_per_route"], "mean", s["mean_inputs_per_route"])
    print("  derived observables", s["derived_observables"], "| OR nodes", s["or_nodes_final"], "max working routes", s["max_working_routes"])
    print("  most derivable", [(x["label"], x["working_routes"]) for x in s["most_derivable"]])
    print("  primitives", s["primitive_nodes_final"]["count"], s["primitive_nodes_final"]["by_type"])
    print("  hubs", [(x["label"], x["used_in_routes"]) for x in s["hubs"]])
    print("  unused", s["unused_nodes"])
    print("  marker lag", s["marker_lag"], "routes with marker", s["routes_with_text_marker"])
    print("  lookback", s["lookback_sections"])
    for f in s["failed_routes"]:
        print("  FAIL", f)
    print("  quantization", [(x["id"], x["classical_inputs"], "->", x["target"]) for x in s["quantization_routes"]])
    print("  classical-limit", [(x["id"], x["quantum_inputs"], "->", x["target"]) for x in s["classical_limit_routes"]])
    print("  feeders", s["classical_feeders_of_quantization"]["distinct_nodes"], s["classical_feeders_of_quantization"]["by_type"])
    print("  feeders ranked", [(x["label"], x["routes"]) for x in s["classical_feeders_of_quantization"]["ranked"]])
    for r in s["per_section"]:
        print("   ", r)
print("\ndiff v1->v2", json.dumps(stats["diff_v1_to_v2"], ensure_ascii=False))
print("diff v2->v3 (counts)", {k: len(v) for k, v in stats["diff_v2_to_v3"].items()})
print("diff v3.0->v3.1", stats["diff_v3.0_to_v3.1"])
print("diff v2->v3 relabelled/changed", stats["diff_v2_to_v3"]["nodes_relabelled"], stats["diff_v2_to_v3"]["routes_with_changed_inputs_or_target"], stats["diff_v2_to_v3"]["nodes_removed"], stats["diff_v2_to_v3"]["routes_removed"])

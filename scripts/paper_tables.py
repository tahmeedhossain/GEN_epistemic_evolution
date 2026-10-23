#!/usr/bin/env python3
"""Write the numbers and tables used in the paper from data/statistics.json.

Usage: python3 scripts/paper_tables.py      (after network_stats.py)
Outputs paper/numbers.tex (one macro per quoted number) and paper/tab_*.tex, so the paper cannot
quote a number the data do not contain.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "data/statistics.json").read_text())
V3 = json.loads((ROOT / "data/v3.1_maxwell_to_qed_network.json").read_text())
N = {n["id"]: n for n in V3["nodes"]}
R = {r["id"]: r for r in V3["routes"]}
s1, s2, s3 = S["v1"], S["v2"], S["v3"]
last, four = s1["by_stage"][-1], s1["by_stage"][3]

TEX = {"–": "--", "—": "---", "ö": '\\"o', "ü": '\\"u', "ä": '\\"a', "Ø": "\\O{}", "è": "\\`e", "é": "\\'e",
       "ε₀": "$\\varepsilon_0$", "μ₀": "$\\mu_0$", "’": "'", "ħ": "$\\hbar$", "&": "\\&", "%": "\\%"}


def tex(s):
    for a in sorted(TEX, key=len, reverse=True):
        s = s.replace(a, TEX[a])
    bad = [c for c in s if ord(c) > 127]
    if bad:
        raise ValueError(f"no LaTeX mapping for {bad!r} in {s!r}")
    return s


part2 = next(s["first_paragraph"] for s in V3["sections"] if s["part"])
fq = s3["classical_feeders_of_quantization"]
macros = {
    # v3.1 (structure identical to v3.0)
    "vThreeSections": s3["sections"], "vThreeParagraphs": s3["paragraphs"], "vThreePartTwoParas": s3["paragraphs"] - part2,
    "vThreeNodes": s3["nodes"], "vThreeObs": s3["node_types"]["observable"], "vThreeModels": s3["node_types"]["model"],
    "vThreeStates": s3["node_types"]["state"], "vThreeQuantum": s3["node_era"]["quantum"], "vThreeClassicalNodes": s3["node_era"]["classical"],
    "vThreeQObs": s3["node_types_by_era"]["quantum"]["observable"], "vThreeQModels": s3["node_types_by_era"]["quantum"]["model"],
    "vThreeQStates": s3["node_types_by_era"]["quantum"]["state"], "vThreeDerivedObs": s3["derived_observables"],
    "vThreeRoutes": s3["routes"], "vThreeRClassical": s3["route_kinds"]["classical"], "vThreeRQuantum": s3["route_kinds"]["quantum"],
    "vThreeRQuantization": s3["route_kinds"]["quantization"], "vThreeRLimit": s3["route_kinds"]["classical_limit"],
    "vThreeRFailed": s3["route_kinds"]["failed"], "vThreeAND": s3["route_logic"]["AND"], "vThreeSingle": s3["route_logic"]["single"],
    "vThreeMeanInputs": f'{s3["mean_inputs_per_route"]:.2f}', "vThreeOR": s3["or_nodes_final"], "vThreeSingleRoute": s3["single_route_nodes_final"],
    "vThreePrimitives": s3["primitive_nodes_final"]["count"], "vThreePrimModels": s3["primitive_nodes_final"]["by_type"]["model"],
    "vThreeMarked": s3["routes_with_text_marker"], "vThreeLag": len(s3["marker_lag"]),
    "vThreeLookMean": f'{s3["lookback_sections"]["mean"]:.1f}', "vThreeLookMax": s3["lookback_sections"]["max"],
    "vThreeLookShare": f'{100 * s3["lookback_sections"]["share_reaching_back_5_or_more"]:.0f}',
    "vThreeUnused": len(s3["unused_nodes"]), "vThreeUnusedObs": s3["unused_nodes_by_type"]["observable"],
    "vThreeFeeders": fq["distinct_nodes"], "vThreeFeedObs": fq["by_type"]["observable"], "vThreeFeedModels": fq["by_type"]["model"],
    "vThreeFeedStates": fq["by_type"]["state"], "vThreeMaxRoutes": s3["max_working_routes"],
    "vThreeWorking": s3["working_routes"], "vThreeRoutesModelState": s3["working_routes_with_model_and_state"],
    "vThreeRoutesModel": s3["working_routes_with_model"], "vThreeObsModelState": s3["routes_into_observables_with_model_and_state"],
    "vThreeObsTargets": s3["working_route_targets"]["observable"], "vThreeReached": s3["closure_from_primitives"]["reached"],
    # v2.0
    "vTwoSections": s2["sections"], "vTwoParagraphs": s2["paragraphs"], "vTwoNodes": s2["nodes"], "vTwoObs": s2["node_types"]["observable"],
    "vTwoModels": s2["node_types"]["model"], "vTwoStates": s2["node_types"]["state"], "vTwoRoutes": s2["routes"], "vTwoOR": s2["or_nodes_final"],
    "vTwoPrimitives": s2["primitive_nodes_final"]["count"], "vTwoPrimModels": s2["primitive_nodes_final"]["by_type"]["model"],
    "vTwoMarked": s2["routes_with_text_marker"], "vTwoLookMean": f'{s2["lookback_sections"]["mean"]:.1f}',
    # v1.0 / v1.1
    "vOneStages": s1["stages"], "vOneNodes": s1["nodes"], "vOneObs": s1["node_types"]["observable"], "vOneModels": s1["node_types"]["model"],
    "vOneStates": s1["node_types"]["state"], "vOneRoutes": s1["routes"], "vOneGates": s1["gates"], "vOneANDg": s1["and_gates"], "vOneORg": s1["or_gates"],
    "vOneEdgesDistinct": last["gate_encoding"]["edges_distinct"], "vOneEdgesCounter": last["gate_encoding"]["edges_counter_on_page"],
    "vOneElements": last["gate_encoding"]["drawn_elements"], "vOneSegments": last["edge_encoding"]["edge_segments"],
    "vOneJunctions": last["edge_encoding"]["junction_dots"], "vOneORtargets": last["edge_encoding"]["or_targets"],
    "vOneFourNodes": four["nodes"], "vOneFourGates": four["gate_encoding"]["gates"], "vOneFourEdgesDistinct": four["gate_encoding"]["edges_distinct"],
    "vOneFourEdgesCounter": four["gate_encoding"]["edges_counter_on_page"], "vOneFourSegments": four["edge_encoding"]["edge_segments"],
    "vOneFourJunctions": four["edge_encoding"]["junction_dots"], "vOneFourRoutes": four["edge_encoding"]["routes"],
    "vOneFourAnticipatory": four["gate_encoding"]["or_gates_with_one_visible_route"],
    "vOneAnticipatoryMax": max(r["gate_encoding"]["or_gates_with_one_visible_route"] for r in s1["by_stage"]),
    # differences between versions
    "dOneTwoNodes": len(S["diff_v1_to_v2"]["nodes_added"]), "dOneTwoRoutes": len(S["diff_v1_to_v2"]["routes_added"]),
    "dOneTwoRewired": len(S["diff_v1_to_v2"]["routes_with_changed_inputs_or_target"]), "dOneTwoRelabelled": len(S["diff_v1_to_v2"]["nodes_relabelled"]),
    "dTwoThreeNodes": len(S["diff_v2_to_v3"]["nodes_added"]), "dTwoThreeRoutes": len(S["diff_v2_to_v3"]["routes_added"]),
    "dThreeOneParas": len(S["diff_v3.0_to_v3.1"]["paragraphs_changed"]), "dThreeOneDescr": len(S["diff_v3.0_to_v3.1"]["node_descriptions_changed"]),
}
lines = ["% Generated by scripts/paper_tables.py from data/statistics.json. Do not edit by hand."]
lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()]
(ROOT / "paper/numbers.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Table: sections
rows = []
for sec, meta in zip(s3["per_section"], V3["sections"]):
    years = tex(meta["years"].replace(" – ", "–"))
    rows.append(f'{sec["section"]} & {tex(meta["title"])} & {years} & {sec["new_nodes"]}'
                f'{" (" + str(sec["new_quantum_nodes"]) + ")" if sec["new_quantum_nodes"] else ""} & {sec["new_routes"]} & {sec["new_routes_into_earlier_nodes"]} \\\\')
    if meta["index"] == 15:
        rows.append("\\midrule")
(ROOT / "paper/tab_sections.tex").write_text("\n".join(rows) + "\n")

# ---------------------------------------------------------------- Table: crossing routes
def names(ids):
    return ", ".join(tex(N[i]["label"]) for i in ids)


qrows = []
for q in s3["quantization_routes"]:
    r = R[q["id"]]
    qin = [i["node"] for i in r["inputs"] if N[i["node"]]["era"] == "quantum"]
    qrows.append(f'{q["section"]} & {tex(q["title"])} & {names(q["classical_inputs"])} & {names(qin) if qin else "--"} & {tex(q["target_label"])} \\\\')
qrows.append("\\midrule")
for q in s3["classical_limit_routes"]:
    r = R[q["id"]]
    qrows.append(f'{q["section"]} & {tex(q["title"].replace(" (classical limit)", ""))} & -- & {names(q["quantum_inputs"])} & {tex(q["target_label"])} \\\\')
(ROOT / "paper/tab_crossing.tex").write_text("\n".join(qrows) + "\n")

# ---------------------------------------------------------------- Table: failed predictions
frows = []
for f in s3["failed_routes"]:
    w = R[f["first_working_route_after"]]
    frows.append(f'{tex(f["title"])} & {tex(f["target_label"])} & {f["failed_in_section"]} & {tex(w["title"])} & {f["resolved_in_section"]} & {f["latency_paragraphs"]} \\\\')
(ROOT / "paper/tab_failures.tex").write_text("\n".join(frows) + "\n")

# ---------------------------------------------------------------- Table: versions
vrows = [
    f'v1.0 & Gate-node network & stage & {s1["stages"]} & {s1["nodes"]} & {s1["routes"]} & AND and OR as gate nodes ({s1["and_gates"]} + {s1["or_gates"]}) \\\\',
    f'v1.1 & Coloured logic edges & stage & {s1["stages"]} & {s1["nodes"]} & {s1["routes"]} & AND and OR on edges \\\\',
    f'v2.0 & Historical reader & paragraph & {s2["sections"]} & {s2["nodes"]} & {s2["routes"]} & {s2["paragraphs"]} paragraphs, reading-coupled \\\\',
    f'v3.0 & Maxwell to QED & paragraph & {s3["sections"]} & {s3["nodes"]} & {s3["routes"]} & Part II, era colouring \\\\',
    f'v3.1 & Maxwell to QED, corrected & paragraph & {s3["sections"]} & {s3["nodes"]} & {s3["routes"]} & text corrections only \\\\',
]
(ROOT / "paper/tab_versions.tex").write_text("\n".join(vrows) + "\n")
print("wrote numbers.tex and", ", ".join(p.name for p in sorted((ROOT / "paper").glob("tab_*.tex"))))

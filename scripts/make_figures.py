#!/usr/bin/env python3
"""Draw the growth figure used in the paper (paper/figures/growth.pdf).

Usage: python3 scripts/make_figures.py    (after network_stats.py)
Colours were checked for colour-vision separation with a palette validator; every series also
carries a direct label or a dash pattern, so identity never depends on colour alone.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "data/statistics.json").read_text())
V3 = json.loads((ROOT / "data/v3.1_maxwell_to_qed_network.json").read_text())
g = S["v3"]["growth"]
x = [r["paragraph"] + 1 for r in g]                      # paragraphs numbered from 1
split = next(s["first_paragraph"] for s in V3["sections"] if s["part"]) + 1
sec_start = [s["first_paragraph"] + 1 for s in V3["sections"]]

INK, MUTED, GRID = "#1B232E", "#5A6573", "#D5DBE2"
QTINT = "#FDF0E9"
TYPE = [("nodes_observable", "Observables", "#A86C12"), ("nodes_model", "Models", "#6250D6"),
        ("nodes_state", "States", "#00957F")]
KIND = [("routes_classical", "Classical", "#1F6CD0", "-"), ("routes_quantization", "Quantization", "#9B3FB5", "-"),
        ("routes_quantum", "Quantum", "#E0531A", "-"), ("routes_classical_limit", "Classical limit", "#0A9A82", "-"),
        ("routes_failed", "Failed prediction", "#7C8592", (0, (4, 2.5)))]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.frameon": False})
fig, axes = plt.subplots(3, 1, figsize=(6.3, 6.1), sharex=True, gridspec_kw={"height_ratios": [1.15, 1.15, 0.7], "hspace": 0.16})


def frame(ax, ylabel):
    ax.axvspan(split - 0.5, x[-1] + 0.5, color=QTINT, zorder=0, lw=0)
    ax.axvline(split - 0.5, color="#E0531A", lw=0.9, ls=(0, (4, 3)), zorder=1)
    for s in sec_start:
        ax.axvline(s - 0.5, color=GRID, lw=0.5, zorder=0.5)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0.5, x[-1] + 0.5)
    ax.tick_params(length=2.5)


ax = axes[0]
frame(ax, "Nodes introduced")
for key, lab, col in TYPE:
    y = [r.get(key, 0) for r in g]
    ax.step(x, y, where="post", color=col, lw=1.5, label=lab, zorder=3)
    ax.text(x[-1] + 0.9, y[-1], f"{lab} {y[-1]}", color=INK, va="center", fontsize=7.5)
yq = [r["nodes_quantum"] for r in g]
ax.step(x, yq, where="post", color=INK, lw=0.9, ls=(0, (1.2, 1.6)), label="of which quantum", zorder=3)
ax.text(x[-1] + 0.9, yq[-1] - 1.5, f"quantum {yq[-1]}", color=INK, va="center", fontsize=7.5)
ax.legend(loc="upper left", fontsize=7, handlelength=2.2)
ax.text(split + 0.3, ax.get_ylim()[1] * 0.97, "Part II", color="#B8461A", fontsize=7.5, va="top")
ax.set_title("Growth of the v3.1 network with reading position", loc="left", fontsize=9, color=INK, pad=6)

ax = axes[1]
frame(ax, "Routes")
for key, lab, col, ls in KIND:
    y = [r.get(key, 0) for r in g]
    ax.step(x, y, where="post", color=col, lw=1.5, ls=ls, label=lab, zorder=3)
    if y[-1] >= 10:
        ax.text(x[-1] + 0.9, y[-1], f"{lab} {y[-1]}", color=INK, va="center", fontsize=7.5)
ax.legend(loc="upper left", fontsize=7, handlelength=2.6, ncol=1)

ax = axes[2]
frame(ax, "Nodes with\n2+ routes")
y = [r["or_nodes"] for r in g]
ax.step(x, y, where="post", color=INK, lw=1.5, zorder=3)
ax.text(x[-1] + 0.9, y[-1], f"{y[-1]}", color=INK, va="center", fontsize=7.5)
ax.set_xticks(sec_start)
ax.set_xticklabels([str(i + 1) if (i % 2 == 0 or i + 1 >= 16) else "" for i in range(len(sec_start))], fontsize=7)
ax.set_xlabel("Section of the note (tick at its first paragraph); shaded: Part II")

out = ROOT / "paper/figures/growth.pdf"
fig.savefig(out, bbox_inches="tight", pad_inches=0.04)
fig.savefig(ROOT / "paper/figures/growth.png", dpi=200, bbox_inches="tight", pad_inches=0.04)
print("wrote", out)

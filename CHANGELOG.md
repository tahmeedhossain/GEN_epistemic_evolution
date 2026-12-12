# Changelog

All versions stay online at their own address and are not edited after release. Known issues in earlier versions are documented here instead of being fixed in place. Structural differences between versions are computed from the data (`data/statistics.json`, keys `diff_v1_to_v2`, `diff_v2_to_v3`, `diff_v3.0_to_v3.1`).

## Companion page: update rules (2026-12-13)

Not a version: the five versions are unchanged. `update-rules/` replays the electromagnetism-to-QED part of GEN_Physics year by year, with the update rule (U1 to U24) of every node and edge shown in the graph. It is a copy of GEN_Physics `out/stories/em_qed/` (built there by `src/export_story_em_qed.py`) with a link back to this site; its graph is GEN_Physics's own selection (153 nodes, 354 edges, 529 rule events), not the network of the reader. The landing page links to it from the top, from a new section and from the files table.

## v3.1: Maxwell to QED, corrected (latest)

Text only; the network (nodes, routes, appearance points) is identical to v3.0, which `scripts/network_stats.py` checks.

Corrections found while checking the note against its sources and its own network for the paper:

- **Section 21 and the Lamb shift node.** Lamb and Retherford's 1947 measurement gave about 1000 Mc/s (Phys. Rev. 72, 241). v3.0 attributed to them the value of about 1058 MHz, which comes from later, more precise measurements.
- **Section 10.** Riemann's 1858 work on the propagation of electrical action was a paper, withdrawn and published in 1867, not a lecture.
- **Section 2.** Stephen Gray's 1729 line was hemp packthread on silk supports (Phil. Trans. 37, 18); v3.0 called it a damp thread.
- **Section 4.** v3.0 credited Gauss and Green with computing the work needed to assemble a charge distribution. The attribution could not be confirmed; the sentence now states the result without it.
- **Speed of light node.** Its description said two independent routes lead to it, but the network draws only one, the prediction from the couplings and Maxwell's equations. The description now says so.

v2.0 still contains the four Part I items above.

## v3.0: Maxwell to QED

- Part II: eight new sections (16 to 23) and 28 paragraphs, from blackbody radiation to QED as a gauge theory.
- 41 new nodes (40 quantum, plus the classical equipartition theorem) and 47 new routes. No node or route of v2.0 is removed, renamed or rewired.
- Colour coding for the classical-to-quantum move: quantum nodes carry a vermilion ring; quantum routes are vermilion (AND) and gold (OR); 23 quantization routes are blue-to-vermilion gradients and 3 classical-limit routes vermilion-to-blue; 6 failed predictions are broken grey routes marked ✕.
- The canvas splits at a line marked "Planck, 1900" once Part II begins.
- New controls: *Emphasize quantum* (fades routes that are classical at both ends), *Follow* (frames the last five sections), *Whole network*.

## v2.0: Historical reader

- The eight-stage concept note became a 15-section history (antiquity to 1986) in 50 paragraphs.
- Reading drives the network: a node appears at the paragraph that first mentions it; a route at the paragraph that describes it, or when its last node appears.
- Terms in the text link to their nodes; hovering highlights the node, selecting opens a card that lists every paragraph discussing it. Section rail at the top; on phones the network stays pinned above the text.
- Content: 3 nodes added (additivity and conservation of charge, resistance, Ohm's law), 5 routes added (force on a current element, resistance from voltage and current, local Ohm's law, Minkowski's field tensor, Lorentz invariants by contraction), 2 routes with changed inputs (total charge now uses additivity of charge; the stress-energy tensor), 20 nodes renamed to match the text.

## v1.1: Coloured logic edges

- Same note, stages, nodes and routes as v1.0; only the drawing of the logic changed.
- The 90 gate nodes are removed. Inputs needed together are blue edges meeting at a junction dot; alternatives are magenta arrows.
- Models changed from indigo to violet so they are not confused with blue edges; edges no longer take the colour of the node they leave.
- At the last stage the canvas shows 76 nodes instead of 166 elements, and 248 edge segments with 67 junction dots instead of 271 edges.
- Behaviour change: v1.0 shows an OR gate as soon as the first of its routes appears; v1.1 marks a route as an alternative only once a second route into the same node is visible.

## v1.0: Gate-node network

- Eight-stage concept note, electrostatics to the covariant and geometric form.
- 76 nodes (25 observables, 33 models, 18 states); logic drawn as 70 AND gates and 20 OR gates; edges coloured by the node they leave.

Known issue, kept as published: the page adds each link from an AND gate to an OR gate twice (once as the gate's output, once as the OR gate's input). The copies overlap exactly, so the drawing is correct, but the edge counter reads 319 at the last stage instead of the 271 distinct edges.

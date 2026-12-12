# Electromagnetism as a growing network

A historical note on electromagnetism, from rubbed amber to quantum electrodynamics, paired with a network that grows while you read it. The network has three kinds of node:

- **Observables**: what is measured (charge, force, voltage, a spectral line). Some are derived from other observables, like the field value E = F/q.
- **Models**: laws and mathematical structures, each listed with its properties (the cross product is anticommutative and non-associative; gauge transformations commute; Lorentz boosts do not).
- **States**: the mathematical form of a system's state (a configuration of charges, a field on space, a point in phase space, a vector in Hilbert space or Fock space).

A **route** lists inputs that are needed together (AND) to obtain a node; several routes into the same node are alternatives (OR). Every node and every input of every route carries a written description. A node appears at the paragraph that first mentions it, and a route at the paragraph that describes it, so the network at any point of the reading is exactly what the text has introduced so far.

**Live site:** https://tahmeedhossain.github.io/GEN_epistemic_evolution/

## Why this exists

This repository is part of the Great Epistemic Network project, which has three aims:

1. **Generate research ideas automatically.** Once a field is written as typed nodes and routes, its gaps can be listed by a program: nodes with a single route, nodes nothing derives, failed predictions, links nobody has drawn. In this release, which covers settled physics, that list checks the note rather than setting an agenda; the same method is applied to open questions in the releases on [quantum foundations](https://tahmeedhossain.github.io/GEN_GPT_Level/) and [quantum resource theories](https://tahmeedhossain.github.io/GEN_QRT_Level/).
2. **Make reviewing a field easy.** Every node and route has a stable identifier, a description and the paragraph that introduces it, so a reviewer can point to the exact claim they question. Versions are kept, so every change can be traced.
3. **See a field through its review.** The network is the review: reading the history and watching the graph grow are one activity.

## Versions

| Version | Address | What it is |
|---|---|---|
| **v3.1** (latest) | [`v3.1/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/v3.1/) | Maxwell to QED with five text corrections; the network is identical to v3.0 |
| v3.0 | [`v3.0/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/v3.0/) | Adds Part II (8 sections, blackbody radiation to QED) and colours for the classical-to-quantum move |
| v2.0 | [`v2.0/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/v2.0/) | Historical reader: 15 sections; the network grows paragraph by paragraph as you scroll |
| v1.1 | [`v1.1/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/v1.1/) | Eight-stage concept note with AND and OR drawn as coloured edges |
| v1.0 | [`v1.0/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/v1.0/) | Eight-stage concept note with AND and OR drawn as gate nodes |

[`latest/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/latest/) always opens the newest version. See [CHANGELOG.md](CHANGELOG.md) for what changed between versions and why.

**Switching versions.** Every page has a *Version* button in its header (in the canvas toolbar for v1.x) that lists all versions with a one-line summary. Earlier versions show a notice with a link to the newest one. [Compare versions](https://tahmeedhossain.github.io/GEN_epistemic_evolution/compare.html) shows any two versions side by side, for example [v1.0 and v1.1](https://tahmeedhossain.github.io/GEN_epistemic_evolution/compare.html?a=v1.0&b=v1.1).

## Numbers (v3.1)

23 sections and 78 paragraphs; 120 nodes (43 observables, 52 models, 25 states; 40 quantum) and 122 routes: 75 classical, 15 quantum, 23 quantization (classical inputs, quantum result), 3 classical limit (quantum inputs, classical result) and 6 failed predictions. Every number is computed by the scripts below and stored in [`data/statistics.json`](data/statistics.json).

## Repository layout

```
index.html            landing page: aims, versions and what changed, how to switch, files
compare.html          two versions side by side
latest/               redirect to the newest version
v1.0/ v1.1/ v2.0/ v3.0/ v3.1/   the versions, each a single page, frozen as published
update-rules/         companion page: the same history replayed with the 24 update rules of GEN_Physics
assets/versions.js    the version switcher and the notice on earlier versions (one manifest)
versions.json         machine-readable list of versions, addresses and data files
data/                 each version's network as JSON, plus statistics.json (see data/README.md)
scripts/              extraction, statistics, figures, screenshots and page build
paper/                LaTeX source of the paper, figures, bibliography check
```

## Rule replay (companion page)

[`update-rules/`](https://tahmeedhossain.github.io/GEN_epistemic_evolution/update-rules/) replays the electromagnetism-to-QED part of [GEN_Physics](https://github.com/tahmeedhossain/GEN_Physics), the project's complete network of physics, year by year. Every node and edge that changes in a year carries a tag naming its update rule (U1 to U24); predictions stay dotted until they are observed; a side panel lists each year's events by rule. Its graph is GEN_Physics's own selection (the 18 models of the story, every node joined to one of them by an edge, and all edges among these nodes), not the network of the reader, whose routes carry no rule labels. The folder is a copy of GEN_Physics `out/stories/em_qed/`, built there by `src/export_story_em_qed.py`; when that page changes, copy its two files here and run `python3 scripts/build_site.py`, which reads the counts on the landing page from `update-rules/data.json`.

## Reproduce

```bash
node scripts/extract_data.mjs        # data/*.json from the pages
python3 scripts/network_stats.py     # data/statistics.json
python3 scripts/build_site.py        # index.html and versions.json
python3 scripts/paper_tables.py      # paper/numbers.tex and paper/tab_*.tex
python3 scripts/make_figures.py      # paper/figures/growth.pdf (matplotlib)
python3 scripts/capture_screens.py   # paper/figures/*.png (needs playwright + chromium)
python3 paper/verify_bib.py          # paper/bib_verification.md (needs network access to Crossref)
cd paper && latexmk -pdf main.tex
```

## Paper

[`paper/main.pdf`](paper/main.pdf) describes the schema, the rule that ties the network to the text, the versions, the classical-to-quantum classification and the statistics. The bibliography is checked against Crossref ([`paper/bib_verification.md`](paper/bib_verification.md)). Before submitting to arXiv, fill in the author and affiliation placeholders (`paper/main.tex`, `CITATION.cff`, `LICENSE`) and follow [`paper/README.md`](paper/README.md).

## Licence and citation

Code: MIT. Text, data and figures: CC BY 4.0. See [LICENSE](LICENSE) and [CITATION.cff](CITATION.cff).

Prepared with AI assistance (Claude, Anthropic); the author is responsible for the content.

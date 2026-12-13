# Results: every number in the article, and where it comes from

Commands run from the repository root. None of them calls a model.

## The representation

| Article | Value | Source | Command |
|---|---|---|---|
| Grounding links that resolve against the pinned source | 128 of 128 | source gate | `python sources/g0_source_gate.py` |
| Targets confirmed against the expected source unit | 63 of 64 (one Article 6 target checked against its article) | source gate | same |
| Grounded items; items with two sources | 127; 1 | source gate | same |
| Obligations, permissions, conditions, exceptions | 59, 7, 39, 8 | graph | `python -B results/graph_statistics.py` |
| Classes; from external vocabularies | 87; 34 | `ontology/gdpr_kg.ttl` | same |
| Obligations naming their bearer | 59 | graph | same |
| Duty and permission records with provenance and status `draft` | 66 | graph | same |
| Cross-references; ending at placeholders; toward Articles 15-22 | 97; 57; 41 | graph | same |
| Duty-qualification links in the four study articles; in another paragraph or point | 258; 223 (86%) | `evaluation/study1_2_followup/stores.py` | same, or `python -B evaluation/study1_2_followup/stores.py` |
| Of the 223, exposed by the text follow-up | 40 | text store | `python -B results/graph_statistics.py` |
| Duty-bearing provisions; bundling several duties | 47; 15 | graph | same |
| Paragraphs and points of Articles 12, 13, 14, 46 | 87 | `sources/*.units.json` | same |
| All five articles pass the reasoner, shape and CQ gates | pass | gate | `python verify.py` |

## Model screen

| Article | Value | Source |
|---|---|---|
| Three 7-8B models screened; tool calls accepted | `llama3` returned an error to the tool request; `mistral:7b` and `qwen2.5:7b` emitted a call | `evaluation/model_screen/tool_probe.output.txt` |
| Identifier reused in a second call | `mistral:7b` 0/10, `qwen2.5:7b` 10/10 | `evaluation/model_screen/chaining_gate.run2.output.txt` |

## Study 1 (250 items)

Analysis: `evaluation/study1_2_followup/study.analysis.txt`, recomputed by

```
python -B evaluation/study1_2_followup/reach.py evaluation/study1_2_followup/study.traces.json --out study.reach.json
python -B evaluation/study1_2_followup/analyse.py evaluation/study1_2_followup/study.reach.json --traces evaluation/study1_2_followup/study.traces.json --out study.analysis.json
```

| Article | Value | Line |
|---|---|---|
| Article 14: graph surfaced a qualification on every item, text on 90% | 1.000 vs 0.904 | `APP-14 graph` / `APP-14 text` |
| Eight discordant items, all in favour of the graph | discordant graph 8 / text 0 | `APP-14 McNemar exact` |
| Article 13: both 100% | 1.000 / 1.000 | `APP-13` rows |
| Article 46 negative control: no target on any item (50 here, 48 in Study 2: 98) | `noTgt` 25 + 25 | `APP-46`, `NA-46` rows |
| Article 12 leaned slightly toward text, on few informative items | 7 paired items | `APP-12` rows |
| Mean tool calls on Article 13, graph vs text | 4.28 vs 2.53 | `study.analysis.json`, `strata.APP-13.arms.*.calls_mean` |
| Post-hoc mean fraction on the Study 1 text traces | 0.610 (Art 13), 0.138 (Art 14) | `python -B evaluation/study1_2_followup/graded_analyse.py evaluation/study1_2_followup/study.reach.json --out study_graded.json` |

## Study 2 (220 fresh items)

Analysis: `evaluation/study1_2_followup/graded.analysis.txt`, recomputed by

```
python -B evaluation/study1_2_followup/graded_analyse.py evaluation/study1_2_followup/graded.reach.json --out graded.analysis.json
```

| Article | Value | Line |
|---|---|---|
| Median fraction, Article 13, graph vs text | 1.00 vs 0.67 | `APP-13 graph` / `APP-13 text` |
| Median fraction, Article 14, graph vs text | 1.00 vs 0.14 | `APP-14` rows |
| Mean text fraction | 0.607 (Art 13), 0.136 (Art 14) | same rows, `mean` |
| Text traces surfacing every target, Studies 1 and 2 | 0 of 267 (59 + 83 + 64 + 61) | `all` column of both analyses |
| Every distinct qualification reached at least once by text | 4/4 (Art 13), 7/7 (Art 14) | `DISTINCT rels` |

## Study 3 (88 items, whole article in the prompt)

Analysis: `evaluation/study3_full_article/fullarticle.analysis.txt`, recomputed by

```
python -B evaluation/study3_full_article/score.py evaluation/study3_full_article/fullarticle.traces.json --out fullarticle.analysis.json
```

The article's table reads the `primary` rows:

| | Art 13 full text | graph tools | links as text | Art 14 full text | graph tools | links as text |
|---|---|---|---|---|---|---|
| Mean recall (`rec.mean`) | 0.51 | 0.98 | 0.58 | 0.21 | 1.00 | 0.70 |
| Complete set cited (`complete`) | 0/42 | 40/42 | 5/42 | 0/46 | 46/46 | 30/46 |
| Mean precision (`pre.mean`) | 0.93 | 0.92 | 0.99 | 0.74 | 1.00 | 0.99 |
| Median input tokens (`tok.med`) | 1,024 | 3,054 | 1,182 | 1,326 | 4,017 | 1,806 |

Per-qualification citation counts (for example, the Article 14(5)(c) and (d) exceptions
cited on 2 and 1 of 46 items) are in `fullarticle.analysis.json`.

## Exploratory run at temperature 0.7

Analysis: `evaluation/exploratory_temperature/var07.analysis.txt`, recomputed by

```
python -B evaluation/exploratory_temperature/variance_analyse.py evaluation/exploratory_temperature/var07.reach.json evaluation/exploratory_temperature/var07.traces.json --out var07.analysis.json
```

| Article | Value | Line |
|---|---|---|
| Item-conditions with the same relied-on provisions across all ten runs | 5 of 100 | sum of `all-identical` over the ten stratum-condition rows |

## Figures

| Figure | File | Regenerate |
|---|---|---|
| 1, the five layers | `results/figures/fig1_layers.pdf` (`.svg` source) | vector drawing |
| 2, one Article 14 duty through both follow-ups | `results/figures/fig2_trace.png` | `python -B evaluation/study3_full_article/plot_trace.py fig2_trace.png` (matplotlib 3.10.0 gives a byte-identical file) |

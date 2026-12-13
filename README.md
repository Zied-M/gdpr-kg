# Beyond GDPR as Text: Linking Provisions for Compliance Evidence

Artifact accompanying the article *Beyond GDPR as Text: Linking Provisions for Compliance
Evidence*, submitted to *IEEE Security & Privacy*, theme issue "One Decade of GDPR".

The repository contains:

- **the representation**: GDPR Articles 6, 12, 13, 14 and 46 as typed, source-grounded
  records (OWL 2 DL ontology, SHACL shapes, RDF graph);
- **the verification gate**: source, shape, reasoner and competency-question checks that
  every result in the article was produced under;
- **the evaluation**: protocols, frozen samples, harnesses, model traces and analyses of
  the three studies, from which every reported number can be recomputed without running a
  model.

## Quickstart

Python 3.10 or later. The reasoner leg also needs a Java runtime on `PATH`.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python verify.py                   # the full gate, a few minutes
python -B results/graph_statistics.py
```

`verify.py` runs five legs and exits 0 only if all pass:

| Leg | Checks | Flag |
|---|---|---|
| Source gate | each of the 128 grounding links resolves to its passage in the digest-pinned EUR-Lex text | `--source` |
| Shapes | pySHACL conformance of each article and of the union; accept/reject fixtures | `--shacl` |
| Competency questions | 27 frozen CQs as SPARQL under OWL 2 RL, each against a count fixed before execution | `--cq` |
| Reasoner | HermiT consistency of the union, no unsatisfiable class | `--reasoner` |
| Evaluation integrity | SHA-256 of the pre-registrations, pinned instruments and outputs | `--eval` |

[`results/RESULTS.md`](results/RESULTS.md) maps every number in the article to the file
that holds it and the command that recomputes it.

## Layout

```
ontology/            gdpr_kg.ttl (OWL 2 DL TBox), shapes.ttl (SHACL), shacl_test/ fixtures
articles/            art6, art12, art13, art14, art46 .ttl; the certification union; Protege catalog
sources/             pinned EUR-Lex text per article, unit offsets, SOURCE.json, the source gate
cq_sparql/           27 competency questions as .rq, the per-article runners, expected results
methodology/         the frozen competency-question set
evaluation/          the studies (see evaluation/README.md)
results/             RESULTS.md, graph_statistics.py, the article's figures
verify.py            the gate
```

Paths are resolved relative to the repository root; keep the tree as it is.

## The representation in brief

Five layers: legal source (articles, paragraphs, points, following GDPRtEXT), normative
records (obligations, permissions, conditions, exceptions), domain concepts (actors,
purposes, legal bases, drawing on DPV), provenance and review state (PROV-O), and an
optional, unpopulated layer for conclusions about a situation. Every normative record
carries a `groundedIn` link to the provision that states it; each provision carries
`oa:start`/`oa:end` offsets into the pinned source text rather than a copy of it.
Duties reach their qualifications through `appliesIf`, `notApplicableIf` and
`hasException`, wherever in the article those qualifications are written.

| | |
|---|---|
| Articles | 6, 12, 13, 14, 46 |
| Records | 59 obligations, 7 permissions, 39 conditions, 8 exceptions; no Right yet |
| Grounding | 127 grounded items, 128 grounding links, 64 source targets |
| Ontology | 87 classes, 34 of them from external vocabularies |
| Reused vocabularies | GDPRtEXT, DPV / DPV-GDPR, GConsent, PROV-O, ELI |
| Review status | `draft` on every primary record: no legal validation has been performed |

Bundled enumerations are split one obligation per listed item, each grounded in the same
point. This is an original design decision and it determines the obligation counts.

## The evaluation in brief

Policy segments come from the LexiGen synthetic corpus. The model is Qwen2.5-7B-Instruct
(`qwen2.5:7b` under Ollama, 4-bit, temperature 0). The reference in every study is the
set of duty-qualification links the graph encodes; it is not legal ground truth.

| Study | Folder | Question |
|---|---|---|
| Model screen | `evaluation/model_screen/` | which 7-8B model reuses an identifier returned by a previous tool call |
| 1 | `evaluation/study1_2_followup/` | does the follow-up surface at least one qualification written apart from the duty (250 items) |
| 2 | `evaluation/study1_2_followup/` | which fraction of a duty's qualifications is surfaced (220 fresh items) |
| 3 | `evaluation/study3_full_article/` | given the whole article, does the model assemble the qualifications (88 items) |
| Exploratory | `evaluation/exploratory_temperature/` | agreement of relied-on provisions across ten runs at temperature 0.7 |

## Limitations

- The gate is technical, not doctrinal. The legal interpretation is unvalidated, and the
  obligation counts follow the chosen splitting rule.
- The graph is the reference for every measure, so the studies cannot detect a
  qualification the graph omits or links wrongly.
- The corpus is synthetic, and the effect is shown for one small model.
- The source text is a normalised copy of the EUR-Lex text (CELEX 32016R0679); see
  `sources/SOURCE.json` for the normalisation and digests.

## Third-party data

The policy segments in `evaluation/study1_2_followup/*.traces.json` and
`evaluation/exploratory_temperature/var07.traces.json` are reproduced unchanged from the LexiGen
corpus (Bouhejba et al., ICAART 2026, <https://github.com/AliBouhejba/LexiGen>), licensed
CC BY 4.0, Copyright (c) 2025 Ali Bouhejba. The corpus itself is not redistributed; the
frozen samples identify segments by position and text digest. Regenerating traces needs
the corpus file, as described in `evaluation/README.md`.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Graph, shapes, competency questions, protocols and
results: CC BY 4.0 ([`LICENSE-DATA`](LICENSE-DATA)).

## Citation

See [`CITATION.cff`](CITATION.cff). Until publication, please cite the repository.

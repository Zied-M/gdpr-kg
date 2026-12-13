# Evaluation

Each study was pre-registered: the protocol, the sample and the instruments were frozen
and hashed before any model output was produced. The traces of the model runs are
included, so every analysis can be recomputed without a model (see
`../results/RESULTS.md`). `python verify.py --eval` checks the digests.

| Folder | In the article | Protocol | Sample | Traces | Analysis |
|---|---|---|---|---|---|
| `model_screen/` | model screen | in the scripts | `sample.frozen.json`, `payloads.json` | `*.output.txt` | same |
| `study1_2_followup/` | Study 1 | `PREREGISTRATION.md` | `sample.frozen.json` (split `study`) | `study.traces.json` | `study.analysis.txt` |
| `study1_2_followup/` | Study 2 | `PREREGISTRATION-GRADED.md` | `graded.frozen.json` | `graded.traces.json` | `graded.analysis.txt` |
| `study3_full_article/` | Study 3 | `PREREGISTRATION-FULLARTICLE.md` | `fullarticle.frozen.json` | `fullarticle.traces.json` | `fullarticle.analysis.txt` |
| `exploratory_temperature/` | exploratory, temperature 0.7 | not pre-registered | `../study1_2_followup/stability.frozen.json` | `var07.traces.json` | `var07.analysis.txt` |

## Pipeline

```
freeze_*.py      corpus -> frozen sample (segment index + text digest, never the text)
run_*.py         sample + corpus + model -> traces (every tool call and its provenance)
reach.py         traces -> what each trace put in front of the model   (Studies 1, 2, exploratory)
analyse.py / graded_analyse.py / variance_analyse.py / score.py        -> analysis .json and .txt
```

`stores.py` builds the two follow-ups from the pinned source text and the graph: the text
follow-up returns a duty's chapeau and sibling provisions as text, the graph follow-up
returns the qualification records linked to the duty. Retrieval is identical across arms.
`python -B evaluation/study1_2_followup/stores.py` runs its self-check (87 units, 74 duties, 258
relations, 223 cross-provision). The analysis scripts take `--selfcheck`.

## Re-running the model

Not needed to reproduce the numbers. To produce fresh traces:

1. Obtain `LexiGen_corpus.json` from <https://github.com/AliBouhejba/LexiGen> (commit
   `e72f014b`, file at `corpus_creation/data/`). Its SHA-256,
   `a9cbcdb548d44b6b223052c1995c1a397b0abd76a1d72fd4cc8cd039f47ecefd`, is recorded in
   every frozen sample.
2. Run Ollama locally with `qwen2.5:7b` (model blob
   `sha256-845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`), at
   `http://127.0.0.1:11434`.
3. Run, for example:

```
python -B evaluation/study1_2_followup/run_arms.py --sample evaluation/study1_2_followup/sample.frozen.json --split study --corpus LexiGen_corpus.json --out study.traces.json
python -B evaluation/study3_full_article/run_fullarticle.py --sample evaluation/study3_full_article/fullarticle.frozen.json --corpus LexiGen_corpus.json --out fullarticle.traces.json
```

The pinned Study 3 scripts carry the author's local corpus path as their default; pass
`--corpus` (or the corpus path as the first argument of `freeze_fullarticle.py`).
Temperature 0 output is deterministic for a fixed model blob and context size, but may
differ across hardware and Ollama versions; the shipped traces are the record.

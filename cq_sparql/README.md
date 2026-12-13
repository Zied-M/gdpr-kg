# Competency questions

The 27 competency questions are frozen in `../methodology/competency_questions.json`. The
ones answerable by a single query are encoded here as one `.rq` file each; CQ-A9 and CQ-C8
are evaluation-level and are answered by procedures over the graph, not by one query.

Each runner loads the TBox and a union of articles, materialises the OWL 2 RL closure,
runs the queries and compares every row count with the count written before execution
(`expected_results.md`). A runner prints `PASS` or `CHECK` per query and ends with an
`ALL ... MATCH` line only if every count matches.

| Runner | Union loaded |
|---|---|
| `run_owlrl_art6.py` | TBox + Articles 6, 13 |
| `run_owlrl_art12.py` | TBox + Articles 6, 12, 13 |
| `run_owlrl_art14.py` | TBox + Articles 6, 12, 13, 14 |
| `run_owlrl_art46.py` | TBox + all five articles |

```
python cq_sparql/run_owlrl_art46.py          # add -v to print every row
python verify.py --cq                        # all four runners
```

**Evaluation regime.** Most queries run over the materialised graph, because the articles
assert specific subclasses (for example `gdprkg:LegalBasisConsent`) and the queries ask
for the superclass. CQ-C4 and CQ-C5 run over the plain graph: materialisation would add
rows for inferred actor and concept super-types.

`kg_root.py` resolves the repository root (`--root DIR`, else `GDPR_KG_ROOT`, else the
parent of this folder) and exits 2 if an input is missing, so a wrong tree is never
mistaken for a failed check.

"""Subsample freeze: 50 of the 250 Study 1 items, drawn proportionally to the strata.

    APP-14 20 | APP-13 15 | APP-12 5 | APP-46 5 | NA-46 5   = 50

Seed 20260916 (the Study 1 seed plus one). This is the item set of the exploratory
temperature run in ../exploratory_temperature/.
"""
import json, os, hashlib, random
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "sample.frozen.json")
OUT = os.path.join(HERE, "stability.frozen.json")

STUDY_SEED = 20260915
SEED = STUDY_SEED + 1
M = 50
N_REPEATS = 5

ALLOC = [("APP-14", 20), ("APP-13", 15), ("APP-12", 5), ("APP-46", 5), ("NA-46", 5)]

def main():
    raw = open(SAMPLE, encoding="utf-8").read()
    sample = json.loads(raw)
    sample_sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    assert sample["meta"]["seed"] == STUDY_SEED, "not the study sample this draw is defined against"

    by_stratum = {}
    for item in sample["study"]:
        by_stratum.setdefault(item["stratum"], []).append(item)
    for k in by_stratum:
        by_stratum[k].sort(key=lambda s: s["global_index"])

    rng = random.Random(SEED)
    picked = []
    for name, n in ALLOC:
        pool = by_stratum[name]
        if len(pool) < n:
            raise SystemExit(f"{name}: study stratum has {len(pool)}, need {n}")
        picked += rng.sample(pool, n)
    picked.sort(key=lambda s: s["global_index"])
    assert len(picked) == M and len({s["id"] for s in picked}) == M

    study_ids = {s["id"] for s in sample["study"]}
    assert {s["id"] for s in picked} <= study_ids, "stability item outside the study set"

    out = {
        "items": picked,
        "meta": {
            "seed": SEED,
            "derived_from_seed": STUDY_SEED,
            "M": M,
            "n_repeats": N_REPEATS,
            "temperature": 0.0,
            "drawn_from": "sample.frozen.json :: study",
            "study_sample_sha256_of_file": sample_sha,
            "study_sample_sha256": sample["meta"]["sample_sha256"],
            "corpus_sha256": sample["meta"]["corpus_sha256"],
            "allocation": dict(ALLOC),
            "frozen": "2026-09-15, before any generation",
        },
    }
    out["meta"]["stability_sha256"] = hashlib.sha256(
        json.dumps(sorted(s["id"] for s in picked), separators=(",", ":")).encode()
    ).hexdigest()
    open(OUT, "w", encoding="utf-8").write(json.dumps(out, indent=2, sort_keys=True))

    print(f"study sample sha256   {sample['meta']['sample_sha256']}")
    print(f"seed                  {SEED}  (study seed {STUDY_SEED} + 1)")
    print(f"M                     {M} items x N = {N_REPEATS} repeats x 2 arms "
          f"= {M * N_REPEATS * 2} generations")
    print(f"stability sha256      {out['meta']['stability_sha256']}")
    print(f"wrote                 {OUT}")
    print(f"strata                {dict(Counter(s['stratum'] for s in picked))}")
    print(f"labels                {dict(Counter(s['label'] for s in picked))}")

if __name__ == "__main__":
    main()

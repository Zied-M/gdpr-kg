#!/usr/bin/env python3
import os, sys
import kg_root
try:
    import rdflib
    import owlrl
except ImportError:
    sys.exit("Missing deps. Run:  pip install rdflib owlrl")

ROOT = kg_root.resolve_root()
sys.argv = kg_root.strip_root_args()

TBOX = os.path.join(ROOT, 'ontology', 'gdpr_kg.ttl')
ART6 = os.path.join(ROOT, 'articles', 'art6.ttl')
ART13 = os.path.join(ROOT, 'articles', 'art13.ttl')
kg_root.require(TBOX, ART6, ART13)
kg_root.provenance(ROOT, TBOX)
QDIR = os.path.join(ROOT, 'cq_sparql')

g = rdflib.Graph()
for f in (TBOX, ART6, ART13):
    g.parse(f, format='turtle')
print("[LOAD] gdpr_kg.ttl + art6.ttl + art13.ttl -> %d triples (pre-closure)" % len(g))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
print("[CLOSURE] OWL 2 RL materialised -> %d triples\n" % len(g))

QUERIES = [
    ("CQ-B1_lawful_bases.rq",              "CQ-B1  lawful bases",                 6),
    ("CQ-B2_basis_conditions.rq",          "CQ-B2  per-basis conditions",         3),
    ("CQ-B3_basis_in_union_or_ms_law.rq",  "CQ-B3  bases requiring Union/MS law",  2),
    ("CQ-B4_li_public_authority_exclusion.rq", "CQ-B4  LI public-authority exclusion", 1),
    ("CQ-C5x_cross_article_basis.rq",      "CQ-C5x cross-article (basis touched across articles)", 2),
]

def short(t):
    if isinstance(t, rdflib.URIRef):
        s = str(t)
        return s.replace("https://w3id.org/gdprkg/data#", "ex:").replace("https://w3id.org/gdprkg#", "gdprkg:")
    return str(t)

all_ok = True
for fname, label, expected in QUERIES:
    q = open(os.path.join(QDIR, fname), encoding='utf-8').read()
    rows = list(g.query(q))
    ok = (len(rows) == expected)
    all_ok = all_ok and ok
    print("=== %s ===" % label)
    print("    file=%s  rows=%d  expected=%d  -> %s" % (fname, len(rows), expected, "PASS" if ok else "CHECK"))
    for r in rows:
        print("      " + "  ".join(short(x) for x in r))
    print()

print("Also confirm CQ-C1 (Art-6 = 9 grounded norms) and CQ-C2 (0 GroundedConcept lacking groundedIn)")
print("with the existing CQ-C1/CQ-C2 .rq over the same materialised graph.")

print("=" * 60)
if all_ok:
    print("ALL CQ ROW-COUNTS MATCH expected_results.md, Article 6")
    sys.exit(0)
else:
    print("MISMATCH: compare against cq_sparql/expected_results.md (Article-6 section).")
    sys.exit(1)

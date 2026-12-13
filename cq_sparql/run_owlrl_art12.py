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

TBOX  = os.path.join(ROOT, 'ontology',  'gdpr_kg.ttl')
ART13 = os.path.join(ROOT, 'articles', 'art13.ttl')
ART6  = os.path.join(ROOT, 'articles', 'art6.ttl')
ART12 = os.path.join(ROOT, 'articles', 'art12.ttl')
kg_root.require(TBOX, ART13, ART6, ART12)
kg_root.provenance(ROOT, TBOX)
QDIR = os.path.join(ROOT, 'cq_sparql')

GDPRKG = "https://w3id.org/gdprkg#"
DATA   = "https://w3id.org/gdprkg/data#"
GK  = rdflib.Namespace(GDPRKG)
EX  = rdflib.Namespace(DATA)
RDF = rdflib.RDF
OWL = rdflib.OWL

g_plain = rdflib.Graph()
for f in (TBOX, ART13, ART6, ART12):
    g_plain.parse(f, format='turtle')
print("[LOAD] gdpr_kg.ttl + art13.ttl + art6.ttl + art12.ttl -> %d triples (pre-closure)"
      % len(g_plain))

g = rdflib.Graph()
for t in g_plain:
    g.add(t)
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
print("[CLOSURE] OWL 2 RL materialised -> %d triples\n" % len(g))

def short(t):
    if isinstance(t, rdflib.URIRef):
        s = str(t)
        return s.replace(DATA, "ex:").replace(GDPRKG, "gdprkg:")
    return str(t)

def ln(u):
    s = str(u)
    return s.split('#')[-1] if '#' in s else s.rsplit('/', 1)[-1]

all_ok = True

QUERIES = [
    ("CQ-C1_article_to_norms_grounded.rq", "CQ-C1  article -> grounded norms", 61, "materialised",
     ""),
    ("CQ-C2_uniform_grounding.rq", "CQ-C2  uniform grounding (0 = pass)", 0, "materialised",
     ""),
    ("CQ-C3_bearer.rq", "CQ-C3  obligation -> bearer", 34, "materialised",
     ""),
    ("CQ-C4_referenced_actor.rq", "CQ-C4  obligation -> referenced actor", 4, "plain",
     ""),
    ("CQ-C5_domain_concept.rq", "CQ-C5  obligation -> disclosed concept", 5, "plain",
     ""),
    ("CQ-C5x_cross_article_basis.rq", "CQ-C5x cross-article basis (Point-join)", 2, "materialised",
     ""),
    ("CQ-C7_temporal.rq", "CQ-C7  temporal triggers", 21, "materialised",
     ""),
]

for fname, label, expected, regime, note in QUERIES:
    q = open(os.path.join(QDIR, fname), encoding='utf-8').read()
    src = g if regime == "materialised" else g_plain
    rows = list(src.query(q))
    ok = (len(rows) == expected)
    all_ok = all_ok and ok
    print("=== %s ===" % label)
    print("    file=%s  regime=%s  rows=%d  expected=%d  -> %s"
          % (fname, regime, len(rows), expected, "PASS" if ok else "CHECK"))
    for r in rows:
        print("      " + "  ".join(short(x) for x in r))
    print()

print("=== CQ-C6  provenance / review (mode split) ===")
c6 = list(g.query(open(os.path.join(QDIR, "CQ-C6_provenance_review.rq"), encoding='utf-8').read()))
n_direct    = sum(1 for r in c6 if str(r["mode"]) == "direct")
n_inherited = sum(1 for r in c6 if str(r["mode"]) == "inherited")
n_total     = len(c6)
c6_ok = (n_direct == 46 and n_inherited == 89 and n_total == 135)
all_ok = all_ok and c6_ok
print("    file=CQ-C6_provenance_review.rq  regime=materialised")
print("    direct=%d (expected 46)  inherited=%d (expected 89)  total=%d (expected 135)  -> %s"
      % (n_direct, n_inherited, n_total, "PASS" if c6_ok else "CHECK"))
print()

def is_art12(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art12") or "12-" in l

def check(name, actual, expected):
    global all_ok
    ok = (actual == expected)
    all_ok = all_ok and ok
    print("    [FIXTURE] %-58s actual=%s  expected=%s  -> %s"
          % (name, actual, expected, "PASS" if ok else "CHECK"))
    return ok

print("=== Art-12 fixture checks (materialised graph) ===")
print("    (Art-12 node = ex: subject whose localname startswith 'art12' or contains '12-')")

htl = list(g.triples((None, GK.hasTimeLimit, None)))
check("gdprkg:hasTimeLimit edges", len(htl), 5)

gpt = list(g.triples((None, GK.grantsPermissionTo, None)))
check("gdprkg:grantsPermissionTo edges", len(gpt), 6)
gpt_objs = set(o for _, _, o in gpt)
check("gdprkg:grantsPermissionTo objects all = ex:actor-controller",
      (len(gpt_objs) == 1 and EX["actor-controller"] in gpt_objs), True)

rp12 = [(s, o) for s, p, o in g.triples((None, GK.referencesProvision, None)) if is_art12(s)]
check("gdprkg:referencesProvision edges on Art-12 subjects", len(rp12), 49)

for pr in ("disclosedToDataSubject", "disclosesConcept", "notApplicableIf", "hasLegalEffect"):
    n = [(s, o) for s, p, o in g.triples((None, GK[pr], None)) if is_art12(s)]
    check("forbidden gdprkg:%s on Art-12 nodes" % pr, len(n), 0)

perms = sorted(set(s for s in g.subjects(RDF.type, GK.Permission) if str(s).startswith(DATA)))
need = [GK.Permission, GK.PrimaryNormativeUnit, GK.NormativeElement, GK.GroundedConcept]
perm_all4 = sum(1 for p in perms if all((p, RDF.type, t) in g for t in need))
check("ex: Permission instances", len(perms), 6)
check("ex: Permission instances inferring all 4 types "
      "{Permission,PrimaryNormativeUnit,NormativeElement,GroundedConcept}", perm_all4, 6)

nothing = list(g.subjects(RDF.type, OWL.Nothing))
check("owl:Nothing members", len(nothing), 0)

subjects = set(g.subjects())
dangling = set(o for _, _, o in g
               if isinstance(o, rdflib.URIRef) and str(o).startswith(DATA) and o not in subjects)
check("dangling ex: object IRIs (never a subject across the closed graph)", len(dangling), 0)
print()

print("=" * 68)
if all_ok:
    print("ALL ART-12 CERTIFICATION CHECKS MATCH expected_results.md, Article 12")
    sys.exit(0)
else:
    print("MISMATCH: see rows above")
    sys.exit(1)

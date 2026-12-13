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
ART14 = os.path.join(ROOT, 'articles', 'art14.ttl')
kg_root.require(TBOX, ART13, ART6, ART12, ART14)
kg_root.provenance(ROOT, TBOX)
QDIR = os.path.join(ROOT, 'cq_sparql')

GDPRKG = "https://w3id.org/gdprkg#"
DATA   = "https://w3id.org/gdprkg/data#"
GK  = rdflib.Namespace(GDPRKG)
EX  = rdflib.Namespace(DATA)
RDF = rdflib.RDF
OWL = rdflib.OWL

g_plain = rdflib.Graph()
for f in (TBOX, ART13, ART6, ART12, ART14):
    g_plain.parse(f, format='turtle')
print("[LOAD] gdpr_kg.ttl + art13.ttl + art6.ttl + art12.ttl + art14.ttl -> %d triples (pre-closure)"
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
VERBOSE = ("-v" in sys.argv or "--verbose" in sys.argv)

QUERIES = [
    ("CQ-C1_article_to_norms_grounded.rq", "CQ-C1  article -> grounded norms", 102, "materialised",
     ""),
    ("CQ-C2_uniform_grounding.rq", "CQ-C2  uniform grounding (0 = pass)", 0, "materialised",
     ""),
    ("CQ-C3_bearer.rq", "CQ-C3  obligation -> bearer", 58, "materialised",
     ""),
    ("CQ-C4_referenced_actor.rq", "CQ-C4  obligation -> referenced actor", 9, "plain",
     ""),
    ("CQ-C5_domain_concept.rq", "CQ-C5  obligation -> disclosed concept", 11, "plain",
     ""),
    ("CQ-C5x_cross_article_basis.rq", "CQ-C5x cross-article basis (Point-join)", 4, "materialised",
     ""),
    ("CQ-C7_temporal.rq", "CQ-C7  temporal triggers (frozen label filter)", 44, "materialised",
     ""),
    ("CQ-A1_art13_coverage.rq", "CQ-A1  obligations + grounding (unscoped)", 58, "materialised",
     ""),
    ("CQ-A3_conditional_duties.rq", "CQ-A3  conditional duties (Art 13/14)", 111, "materialised",
     ""),
    ("CQ-A4_art13_exemption.rq", "CQ-A4  exemptions, grouped (unscoped)", 8, "materialised",
     ""),
    ("CQ-A5_art14_exemptions.rq", "CQ-A5  Art-14 exemptions -> defeated duties", 92, "materialised",
     ""),
    ("CQ-A6_art14_remaining_obligation.rq", "CQ-A6  duty surviving the 14(5)(b) exemption", 1, "materialised",
     ""),
    ("CQ-A8_art14_timing.rq", "CQ-A8  Art-14 timing (fixed + event)", 66, "materialised",
     ""),
    ("CQ-B1_lawful_bases.rq", "CQ-B1  lawful bases (REGRESSION)", 6, "materialised",
     ""),
    ("CQ-B2_basis_conditions.rq", "CQ-B2  basis -> condition (REGRESSION)", 3, "materialised",
     ""),
    ("CQ-B3_basis_in_union_or_ms_law.rq", "CQ-B3  bases needing Union/MS law (REGRESSION)", 2, "materialised",
     ""),
    ("CQ-B4_li_public_authority_exclusion.rq", "CQ-B4  LI public-authority carve-out (REGRESSION)", 1, "materialised",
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
    if VERBOSE or not ok or len(rows) <= 12:
        for r in rows:
            print("      " + "  ".join(short(x) for x in r))
    else:
        print("      (%d rows suppressed; re-run with -v to print them)" % len(rows))
    print()

print("=== CQ-C6  provenance / review (mode split) ===")
c6 = list(g.query(open(os.path.join(QDIR, "CQ-C6_provenance_review.rq"), encoding='utf-8').read()))
n_direct    = sum(1 for r in c6 if str(r["mode"]) == "direct")
n_inherited = sum(1 for r in c6 if str(r["mode"]) == "inherited")
n_total     = len(c6)
c6_ok = (n_direct == 70 and n_inherited == 258 and n_total == 328)
all_ok = all_ok and c6_ok
print("    file=CQ-C6_provenance_review.rq  regime=materialised")
print("    direct=%d (expected 70)  inherited=%d (expected 258)  total=%d (expected 328)  -> %s"
      % (n_direct, n_inherited, n_total, "PASS" if c6_ok else "CHECK"))
print()

def is_art14(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art14") or "14-" in l

def is_art12(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art12") or "12-" in l

def check(name, actual, expected):
    global all_ok
    ok = (actual == expected)
    all_ok = all_ok and ok
    print("    [FIXTURE] %-64s actual=%s  expected=%s  -> %s"
          % (name, actual, expected, "PASS" if ok else "CHECK"))
    return ok

print("=== Art-14 fixture checks (materialised graph unless noted) ===")
print("    (Art-14 node = ex: subject whose localname startswith 'art14' or contains '14-')")

art14_obl = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Obligation)) if is_art14(s))
art14_cnd = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Condition)) if is_art14(s))
art14_exc = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Exception)) if is_art14(s))
check("Art-14 Obligation instances", len(art14_obl), 24)
check("Art-14 Condition instances", len(art14_cnd), 12)
check("Art-14 Exception instances", len(art14_exc), 4)

para_of = {}
for o in art14_obl:
    prov = list(g_plain.objects(o, GK.groundedIn))
    assert len(prov) == 1, "obligation %s has %d groundedIn edges" % (short(o), len(prov))
    p = ln(prov[0])
    para_of[o] = p.split('-')[1]
for p, exp in (("p1", 9), ("p2", 13), ("p3", 0), ("p4", 1), ("p5", 1)):
    check("Art-14 obligations grounded in paragraph %s" % p,
          sum(1 for v in para_of.values() if v == p), exp)

htl_all = list(g_plain.triples((None, GK.hasTimeLimit, None)))
check("gdprkg:hasTimeLimit edges on Art-14 subjects",
      len([1 for s, _, _ in htl_all if is_art14(s)]), 22)
check("gdprkg:hasTimeLimit edges, COMBINED (5 art12 + 22 art14)", len(htl_all), 27)
check("gdprkg:hasTimeLimit distinct strings on Art-14 subjects (one shared 14(3)(a) string)",
      len(set(o for s, _, o in htl_all if is_art14(s))), 1)

check("gdprkg:appliesIf edges on Art-14 subjects",
      len([1 for s, _, _ in g_plain.triples((None, GK.appliesIf, None)) if is_art14(s)]), 54)
check("gdprkg:hasException edges on Art-14 subjects (23 obligations x 4 grounds)",
      len([1 for s, _, _ in g_plain.triples((None, GK.hasException, None)) if is_art14(s)]), 92)

d2ds = list(g_plain.triples((None, GK.disclosedToDataSubject, None)))
check("gdprkg:disclosedToDataSubject on Art-14 subjects",
      len([1 for s, _, _ in d2ds if is_art14(s)]), 23)
check("gdprkg:disclosedToDataSubject COMBINED (21 art13 + 23 art14)", len(d2ds), 44)
check("gdprkg:disclosedToDataSubject objects all = ex:actor-data-subject",
      set(o for _, _, o in d2ds) == {EX["actor-data-subject"]}, True)

dc = list(g_plain.triples((None, GK.disclosesConcept, None)))
check("gdprkg:disclosesConcept on Art-14 subjects", len([1 for s, _, _ in dc if is_art14(s)]), 6)
check("gdprkg:disclosesConcept COMBINED (5 art13 + 6 art14)", len(dc), 11)

ra = list(g_plain.triples((None, GK.referencesActor, None)))
check("gdprkg:referencesActor on Art-14 subjects", len([1 for s, _, _ in ra if is_art14(s)]), 5)
check("gdprkg:referencesActor COMBINED (3 art13 + 1 art12 + 5 art14)", len(ra), 9)

rp = list(g_plain.triples((None, GK.referencesProvision, None)))
def _is_scope(s, o):
    return ((s, RDF.type, GK.Exception) in g_plain
            and ((o, RDF.type, GK.Paragraph) in g_plain
                 or (o, RDF.type, GK.Point) in g_plain))

check("gdprkg:referencesProvision CITATIONS on Art-14 subjects UNCHANGED at 11",
      len([1 for s, _, o in rp if is_art14(s) and not _is_scope(s, o)]), 11)
check("gdprkg:referencesProvision scope edges on Art-14 subjects",
      len([1 for s, _, o in rp if is_art14(s) and _is_scope(s, o)]), 16)
check("gdprkg:referencesProvision on Art-14 subjects, TOTAL",
      len([1 for s, _, _ in rp if is_art14(s)]), 27)
check("gdprkg:referencesProvision on Art-12 subjects (UNCHANGED by the rewire)",
      len([1 for s, _, _ in rp if is_art12(s)]), 49)

rolb = list(g_plain.triples((None, GK.reliesOnLegalBasis, None)))
check("gdprkg:reliesOnLegalBasis COMBINED (2 art13 + 2 art14)", len(rolb), 4)
check("gdprkg:reliesOnLegalBasis on Art-14 subjects",
      len([1 for s, _, _ in rolb if is_art14(s)]), 2)

n = len([1 for s, _, _ in g_plain.triples((None, GK.hasLegalEffect, None)) if is_art14(s)])
check("forbidden gdprkg:hasLegalEffect on Art-14 nodes (unchanged, still 0)", n, 0)

nai14 = [(s, o) for s, _, o in g_plain.triples((None, GK.notApplicableIf, None)) if is_art14(s)]
check("gdprkg:notApplicableIf on Art-14 nodes (the 23 collection-source edges)",
      len(nai14), 23)
check("all 23 are gdprkg:Obligation subjects",
      all((s, RDF.type, GK.Obligation) in g_plain for s, _ in nai14), True)
check("all 23 target the ONE shared node ex:cond-collected-from-data-subject",
      {short(o) for _, o in nai14} == {"ex:cond-collected-from-data-subject"}, True)
check("notApplicableIf on a gdprkg:LegalBasis - MUST be 0",
      len([1 for s, _, _ in g_plain.triples((None, GK.notApplicableIf, None))
           if (s, RDF.type, GK.LegalBasis) in g_plain]), 0)
check("ex:obl-art14-5-b-protective-measures is NOT among them (outside the 14(1)-(4) scope)",
      not any(short(s) == "ex:obl-art14-5-b-protective-measures" for s, _ in nai14), True)

check("gdprkg:grantsPermissionTo edges (REGRESSION, art12)",
      len(list(g_plain.triples((None, GK.grantsPermissionTo, None)))), 6)
check("ex: gdprkg:Permission instances (REGRESSION, art12)",
      len(set(s for s in g.subjects(RDF.type, GK.Permission) if str(s).startswith(DATA))), 6)
check("Art-14 gdprkg:Permission instances (Art 14 grants no discretionary power)",
      len([1 for s in g.subjects(RDF.type, GK.Permission) if is_art14(s)]), 0)

check("ex:ref-art89 typed gdprkg:ReferencedProvision (the ONE new stub)",
      (EX["ref-art89"], RDF.type, GK.ReferencedProvision) in g_plain, True)
check("ex:ref-art89 in-edges (referencesProvision from exc-art14-5-b)",
      len(list(g_plain.subjects(GK.referencesProvision, EX["ref-art89"]))), 1)
check("ex:concept-data-category typed gdprkg:DataCategory (canonical node)",
      (EX["concept-data-category"], RDF.type, GK.DataCategory) in g_plain, True)
check("ex:concept-data-category INFERS gdprkg:DisclosableConcept (range of disclosesConcept)",
      (EX["concept-data-category"], RDF.type, GK.DisclosableConcept) in g, True)
check("ex:concept-data-category is NOT a GroundedConcept",
      (EX["concept-data-category"], RDF.type, GK.GroundedConcept) in g, False)
check("ex:actor-personal-data-source typed gdprkg:Actor_PersonalDataSource",
      (EX["actor-personal-data-source"], RDF.type, GK.Actor_PersonalDataSource) in g_plain, True)
check("ex:actor-personal-data-source INFERS gdprkg:Actor (range of referencesActor)",
      (EX["actor-personal-data-source"], RDF.type, GK.Actor) in g, True)

canon = sorted(set(s for s in g_plain.subjects()
                   if isinstance(s, rdflib.URIRef) and str(s).startswith(DATA)
                   and (ln(s).startswith("concept-") or ln(s).startswith("actor-")
                        or ln(s).startswith("ref-"))))
check("canonical concept-/actor-/ref- nodes carrying an article suffix (must be 0)",
      len([c for c in canon if ln(c).endswith("-art13") or ln(c).endswith("-art14")
           or ln(c).endswith("-art12") or ln(c).endswith("-art6")]), 0)
check("ex:concept-* canonical nodes (6 reused-from-art13 + 1 minted)",
      len([c for c in canon if ln(c).startswith("concept-")]), 7)
check("ex:actor-* canonical nodes (5 reused-from-art13 + 1 minted)",
      len([c for c in canon if ln(c).startswith("actor-")]), 6)

refart14 = EX["ref-art14"]
occurrences = (len(list(g_plain.triples((refart14, None, None))))
               + len(list(g_plain.triples((None, None, refart14)))))
check("ex:ref-art14 occurrences anywhere in the 5-file union (REWIRED AWAY -> 0)",
      occurrences, 0)
check("ex:art14 referencesProvision in-edges from art12.ttl (obl-12-1-form, obl-12-5-free, perm-12-7-icons)",
      len([1 for s in g_plain.subjects(GK.referencesProvision, EX["art14"]) if is_art12(s)]), 3)

check("owl:Nothing members", len(list(g.subjects(RDF.type, OWL.Nothing))), 0)

subjects = set(g.subjects())
dangling = sorted(set(o for _, _, o in g
                      if isinstance(o, rdflib.URIRef) and str(o).startswith(DATA)
                      and o not in subjects))
if dangling:
    print("    [FIXTURE] dangling ex: IRIs found: %s" % ", ".join(short(d) for d in dangling))
check("dangling ex: object IRIs (never a subject across the closed graph)",
      len(dangling), 0)
print()

print("=" * 72)
if all_ok:
    print("ALL ART-14 CHECKS MATCH THE PRE-RUN PREDICTIONS IN expected_results.md, Article 14")
    sys.exit(0)
else:
    print("MISMATCH: see rows above.")
    sys.exit(1)

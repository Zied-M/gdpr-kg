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
ART46 = os.path.join(ROOT, 'articles', 'art46.ttl')
kg_root.require(TBOX, ART13, ART6, ART12, ART14, ART46)
kg_root.provenance(ROOT, TBOX)
QDIR = os.path.join(ROOT, 'cq_sparql')

GDPRKG = "https://w3id.org/gdprkg#"
DATA   = "https://w3id.org/gdprkg/data#"
GK  = rdflib.Namespace(GDPRKG)
EX  = rdflib.Namespace(DATA)
RDF = rdflib.RDF
RDFS = rdflib.RDFS
OWL = rdflib.OWL

g_plain = rdflib.Graph()
for f in (TBOX, ART13, ART6, ART12, ART14, ART46):
    g_plain.parse(f, format='turtle')
print("[LOAD] gdpr_kg + art13 + art6 + art12 + art14 + art46 -> %d triples (pre-closure)"
      % len(g_plain))
print("[LOAD] NOT loaded (by design): ../fixtures/art46_scenarios.ttl (non-normative demonstrator)")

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
    ("CQ-C1_article_to_norms_grounded.rq", "CQ-C1  article -> grounded norms", 107, "materialised",
     ""),
    ("CQ-C2_uniform_grounding.rq", "CQ-C2  uniform grounding (0 = pass)", 0, "materialised",
     ""),
    ("CQ-C3_bearer.rq", "CQ-C3  obligation -> bearer", 59, "materialised",
     ""),
    ("CQ-C4_referenced_actor.rq", "CQ-C4  obligation -> referenced actor", 9, "plain",
     ""),
    ("CQ-C5_domain_concept.rq", "CQ-C5  obligation -> disclosed concept", 11, "plain",
     ""),
    ("CQ-C5x_cross_article_basis.rq", "CQ-C5x cross-article basis (Point-join)", 4, "materialised",
     ""),
    ("CQ-C7_temporal.rq", "CQ-C7  temporal triggers (frozen label filter)", 44, "materialised",
     ""),
    ("CQ-A1_art13_coverage.rq", "CQ-A1  obligations + grounding (unscoped)", 59, "materialised",
     ""),
    ("CQ-A3_conditional_duties.rq", "CQ-A3  conditional duties", 112, "materialised",
     ""),
    ("CQ-A4_art13_exemption.rq", "CQ-A4  exemptions, grouped (unscoped)", 8, "materialised",
     ""),
    ("CQ-A5_art14_exemptions.rq", "CQ-A5  Art-14 exemptions -> defeated duties (REGRESSION)", 92, "materialised",
     ""),
    ("CQ-A6_art14_remaining_obligation.rq", "CQ-A6  duty surviving 14(5)(b) (REGRESSION)", 1, "materialised",
     ""),
    ("CQ-A8_art14_timing.rq", "CQ-A8  Art-14 timing (REGRESSION)", 66, "materialised",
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
c6_ok = (n_direct == 80 and n_inherited == 262 and n_total == 342)
all_ok = all_ok and c6_ok
print("    file=CQ-C6_provenance_review.rq  regime=materialised")
print("    direct=%d (expected 80)  inherited=%d (expected 262)  total=%d (expected 342)  -> %s"
      % (n_direct, n_inherited, n_total, "PASS" if c6_ok else "CHECK"))
print()

def is_art46(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art46") or "46-" in l

def is_art12(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art12") or "12-" in l

def is_art13(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art13") or "13-" in l

def is_art14(node):
    if not isinstance(node, rdflib.URIRef) or not str(node).startswith(DATA):
        return False
    l = ln(node)
    return l.startswith("art14") or "14-" in l

def check(name, actual, expected):
    global all_ok
    ok = (actual == expected)
    all_ok = all_ok and ok
    print("    [FIXTURE] %-68s actual=%s  expected=%s  -> %s"
          % (name, actual, expected, "PASS" if ok else "CHECK"))
    return ok

print("=== Art-46 fixture checks (plain graph unless noted) ===")
print("    (Art-46 node = ex: subject whose localname startswith 'art46' or contains '46-')")

a46_obl  = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Obligation)) if is_art46(s))
a46_perm = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Permission)) if is_art46(s))
a46_mech = sorted(s for s in set(g_plain.subjects(RDF.type, GK.TransferMechanism)) if is_art46(s))
a46_cnd  = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Condition)) if is_art46(s))
a46_exc  = sorted(s for s in set(g_plain.subjects(RDF.type, GK.Exception)) if is_art46(s))
check("Art-46 Obligation instances", len(a46_obl), 1)
check("Art-46 Permission instances", len(a46_perm), 1)
check("Art-46 TransferMechanism instances", len(a46_mech), 8)
check("Art-46 Condition instances", len(a46_cnd), 4)
check("Art-46 Exception instances", len(a46_exc), 0)

mech_points = sorted(ln(p) for m in a46_mech for p in g_plain.objects(m, GK.groundedIn))
check("Art-46 mechanisms grounded in 8 DISTINCT points", len(set(mech_points)), 8)
check("Art-46 mechanism grounding points are exactly 46(2)(a)-(f) + 46(3)(a)-(b)",
      mech_points == ['art46-p2-a', 'art46-p2-b', 'art46-p2-c', 'art46-p2-d',
                      'art46-p2-e', 'art46-p2-f', 'art46-p3-a', 'art46-p3-b'], True)

ps = list(g_plain.triples((None, GK.providesSafeguard, None)))
check("gdprkg:providesSafeguard edges", len(ps), 8)
check("gdprkg:providesSafeguard objects ALL = ex:concept-safeguard (canonical shared node)",
      set(o for _, _, o in ps) == {EX["concept-safeguard"]}, True)
check("every TransferMechanism infers gdprkg:GroundedConcept",
      all((m, RDF.type, GK.GroundedConcept) in g for m in a46_mech), True)
check("NO TransferMechanism infers gdprkg:PrimaryNormativeUnit",
      any((m, RDF.type, GK.PrimaryNormativeUnit) in g for m in a46_mech), False)
check("NO TransferMechanism infers gdprkg:NormativeElement (seeAlso, not referencesProvision)",
      any((m, RDF.type, GK.NormativeElement) in g for m in a46_mech), False)

nai = list(g_plain.triples((None, GK.notApplicableIf, None)))
check("gdprkg:notApplicableIf edges, WHOLE UNION (1 art46 + 23 art14)", len(nai), 24)
nai46 = [(x, o) for x, _, o in nai if short(x) == "ex:perm-46-1-transfer"]
check("Art-46 notApplicableIf edges on ex:perm-46-1-transfer",
      len(nai46), 1)
check("that edge's object is ex:cond-46-1-adequacy-decision-exists",
      [short(o) for _, o in nai46] == ["ex:cond-46-1-adequacy-decision-exists"], True)
check("Collection-source notApplicableIf edges, all subjects are art14 Obligations",
      all(short(x).startswith("ex:obl-art14") for x, _, o in nai if short(x) != "ex:perm-46-1-transfer"), True)
check("Collection-source notApplicableIf edges all target ex:cond-collected-from-data-subject",
      all(short(o) == "ex:cond-collected-from-data-subject" for x, _, o in nai if short(x) != "ex:perm-46-1-transfer"), True)
check("notApplicableIf on a gdprkg:LegalBasis - MUST be 0",
      len([1 for x, _, _ in nai if (x, RDF.type, GK.LegalBasis) in g_plain]), 0)
check("the 46(1) Permission infers NormativeElement",
      (EX["perm-46-1-transfer"], RDF.type, GK.NormativeElement) in g, True)

gpt = list(g_plain.triples((None, GK.grantsPermissionTo, None)))
a46_gpt = [(s, o) for s, _, o in gpt if is_art46(s)]
check("gdprkg:grantsPermissionTo on Art-46 subjects", len(a46_gpt), 2)
check("Art-46 permission bearers = {controller, processor}",
      set(short(o) for _, o in a46_gpt) == {"ex:actor-controller", "ex:actor-processor"}, True)
check("gdprkg:grantsPermissionTo COMBINED (6 art12 + 2 art46)", len(gpt), 8)
check("gdprkg:Permission instances COMBINED",
      len(set(s for s in g.subjects(RDF.type, GK.Permission) if str(s).startswith(DATA))), 7)

ioo = list(g_plain.triples((None, GK.imposesObligationOn, None)))
check("imposesObligationOn -> ex:actor-supervisory-authority",
      len([1 for _, _, o in ioo if o == EX["actor-supervisory-authority"]]), 1)
check("imposesObligationOn -> ex:actor-controller UNCHANGED at 58",
      len([1 for _, _, o in ioo if o == EX["actor-controller"]]), 58)

check("gdprkg:appliesIf on Art-46 subjects (2 on the Permission + 1 on the Obligation)",
      len([1 for s, _, _ in g_plain.triples((None, GK.appliesIf, None)) if is_art46(s)]), 3)
rp = list(g_plain.triples((None, GK.referencesProvision, None)))
check("gdprkg:referencesProvision on Art-46 subjects (the other 5 use seeAlso)",
      len([1 for s, _, _ in rp if is_art46(s)]), 2)
check("rdfs:seeAlso from Art-46 mechanisms to stubs",
      len([1 for s, _, o in g_plain.triples((None, RDFS.seeAlso, None))
           if is_art46(s) and str(o).startswith(DATA)]), 5)

for pr, lbl in (("hasLegalEffect", "LegalEffect not used"),
                ("disclosesConcept", "not a disclosure article"),
                ("disclosedToDataSubject", "not a disclosure article"),
                ("hasTimeLimit", "no deadline in Art 46"),
                ("referencesActor", "the supervisory authority is the BEARER, not a referenced actor")):
    n = len([1 for s, _, _ in g_plain.triples((None, GK[pr], None)) if is_art46(s)])
    check("expected-ABSENT gdprkg:%s on Art-46 nodes (%s)" % (pr, lbl), n, 0)
check("gdprkg:LegalEffect instances, WHOLE UNION",
      len(set(g.subjects(RDF.type, GK.LegalEffect))), 0)
check("gdprkg:LegalBasis instances, WHOLE UNION (unchanged at 6; a 7th = the forbidden typing)",
      len(set(s for s in g.subjects(RDF.type, GK.LegalBasis) if str(s).startswith(DATA))), 6)

stubs = sorted(set(s for s in g_plain.subjects(RDF.type, GK.ReferencedProvision)))
check("ReferencedProvision individuals COMBINED (17 - 1 rewired away + 5 new)", len(stubs), 21)
for st in ("ref-art45-3", "ref-art93-2", "ref-art40", "ref-art42", "ref-art63"):
    check("new stub ex:%s declared" % st, (EX[st], RDF.type, GK.ReferencedProvision) in g_plain, True)
check("ex:ref-art47 REUSED, declared exactly ONCE across the union (zero duplicate stubs)",
      len(list(g_plain.triples((EX["ref-art47"], RDF.type, GK.ReferencedProvision)))), 1)
check("ex:actor-processor typed gdprkg:Processor (instance mint, NOT a TBox change)",
      (EX["actor-processor"], RDF.type, GK.Processor) in g_plain, True)
check("ex:actor-processor INFERS gdprkg:Actor", (EX["actor-processor"], RDF.type, GK.Actor) in g, True)

canon = sorted(set(s for s in g_plain.subjects()
                   if isinstance(s, rdflib.URIRef) and str(s).startswith(DATA)
                   and (ln(s).startswith("concept-") or ln(s).startswith("actor-"))))
check("ex:concept-* canonical nodes (UNCHANGED at 7; Art 46 minted none)",
      len([c for c in canon if ln(c).startswith("concept-")]), 7)
check("ex:actor-* canonical nodes (6 + ex:actor-processor)",
      len([c for c in canon if ln(c).startswith("actor-")]), 7)
check("canonical concept-/actor- nodes carrying an article suffix (must be 0)",
      len([c for c in canon if any(ln(c).endswith(x) for x in
           ("-art13", "-art14", "-art12", "-art6", "-art46"))]), 0)

refart46 = EX["ref-art46"]
occurrences = (len(list(g_plain.triples((refart46, None, None))))
               + len(list(g_plain.triples((None, None, refart46)))))
check("ex:ref-art46 occurrences anywhere in the 6-file union (REWIRED AWAY -> 0)", occurrences, 0)
a46_in = sorted(short(s) for s in g_plain.subjects(GK.referencesProvision, EX["art46"]))
check("ex:art46 referencesProvision in-edges (the rewire, from the other side)", len(a46_in), 2)
check("ex:art46 in-edge subjects are the two 1(f) Conditions",
      a46_in == ["ex:cond-13-1-f-transfer-safeguarded", "ex:cond-14-1-f-transfer-safeguarded"], True)
def _is_scope(s, o):
    return ((s, RDF.type, GK.Exception) in g_plain
            and ((o, RDF.type, GK.Paragraph) in g_plain
                 or (o, RDF.type, GK.Point) in g_plain))

check("referencesProvision CITATIONS on Art-13 subjects UNCHANGED at 8",
      len([1 for s, _, o in rp if is_art13(s) and not _is_scope(s, o)]), 8)
check("referencesProvision scope edges on Art-13 subjects",
      len([1 for s, _, o in rp if is_art13(s) and _is_scope(s, o)]), 3)
check("referencesProvision on Art-13 subjects, TOTAL",
      len([1 for s, _, _ in rp if is_art13(s)]), 11)
check("referencesProvision on Art-12 subjects UNCHANGED at 49",
      len([1 for s, _, _ in rp if is_art12(s)]), 49)
check("referencesProvision CITATIONS on Art-14 subjects UNCHANGED at 11",
      len([1 for s, _, o in rp if is_art14(s) and not _is_scope(s, o)]), 11)
check("referencesProvision scope edges on Art-14 subjects",
      len([1 for s, _, o in rp if is_art14(s) and _is_scope(s, o)]), 16)
check("referencesProvision on Art-14 subjects, TOTAL",
      len([1 for s, _, _ in rp if is_art14(s)]), 27)

check("no scenario-fixture IRIs present",
      len([1 for s in set(g_plain.subjects())
           if isinstance(s, rdflib.URIRef) and str(s).startswith("https://w3id.org/gdprkg/scenario#")]), 0)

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

print("=" * 76)
if all_ok:
    print("ALL ART-46 CHECKS MATCH THE PRE-RUN PREDICTIONS IN expected_results.md, Article 46")
    sys.exit(0)
else:
    print("MISMATCH: see rows above.")
    sys.exit(1)

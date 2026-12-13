#!/usr/bin/env python3
"""verify.py: reproduce the verification gate of the GDPR knowledge graph.

    python verify.py               # every leg
    python verify.py --source      # source gate: grounding offsets resolve into pinned EUR-Lex text
    python verify.py --shacl       # pySHACL conformance and accept/reject fixtures
    python verify.py --cq          # SPARQL competency questions under OWL 2 RL
    python verify.py --reasoner    # headless HermiT consistency
    python verify.py --eval        # evaluation/ digests (pre-registrations, instruments, outputs)

Exit code 0 iff every requested leg passes.

The reasoner leg strips owl:imports so HermiT can run offline, which means the external
vocabularies (DPV, PROV-O, GDPRtEXT, ELI) are not loaded. Consistency with imports
resolved was checked in Protege; this leg is a regression check.
"""
import subprocess, sys, os

ROOT  = os.path.dirname(os.path.abspath(__file__))
TBOX  = os.path.join(ROOT, 'ontology', 'gdpr_kg.ttl')
SHAPES= os.path.join(ROOT, 'ontology', 'shapes.ttl')
ARTS  = [os.path.join(ROOT, 'articles', f'art{n}.ttl') for n in (13, 6, 12, 14, 46)]
FIX   = [(os.path.join(ROOT,'ontology','shacl_test','data_conformant.ttl'),    True),
         (os.path.join(ROOT,'ontology','shacl_test','data_nonconformant.ttl'), False)]
RUNNERS = ['run_owlrl_art6.py', 'run_owlrl_art12.py', 'run_owlrl_art14.py',
           'run_owlrl_art46.py']

def leg_source():
    print('== Source gate (grounding offsets against the pinned EUR-Lex text) ==')
    p = subprocess.run([sys.executable, '-B', os.path.join(ROOT, 'sources', 'g0_source_gate.py')],
                       capture_output=True, text=True)
    for line in (p.stdout or '').splitlines():
        if line.startswith(('grounding links resolved', 'provisions:', 'grounded items')):
            print('  ' + line)
    print(f'  exit={p.returncode} -> {"PASS" if p.returncode == 0 else "FAIL"}')
    if p.returncode:
        sys.stderr.write(p.stdout[-3000:] + p.stderr[-2000:])
    return p.returncode == 0


def _load(*paths):
    from rdflib import Graph
    g = Graph()
    for p in paths:
        g.parse(p, format='turtle')
    return g

def leg_shacl():
    from pyshacl import validate
    print('== SHACL conformance (pySHACL) ==')
    shapes = _load(SHAPES)
    ok = True
    for a in ARTS:
        c, _, _ = validate(_load(TBOX, a), shacl_graph=shapes, advanced=True)
        print(f'  {os.path.basename(a):24s} Conforms: {c}')
        ok &= c
    c, _, _ = validate(_load(TBOX, *ARTS), shacl_graph=shapes, advanced=True)
    print(f'  {"COMBINED (5 articles)":24s} Conforms: {c}')
    ok &= c
    for path, expected in FIX:
        c, _, _ = validate(_load(TBOX, path), shacl_graph=shapes, advanced=True)
        good = (c == expected)
        print(f'  {os.path.basename(path):24s} Conforms: {c}  expected: {expected}  -> '
              f'{"PASS" if good else "FAIL"}')
        ok &= good
    return ok

def cq_verdict(stdout):
    """Score a runner on what it printed, independently of its exit code.

    A runner passes only if it prints a verdict line of the form 'ALL ... MATCH ...'
    and no 'MISMATCH' and no '-> CHECK' row. A missing verdict line is a FAIL.

    Returns (ok, line_to_show).
    """
    lines = [l.strip() for l in stdout.splitlines() if l.strip()]
    bad = [l for l in lines if 'MISMATCH' in l or '-> CHECK' in l]
    if bad:
        return False, bad[0]
    good = [l for l in lines
            if l.startswith('ALL ') and 'MATCH' in l and 'MISMATCH' not in l]
    if not good:
        return False, '(no verdict line printed -- runner output not scoreable)'
    return True, good[-1]

def leg_cq():
    print('== Competency questions (SPARQL under OWL 2 RL materialisation) ==')
    ok = True
    cqdir = os.path.join(ROOT, 'cq_sparql')
    for r in RUNNERS:
        p = subprocess.run([sys.executable, r], cwd=cqdir,
                           capture_output=True, text=True)
        said_ok, verdict = cq_verdict(p.stdout or '')
        good = (p.returncode == 0) and said_ok
        print(f'  {r:24s} exit={p.returncode}  verdict={"OK" if said_ok else "BAD"}  '
              f'-> {"PASS" if good else "FAIL"}  {verdict[:88]}')
        if not good:
            if p.returncode == 0 and not said_ok:
                print(f'[verify.py] {r} exited 0 but its own output does not '
                      f'certify a match; scoring FAIL.', file=sys.stderr)
            sys.stderr.write(p.stdout[-3000:] + p.stderr[-2000:])
        ok &= good
    return ok

def leg_reasoner():
    print('== Reasoner consistency (HermiT, headless, imports stripped) ==')
    from rdflib import OWL
    from owlready2 import World, sync_reasoner_hermit, Nothing
    import tempfile
    g = _load(TBOX, *ARTS)
    stripped = list(g.triples((None, OWL.imports, None)))
    for t in stripped:
        g.remove(t)
    tmp = os.path.join(tempfile.mkdtemp(), 'union.owl')
    g.serialize(tmp, format='xml')
    print(f'  stripped {len(stripped)} owl:imports (external vocabularies not loaded)')
    w = World()
    onto = w.get_ontology('file://' + tmp).load()
    try:
        with onto:
            sync_reasoner_hermit(w, debug=0)
    except Exception as e:
        print(f'  HermiT: INCONSISTENT or failed -> {type(e).__name__}: {e}')
        return False
    unsat = [c for c in onto.classes() if Nothing in c.is_a]
    print(f'  HermiT: consistent; unsatisfiable classes: {len(unsat)}')
    return len(unsat) == 0

def leg_eval():
    """Not a gate leg: checks every digest in evaluation/*/*.sha256 (sha256sum format)."""
    import glob, hashlib
    print('== Evaluation integrity (pre-registration and instrument digests) ==')
    ok = True
    for sidecar in sorted(glob.glob(os.path.join(ROOT, 'evaluation', '*', '*.sha256'))):
        lines = open(sidecar, encoding='utf-8').read().splitlines()
        pairs = [(h, n.lstrip('*')) for h, n in (l.split(None, 1) for l in lines if l.strip())]
        for want, name in pairs:
            path = os.path.join(os.path.dirname(sidecar), name)
            got = hashlib.sha256(open(path, 'rb').read()).hexdigest() if os.path.exists(path) else 'missing'
            ok &= got == want
            print(f'  {"OK  " if got == want else "FAIL"} {os.path.relpath(path, ROOT)}')
    return ok

def main():
    args = set(sys.argv[1:])
    legs = [('--source', leg_source), ('--shacl', leg_shacl), ('--cq', leg_cq), ('--reasoner', leg_reasoner),
            ('--eval', leg_eval)]
    chosen = [(f, fn) for f, fn in legs if f in args] or legs
    results = []
    for flag, fn in chosen:
        results.append((flag, fn()))
        print()
    print('== SUMMARY ==')
    for flag, r in results:
        print(f'  {flag:12s} {"PASS" if r else "FAIL"}')
    return 0 if all(r for _, r in results) else 1

if __name__ == '__main__':
    sys.exit(main())

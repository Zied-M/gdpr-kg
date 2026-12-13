#!/usr/bin/env python3
"""Source gate: every provision's oa:start/oa:end offsets resolve into its digest-pinned source text.

  leg 1  source integrity: each sources/art<N>.txt hashes to the sha256 pinned in SOURCE.json
  leg 2  resolution: every expected target carries one oa:start and one oa:end within the file
  leg 3  manifest agreement: those offsets equal char_start/char_end in art<N>.units.json

The denominator (128 grounding links over 64 source targets) is pinned in g0-expected.json
and is never recounted from the graph.

    python sources/g0_source_gate.py
    python sources/g0_source_gate.py --text art14-p5-a     # print the text a unit resolves to

Exit: 0 pass, 1 resolution failure, 2 missing input, 3 source integrity failure.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', 'cq_sparql'))
import kg_root

from rdflib import Graph, Namespace, RDF, XSD
from rdflib.namespace import SKOS

GDPRKG = Namespace("https://w3id.org/gdprkg#")
OA = Namespace("http://www.w3.org/ns/oa#")
ARTICLES = [6, 12, 13, 14, 46]

GROUNDING_CLASSES = ('Paragraph', 'Point')
PROVISION_CLASSES = ('Article',) + GROUNDING_CLASSES

INTEGER_TYPES = {XSD.integer, XSD.nonNegativeInteger, XSD.int, XSD.long,
                 XSD.short, XSD.positiveInteger, XSD.unsignedInt,
                 XSD.unsignedLong, XSD.unsignedShort}

EXIT_OK = 0
EXIT_RESOLUTION = 1
EXIT_MISSING_INPUT = kg_root.EXIT_MISSING_INPUT
EXIT_SOURCE = 3

MANIFEST = 'sources/g0-expected.json'
SOURCE_JSON = 'sources/SOURCE.json'

def manifest_path(root, argv):
    """--manifest=<path> overrides <root>/sources/g0-expected.json.

    The expected set belongs to the GATE, not to the tree being measured, so
    the current gate can be pointed at an older checkout without writing a file
    into it.
    """
    for i, a in enumerate(argv):
        if a == '--manifest' and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith('--manifest='):
            return a.split('=', 1)[1]
    return os.path.join(root, *MANIFEST.split('/'))

def load_manifest(path):
    """The fixed expected set. Not derived from the graph -- that is the point.

    Missing manifest is EXIT 2, not a silently-recounted denominator: a gate
    that cannot find the thing it measures against has not passed.
    """
    kg_root.require(path)
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)

def load_units(root, art):
    with open(kg_root.require(os.path.join(
            root, 'sources', 'art%d.units.json' % art)), encoding='utf-8') as fh:
        return json.load(fh)['units']

def load_text(root, art):
    with open(kg_root.require(os.path.join(
            root, 'sources', 'art%d.txt' % art)), encoding='utf-8') as fh:
        return fh.read()

def source_gate(root, out=sys.stdout):
    """Leg 1. Run first: if a source file moved, every offset is meaningless."""
    path = kg_root.require(os.path.join(root, *SOURCE_JSON.split('/')))
    with open(path, encoding='utf-8') as fh:
        src = json.load(fh)
    pinned = {a['article']: a for a in src['articles']}
    out.write("\n[LEG 1 -- SOURCE INTEGRITY, exit %d on failure]\n" % EXIT_SOURCE)
    bad = []
    for art in ARTICLES:
        rec = pinned.get(art)
        p = kg_root.require(os.path.join(root, 'sources', 'art%d.txt' % art))
        got = kg_root.sha256(p)
        text = load_text(root, art)
        if rec is None:
            bad.append((art, 'not pinned in %s' % SOURCE_JSON))
        elif got != rec['sha256']:
            bad.append((art, 'sha256 %s, pinned %s' % (got[:16], rec['sha256'][:16])))
        elif len(text) != rec['char_length']:
            bad.append((art, 'length %d, pinned %d' % (len(text), rec['char_length'])))
        else:
            up = kg_root.require(os.path.join(
                root, 'sources', 'art%d.units.json' % art))
            with open(up, encoding='utf-8') as fh:
                um = json.load(fh)
            if um.get('sha256') != rec['sha256']:
                bad.append((art, 'units.json sha256 %s, source %s'
                            % (str(um.get('sha256'))[:16], rec['sha256'][:16])))
            elif um.get('char_length') != rec['char_length']:
                bad.append((art, 'units.json char_length %s, source %d'
                            % (um.get('char_length'), rec['char_length'])))
            else:
                out.write("  art%-3d  %d chars  sha256=%s  OK (units.json "
                          "agrees)\n" % (art, len(text), got[:16]))
    for art, why in bad:
        out.write("  [SOURCE FAIL] art%d: %s\n" % (art, why))
    out.write("  verdict: %s\n" % ('PASS' if not bad else 'FAIL'))
    return not bad

def collect(root):
    """Rows for offset-bearing nodes, plus groundedIn in-degrees.

    A target with no pointer produces no row, so rows alone cannot show it is
    missing; the in-degree map plus the manifest can.
    """
    rows = []
    indeg = {}
    required = set()
    noted = []
    for art in ARTICLES:
        g = Graph()
        g.parse(kg_root.require(
            os.path.join(root, 'articles', 'art%d.ttl' % art)), format='turtle')
        units = {u['unit_id']: u for u in load_units(root, art)}
        text = load_text(root, art)
        for cls in GROUNDING_CLASSES:
            for sub in g.subjects(RDF.type, GDPRKG[cls]):
                required.add(('art%d' % art, str(sub).split('#')[-1]))
        for cls in PROVISION_CLASSES:
            for sub in g.subjects(RDF.type, GDPRKG[cls]):
                if list(g.objects(sub, SKOS.note)):
                    noted.append(('art%d' % art, str(sub).split('#')[-1]))
        for _s, _p, o in g.triples((None, GDPRKG.groundedIn, None)):
            key = ('art%d' % art, str(o).split('#')[-1])
            indeg[key] = indeg.get(key, 0) + 1
        subjects = set(g.subjects(OA.start, None)) | set(g.subjects(OA.end, None))
        for s in subjects:
            local = str(s).split('#')[-1]
            starts = [o for o in g.objects(s, OA.start)]
            ends = [o for o in g.objects(s, OA.end)]
            rows.append({
                'article': 'art%d' % art,
                'provision': local,
                'starts': starts,
                'ends': ends,
                'unit': units.get(local),
                'units': units,
                'textlen': len(text),
            })
    return rows, indeg, required, noted

def grounding_census(root, out=sys.stdout):
    """Descriptive RDF-union census; never used to move the pinned denominator."""
    graph = Graph()
    for art in ARTICLES:
        graph.parse(os.path.join(root, 'articles', 'art%d.ttl' % art), format='turtle')
    links = set(graph.subject_objects(GDPRKG.groundedIn))
    subjects = {s for s, _ in links}
    targets = {o for _, o in links}
    multiple = sum(len(set(graph.objects(s, GDPRKG.groundedIn))) > 1 for s in subjects)
    out.write("grounded items: %d; grounding links: %d; source targets: %d; "
              "items with multiple sources: %d\n"
              % (len(subjects), len(links), len(targets), multiple))

def _as_int(vals):
    """Exactly one integer-typed literal. Anything else is a defect.

    The datatype is asserted, not inferred from int() succeeding: int() accepts a
    plain "0" string literal.
    """
    if len(vals) != 1:
        return None, 'expected 1 value, found %d' % len(vals)
    dt = getattr(vals[0], 'datatype', None)
    if dt not in INTEGER_TYPES:
        return None, ('datatype %s, expected an XSD integer type'
                      % (str(dt).split('#')[-1] if dt else 'none (plain literal)'))
    try:
        return int(vals[0]), None
    except (TypeError, ValueError):
        return None, 'not an integer: %r' % (vals[0],)

def score(rows, unnamed):
    """Legs 2 and 3, per node.

    resolved | resolved-listed (unnamed target, weaker match) | unresolvable
    (leg 2 failed) | drifted (resolves, wrong range -- the status a two-leg
    gate cannot produce) | no-pointer."""
    listed = {(u['article'], u['provision']) for u in unnamed}
    for r in rows:
        key = (r['article'], r['provision'])
        start, err_s = _as_int(r['starts'])
        end, err_e = _as_int(r['ends'])
        r['start'], r['end'] = start, end
        if start is None or end is None:
            r['status'] = 'unresolvable'
            r['diagnosis'] = 'oa:start %s; oa:end %s' % (err_s or 'ok', err_e or 'ok')
            continue
        if not (0 <= start <= end <= r['textlen']):
            r['status'] = 'unresolvable'
            r['diagnosis'] = ('range %d:%d outside 0..%d'
                              % (start, end, r['textlen']))
            continue
        unit = r['unit']
        if unit is not None:
            if start == unit['char_start'] and end == unit['char_end']:
                r['status'], r['diagnosis'] = 'resolved', '-'
            else:
                r['status'] = 'drifted'
                r['diagnosis'] = ('graph %d:%d, units.json %d:%d'
                                  % (start, end, unit['char_start'],
                                     unit['char_end']))
            continue
        if key not in listed:
            r['status'] = 'unresolvable'
            r['diagnosis'] = ('no source unit named %s, and it is not in '
                              'offset_gate.unnamed_targets' % r['provision'])
            continue
        hit = [u['unit_id'] for u in r['units'].values()
               if u['char_start'] == start and u['char_end'] == end]
        if hit:
            r['status'] = 'resolved-listed'
            r['diagnosis'] = 'offsets match unit %s' % ', '.join(sorted(hit))
        else:
            r['status'] = 'drifted'
            r['diagnosis'] = ('range %d:%d matches no unit in this article'
                              % (start, end))
    return rows

def unnamed_gate(rows, unnamed, out=sys.stdout):
    """The set of nodes with no same-unit_id unit is gated, not inferred."""
    listed = {(u['article'], u['provision']) for u in unnamed}
    live = {(r['article'], r['provision']) for r in rows if r['unit'] is None}
    out.write("\n[unnamed targets -- nodes whose IRI local name is not a unit_id]\n")
    for art, prov in sorted(listed):
        why = next(u.get('reason', '-') for u in unnamed
                   if (u['article'], u['provision']) == (art, prov))
        out.write("  %-8s %-22s %s\n" % (art, prov, why))
    ok = True
    for art, prov in sorted(live - listed):
        out.write("  [FAIL] %-8s %-22s carries offsets, has no source unit, and "
                  "is NOT enumerated\n" % (art, prov))
        ok = False
    for art, prov in sorted(listed - live):
        out.write("  [FAIL] %-8s %-22s is enumerated but no such offset-bearing "
                  "node exists\n" % (art, prov))
        ok = False
    out.write("  verdict: %s (%d enumerated)\n"
              % ('PASS' if ok else 'FAIL', len(listed)))
    return ok

def structure(indeg, manifest, out=sys.stdout):
    """Live grounding in-degree vs the manifest. A drift here is the expected
    set being stale, not a pointer being wrong -- correct it deliberately."""
    expect = {(t['article'], t['provision']): t['nodes']
              for t in manifest['normalised_gate']['targets']}
    live = {k: v for k, v in indeg.items() if v > 0}
    drift = []
    for k in sorted(set(expect) | set(live)):
        e, a = expect.get(k, 0), live.get(k, 0)
        if e != a:
            drift.append((k, e, a))
    if drift:
        out.write("\n[STRUCTURE] the live grounding structure disagrees with %s\n"
                  % MANIFEST)
        for (art, prov), e, a in drift:
            what = ('not in the manifest' if e == 0 else
                    'no longer a grounding target' if a == 0 else
                    'in-degree changed')
            out.write("    %-8s %-22s expected %2d  live %2d   (%s)\n"
                      % (art, prov, e, a, what))
        out.write("    Correct the manifest deliberately, or restore the graph. "
                  "The gate does not recount.\n")
    return drift

def report(rows, manifest, out=sys.stdout):
    """Legs 2 and 3 scored against the pinned denominator: deleting a pointer
    lowers the numerator and leaves the total alone.

    The manifest key total_nodes counts grounding links, not unique subjects;
    several provisions can support one shared subject.
    """
    targets = manifest['normalised_gate']['targets']
    total_links = manifest['normalised_gate']['total_nodes']
    by_prov = {(r['article'], r['provision']): r for r in rows}
    counts = {k: 0 for k in ('resolved', 'resolved-listed', 'drifted',
                             'unresolvable', 'no-pointer')}
    scored = []
    for t in targets:
        r = by_prov.get((t['article'], t['provision']))
        scored.append({
            'article': t['article'], 'provision': t['provision'],
            'nodes': t['nodes'],
            'status': 'no-pointer' if r is None else r['status'],
            'diagnosis': ('no oa:start / oa:end in the graph' if r is None
                          else r['diagnosis']),
            'range': ('-' if r is None or r.get('start') is None
                      else '%d:%d' % (r['start'], r['end'])),
        })
    for r in scored:
        counts[r['status']] += 1
    ok_status = ('resolved', 'resolved-listed')
    resolved = sum(r['nodes'] for r in scored if r['status'] in ok_status)
    out.write("\n[LEGS 2+3 -- RESOLUTION and MANIFEST AGREEMENT, exit %d on "
              "failure]\n" % EXIT_RESOLUTION)
    out.write("%-8s %-20s %-16s %5s  %-12s %s\n"
              % ('article', 'provision', 'status', 'links', 'range',
                 'diagnosis'))
    out.write('-' * 76 + '\n')
    for r in scored:
        if r['status'] == 'resolved':
            continue
        out.write("%-8s %-20s %-16s %5d  %-12s %s\n"
                  % (r['article'], r['provision'], r['status'], r['nodes'],
                     r['range'], r['diagnosis']))
    tset = {(t['article'], t['provision']) for t in targets}
    extra = [r for r in rows if (r['article'], r['provision']) not in tset]
    extra_bad = [r for r in extra if r['status'] not in ok_status]
    out.write("\n[non-target provisions -- offset-bearing, outside the pinned target list and "
              "outside the pinned denominator]\n")
    out.write("  scored: %d   failing: %d\n" % (len(extra), len(extra_bad)))
    for r in extra_bad:
        out.write("  [FAIL] %-8s %-20s %-16s %s\n"
                  % (r['article'], r['provision'], r['status'], r['diagnosis']))
    out.write("\nprovisions: %d resolved, %d resolved-listed, %d drifted, "
              "%d unresolvable, %d no-pointer\n"
              % (counts['resolved'], counts['resolved-listed'],
                 counts['drifted'], counts['unresolvable'],
                 counts['no-pointer']))
    out.write("grounding links resolved: %d/%d = %.1f%% (100%% required)\n"
              % (resolved, total_links,
                 100.0 * resolved / total_links if total_links else 0.0))
    out.write("  denominator %d is PINNED by %s over %d expected targets; "
              "it does not move.\n"
              % (total_links, MANIFEST,
                 manifest['normalised_gate']['grounding_targets']))
    return counts, resolved, total_links, extra_bad

def grounding_population(rows, required, manifest, out=sys.stdout):
    """Every Paragraph and Point carries a pointer, derived from the graph's own
    rdf:type rather than pinned as a count, so a new provision arriving without a
    pointer is caught. An Article is exempt by class: it is the file the offsets
    index. A Paragraph or Point that deliberately grounds nothing must be listed in
    offset_gate.exempt_provisions.
    """
    exempt = {(e['article'], e['provision']) for e in
              manifest.get('offset_gate', {}).get('exempt_provisions', [])}
    have = {(r['article'], r['provision']) for r in rows}
    missing = sorted(required - have - exempt)
    stale = sorted(exempt & have)
    out.write("\n" + "[grounding population -- every Paragraph/Point carries "
              "a pointer]\n")
    out.write("  required by rdf:type: %d   carrying a pair: %d   exempt: %d\n"
              % (len(required), len(required & have), len(exempt)))
    for art, prov in missing:
        out.write("  [FAIL] %-8s %-22s is a Paragraph/Point with no oa:start / "
                  "oa:end and is not in offset_gate.exempt_provisions\n"
                  % (art, prov))
    for art, prov in stale:
        out.write("  [FAIL] %-8s %-22s is enumerated exempt but carries a "
                  "pointer\n" % (art, prov))
    ok = not missing and not stale
    out.write("  verdict: %s\n" % ('PASS' if ok else 'FAIL'))
    return ok

def note_gate(noted, out=sys.stdout):
    """No skos:note on a provision node: provision text is carried only as offsets
    into the pinned source, never as a stored copy.
    """
    out.write("\n[skos:note on provision nodes: must be none]\n")
    for art, prov in sorted(noted):
        out.write("  [FAIL] %-8s %-22s carries skos:note. Legal text lives in "
                  "the source file; commentary goes in rdfs:comment or "
                  "skos:scopeNote.\n" % (art, prov))
    out.write("  found: %d   verdict: %s\n"
              % (len(noted), 'PASS' if not noted else 'FAIL'))
    return not noted

def population(rows, manifest, out=sys.stdout):
    """The offset-bearing population is pinned; non-target nodes contribute
    nothing to the denominator, so without this deleting one is invisible."""
    spec = manifest.get('offset_gate', {})
    want = spec.get('expected_offset_pairs')
    out.write("\n[offset population]\n")
    out.write("  nodes carrying oa:start / oa:end: %d  (manifest: %s)\n"
              % (len(rows), want if want is not None else 'not pinned'))
    ok = want is None or len(rows) == want
    if not ok:
        out.write("  [FAIL] the offset-bearing population changed. Correct the "
                  "manifest deliberately, or restore the graph.\n")
    out.write("  verdict: %s\n" % ('PASS' if ok else 'FAIL'))
    return ok

def show_text(root, argv, out=sys.stdout):
    """Resolve offsets to text. The mitigation for losing the literal."""
    want = None
    for i, a in enumerate(argv):
        if a == '--text' and i + 1 < len(argv):
            want = argv[i + 1]
        elif a.startswith('--text='):
            want = a.split('=', 1)[1]
    if not want:
        out.write("[USAGE] --text <unit-id | art<N>>\n")
        return EXIT_RESOLUTION
    m = re.match(r'^art(\d+)', want)
    if not m:
        out.write("[USAGE] --text takes a unit id (art13-p1-a) or an article "
                  "(art13); got %r\n" % want)
        return EXIT_RESOLUTION
    art = int(m.group(1))
    if art not in ARTICLES:
        out.write("[USAGE] article %d is not in this corpus (%s)\n"
                  % (art, ', '.join('art%d' % a for a in ARTICLES)))
        return EXIT_RESOLUTION
    text = load_text(root, art)
    units = load_units(root, art)
    g = Graph()
    g.parse(kg_root.require(
        os.path.join(root, 'articles', 'art%d.ttl' % art)), format='turtle')
    live = {}
    for s in set(g.subjects(OA.start, None)):
        st = list(g.objects(s, OA.start))
        en = list(g.objects(s, OA.end))
        if len(st) == 1 and len(en) == 1:
            live[str(s).split('#')[-1]] = (int(st[0]), int(en[0]))
    by_id = {u['unit_id']: u for u in units}
    picked = ([want] if want in by_id or want in live
              else [u['unit_id'] for u in units])
    if want not in by_id and want not in live and want != 'art%d' % art:
        out.write("[not found] %r is neither a unit id nor art%d\n" % (want, art))
        return EXIT_RESOLUTION
    out.write("[source] sources/art%d.txt  (%d chars)\n" % (art, len(text)))
    for uid in picked:
        rng = live.get(uid)
        src = 'graph'
        if rng is None:
            u = by_id.get(uid)
            if u is None:
                continue
            rng, src = (u['char_start'], u['char_end']), 'units.json'
        out.write("\n%-20s %d:%d  (from %s)\n" % (uid, rng[0], rng[1], src))
        out.write("  %s\n" % text[rng[0]:rng[1]])
    return EXIT_OK

_TRAILER_PROV = re.compile(
    r'provisions:\s*(\d+) exact,\s*(\d+) abridged,\s*(\d+) mismatch,\s*'
    r'(\d+) no-anchor')
_TRAILER_NODES = re.compile(
    r'grounded nodes resolved:\s*(\d+)/(\d+)\s*=\s*([\d.]+)%')

def main():
    root = kg_root.resolve_root()
    argv = kg_root.strip_root_args()
    if any(a == '--text' or a.startswith('--text=') for a in argv):
        return show_text(root, argv)
    mpath = os.path.normpath(manifest_path(root, argv))
    manifest = load_manifest(mpath)
    print("[MANIFEST] %s" % mpath)
    print("           sha256=%s" % kg_root.sha256(mpath))
    print("[ROOT]     %s" % root)

    source_ok = source_gate(root)
    rows, indeg, required, noted = collect(root)
    unnamed = manifest.get('offset_gate', {}).get('unnamed_targets', [])
    rows = score(rows, unnamed)
    counts, _resolved, _total, extra_bad = report(rows, manifest)
    grounding_census(root)
    drift = structure(indeg, manifest)
    named_ok = unnamed_gate(rows, unnamed)
    pop_ok = population(rows, manifest)
    grounded_ok = grounding_population(rows, required, manifest)
    notes_ok = note_gate(noted)

    resolution_ok = (counts['drifted'] == 0 and counts['unresolvable'] == 0
                     and counts['no-pointer'] == 0 and not extra_bad
                     and not drift and named_ok and pop_ok and grounded_ok
                     and notes_ok)
    print("\n===== G0 VERDICT =====")
    print("  leg 1  source integrity:       %s"
          % ('PASS' if source_ok else 'FAIL'))
    print("  legs 2+3  resolution/manifest: %s"
          % ('PASS' if resolution_ok else 'FAIL'))
    if not resolution_ok:
        print("  exit %d -- resolution. (Source integrity %s; 1 outranks 3.)"
              % (EXIT_RESOLUTION,
                 'also failed' if not source_ok else 'passed'))
        return EXIT_RESOLUTION
    if not source_ok:
        print("  exit %d -- source integrity." % EXIT_SOURCE)
        return EXIT_SOURCE
    print("  exit %d" % EXIT_OK)
    return EXIT_OK

if __name__ == '__main__':
    sys.exit(main())

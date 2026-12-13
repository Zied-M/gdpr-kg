"""Recompute the structural figures the article reports about the graph.

    python -B results/graph_statistics.py

Each line prints the figure and the value stated in the article; the script exits 1 if
any differs. The grounding-link figures (128 links, 127 items, 64 targets) come from the
source gate: python sources/g0_source_gate.py.
"""
import os
import sys

from rdflib import Graph, Namespace, OWL, RDF, URIRef

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "evaluation", "study1_2_followup"))
import stores  # noqa: E402
import reach  # noqa: E402

G = Namespace("https://w3id.org/gdprkg#")
EX = "https://w3id.org/gdprkg/data#"
RIGHTS = {f"ref-art{n}" for n in range(15, 23)}


def graph_counts():
    g = Graph()
    for f in ["ontology/gdpr_kg.ttl"] + [f"articles/art{a}.ttl" for a in (6, 12, 13, 14, 46)]:
        g.parse(os.path.join(ROOT, f), format="turtle")
    typed = lambda c: {s for s in g.subjects(RDF.type, G[c])}
    obl, perm = typed("Obligation"), typed("Permission")
    tbox = Graph().parse(os.path.join(ROOT, "ontology", "gdpr_kg.ttl"), format="turtle")
    classes = {s for s in tbox.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)}
    refs = list(g.subject_objects(G.referencesProvision))
    to_ph = [o for _, o in refs if (o, RDF.type, G.ReferencedProvision) in g]
    return {
        "obligations": len(obl),
        "permissions": len(perm),
        "conditions": len(typed("Condition")),
        "exceptions": len(typed("Exception")),
        "rights": len(typed("Right")),
        "classes in the ontology": len(classes),
        "classes from external vocabularies": sum(1 for c in classes if not str(c).startswith(str(G))),
        "obligations naming their bearer": len({s for s in g.subjects(G.imposesObligationOn, None)} & obl),
        "duty and permission records with provenance": len({s for s in g.subjects(G.hasProvenance, None)} & (obl | perm)),
        "cross-references": len(refs),
        "cross-references ending at placeholders": len(to_ph),
        "of which toward the data-subject rights (Arts 15-22)": sum(1 for o in to_ph if str(o).replace(EX, "") in RIGHTS),
    }


def study_counts():
    """Over Articles 12, 13, 14 and 46, the four articles used in the studies."""
    c, g = stores.load()
    rel = sum(len(d["relations"]) for d in g.duties.values())
    cross = exposed = 0
    for did, d in g.duties.items():
        own = d["grounded_in"]
        t = stores.TextStore(c, g, int(own[0].split("-")[0][3:]))
        units = set(own)
        for u in own:
            _, prov = t.get_conditions(c.units[u]["label"])
            units |= set(prov["units_text"])
        spans, _ = reach.surfaced_sets([{"provenance": {"units_text": sorted(units)}}], c)
        for r in g.cross_provision_relations(did):
            cross += 1
            exposed += any(reach.covered(u, c, spans) for u in r["grounded_in"])
    return {
        "paragraphs and points in the study articles": len(c.units),
        "duty-bearing provisions": len(g.by_unit),
        "provisions bundling several duties": sum(1 for ds in g.by_unit.values() if len(ds) > 1),
        "duty-qualification links": rel,
        "links to a qualification in another paragraph or point": cross,
        "of those, exposed by the text follow-up": exposed,
    }


ARTICLE = {
    "obligations": 59, "permissions": 7, "conditions": 39, "exceptions": 8, "rights": 0,
    "classes in the ontology": 87, "classes from external vocabularies": 34,
    "obligations naming their bearer": 59, "duty and permission records with provenance": 66,
    "cross-references": 97, "cross-references ending at placeholders": 57,
    "of which toward the data-subject rights (Arts 15-22)": 41,
    "paragraphs and points in the study articles": 87, "duty-bearing provisions": 47,
    "provisions bundling several duties": 15, "duty-qualification links": 258,
    "links to a qualification in another paragraph or point": 223,
    "of those, exposed by the text follow-up": 40,
}

if __name__ == "__main__":
    got = {**graph_counts(), **study_counts()}
    bad = 0
    for k, want in ARTICLE.items():
        ok = got[k] == want
        bad += not ok
        print(f"  {'OK  ' if ok else 'DIFF'} {k:56s} {got[k]:>5}   (article: {want})")
    sys.exit(1 if bad else 0)

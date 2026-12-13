"""Figure 2 of the article: one Article 14 duty through the two follow-up interfaces.

Left: what the text follow-up (TextStore.get_conditions) returns for Article 14(1)(a),
the paragraph's opening words and its neighbouring points. Right: what the graph
follow-up (GraphStore.get_conditions) returns for the same duty, its seven links.
The links are read from the study store so the figure cannot drift from the graph.

    python -B evaluation/study3_full_article/plot_trace.py fig2_trace.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "study3_full_article"))
import stores

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DUTY = "obl-art14-1-a-controller-identity"
SHORT = {
    "cond-collected-from-data-subject": "collected from the data subject",
    "cond-14-3-b-first-communication": "at the first communication",
    "cond-14-3-c-first-disclosure": "at the first disclosure",
    "exc-art14-5-a-already-has-info": "already has the information",
    "exc-art14-5-b-impossible-disproportionate": "impossible or disproportionate",
    "exc-art14-5-c-laid-down-by-law": "laid down by law",
    "exc-art14-5-d-professional-secrecy": "professional secrecy",
}
INK, MUTED, RULE = "#1a1a1a", "#6b6a66", "#b9b8b3"
FILL = {"text": "#f1efe8", "cond": "#e6f1fb", "exc": "#faece7", "duty": "#eeedfe"}
EDGE = {"text": "#888780", "cond": "#185fa5", "exc": "#993c1d", "duty": "#534ab7"}

def cite(unit):
    """art14-p5-a -> 14(5)(a)"""
    parts = unit.replace("art", "").split("-")
    return parts[0] + "".join("(%s)" % p.lstrip("p") for p in parts[1:])

def box(ax, x, y, w, h, kind, title, sub=None, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6",
                                facecolor=FILL[kind], edgecolor=EDGE[kind], linewidth=0.8))
    if sub:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=fs,
                fontweight="bold", color=INK)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=fs - 1,
                color=MUTED)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs, color=INK)

def panel(ax, x, y, w, h, title):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                                facecolor="none", edgecolor=RULE, linewidth=0.8,
                                linestyle=(0, (4, 3))))
    ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="center", fontsize=8.5,
            fontweight="bold", color=INK)

def main(dst):
    _, graph = stores.load()
    duty = graph.duties[DUTY]
    rels = duty["relations"]
    assert set(r["relation_id"] for r in rels) == set(SHORT), "graph links changed"
    order = list(SHORT)
    rels = sorted(rels, key=lambda r: order.index(r["relation_id"]))

    fig, ax = plt.subplots(figsize=(7.0, 3.5), facecolor="white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")

    box(ax, 16, 42, 68, 7, "duty", "Duty: provide the identity and contact details of the controller",
        "Article 14(1)(a)", fs=8)
    for x_from, x_to in ((38, 20), (62, 70)):
        ax.annotate("", xy=(x_to, 37.3), xytext=(x_from, 42),
                    arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9))

    panel(ax, 1, 1, 38, 36, "Text follow-up returns passages")
    box(ax, 4, 23.5, 32, 7.5, "text", "Article 14(1), opening words",
        "states the collection condition")
    box(ax, 4, 13.5, 32, 7.5, "text", "Article 14(1)(b) to (f)", "the neighbouring points")
    ax.text(20, 8.4, "Not returned: Article 14(3) and 14(5),", ha="center", va="center",
            fontsize=7.5, color=INK)
    ax.text(20, 5.4, "which hold the timing and the exceptions", ha="center",
            va="center", fontsize=7.5, color=INK)

    panel(ax, 42, 1, 57, 36, "Graph follow-up returns the duty's links")
    y = 28.6
    for r in rels:
        kind = "exc" if r["kind"] == "hasException" else "cond"
        ax.text(44, y + 1.7, r["kind"], ha="left", va="center", fontsize=7, color=EDGE[kind],
                family="monospace")
        box(ax, 58.5, y, 27, 3.4, kind, SHORT[r["relation_id"]], fs=7.5)
        ax.text(86.5, y + 1.7, ", ".join(cite(u) for u in r["grounded_in"]), ha="left",
                va="center", fontsize=7.5, color=INK)
        y -= 4.2
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(dst, dpi=300)

if __name__ == "__main__":
    main(sys.argv[1])

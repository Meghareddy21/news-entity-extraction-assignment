"""Draw the Part B2 knowledge graph and save it as graph.png.

Colours: Article = blue, Person = green, Organization = orange, Location = purple.
Organizations that appear in the same article as the chosen person get a red outline.
Run:  python draw_graph.py            (or: python draw_graph.py "Li Wei")
"""
import sys
import textwrap
import matplotlib
matplotlib.use("Agg")                       # draw straight to a file, no window needed
import matplotlib.pyplot as plt
from part_b import sample_graph, orgs_mentioned_with

COLOURS = {"Article": "#4C78A8", "Person": "#54A24B", "Organization": "#F58518", "Location": "#B279A2"}
ROW_Y = {"Article": 6.6, "Person": 4.4, "Organization": 2.2, "Location": 0.0}   # top to bottom
X_GAP = 5.2


def layout(g):
    """Give every kind of node its own row, spread evenly left to right."""
    rows = {}
    for node, data in g.nodes(data=True):
        rows.setdefault(data["label"], []).append(node)
    pos = {}
    for label, nodes in rows.items():
        nodes = sorted(nodes)
        for i, node in enumerate(nodes):
            pos[node] = ((i - (len(nodes) - 1) / 2) * X_GAP, ROW_Y[label])
    return pos


def draw(person="Maria Gomez", out="graph.png"):
    g = sample_graph()
    pos = layout(g)
    hits = set(orgs_mentioned_with(g, person))
    fig, ax = plt.subplots(figsize=(15, 9))

    # edges first (so the boxes sit on top)
    for u, v, d in g.edges(data=True):
        ax.annotate("", xy=pos[v], xytext=pos[u], zorder=1,
                    arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.6, shrinkA=30, shrinkB=30,
                                    connectionstyle="arc3,rad=0.06"))
        mx, my = (pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2
        ax.text(mx, my, d["rel"], fontsize=9, ha="center", va="center", color="#222", zorder=2,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbb"))

    # nodes as coloured boxes with the full name inside
    for n, (x, y) in pos.items():
        label = g.nodes[n]["label"]
        hit = n in hits
        ax.text(x, y, textwrap.fill(n, 20), ha="center", va="center", fontsize=10, fontweight="bold",
                color="white", zorder=3,
                bbox=dict(boxstyle="round,pad=0.6", fc=COLOURS[label],
                          ec="red" if hit else "white", lw=4 if hit else 1.5))

    handles = [plt.Line2D([0], [0], marker="s", color="w", markerfacecolor=c, markersize=13, label=k)
               for k, c in COLOURS.items()]
    handles.append(plt.Line2D([0], [0], marker="s", color="w", markerfacecolor="white",
                              markeredgecolor="red", markeredgewidth=3, markersize=13,
                              label=f"Organization in the same article as {person}"))
    ax.legend(handles=handles, loc="lower right", fontsize=10, frameon=True)
    ax.set_title("Part B2 knowledge graph:  Person -worksAt-> Organization -locatedIn-> Location,"
                 "   Article -mentions-> Person / Organization", fontsize=12)
    ax.set_xlim(-8.2, 8.2); ax.set_ylim(-1.4, 7.8)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")


if __name__ == "__main__":
    draw(*sys.argv[1:2] or ["Maria Gomez"])

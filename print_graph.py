"""Prints the Part B2 graph as plain text (works in Command Prompt)."""
from part_b import sample_graph, orgs_mentioned_with

g = sample_graph()
KINDS = ["Article", "Person", "Organization", "Location"]


def kind(n):
    return g.nodes[n].get("label", "?")


print("PART B2 - KNOWLEDGE GRAPH (sample data)\n")
print("NODES")
for k in KINDS:
    names = [n for n in g.nodes if str(kind(n)).lower() == k.lower()]
    print(f"  {k:<13}: " + "; ".join(names))

print("\nEDGES  (from --[relationship]--> to)")
for u, v, rel in sorted(g.edges(data="rel"), key=lambda e: (e[2], e[0])):
    print(f"  {u}  --[{rel}]-->  {v}")

print("\nGRAPH AS A TREE (person -> organization -> location)")
for p in [n for n in g.nodes if str(kind(n)).lower() == "person"]:
    print(p)
    for _, o, rel in g.out_edges(p, data="rel"):
        if rel == "worksAt":
            print(f"  --[worksAt]--> {o}")
            for _, l, r2 in g.out_edges(o, data="rel"):
                if r2 == "locatedIn":
                    print(f"        --[locatedIn]--> {l}")

print("\nQUERY: organizations in the same article as 'Maria Gomez'")
for org, arts in sorted(orgs_mentioned_with(g, "Maria Gomez").items()):
    print(f"  {org}  <- {', '.join(arts)}")

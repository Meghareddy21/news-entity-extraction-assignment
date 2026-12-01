"""Part B: (1) evaluate an LLM entity extraction, (2) model articles as a graph and query it."""
import networkx as nx

# ----------------------------------------------------------------------------
# B1. Evaluation: precision / recall per entity type and overall
# ----------------------------------------------------------------------------
REFERENCE = {"people": {"Maria Gomez"},
             "organizations": {"Northwind Logistics"},
             "locations": {"Denver"}}
LLM_OUTPUT = {"people": {"Maria Gomez"},
              "organizations": {"Northwind Logistics", "Denver"},
              "locations": set()}


def prf(tp, fp, fn):
    """Precision, recall, F1. A ratio with a zero denominator is returned as None (undefined)."""
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)
          if precision and recall else (0.0 if precision is not None and recall is not None else None))
    return precision, recall, f1


def evaluate(reference, predicted):
    """Return per-type counts/scores and a micro-averaged overall score (typed, exact match)."""
    results, TP, FP, FN = {}, 0, 0, 0
    for kind in reference:
        tp = len(reference[kind] & predicted[kind])
        fp = len(predicted[kind] - reference[kind])
        fn = len(reference[kind] - predicted[kind])
        results[kind] = {"tp": tp, "fp": fp, "fn": fn, **dict(zip(("precision", "recall", "f1"), prf(tp, fp, fn)))}
        TP, FP, FN = TP + tp, FP + fp, FN + fn
    p, r, f1 = prf(TP, FP, FN)
    results["overall_micro"] = {"tp": TP, "fp": FP, "fn": FN, "precision": p, "recall": r, "f1": f1}
    # Same comparison ignoring the entity type: shows what a type-blind check would miss.
    flat_ref = set().union(*reference.values())
    flat_pred = set().union(*predicted.values())
    p2, r2, f2 = prf(len(flat_ref & flat_pred), len(flat_pred - flat_ref), len(flat_ref - flat_pred))
    results["overall_type_blind"] = {"precision": p2, "recall": r2, "f1": f2}
    return results


# ----------------------------------------------------------------------------
# B2. Knowledge graph
#   Person -worksAt-> Organization -locatedIn-> Location
#   Article -mentions-> Person | Organization
# ----------------------------------------------------------------------------
def build_graph(articles, employment, locations):
    """articles: {title: [entity names]}, employment: {(person, org)}, locations: {(org, location)}."""
    g = nx.MultiDiGraph()
    for title, mentioned in articles.items():
        g.add_node(title, label="Article")
        for name, label in mentioned:
            g.add_node(name, label=label)
            g.add_edge(title, name, rel="mentions")
    for person, org in employment:
        g.add_node(person, label="Person")
        g.add_node(org, label="Organization")
        g.add_edge(person, org, rel="worksAt")
    for org, place in locations:
        g.add_node(org, label="Organization")
        g.add_node(place, label="Location")
        g.add_edge(org, place, rel="locatedIn")
    return g


def orgs_mentioned_with(g, person):
    """All organizations mentioned in the same article as `person` (the person's own employer
    is included only if an article mentions it). Returns {organization: sorted article titles}."""
    found = {}
    for article, _, data in g.in_edges(person, data=True):
        if data["rel"] != "mentions" or g.nodes[article]["label"] != "Article":
            continue
        for _, target, edge in g.out_edges(article, data=True):
            if edge["rel"] == "mentions" and g.nodes[target]["label"] == "Organization":
                found.setdefault(target, set()).add(article)
    return {org: sorted(titles) for org, titles in sorted(found.items())}


CYPHER_QUERY = """\
MATCH (p:Person {name: $person})<-[:MENTIONS]-(a:Article)-[:MENTIONS]->(o:Organization)
RETURN o.name AS organization, collect(DISTINCT a.title) AS articles
ORDER BY organization;"""


def sample_graph():
    articles = {
        "Northwind Logistics Announces Denver Partnership": [
            ("Maria Gomez", "Person"), ("Northwind Logistics", "Organization")],
        "Logistics Leaders Meet at Industry Summit": [
            ("Maria Gomez", "Person"), ("Acme Freight", "Organization")],
        "Acme Freight Opens Hub": [("Acme Freight", "Organization"), ("Li Wei", "Person")],
    }
    employment = {("Maria Gomez", "Northwind Logistics"), ("Li Wei", "Acme Freight")}
    locations = {("Northwind Logistics", "Denver")}
    return build_graph(articles, employment, locations)


if __name__ == "__main__":
    import json
    import sys

    # python part_b.py b1  -> only B1;  python part_b.py b2  -> only B2;  no argument -> both
    which = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    if which in ("all", "b1"):
        print("B1. Evaluation")
        print(json.dumps(evaluate(REFERENCE, LLM_OUTPUT), indent=2, default=lambda x: None))
    if which in ("all", "b2"):
        if which == "all":
            print()
        print("B2. Organizations mentioned in the same article as 'Maria Gomez':")
        print(json.dumps(orgs_mentioned_with(sample_graph(), "Maria Gomez"), indent=2))
        print("\nCypher version:\n" + CYPHER_QUERY)

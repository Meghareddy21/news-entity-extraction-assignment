# News Article Entity Extraction – Assignment Solution

Python solution for a take-home assignment with two parts: (A) clean a list of news articles and count
articles per topic per calendar week, and (B) evaluate an LLM's entity extraction and model the entities
as a graph. Only the Python standard library, `networkx` and `pytest` are used.

## Run
```bash
pip install -r requirements.txt   # pytest, networkx, matplotlib
python part_a.py        # Part A output
python part_b.py        # Part B output (evaluation and graph query)
python draw_graph.py    # draws the Part B2 graph and saves graph.png
python -m pytest -q     # 7 tests
```

## Part A – Cleaning and weekly counts (`part_a.py`)

**Cleaning rules**
1. Dates are parsed from both `YYYY-MM-DD` and `MM/DD/YYYY` and stored as ISO dates.
2. Topics are trimmed and lower-cased (`Local` and `local` are the same topic).
3. Two articles are duplicates when the **normalized title** (case-insensitive, whitespace collapsed) and the **date** match. The first one is kept.

**Result (5 articles become 4)**

| Week (Mon–Sun) | Topic | Articles |
|---|---|---|
| 2026-07-27 to 2026-08-02 | local | 1 |
| 2026-08-03 to 2026-08-09 | business | 2 |
| 2026-08-03 to 2026-08-09 | sports | 1 |

**Assumptions**
- `08/01/2026` is read as **MM/DD/YYYY** (1 August 2026). That is the only reading that makes it a duplicate of `2026-08-01`, and the first row has the same title, so the data supports it. A real pipeline with mixed formats should record the source format instead of guessing.
- A "calendar week" is the ISO week, **Monday to Sunday**. 2026-08-01 is a Saturday, so it falls in the week starting 2026-07-27, and 2026-08-09 is a Sunday, so it falls in the week starting 2026-08-03. With a Sunday-start week, `2026-08-09` would move to a different week, so the week definition should be agreed with the stakeholder.
- Duplicates are judged on title **and** date. The same headline published on two different days is kept as two articles.

## Part B1 – Evaluating the LLM extraction (`part_b.py`)

Text: "Maria Gomez, CEO of Northwind Logistics, announced a partnership with the city of Denver."

| Entity type | TP | FP | FN | Precision | Recall |
|---|---|---|---|---|---|
| People | 1 | 0 | 0 | 1.00 | 1.00 |
| Organizations | 1 | 1 (Denver) | 0 | 0.50 | 1.00 |
| Locations | 0 | 0 | 1 (Denver) | undefined (0/0) | 0.00 |
| **Overall (micro, typed)** | 2 | 1 | 1 | **0.67** | **0.67** (F1 0.67) |

Notes on the numbers:
- Locations precision is 0/0 because the model predicted no locations. It is reported as undefined and not as 0 or 1.
- If the type is ignored (comparing only the set of names), the model scores **1.0 precision and 1.0 recall**. All three names were found, but one was given the wrong type. A type-blind metric hides this error.

**Which errors matter more?**
Both errors come from one mistake: Denver was labelled an Organization, not a Location. It is one false positive (precision) and one false negative (recall), but they do not cost the same:

- **The false positive matters more when the output feeds a knowledge graph or any automated action.** A wrong "Denver is an organization" creates a bad node, and it can create false edges such as `Maria Gomez –worksAt→ Denver` or `Denver –locatedIn→ ...`. Wrong facts spread silently to every query that uses the graph, and they are hard to find and remove later.
- **The false negative matters more when the goal is search or monitoring.** A missed location means a missing `locatedIn` link and a lost result for "news about Denver". The data is incomplete, but nothing in the graph is wrong, and it can be repaired later.
- **For this task (building a graph), I would weight precision higher,** and I would add a type check against a gazetteer (a list of known places) so that "Denver" cannot be an organization. In practice I would report precision and recall per entity type, never only one overall number.

## Part B2 – Graph model and query (`part_b.py`)

**Model**
```
(Person)-[:worksAt]->(Organization)-[:locatedIn]->(Location)
(Article)-[:mentions]->(Person | Organization)
```

**Query:** all organizations mentioned in the same article as a given person (Cypher):
```cypher
MATCH (p:Person {name: $person})<-[:MENTIONS]-(a:Article)-[:MENTIONS]->(o:Organization)
RETURN o.name AS organization, collect(DISTINCT a.title) AS articles
ORDER BY organization;
```
The same query runs in Python over a NetworkX graph (`orgs_mentioned_with`). For `Maria Gomez` on the sample data it returns:

| Organization | Articles |
|---|---|
| Acme Freight | Logistics Leaders Meet at Industry Summit |
| Northwind Logistics | Northwind Logistics Announces Denver Partnership |

**The graph** (`graph.png`, drawn by `draw_graph.py`). The articles and names are sample data I made up,
because the assignment only gave the relationship pattern. Organizations with a red outline are the answer to the query for Maria Gomez.

![Part B2 knowledge graph](graph.png)

```mermaid
flowchart TD
    A1[Article: Northwind Logistics Announces Denver Partnership] -->|mentions| P1[Person: Maria Gomez]
    A1 -->|mentions| O1[Organization: Northwind Logistics]
    A2[Article: Logistics Leaders Meet at Industry Summit] -->|mentions| P1
    A2 -->|mentions| O2[Organization: Acme Freight]
    A3[Article: Acme Freight Opens Hub] -->|mentions| P2[Person: Li Wei]
    A3 -->|mentions| O2
    P1 -->|worksAt| O1
    P2 -->|worksAt| O2
    O1 -->|locatedIn| L1[Location: Denver]
```

The query follows article mentions, not `worksAt` edges. A person's employer is included only if an article mentions it. `Li Wei` is not returned because no article mentions both people.

## Requirement checklist (from the assignment)

| Requirement | Where it is done |
|---|---|
| A: clean duplicate titles | `clean_articles` in `part_a.py` |
| A: clean inconsistent date formats | `parse_date` in `part_a.py` |
| A: articles per topic per calendar week | `weekly_topic_counts`, table above |
| B1: score precision and recall | `evaluate` in `part_b.py`, table above |
| B1: explain which errors matter more | section "Which errors matter more?" above |
| B2: graph with worksAt, locatedIn and mentions edges | `build_graph` in `part_b.py`, picture `graph.png` |
| B2: query for organizations in the same article as a person | `orgs_mentioned_with` and the Cypher query above |
| 3: share the GitHub link | the link to this repository |

## Files
```
graph.png                  picture of the Part B2 graph
draw_graph.py              draws graph.png
part_a.py                  cleaning and weekly counts
part_b.py                  evaluation, graph model and query
data/articles.json         the Part A input
tests/test_assignment.py   7 tests
requirements.txt
```
## Real outputs (run on my own computer)
- Part A: [outputs/part_a_output.txt](outputs/part_a_output.txt)
- Part B (B1 scores and B2 query): [outputs/part_b_output.txt](outputs/part_b_output.txt)
- Part B2 graph picture: see `graph.png` below
- Tests (7 passed): [outputs/tests_output.txt](outputs/tests_output.txt)

  ## Results (real output from running the code)

> **Note on sample data:** The assignment gave only the pattern, not real articles. The names and titles in Part B (Maria Gomez, Li Wei, Northwind Logistics, Acme Freight, Denver) and the example "reference" and "LLM output" lists are **made-up sample data** that I created to demonstrate the method.

### Part A: cleaned articles and weekly counts (`python part_a.py`)
```
Cleaned articles (5 -> 4):
  {'title': 'City Council Approves New Transit Line', 'topic': 'local', 'date': '2026-08-01'}
  {'title': 'Tech Firm Announces Layoffs', 'topic': 'business', 'date': '2026-08-03'}
  {'title': 'Regional Team Wins Championship', 'topic': 'sports', 'date': '2026-08-06'}
  {'title': 'Tech Firm Opens New Office', 'topic': 'business', 'date': '2026-08-09'}

Articles per topic per calendar week (Monday-Sunday):
week_start  week_end    topic     count
2026-07-27  2026-08-02  local     1
2026-08-03  2026-08-09  business  2
2026-08-03  2026-08-09  sports    1
```
Five articles became four because one was a duplicate (same title and same date written in two formats).

### Part B1: precision and recall (`python part_b.py`)
| Group | Correct (TP) | Wrong extra (FP) | Missed (FN) | Precision | Recall |
|---|---|---|---|---|---|
| People | 1 | 0 | 0 | 1.0 | 1.0 |
| Organizations | 1 | 1 | 0 | 0.5 | 1.0 |
| Locations | 0 | 0 | 1 | n/a (nothing predicted) | 0.0 |
| **Overall** | 2 | 1 | 1 | 0.67 | 0.67 |
| Overall ignoring type | | | | 1.0 | 1.0 |

### Part B2: organizations in the same article as Maria Gomez
```
Acme Freight        <- Logistics Leaders Meet at Industry Summit
Northwind Logistics <- Northwind Logistics Announces Denver Partnership
```

**Graph picture** (`python draw_graph.py`; the organizations outlined in red are the answer):

![Part B2 knowledge graph](graph.png)

**Graph as text** (`python print_graph.py`, full output in [outputs/part_b2_graph_text.txt](outputs/part_b2_graph_text.txt)):
```
Maria Gomez
  --[worksAt]--> Northwind Logistics
        --[locatedIn]--> Denver
Li Wei
  --[worksAt]--> Acme Freight
```

**Tests:** `python -m pytest -q` gives `7 passed`.

Full raw outputs: [part_a_output.txt](outputs/part_a_output.txt), [part_b_output.txt](outputs/part_b_output.txt), [tests_output.txt](outputs/tests_output.txt).


- Part B2 graph as text: [outputs/part_b2_graph_text.txt](outputs/part_b2_graph_text.txt) (run `python print_graph.py`)

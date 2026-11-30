from datetime import date
from part_a import clean_articles, parse_date, week_start, weekly_topic_counts
from part_b import REFERENCE, LLM_OUTPUT, evaluate, sample_graph, orgs_mentioned_with

RAW = [
    {"title": "City Council Approves New Transit Line", "topic": "local", "date": "2026-08-01"},
    {"title": "City Council Approves New Transit Line", "topic": "Local", "date": "08/01/2026"},
    {"title": "Tech Firm Announces Layoffs", "topic": "business", "date": "2026-08-03"},
    {"title": "Regional Team Wins Championship", "topic": "sports", "date": "2026-08-06"},
    {"title": "Tech Firm Opens New Office", "topic": "business", "date": "2026-08-09"},
]


def test_date_formats():
    assert parse_date("2026-08-01") == parse_date("08/01/2026") == date(2026, 8, 1)


def test_duplicate_removed_and_topic_lowercased():
    cleaned = clean_articles(RAW)
    assert len(cleaned) == 4
    assert all(a["topic"] == a["topic"].lower() for a in cleaned)


def test_same_title_different_day_is_kept():
    rows = [{"title": "A", "topic": "x", "date": "2026-08-01"}, {"title": "a ", "topic": "x", "date": "2026-08-02"}]
    assert len(clean_articles(rows)) == 2


def test_week_runs_monday_to_sunday():
    assert week_start(date(2026, 8, 1)) == date(2026, 7, 27)   # Saturday
    assert week_start(date(2026, 8, 9)) == date(2026, 8, 3)    # Sunday


def test_weekly_counts():
    counts = weekly_topic_counts(clean_articles(RAW))
    assert counts == {("2026-07-27", "local"): 1, ("2026-08-03", "business"): 2, ("2026-08-03", "sports"): 1}


def test_evaluation_numbers():
    r = evaluate(REFERENCE, LLM_OUTPUT)
    assert r["people"]["precision"] == 1.0 and r["people"]["recall"] == 1.0
    assert r["organizations"]["precision"] == 0.5 and r["organizations"]["recall"] == 1.0
    assert r["locations"]["precision"] is None and r["locations"]["recall"] == 0.0
    assert round(r["overall_micro"]["precision"], 3) == round(r["overall_micro"]["recall"], 3) == 0.667
    assert r["overall_type_blind"]["f1"] == 1.0


def test_graph_query():
    result = orgs_mentioned_with(sample_graph(), "Maria Gomez")
    assert set(result) == {"Northwind Logistics", "Acme Freight"}
    assert "Li Wei" not in result

"""Part A: clean a list of articles and count articles per topic per calendar week."""
import json
import sys
from collections import Counter
from datetime import date, datetime, timedelta

# Order matters. "08/01/2026" is read as MM/DD/YYYY (see README, assumption 1).
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y")


def parse_date(value):
    """Parse a date string in any supported format. Returns a date, or raises ValueError."""
    value = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {value!r}")


def normalize_title(title):
    """Lower-case and collapse whitespace so 'Tech  Firm' and 'tech firm' match."""
    return " ".join(title.split()).casefold()


def clean_articles(articles):
    """Return articles with a normalized topic and ISO date, duplicates removed.

    Two articles are duplicates when their normalized title AND date are the same,
    even if the topic casing or the date format differs. The first one is kept.
    """
    seen, cleaned = set(), []
    for article in articles:
        day = parse_date(article["date"])
        key = (normalize_title(article["title"]), day)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append({
            "title": " ".join(article["title"].split()),
            "topic": article["topic"].strip().lower(),
            "date": day.isoformat(),
        })
    return cleaned


def week_start(day):
    """Monday of the ISO calendar week that contains `day`."""
    return day - timedelta(days=day.weekday())


def weekly_topic_counts(articles):
    """Count articles per (week_start, topic). Weeks run Monday to Sunday."""
    counts = Counter()
    for article in articles:
        day = date.fromisoformat(article["date"])
        counts[(week_start(day).isoformat(), article["topic"])] += 1
    return dict(sorted(counts.items()))


def main(path="data/articles.json"):
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    cleaned = clean_articles(raw)
    print(f"Cleaned articles ({len(raw)} -> {len(cleaned)}):")
    for a in cleaned:
        print(" ", a)
    print("\nArticles per topic per calendar week (Monday-Sunday):")
    print(f"{'week_start':<12}{'week_end':<12}{'topic':<10}count")
    for (ws, topic), n in weekly_topic_counts(cleaned).items():
        we = (date.fromisoformat(ws) + timedelta(days=6)).isoformat()
        print(f"{ws:<12}{we:<12}{topic:<10}{n}")


if __name__ == "__main__":
    main(*sys.argv[1:])

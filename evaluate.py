"""Run the hand-authored scenarios against retrieval and a keyword baseline."""
import csv
from collections import Counter
from discovery import Discovery, ROOT, terms

TRIGGERS = {"automation": {"ai", "chatbot", "automation"},
            "software": {"app", "portal", "software"},
            "cloud": {"cloud", "aws", "azure"},
            "growth": {"seo", "ads", "marketing"}}


def keyword_route(text):
    matches = [key for key, words in TRIGGERS.items() if words.intersection(terms(text))]
    return matches[0] if len(matches) == 1 else "review"


def evaluate(name, predict, rows):
    outcomes = Counter()
    mistakes = []
    for row in rows:
        expected, brief = row["expected"], row["brief"]
        actual = predict(brief)
        outcomes[expected, actual] += 1
        if expected != actual:
            mistakes.append((expected, actual, brief))
    total = len(rows)
    correct = sum(count for (label, guess), count in outcomes.items() if label == guess)
    routed = sum(count for (_, guess), count in outcomes.items() if guess != "review")
    right_routes = correct - outcomes["review", "review"]
    review_total = sum(count for (label, _), count in outcomes.items() if label == "review")
    print(f"\n{name}\nExact decisions: {correct}/{total}\nCorrect suggested routes: "
          f"{right_routes}/{routed}\nCoverage: {routed}/{total}\nReview cases deferred: "
          f"{outcomes['review', 'review']}/{review_total}")
    for expected, actual, brief in mistakes:
        print(f"  {expected} -> {actual}: {brief}")


if __name__ == "__main__":
    with (ROOT / "evaluation.csv").open(encoding="utf-8", newline="") as handle:
        cases = list(csv.DictReader(handle))
    model = Discovery()
    evaluate("Keyword baseline", keyword_route, cases)
    evaluate("TF-IDF service retrieval", lambda text: model.brief(text)["decision"], cases)

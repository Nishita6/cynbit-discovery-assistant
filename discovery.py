"""Propose a discovery brief using a small, source-linked service catalogue."""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MIN_SCORE = 0.24
MIN_MARGIN = 0.10
STOP = set("a an the for with to of and in at we our us or on as can is it from that".split())


def terms(text):
    return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP]


class Index:
    """Cosine retrieval over L2-normalized, log-TF / smoothed-IDF vectors."""

    def __init__(self, documents):
        counts = Counter(term for doc in documents for term in set(terms(doc)))
        self.idf = {
            term: 1 + math.log((1 + len(documents)) / (1 + count))
            for term, count in counts.items()
        }
        self.vectors = [self.vector(doc) for doc in documents]

    def vector(self, text):
        weights = {
            term: (1 + math.log(count)) * self.idf[term]
            for term, count in Counter(terms(text)).items() if term in self.idf
        }
        norm = math.sqrt(sum(value * value for value in weights.values()))
        return {term: weight / norm for term, weight in weights.items()}

    def matches(self, text):
        query = self.vector(text)
        for vector in self.vectors:
            shared = sorted(query.keys() & vector.keys())
            yield sum(query[word] * vector[word] for word in shared), shared


class Discovery:
    def __init__(self):
        catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        self.services = catalog["services"]
        self.url = catalog["services_url"]
        examples = [(route, example) for route, service in self.services.items()
                    for example in service["examples"]]
        self.routes = [route for route, _ in examples]
        self.index = Index([example for _, example in examples])
        self.cases = catalog["cases"]
        self.case_index = Index([case["evidence"] for case in self.cases])

    def brief(self, text):
        best = {}
        for route, (score, shared) in zip(self.routes, self.index.matches(text)):
            if route not in best or score > best[route][0]:
                best[route] = (score, shared)
        ranked = sorted(best, key=lambda route: best[route][0], reverse=True)
        first, second = ranked[:2]
        score, words = best[first]
        gap = score - best[second][0]
        candidates = [
            {"service": self.services[key]["name"], "similarity": round(best[key][0], 3),
             "matched_terms": best[key][1]} for key in ranked[:2] if best[key][0] > 0
        ]
        result = {"decision": "review", "candidates": candidates, "service_source": self.url,
                  "related_case": None}
        if score < MIN_SCORE or len(words) < 2:
            result.update(reason="Too little matching language", question=
                          "What is one task you want to change, who does it, and what would improve?")
            return result
        if gap < MIN_MARGIN:
            result.update(reason="Two service areas have similar scores", question=
                          "Which business outcome should the first phase deliver?")
            return result
        result.update(decision=first, reason="Suggested service for staff review",
                      question=self.services[first]["question"])
        case_matches = zip(self.cases, self.case_index.matches(text))
        eligible = [(sim, case) for case, (sim, overlap) in case_matches
                    if case["route"] == first and len(overlap) >= 2 and sim >= 0.30]
        if eligible:
            _, case = max(eligible, key=lambda item: item[0])
            result["related_case"] = {"name": case["name"], "url": case["url"]}
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("enquiry", nargs="?", help="Project description in English")
    args = parser.parse_args()
    enquiry = args.enquiry if args.enquiry is not None else input("Project enquiry: ")
    print(json.dumps(Discovery().brief(enquiry), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

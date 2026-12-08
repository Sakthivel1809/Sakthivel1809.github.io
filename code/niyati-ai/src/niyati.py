"""NIYATI AI core: scheme eligibility matching + cited Q&A retrieval.

Rebuilt MVP (2026-12) from Sakthivel K's UOBA / NIYATI AI project deck.
Pure standard-library Python so it runs anywhere without installs.

Design notes
------------
- Eligibility is rule-based and explainable: every match lists *why* it
  matched, and every non-match can list what blocked it. For a welfare
  product, an unexplained score is not trustworthy.
- Q&A is retrieval over the scheme dataset (TF-IDF cosine), and every
  answer carries the official source link. The assistant never invents
  scheme facts; if retrieval confidence is low it says so.
- Language detection is script-based (Tamil vs Latin) as a lightweight
  stand-in for the deck's automatic language detection. Voice input
  (Vosk / Coqui TTS in the original deck) is out of scope for this MVP.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "schemes.json"

STOPWORDS = {
    "the", "a", "an", "is", "are", "for", "of", "to", "in", "and", "or",
    "i", "me", "my", "what", "which", "how", "can", "do", "does", "get",
    "scheme", "schemes", "government", "india", "indian",
}


def load_schemes(path: Path = DATA_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def detect_language(text: str) -> str:
    """Return 'ta' if the text contains Tamil script, else 'en'."""
    return "ta" if re.search(r"[\u0B80-\u0BFF]", text) else "en"


# --------------------------------------------------------------------------
# Eligibility matching
# --------------------------------------------------------------------------

def _check_rules(profile: dict, rules: dict) -> tuple[list[str], list[str]]:
    """Return (reasons_matched, reasons_blocked) for one scheme."""
    matched: list[str] = []
    blocked: list[str] = []

    if "min_age" in rules:
        if profile.get("age", 0) >= rules["min_age"]:
            matched.append(f"age {profile['age']} meets minimum {rules['min_age']}")
        else:
            blocked.append(f"needs age {rules['min_age']}+")
    if "max_age" in rules:
        if profile.get("age", 999) <= rules["max_age"]:
            matched.append(f"age {profile['age']} within maximum {rules['max_age']}")
        else:
            blocked.append(f"only up to age {rules['max_age']}")
    if "max_income" in rules:
        if profile.get("income", 0) <= rules["max_income"]:
            matched.append(f"income within Rs. {rules['max_income']:,}")
        else:
            blocked.append(f"income above Rs. {rules['max_income']:,}")
    if "occupation" in rules:
        if profile.get("occupation") in rules["occupation"]:
            matched.append(f"occupation: {profile['occupation']}")
        else:
            blocked.append("occupation: " + "/".join(rules["occupation"]))
    if "gender" in rules:
        if profile.get("gender") in rules["gender"]:
            matched.append(f"for {profile['gender']} applicants")
        else:
            blocked.append("for " + "/".join(rules["gender"]) + " applicants")
    if rules.get("requires_land"):
        if profile.get("has_land"):
            matched.append("land-holding family")
        else:
            blocked.append("needs agricultural land")
    if rules.get("requires_rural"):
        if profile.get("rural"):
            matched.append("rural household")
        else:
            blocked.append("rural households only")
    if rules.get("requires_girl_child_under_10"):
        if profile.get("girl_child_under_10"):
            matched.append("girl child below 10")
        else:
            blocked.append("needs a girl child below 10")

    return matched, blocked


def match_schemes(profile: dict, schemes: list[dict] | None = None) -> list[dict]:
    """Rank schemes for a profile. Only fully-eligible schemes are returned,
    each with the reasons it matched."""
    schemes = schemes if schemes is not None else load_schemes()
    results = []
    for scheme in schemes:
        matched, blocked = _check_rules(profile, scheme["rules"])
        if blocked:
            continue
        results.append({
            "id": scheme["id"],
            "name": scheme["name"],
            "category": scheme["category"],
            "benefit": scheme["benefit"],
            "documents": scheme["documents"],
            "source": scheme["source"],
            "why": matched,
            "score": len(matched),
        })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


# --------------------------------------------------------------------------
# Cited Q&A (TF-IDF retrieval over the scheme dataset)
# --------------------------------------------------------------------------

def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower())
            if t not in STOPWORDS and len(t) > 2]


class SchemeIndex:
    def __init__(self, schemes: list[dict]):
        self.schemes = schemes
        self.docs = [
            _tokens(f"{s['name']} {s['category']} {s['description']} {s['benefit']}")
            for s in schemes
        ]
        df = Counter()
        for doc in self.docs:
            df.update(set(doc))
        n = len(self.docs)
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self.vectors = [self._vector(doc) for doc in self.docs]

    def _vector(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        vec = {t: (1 + math.log(c)) * self.idf.get(t, 1.0)
               for t, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict, float]]:
        qvec = self._vector(_tokens(query))
        scored = []
        for scheme, vec in zip(self.schemes, self.vectors):
            score = sum(qvec.get(t, 0.0) * w for t, w in vec.items())
            scored.append((scheme, round(score, 4)))
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[:top_k]


def answer_question(question: str, schemes: list[dict] | None = None,
                    threshold: float = 0.08) -> dict:
    """Answer from the dataset only, with citations. Low-confidence
    questions get an honest 'not sure' instead of an invented answer."""
    schemes = schemes if schemes is not None else load_schemes()
    index = SchemeIndex(schemes)
    hits = [(s, score) for s, score in index.search(question) if score >= threshold]
    language = detect_language(question)
    if not hits:
        return {
            "language": language,
            "answer": ("I could not find a matching scheme in my dataset. "
                       "Please check the official portal myscheme.gov.in."),
            "citations": [{"name": "myScheme portal",
                           "source": "https://www.myscheme.gov.in/"}],
            "confidence": 0.0,
        }
    best, score = hits[0]
    answer = f"{best['name']}: {best['description']} Benefit: {best['benefit']}"
    return {
        "language": language,
        "answer": answer,
        "citations": [{"name": s["name"], "source": s["source"]}
                      for s, _ in hits],
        "confidence": score,
    }

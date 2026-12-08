"""B2B Lead Intelligence Engine — demo pipeline.

Rebuilt MVP (2026-12) from Sakthivel K's "Hyper-Personalization in B2B
Outreach" project document. Pure standard-library Python.

Original design: multi-source prospect research -> fine-tuned DeBERTa-v3
(47-class intent detection, pain-point NER, urgency scoring) -> tone
adaptation -> personalized outreach, validated at 11.7% mean reply rate
(5.8x over generic templates) in controlled experiments.

This demo implements the same pipeline shape with transparent,
keyword-scored NLP so it runs anywhere and every decision is explainable:
  signals text -> intent detection -> pain-point extraction ->
  urgency scoring -> personalization hooks -> outreach draft.

Honest scope: this is NOT the fine-tuned transformer and does not claim
the original experiment's reply-rate results. It demonstrates the
architecture and produces inspectable outputs on sample data. The
evaluation here measures intent accuracy on a small labeled sample only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Demo intent taxonomy (subset of the original 47 business triggers)
INTENTS: dict[str, list[str]] = {
    "expansion": ["expand", "expansion", "new cities", "new branch",
                  "scaling", "grow", "growth", "new markets"],
    "cost_pressure": ["cost", "costs", "climbing", "rising", "margins",
                      "expensive", "overrun", "budget"],
    "hiring": ["hiring", "open positions", "candidates", "recruit",
               "staff", "team is growing"],
    "product_launch": ["launch", "launched", "new product", "release",
                       "go-live", "rollout"],
    "vendor_evaluation": ["evaluating", "comparing tools", "shortlist",
                          "vendors", "suppliers", "rfp", "demo"],
    "competition": ["competitor", "rival", "market share", "losing",
                    "competition"],
    "delays": ["delay", "delays", "late", "bottleneck", "slow"],
    "partnership": ["partnership", "partner", "collaborat", "alliance"],
}

PAIN_PATTERNS: list[tuple[str, str]] = [
    (r"([\w ]*?delays?[\w ]*)", "operational delays"),
    (r"([\w ]*?costs? (?:are |is )?(?:climbing|rising|increasing)[\w ]*)",
     "rising costs"),
    (r"([\w ]*?cost overruns?[\w ]*)", "cost overruns"),
    (r"([\w ]*?growth slowed[\w ]*)", "slowing growth"),
    (r"([\w ]*?acquisition cost[\w ]*)", "customer acquisition cost"),
    (r"([\w ]*?supplier delays?[\w ]*)", "supplier delays"),
]

URGENCY_SIGNALS = {
    "urgent": 0.35, "urgently": 0.35, "immediately": 0.35,
    "this quarter": 0.25, "this month": 0.25, "budget approved": 0.3,
    "evaluating": 0.2, "shortlist": 0.2, "hiring": 0.15,
    "announced": 0.1, "planning": 0.05,
}


def detect_intents(text: str) -> list[dict]:
    """Score each intent by keyword evidence; return ranked matches."""
    lowered = text.lower()
    results = []
    for intent, keywords in INTENTS.items():
        hits = [kw for kw in keywords if kw in lowered]
        if hits:
            results.append({
                "intent": intent,
                "score": round(min(1.0, 0.4 + 0.2 * len(hits)), 2),
                "evidence": hits,
            })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def extract_pain_points(text: str) -> list[dict]:
    lowered = text.lower()
    pains, seen = [], set()
    for pattern, label in PAIN_PATTERNS:
        match = re.search(pattern, lowered)
        if match and label not in seen:
            seen.add(label)
            pains.append({"pain": label, "evidence": match.group(1).strip()})
    return pains


def urgency_score(text: str) -> dict:
    lowered = text.lower()
    hits = {sig: w for sig, w in URGENCY_SIGNALS.items() if sig in lowered}
    score = round(min(1.0, sum(hits.values())), 2)
    level = "high" if score >= 0.5 else "medium" if score >= 0.25 else "low"
    return {"score": score, "level": level, "signals": list(hits)}


def generate_outreach(lead: dict, analysis: dict) -> str:
    """Draft a hyper-personalized email from detected signals.
    Every personalization hook traces back to an extracted signal."""
    first_name = lead.get("name", "there").split()[0]
    company = lead.get("company", "your company")
    hooks = []
    if analysis["pain_points"]:
        hooks.append(
            f"Noticed {company} is dealing with "
            f"{analysis['pain_points'][0]['pain']} — teams we work with "
            f"usually feel that first in response times and margins.")
    top_intent = analysis["intents"][0]["intent"] if analysis["intents"] else None
    intent_lines = {
        "expansion": f"With {company} expanding, the outreach volume "
                     f"usually grows faster than the team can personalise.",
        "hiring": f"Saw {company} is hiring — new joiners ramp faster when "
                  f"prospect research is already done for them.",
        "product_launch": f"Congrats on the launch at {company} — the first "
                          f"90 days decide whether it gets pipeline.",
        "vendor_evaluation": f"Since {company} is evaluating tools right now, "
                             f"a side-by-side on reply rate is the fairest test.",
        "competition": f"In a segment getting more competitive, generic "
                       f"outreach is the first thing prospects ignore.",
        "cost_pressure": f"When costs climb, every sales hour spent on manual "
                         f"research hurts twice.",
    }
    if top_intent in intent_lines:
        hooks.append(intent_lines[top_intent])
    if not hooks:
        hooks.append(f"Been following {company}'s work and thought this "
                     f"might be relevant to your team.")
    body = " ".join(hooks)
    return (
        f"Subject: Quick idea for {company}\n\n"
        f"Hi {first_name},\n\n{body}\n\n"
        f"We help B2B teams turn public prospect signals into personalised "
        f"outreach automatically — no template blasts. Open to a 15-minute "
        f"look at how it would work for {company}?\n\nBest regards"
    )


def analyse_lead(lead: dict) -> dict:
    text = lead.get("signals", "")
    analysis = {
        "intents": detect_intents(text),
        "pain_points": extract_pain_points(text),
        "urgency": urgency_score(text),
    }
    analysis["outreach_draft"] = generate_outreach(lead, analysis)
    return analysis


def load_sample_leads() -> list[dict]:
    with open(DATA_DIR / "sample_leads.json", encoding="utf-8") as fh:
        return json.load(fh)


def evaluate_intents() -> dict:
    """Intent accuracy on the small labeled sample (demo metric only)."""
    with open(DATA_DIR / "labeled_intents.json", encoding="utf-8") as fh:
        labeled = json.load(fh)
    correct = 0
    for row in labeled:
        predicted = detect_intents(row["text"])
        if predicted and predicted[0]["intent"] == row["intent"]:
            correct += 1
    return {"accuracy": round(correct / len(labeled), 3),
            "correct": correct, "total": len(labeled)}

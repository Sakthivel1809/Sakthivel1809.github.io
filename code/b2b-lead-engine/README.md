# Automated B2B Lead Intelligence Engine

Turns public prospect signals into **intent detection, pain-point
extraction, urgency scoring and hyper-personalized outreach drafts** —
instead of generic template blasts that get 1–3% reply rates.

Based on the project document *"Hyper-Personalization in B2B Outreach:
A Neural NLP Framework for Prospect-Centric Email."* This repository is
a rebuilt, runnable demo of that pipeline.

## Original design

- Multi-source prospect research (earnings calls, LinkedIn activity,
  company news, funding triggers)
- Fine-tuned **DeBERTa-v3** transformer: 47-class intent detection,
  pain-point extraction (custom NER), urgency scoring
- Knowledge graph linking people, events and challenges
- Tone adaptation + A/B testing + reinforcement-learning feedback loop
- Validated in controlled experiments at **11.7% mean reply rate,
  5.8x over generic templates**

## This demo

The same pipeline shape, implemented with transparent keyword-scored
NLP so it runs anywhere and every output is explainable:

```
signals text
  -> intent detection     (8-intent demo taxonomy, evidence shown)
  -> pain-point extraction (pattern-based, evidence quoted)
  -> urgency scoring       (weighted buying signals)
  -> outreach draft        (every hook traces to a detected signal)
```

Includes 4 sample leads and a small labeled intent set for evaluation.

## Run it

```bash
python3 app.py          # http://localhost:8002
python3 -m unittest discover tests
```

Requires only Python 3.10+. No third-party packages.

## Architecture

```
data/sample_leads.json     demo prospects with public-signal summaries
data/labeled_intents.json  labeled texts for intent evaluation
src/b2b_engine.py          intent / pain / urgency / outreach pipeline
app.py                     stdlib HTTP server: UI + /api/analyse
static/                    demo UI (HTML/CSS/JS)
tests/                     unit tests for the full pipeline
```

## Roadmap

- Replace keyword scoring with the fine-tuned DeBERTa-v3 model
  (PyTorch + Hugging Face) trained on labeled outreach data
- Live signal ingestion (news RSS, earnings transcripts, CRM sync)
- Tone adaptation and multi-armed-bandit subject-line testing
- Reply-rate evaluation harness with A/B assignment

## Honest limitations

- This demo is **not** the fine-tuned transformer and does not claim
  the original experiment's 11.7% reply-rate result.
- Sample leads are fictional; no paid data sources (Crunchbase,
  ZoomInfo, AlphaSense) are connected.
- The evaluation number is intent accuracy on 12 labeled demo texts —
  a pipeline sanity check, not a production metric.

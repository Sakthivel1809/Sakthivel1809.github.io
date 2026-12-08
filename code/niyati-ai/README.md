# NIYATI AI — Beneficiary Scheme Assistant

An AI-powered assistant that helps people discover government welfare
schemes and scholarships they may be eligible for, explains **why** they
match, and answers scheme questions with **official source citations**.

Originally designed as **UOBA (Unified Open-Source Beneficiary Assistant)**
and evolved into **NIYATI AI**, an AI-powered social-security intelligence
platform. This repository is a rebuilt, runnable MVP of that concept.

## Problem

An estimated 100–200 million people in India are eligible for government
scheme benefits but cannot use them, largely because of low financial
literacy and difficulty discovering the right scheme. NIYATI AI closes
that discovery gap.

## Features (MVP)

- **Eligibility matching** — rule-based engine over a scheme dataset
  (age, income, occupation, land, rural household, family flags).
  Every match lists the reasons it matched; nothing is a black-box score.
- **Cited Q&A** — TF-IDF retrieval over scheme descriptions. Answers are
  composed only from the dataset and always carry the official portal
  link. Low-confidence questions get an honest "not found" instead of an
  invented answer.
- **Language detection** — script-based Tamil/English detection, the
  lightweight stand-in for the original design's automatic language
  detection for regional-language access.
- **Web demo** — profile form + scheme cards + ask box, served by a
  standard-library Python server (zero installs).

## Run it

```bash
python3 app.py          # http://localhost:8000
python3 -m unittest discover tests
```

Requires only Python 3.10+. No third-party packages.

## Architecture

```
data/schemes.json     scheme dataset: rules, benefits, documents, sources
src/niyati.py         eligibility engine + TF-IDF cited Q&A
app.py                stdlib HTTP server: static UI + /api/match + /api/ask
static/               demo UI (HTML/CSS/JS)
tests/                unit tests for matching, Q&A, language detection
```

## Roadmap (from the original design)

- Multilingual voice assistant (Vosk speech recognition, Coqui TTS,
  Hugging Face models) for regional-language voice access
- RAG over official scheme documents with chunk-level citations and an
  evaluation set
- Community fraud reporting for fake schemes/service providers
- KYC/Aadhaar verification integration (requires authorised access)

## Honest limitations

- The dataset is a small demo set with simplified eligibility rules —
  always verify on the official portal before applying.
- No real Aadhaar/KYC integration; that needs authorised government APIs.
- Voice features from the original deck are roadmap items, not in this MVP.

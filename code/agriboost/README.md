# AgriBoost — Smart Fertilizer Recommendations

Empowering farmers through smart fertilizer recommendations based on
**crop, soil test levels and area** — with quantities in real fertilizer
bags, a split-application schedule, and bilingual English/Tamil guidance.

Originally a hackathon project (**AgriTech Visionaries**, April 2025):
*"Empowering Farmers Through Smart Fertilizer Recommendations."* This
repository is a rebuilt, runnable MVP of that concept.

## Problem

Most farmers rely on traditional knowledge or local suppliers. There is
no centralised, personalised fertilizer guidance, which leads to
overuse (e.g. excess urea causing poor yield), wasted money, middlemen
dependency and soil damage.

## Features (MVP)

- **Fertilizer Suggestion Engine** — base NPK requirement per crop,
  adjusted by soil-test levels (low/medium/high for N, P, K).
- **Fertilizer calculator** — converts nutrient needs into urea / DAP /
  MOP quantities in kg and bags, accounting for the nitrogen DAP
  already supplies.
- **Split schedule** — stage-wise application plan (basal, tillering,
  flowering…) instead of one heavy dose.
- **Crop-specific guides** in English and Tamil.
- **Warnings** — e.g. high soil nitrogen → reduced urea; sandy soil →
  smaller, more frequent doses.
- 6 crops: paddy, maize, groundnut, cotton, banana, tomato.

## Run it

```bash
python3 app.py          # http://localhost:8001
python3 -m unittest discover tests
```

Requires only Python 3.10+. No third-party packages.

## Architecture

```
data/crops.json       crop NPK needs, split schedules, bilingual guides
src/agriboost.py      recommendation engine + fertilizer calculator
app.py                stdlib HTTP server: static UI + /api/recommend
static/               demo UI (HTML/CSS/JS)
tests/                unit tests for dosing, scaling, warnings, validation
```

## Roadmap (from the original decks)

- Direct fertilizer ordering with transparent pricing and home delivery
- Soil-health-card integration and weather-aware advice
- Crop-disease prediction from leaf photos
- Expansion to seeds, pesticides and equipment; offline support

## Honest limitations

- Recommendation values are demo figures for common Tamil Nadu crops.
  Production use needs soil-health-card data and state agricultural
  university (TNAU) recommendations.
- The original deck's proposed mobile stack (Kotlin/Swift, Node/Django,
  Firebase, AWS/Azure) is a roadmap item — this MVP is a Python web demo.

"""AgriBoost core: fertilizer recommendation + calculator.

Rebuilt MVP (2026-12) from Sakthivel K's AgriBoost / Agriculture
Fertilizer App hackathon decks. Pure standard-library Python.

How it works
------------
- Each crop has a base NPK requirement (kg/acre) and a split schedule.
- Soil-test levels adjust the dose: low soil nutrient -> full/increased
  dose, high soil nutrient -> reduced dose. This is the deck's
  "soil testing integration" idea in simple, explainable form.
- Nutrient needs are converted to real fertilizer bags: DAP supplies
  phosphorus (and some nitrogen), urea tops up nitrogen, MOP supplies
  potash. Farmers buy bags, not kilograms of N - the calculator speaks
  their language.
- Guidance is bilingual (English/Tamil), per the deck's multilingual
  support feature.

Honest scope: recommendation values are demo figures for common Tamil
Nadu crops. A production version must use soil-health-card data and
state agricultural university recommendations.
"""
from __future__ import annotations

import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "crops.json"

# Nutrient content of common fertilizers (fraction by weight)
FERTILIZERS = {
    "urea": {"n": 0.46, "p": 0.0, "k": 0.0, "bag_kg": 45},
    "dap": {"n": 0.18, "p": 0.46, "k": 0.0, "bag_kg": 50},
    "mop": {"n": 0.0, "p": 0.0, "k": 0.60, "bag_kg": 50},
}

# Soil-test adjustment: multiplier on the base nutrient dose
SOIL_ADJUSTMENT = {"low": 1.25, "medium": 1.0, "high": 0.6}

SOIL_TYPES = ["clay", "loam", "sandy", "red", "black"]


def load_crops(path: Path = DATA_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _fertilizer_plan(n_need: float, p_need: float, k_need: float) -> dict:
    """Convert nutrient needs (kg) into fertilizer quantities (kg + bags)."""
    dap_kg = p_need / FERTILIZERS["dap"]["p"] if p_need > 0 else 0.0
    n_from_dap = dap_kg * FERTILIZERS["dap"]["n"]
    urea_kg = max(0.0, n_need - n_from_dap) / FERTILIZERS["urea"]["n"]
    mop_kg = k_need / FERTILIZERS["mop"]["k"] if k_need > 0 else 0.0

    plan = {}
    for name, kg in (("urea", urea_kg), ("dap", dap_kg), ("mop", mop_kg)):
        plan[name] = {
            "kg": round(kg, 1),
            "bags": round(kg / FERTILIZERS[name]["bag_kg"], 2),
            "bag_kg": FERTILIZERS[name]["bag_kg"],
        }
    return plan


def recommend(crop_id: str, area_acres: float = 1.0,
              soil_n: str = "medium", soil_p: str = "medium",
              soil_k: str = "medium", soil_type: str = "loam",
              crops: list[dict] | None = None) -> dict:
    crops = crops if crops is not None else load_crops()
    crop = next((c for c in crops if c["id"] == crop_id), None)
    if crop is None:
        raise ValueError(f"unknown crop: {crop_id}")
    if area_acres <= 0:
        raise ValueError("area must be positive")
    for level in (soil_n, soil_p, soil_k):
        if level not in SOIL_ADJUSTMENT:
            raise ValueError(f"soil level must be one of {list(SOIL_ADJUSTMENT)}")

    base = crop["npk_kg_per_acre"]
    needs = {
        "n": base["n"] * SOIL_ADJUSTMENT[soil_n] * area_acres,
        "p": base["p"] * SOIL_ADJUSTMENT[soil_p] * area_acres,
        "k": base["k"] * SOIL_ADJUSTMENT[soil_k] * area_acres,
    }
    plan = _fertilizer_plan(needs["n"], needs["p"], needs["k"])

    schedule = []
    for split in crop["splits"]:
        schedule.append({
            "stage_en": split["en"],
            "stage_ta": split["ta"],
            "urea_kg": round(plan["urea"]["kg"] * split["pct_n"] / 100, 1),
            "note_en": "Apply full DAP + MOP as basal dose" if split is crop["splits"][0] else "Top-dressing",
        })

    warnings = []
    if soil_n == "high":
        warnings.append("Soil nitrogen is already high - reduced urea dose. "
                        "Excess urea wastes money and harms yield.")
    if soil_type == "sandy":
        warnings.append("Sandy soil loses nutrients quickly - prefer smaller, "
                        "more frequent split doses.")

    return {
        "crop": crop["name_en"],
        "crop_ta": crop["name_ta"],
        "area_acres": area_acres,
        "nutrient_need_kg": {k: round(v, 1) for k, v in needs.items()},
        "fertilizers": plan,
        "schedule": schedule,
        "guide_en": crop["guide_en"],
        "guide_ta": crop["guide_ta"],
        "warnings": warnings,
    }

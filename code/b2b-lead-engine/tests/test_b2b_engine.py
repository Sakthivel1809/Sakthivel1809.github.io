import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from b2b_engine import (analyse_lead, detect_intents, evaluate_intents,
                        extract_pain_points, load_sample_leads, urgency_score)


class TestPipeline(unittest.TestCase):
    def test_intent_detection(self):
        intents = [i["intent"] for i in detect_intents(
            "Announced expansion to new cities, hiring urgently")]
        self.assertIn("expansion", intents)
        self.assertIn("hiring", intents)

    def test_pain_point_extraction(self):
        pains = [p["pain"] for p in extract_pain_points(
            "Warehouse delays and delivery costs are climbing")]
        self.assertIn("operational delays", pains)
        self.assertIn("rising costs", pains)

    def test_urgency_scoring(self):
        high = urgency_score("Budget approved, hiring urgently this quarter")
        low = urgency_score("Planning something next year")
        self.assertEqual(high["level"], "high")
        self.assertLess(low["score"], high["score"])

    def test_outreach_uses_signals(self):
        lead = load_sample_leads()[0]
        result = analyse_lead(lead)
        self.assertIn(lead["company"], result["outreach_draft"])
        self.assertIn("Priya", result["outreach_draft"])
        self.assertTrue(result["intents"])

    def test_evaluation_runs(self):
        result = evaluate_intents()
        self.assertEqual(result["total"], 12)
        self.assertGreaterEqual(result["accuracy"], 0.8)


if __name__ == "__main__":
    unittest.main()

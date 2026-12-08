import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from agriboost import load_crops, recommend

CROPS = load_crops()


class TestRecommend(unittest.TestCase):
    def test_paddy_one_acre_medium_soil(self):
        r = recommend("paddy", 1.0, crops=CROPS)
        self.assertEqual(r["nutrient_need_kg"], {"n": 48.0, "p": 24.0, "k": 20.0})
        # DAP covers P and part of N; urea tops up; MOP covers K
        self.assertGreater(r["fertilizers"]["dap"]["kg"], 0)
        self.assertGreater(r["fertilizers"]["urea"]["kg"], 0)
        self.assertGreater(r["fertilizers"]["mop"]["kg"], 0)

    def test_area_scales_linearly(self):
        one = recommend("maize", 1.0, crops=CROPS)
        two = recommend("maize", 2.0, crops=CROPS)
        self.assertAlmostEqual(two["fertilizers"]["urea"]["kg"],
                               one["fertilizers"]["urea"]["kg"] * 2, places=0)

    def test_high_soil_nitrogen_reduces_urea_and_warns(self):
        medium = recommend("paddy", 1.0, soil_n="medium", crops=CROPS)
        high = recommend("paddy", 1.0, soil_n="high", crops=CROPS)
        self.assertLess(high["fertilizers"]["urea"]["kg"],
                        medium["fertilizers"]["urea"]["kg"])
        self.assertTrue(high["warnings"])

    def test_groundnut_needs_little_nitrogen(self):
        r = recommend("groundnut", 1.0, crops=CROPS)
        paddy = recommend("paddy", 1.0, crops=CROPS)
        self.assertLess(r["nutrient_need_kg"]["n"],
                        paddy["nutrient_need_kg"]["n"])

    def test_schedule_splits_sum_to_urea_total(self):
        r = recommend("cotton", 1.5, crops=CROPS)
        total = sum(s["urea_kg"] for s in r["schedule"])
        self.assertAlmostEqual(total, r["fertilizers"]["urea"]["kg"], delta=0.3)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            recommend("unknown-crop", 1.0, crops=CROPS)
        with self.assertRaises(ValueError):
            recommend("paddy", 0, crops=CROPS)
        with self.assertRaises(ValueError):
            recommend("paddy", 1.0, soil_n="extreme", crops=CROPS)


if __name__ == "__main__":
    unittest.main()

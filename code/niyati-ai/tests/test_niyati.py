import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from niyati import answer_question, detect_language, load_schemes, match_schemes

SCHEMES = load_schemes()


class TestMatching(unittest.TestCase):
    def test_student_matches_scholarship(self):
        profile = {"age": 21, "income": 180000, "occupation": "student",
                   "gender": "male"}
        ids = [m["id"] for m in match_schemes(profile, SCHEMES)]
        self.assertIn("post-matric-scholarship", ids)
        self.assertNotIn("pm-kisan", ids)  # not a farmer, no land

    def test_farmer_with_land_matches_pm_kisan(self):
        profile = {"age": 45, "income": 150000, "occupation": "farmer",
                   "gender": "male", "has_land": True, "rural": True}
        ids = [m["id"] for m in match_schemes(profile, SCHEMES)]
        self.assertIn("pm-kisan", ids)
        self.assertIn("pm-awas", ids)

    def test_high_income_blocks_means_tested_schemes(self):
        profile = {"age": 30, "income": 2000000, "occupation": "employed",
                   "gender": "female"}
        ids = [m["id"] for m in match_schemes(profile, SCHEMES)]
        self.assertNotIn("pm-jay", ids)
        self.assertNotIn("pm-ujjwala", ids)

    def test_every_match_explains_itself(self):
        profile = {"age": 25, "income": 120000, "occupation": "self_employed",
                   "gender": "female", "girl_child_under_10": True}
        for match in match_schemes(profile, SCHEMES):
            self.assertTrue(match["why"])
            self.assertTrue(match["source"].startswith("https://"))


class TestQA(unittest.TestCase):
    def test_scholarship_question(self):
        result = answer_question("scholarship for post matric students", SCHEMES)
        self.assertIn("Scholarship", result["answer"])
        self.assertTrue(result["citations"])

    def test_unknown_question_is_honest(self):
        result = answer_question("quantum physics black hole entropy", SCHEMES)
        self.assertEqual(result["confidence"], 0.0)
        self.assertIn("myscheme", result["citations"][0]["source"])

    def test_language_detection(self):
        self.assertEqual(detect_language("வணக்கம்"), "ta")
        self.assertEqual(detect_language("hello"), "en")


if __name__ == "__main__":
    unittest.main()

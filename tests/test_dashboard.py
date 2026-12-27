import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import EMPTY, ROOT, analyze, clear, evaluation
from src.toxicity_detector import LABELS, ToxicityDetector


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.detector = ToxicityDetector()

    def test_scores_and_insights(self):
        message = "Only a 1diot would blame our healer. <test>"
        output, insights = analyze(message, self.detector)
        self.assertIn("&lt;test&gt;", insights)
        self.assertIn("number substitution", insights)
        expected = self.detector.compare(message)
        for key, label in LABELS.items():
            self.assertIn(label, output)
            for mode in ("original", "normalized"):
                score = expected[f"{mode}_scores"][key]
                self.assertIn(f'value="{score}"', output)
        self.assertIn("No preprocessing changes were required.", analyze("Nice shot!", self.detector)[1])

    def test_empty_clear_and_unavailable(self):
        self.assertIn("non-empty", analyze("  ", self.detector)[0])
        self.assertIn("unavailable", analyze("hello", None)[0])
        self.assertEqual(clear(), ("", None, EMPTY, ""))

    def test_saved_data(self):
        self.assertIn("Approach comparison", evaluation(ROOT / "results"))
        with TemporaryDirectory(dir=ROOT / ".tmp") as folder:
            self.assertIn("unavailable", evaluation(Path(folder)))

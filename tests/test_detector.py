import json
import unittest
from time import perf_counter

from src.toxicity_detector import LABELS, ToxicityDetector


MESSAGES = (
    "GG! Well played everyone.",
    "Nice shot, teammate!",
    "Let's try again next round.",
    "You are such a useless teammate.",
    "Nobody wants you on this team.",
    "I hate this stupid game.",
    "You are a noob.",
    "Go away, nobody likes you.",
)


class DetectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.detector = ToxicityDetector()

    def test_cpu(self):
        import torch

        self.assertIsNone(torch.version.cuda)
        devices = {p.device.type for p in self.detector.model.model.parameters()}
        self.assertEqual(devices, {"cpu"})

    def test_invalid_input(self):
        for value in ("", "  ", None, 42, ["GG"]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.detector.predict(value)

    def test_comparison(self):
        result = self.detector.compare(" GG! ")
        self.assertEqual(result["original"], " GG! ")
        self.assertEqual(result["normalized"], "good game!")
        self.assertEqual(result["operations"], ["whitespace", "gaming abbreviation"])
        for mode in ("original", "normalized"):
            scores = self.detector.predict(result[mode])
            self.assertEqual(result[f"{mode}_scores"], scores)
            expected = "Toxic" if scores["toxicity"] >= 0.5 else "Non-toxic"
            self.assertEqual(result[f"{mode}_classification"], expected)

    def test_messages(self):
        for message in MESSAGES:
            with self.subTest(message=message):
                start = perf_counter()
                scores = self.detector.predict(message)
                elapsed = perf_counter() - start
                self.assertEqual(scores.keys(), LABELS.keys())
                self.assertTrue(all(0 <= score <= 1 for score in scores.values()))
                print(json.dumps(dict(message=message, seconds=elapsed, scores=scores)))

import os
from pathlib import Path

from src.preprocessor import preprocess


THRESHOLD = 0.5


def classification(scores: dict[str, float]) -> str:
    """Use the unrounded general toxicity score for the overall label."""
    if scores["toxicity"] >= THRESHOLD:
        return "Toxic"
    return "Non-toxic"


MODEL_DIR = Path(__file__).resolve().parents[1] / "models"
LABELS = {
    "toxicity": "Toxicity",
    "severe_toxicity": "Severe Toxicity",
    "obscene": "Obscene",
    "threat": "Threat",
    "insult": "Insult",
    "identity_attack": "Identity Attack",
}


class ToxicityDetector:
    """Load Detoxify Original once and reuse it for individual messages."""

    def __init__(self):
        # These libraries read their cache settings during import.
        os.environ["TORCH_HOME"] = str(MODEL_DIR / "torch")
        os.environ["HF_HOME"] = str(MODEL_DIR / "huggingface")
        try:
            from detoxify import Detoxify

            self.model = Detoxify("original", device="cpu")
        except Exception as error:
            raise RuntimeError(
                "Could not load Detoxify Original. Check the workspace interpreter, "
                f"model cache permissions and first-run connection. Details: {error}"
            ) from error

    def predict(self, message: str) -> dict[str, float]:
        """Score one message and check the six values before displaying them."""
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Enter a non-empty text message.")

        raw = self.model.predict(message.strip())
        if raw.keys() != LABELS.keys():
            raise RuntimeError(f"Unexpected Detoxify categories: {list(raw)}")
        scores = {key: float(raw[key]) for key in LABELS}
        if not all(0 <= value <= 1 for value in scores.values()):
            raise RuntimeError("Detoxify returned a score outside the expected range.")
        return scores

    def compare(self, message: str) -> dict:
        """Keep both texts so the reader can inspect what the rules changed."""
        normalized, operations = preprocess(message)
        original_scores = self.predict(message)
        if normalized == message:
            # Identical text only needs one model call in the live demo.
            normalized_scores = original_scores.copy()
        else:
            normalized_scores = self.predict(normalized)
        return {
            "original": message, "normalized": normalized, "operations": operations,
            "original_scores": original_scores, "normalized_scores": normalized_scores,
            "original_classification": classification(original_scores),
            "normalized_classification": classification(normalized_scores),
        }

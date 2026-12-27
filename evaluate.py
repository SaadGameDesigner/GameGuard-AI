"""Repeat the approved, fixed-threshold CPU evaluation from the project root."""

import hashlib
import io
import json
import os
from pathlib import Path
from time import perf_counter

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

from src.preprocessor import preprocess
from src.toxicity_detector import THRESHOLD, MODEL_DIR, ToxicityDetector
from src.evaluation_figures import plot_results


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MODES = ("original", "preprocessed")


def score_messages(data, detector):
    """Time both approaches separately, even when the input text matches."""
    records = []
    for index, entry in enumerate(data.to_dict("records")):
        message = entry["message"]
        row = dict(entry)
        # Alternate order to share any systematic first-call effect.
        order = MODES if index % 2 == 0 else reversed(MODES)
        for mode in order:
            start = perf_counter()
            text = message
            if mode == "preprocessed":
                text, operations = preprocess(message)
            scores = detector.predict(text)
            row[f"{mode}_ms"] = (perf_counter() - start) * 1000
            row[f"{mode}_prediction"] = int(scores["toxicity"] >= THRESHOLD)
            row.update({f"{mode}_{key}": value for key, value in scores.items()})
            if mode == "preprocessed":
                row["normalized_message"] = text
                row["operations"] = json.dumps(operations)
        records.append(row)
    return pd.DataFrame(records)


def metrics(data, mode):
    """Compare predictions with approved labels. Toxic is class 1."""
    truth = data["expected_toxicity"]
    predicted = data[f"{mode}_prediction"]
    tn, fp, fn, tp = confusion_matrix(truth, predicted, labels=[0, 1]).ravel()
    assert tn + fp + fn + tp == len(data)
    return dict(accuracy=accuracy_score(truth, predicted),
                precision=precision_score(truth, predicted, zero_division=0),
                recall=recall_score(truth, predicted, zero_division=0),
                f1=f1_score(truth, predicted, zero_division=0),
                tn=tn, fp=fp, fn=fn, tp=tp,
                mean_ms=data[f"{mode}_ms"].mean(), median_ms=data[f"{mode}_ms"].median())


def main():
    path = ROOT / "data/gaming_chat_test.csv"
    approved = path.with_suffix(".sha256").read_text().split()[0]
    contents = path.read_bytes()
    if hashlib.sha256(contents).hexdigest() != approved:
        raise ValueError("Dataset differs from the approved SHA-256 fingerprint.")
    data = pd.read_csv(io.BytesIO(contents))
    os.environ["HF_HUB_OFFLINE"] = "1"
    checkpoint = MODEL_DIR / "torch/hub/checkpoints/toxic_original-c1212f89.ckpt"
    if not checkpoint.is_file():
        raise FileNotFoundError("Offline evaluation requires the cached Original checkpoint.")
    detector = ToxicityDetector()
    detector.predict("Ready for the match.")  # Untimed warm-up outside the dataset.
    scored = score_messages(data, detector)
    ambiguous = scored[scored.category == "ambiguous"].copy()
    primary = scored[scored.category != "ambiguous"].copy()
    assert (len(primary), len(ambiguous)) == (132, 18)
    primary.to_csv(RESULTS / "evaluation_predictions.csv", index=False)
    ambiguous["classification_changed"] = ambiguous.original_prediction != ambiguous.preprocessed_prediction
    ambiguous.rename(columns={"expected_toxicity": "provisional_label"}).to_csv(
        RESULTS / "ambiguous_analysis.csv", index=False)

    summary = pd.DataFrame({mode: metrics(primary, mode) for mode in MODES}).T
    summary.loc["absolute_difference"] = (summary.loc["preprocessed"] - summary.loc["original"]).abs()
    summary.to_csv(RESULTS / "evaluation_metrics.csv", index_label="approach")

    # Each pair means (original correct, preprocessed correct).
    outcomes = {(True, True): "Both correct", (False, False): "Both incorrect",
                (False, True): "Corrected", (True, False): "Made incorrect"}
    original_ok = primary.original_prediction == primary.expected_toxicity
    processed_ok = primary.preprocessed_prediction == primary.expected_toxicity
    primary["outcome"] = [outcomes[pair] for pair in zip(original_ok, processed_ok)]
    primary[["id", "category", "message", "normalized_message", "annotation_reason", "expected_toxicity",
             "original_toxicity", "preprocessed_toxicity", "original_prediction",
             "preprocessed_prediction", "outcome"]].to_csv(RESULTS / "error_analysis.csv", index=False)
    categories = []
    for category, group in primary.groupby("category"):
        row = {"category": category, "n": len(group)}
        for mode in MODES:
            row.update({f"{mode}_{k}": v for k, v in metrics(group, mode).items()
                        if k in ("accuracy", "fp", "fn")})
        row.update({name: int((group.outcome == name).sum()) for name in outcomes.values()})
        categories.append(row)
    category_results = pd.DataFrame(categories).set_index("category")
    category_results.to_csv(RESULTS / "category_analysis.csv")
    plot_results(RESULTS / "figures", data, primary, summary, category_results)
    print(summary.to_string())


if __name__ == "__main__":
    main()

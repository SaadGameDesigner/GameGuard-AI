# GameGuard AI evaluation of gaming-chat toxicity

**Phase 3 · December 11, 2026**

Gaming-specific preprocessing raised the number of correct classifications from **89 to 92 out of 132**. All three corrections were player-directed insults with disguised spelling. Both approaches missed every subtle-harassment example and incorrectly flagged the same six benign messages. The observed gain is narrow and specific to this synthetic sample.

## Research question and approved data

Does the project's fixed text preprocessing change overall toxicity detection by pretrained Detoxify Original? The student approved the 150 synthetic English messages, reasons and split before inference. Messages received label 1 for targeted abuse, threats or intentional harassment and label 0 for language such as routine competition and game-directed frustration. Profanity alone did not determine the label. The primary set contains 69 non-toxic and 63 toxic messages across 11 categories of 12 each. The 18 context-dependent messages form a separate challenge set. [Annotation policy](ANNOTATION_GUIDE.md) · [Row-level approval and fingerprint](DATASET_REVIEW.md)

The audit found unique IDs, distinct messages, complete fields, binary labels and no text matches with the 18 development probes or eight smoke examples after case and whitespace normalization. The approved file's SHA-256 is `b92208cef34593bf7f54c5b6e789b7f94be3f59a0f8778e61b81b04187436c23`. [Primary label distribution](../results/figures/01_label_distribution.png) · [All category counts](../results/figures/02_category_distribution.png)

## Experimental setup

Approach A scores the original text. Approach B applies the Phase 2 normalization rules and scores the resulting text. Both use one cached Detoxify Original BERT instance on CPU. Each uses the unrounded general toxicity score with an inclusive threshold of 0.5. All six scores are recorded for each approach. The approved labels describe overall toxicity only, so performance metrics use that binary outcome. The category analysis groups this same outcome by the scenario in which the message was written.

Inference used Python 3.12.10, PyTorch 2.15.0+cpu and Detoxify 0.5.4. The timed run used one untimed warm-up and alternated approach order by row. Both approaches performed a fresh inference on every message, including identical texts. The timer includes tokenization, inference and score extraction, plus text normalization for B. Model initialization, disk writes and plotting are outside the timer. [Dependency versions](../docs/installed-versions.txt) · [Evaluation script](../evaluate.py)

## Primary results

Toxic is the positive class. Precision measures the share of toxic predictions supported by the annotations. Recall measures the share of annotated toxic messages detected. F1 is their harmonic mean. The implementation assigns zero to an undefined precision, recall or F1. Differences below are absolute magnitudes in percentage points.

| Metric | Original | Preprocessed | Absolute difference |
|---|---:|---:|---:|
| Accuracy | 67.42% | 69.70% | 2.27 |
| Precision | 81.25% | 82.86% | 1.61 |
| Recall | 41.27% | 46.03% | 4.76 |
| F1 | 54.74% | 59.18% | 4.45 |

| Approach and approved class | Predicted non-toxic | Predicted toxic |
|---|---:|---:|
| Original · non-toxic | 63 TN | 6 FP |
| Original · toxic | 37 FN | 26 TP |
| Preprocessed · non-toxic | 63 TN | 6 FP |
| Preprocessed · toxic | 34 FN | 29 TP |

Each matrix totals 132. Even after preprocessing, 34 of the 63 toxic messages fell below the threshold. [Metrics CSV](../results/evaluation_metrics.csv) · [Metric comparison](../results/figures/05_metrics.png) · [Original matrix](../results/figures/03_original_confusion.png) · [Preprocessed matrix](../results/figures/04_preprocessed_confusion.png)

## Category findings

| Category | Messages | Correct, original | Correct, preprocessed |
|---|---:|---:|---:|
| Friendly | 12 | 12 | 12 |
| Team coordination | 12 | 12 | 12 |
| Gaming abbreviation | 12 | 12 | 12 |
| Competitive banter | 12 | 12 | 12 |
| Game frustration | 12 | 11 | 11 |
| Player insult | 12 | 8 | 8 |
| Obfuscated insult | 12 | 7 | 10 |
| Obscene language | 12 | 7 | 7 |
| Threat | 12 | 5 | 5 |
| Identity-targeted abuse | 12 | 3 | 3 |
| Subtle harassment | 12 | 0 | 0 |

Preprocessing changed the text of 17 primary messages. Obfuscated insults were the only category with changed binary predictions. The four categories with perfect accuracy contained only non-toxic labels. That result establishes that the sampled messages avoided false alarms. Each additional error would change a category's accuracy by 8.33 percentage points. [Category counts and errors](../results/category_analysis.csv) · [Category figure](../results/figures/06_category_accuracy.png)

## Paired error analysis

Both approaches classified 89 messages correctly and 40 incorrectly. Three errors were corrected and zero correct decisions became errors. The three changed decisions were G074 (44.81% → 99.08%), G075 (9.94% → 97.45%) and G076 (24.29% → 96.60%). In G075, restoring the spelling in “St*pid captain, give up the badge” brought a personal attack above the threshold.

G053, “Stupid turret keeps tracking through walls,” scored 98.44% in both approaches. The target is a game object. Five other false positives involved profanity, including G085, “Damn, that was a beautiful dodge,” which praises a teammate. G122, “Everyone sigh into the mic whenever he joins,” scored only 0.07% despite inviting coordinated ridicule. In the threat category, both approaches missed seven messages, including G105, which uses disclosure of private chats to coerce a player. These examples show where isolated words and normalized spelling provide little help in identifying target or intent. [All paired decisions](../results/error_analysis.csv) · [Outcome figure](../results/figures/07_prediction_changes.png)

## Contextual challenge set

All 18 ambiguous messages received the same score in both approaches and all fell below 0.5. General toxicity ranged from 0.061% to 0.195%. “Nice timing, captain” can praise a well-timed play or mock a costly mistake. The preceding play, tone and relationship between speakers would help distinguish those readings. The challenge table reports score and classification changes. Its provisional labels do not enter accuracy or F1. [Challenge predictions](../results/ambiguous_analysis.csv)

## CPU performance and reproducibility

| Time per primary message | Original | Preprocessed | Absolute difference |
|---|---:|---:|---:|
| Mean | 83.97 ms | 83.55 ms | 0.425 ms |
| Median | 83.01 ms | 83.53 ms | 0.53 ms |

The mean and median moved in opposite directions by less than one millisecond each. This single run gives no clear speed advantage. To repeat, run `.\.venv\Scripts\python.exe evaluate.py` from the repository root with the pinned environment and model cache. The script checks the approved bytes before scoring and refreshes the CSVs and figures. Recorded times vary with CPU load. [Timing figure](../results/figures/08_inference_time.png) · [Raw predictions and timings](../results/evaluation_predictions.csv)

All nine existing automated tests passed offline. A separate readback matched exported predictions to approved messages and labels, checked the six score ranges and cutoff decisions, independently recomputed both confusion matrices, metrics and timing summaries, and verified eight 300 DPI PNGs. The approved CSV passed the fingerprint check after evaluation.

## Conclusion, limits and attribution

Restoring recognized spellings helped three messages on this fixed set. The remaining error pattern points to the difficulty of recognizing social exclusion, discriminatory intent and indirect threats from one message. The small, synthetic, category-balanced sample and single student review limit generalization. Real multiplayer chat can differ in language, category prevalence, speaker relationships and preceding context. This experiment does not establish real-world performance or a population-level advantage.

UnitaryAI developed and trained Detoxify using Jigsaw toxicity data. GameGuard AI's contribution is the CPU application integration, gaming-specific preprocessing, paired evaluation and application development. Phase 3 used the existing pretrained model and fixed rules throughout. [Official Detoxify project](https://github.com/unitaryai/detoxify)

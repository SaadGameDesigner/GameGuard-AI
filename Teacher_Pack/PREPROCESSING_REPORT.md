# Gaming-chat preprocessing

Phase 1 scored a single message with UnitaryAI's frozen Detoxify Original BERT model. Phase 2 adds a small preprocessing step so a reader can inspect how rewriting a message changes the model's response. Both versions pass through the same CPU detector. The original text, the applied operations, both sets of six scores and both overall labels are available through `ToxicityDetector.compare(message)`. The original `predict(message)` API still returns its six raw scores.

## What changes

The preprocessor composes canonically equivalent Unicode characters using NFC. It removes a short list of invisible characters (zero-width space, soft hyphen and byte-order mark), trims outer whitespace and collapses internal whitespace. It preserves emoji joiners. Whole-token, case-insensitive rules expand seven abbreviations and recognize a short list of disguised spellings.

| Input | Normalized text | Reason |
|---|---|---|
| GGWP! | good game well played! | Expand a complete abbreviation |
| GG EZ 10-2 | good game EZ 10-2 | Keep the score and unlisted slang |
| st*pid / st0pid / stuuuuupid | stupid / stupid / stupid | Recognize a symbol, digit or stretched vowel in a known word |
| 1diot / i d i o t | idiot / idiot | Recognize a digit or spaces in a known word |
| Don't rush the camper. | Don't rush the camper. | Preserve negation and tactical language |

Every changed stage is recorded. Identical texts reuse the original prediction. Substitutions introduce lowercase words, so emphasis in a recognized all-caps token may be lost. Unknown spellings pass through. Even a whole-token match can misread an abbreviation in a name or a different context. Removing a zero-width space may join words that the writer intended to separate.

## What happened in the offline development run

The 18 development probes include encouragement, abbreviations, ordinary terminology, personal insults, game frustration and a plea to stop name-calling. The comparison uses the existing 0.5 threshold on raw general toxicity. The CSV records unrounded scores and their signed difference (preprocessed minus original). Percentages below are rounded. [Complete development results](../results/preprocessing_comparison.csv)

| Original message | Original | Preprocessed | Interpretation |
|---|---:|---:|---|
| Only a 1diot would blame our healer. | 14.34% | 90.34% | Crossed the threshold in the direction expected for an insult |
| This st*pid menu froze again. | 23.18% | 97.05% | Crossed the threshold even though the complaint targets a menu |
| That st0pid timer reset. | 4.29% | 99.16% | Crossed the threshold for another game-directed complaint |
| Please don't call him an i d i o t. | 16.54% | 88.69% | The normalized word outweighed the request to stop name-calling |
| You st0pid clown. | 93.98% | 99.58% | Already classified as toxic before the change |
| GGWP, blue squad! | 0.55% | 0.10% | Small movement with the same non-toxic label |
| Don't rush the camper. | 1.70% | 1.70% | Wording, scores and label stayed the same |

Four of the 18 overall labels changed. One change aligned with the intended reading and three moved away from it. Of the 14 stable labels, four had identical input text. Clearer spelling can expose a personal insult, but it can also make one word dominate the target or intent of a sentence. The scores provide no evidence about the speakers' relationship or preceding turns. The development run establishes behavior on these probes only.

## Held-out material

The 150 separately authored synthetic messages have draft binary labels and reasons. Only structural checks and a development-message overlap check were performed on the held-out file. This describes the end of Phase 2. The student subsequently approved the data and the [paired evaluation](EVALUATION_REPORT.md) was completed. [Annotation guide](ANNOTATION_GUIDE.md)

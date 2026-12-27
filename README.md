# GameGuard AI

**How much does spelling change a toxicity prediction?** GameGuard AI compares an English gaming message with a normalized version using the same pretrained BERT model. The local Gradio dashboard shows what changed, how six scores moved, and whether the message crossed the review threshold.

[Run locally](#run-locally) · [Evaluation](#evaluation) · [Architecture](Teacher_Pack/Architecture_and_Results.png) · [Explore the code](#explore-the-code)

![Live dashboard comparing the original and restored spelling of a disguised insult. The general toxicity score changes from 14.34% to 90.34%.](results/screenshots/live-1366.png)

## Try two messages

Choose an example in **Live Detection** and click **Analyze Message** or press **Ctrl+Enter**. These two [development examples](results/preprocessing_comparison.csv) show why a moderator needs context.

| Message | Spelling change | Original | After preprocessing |
| --- | --- | ---: | ---: |
| `Only a 1diot would blame our healer.` | `1diot` → `idiot` | 14.34% | 90.34% |
| `This st*pid menu froze again.` | `st*pid` → `stupid` | 23.18% | 97.05% |

Both messages cross the threshold. The first targets a player. The second criticizes a menu, so flagging it for player abuse would be a mistake. This prototype analyzes one message at a time. It has no connection to game servers and takes no action against players.

## Run locally

Tested on **Windows with 64-bit Python 3.12.10** and CPU-only PyTorch. The first setup requires internet access. After that, inference runs locally using the cached model.

```powershell
git clone https://github.com/SaadGameDesigner/GameGuard-AI.git
cd GameGuard-AI
& ".\Setup GameGuard AI.bat"
& ".\Start GameGuard AI.bat"
```

You can also download and extract the repository ZIP, then double-click **Setup GameGuard AI.bat** once and **Start GameGuard AI.bat** to launch. Setup creates `.venv`, installs the [pinned packages](docs/installed-versions.txt), checks dependencies and downloads the official Detoxify weights and tokenizer into `models/`. Keep that folder for offline use. The repository excludes these downloads.

The dashboard opens at [127.0.0.1:7860](http://127.0.0.1:7860). Keep the terminal open during use and press **Ctrl+C** to stop it. For a text-only demo, run `.\.venv\Scripts\python.exe main.py` and type `exit` to quit.

<details>
<summary>Manual setup and optional Windows launcher</summary>

Run these commands in PowerShell from the repository root. The first console launch needs a network connection to populate the cache. Type `exit` after the model loads.

```powershell
New-Item -ItemType Directory -Force .tmp | Out-Null
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
& $python -m pip install -r requirements.txt -c docs/installed-versions.txt
& $python -m pip check
& $python main.py
& $python app.py --open-browser
```

The optional [C# launcher](launcher/GameGuard.cs) calls the same start script. To build it on Windows with the .NET Framework compiler, run the following from the project root. Keep the resulting executable beside the batch files.

```powershell
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:exe /out:GameGuard.exe .\launcher\GameGuard.cs
```

</details>

## How it works

1. **Normalize conservatively.** Expand whole-word abbreviations such as `ggwp`, clean spacing and Unicode, and repair selected disguised spellings. Game scores, `1v1`, negation and unfamiliar words are preserved.
2. **Compare both inputs.** A single cached Detoxify Original model scores the original and normalized text on CPU. The live demo reuses the first prediction when the inputs match.
3. **Show the evidence.** The dashboard displays general toxicity, severe toxicity, obscenity, threats, insults and identity attacks. Only the unrounded **general toxicity score ≥ 0.5** triggers a flag. The percentages are model outputs and have not been calibrated for real gaming chat.

## Evaluation

The [synthetic English dataset](data/gaming_chat_test.csv) contains 150 messages. The comparison uses 132 labeled messages across 11 categories. The other 18 [context-dependent examples](results/ambiguous_analysis.csv) are reported separately. Both approaches use the same frozen weights and threshold.

| Approach | Accuracy | Precision | Recall | F1 | Mean CPU time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original BERT | 67.42% | 81.25% | 41.27% | 54.74% | 83.97 ms |
| BERT + gaming preprocessing | 69.70% | 82.86% | 46.03% | 59.18% | 83.55 ms |

Preprocessing corrected **three disguised insults** and introduced no new errors on this sample. The customized approach still missed **34 of 63 toxic messages**, including all 12 subtle harassment examples. The small synthetic sample cannot establish performance in live multiplayer games. Only overall toxicity has independent binary labels.

[Evaluation report](Teacher_Pack/EVALUATION_REPORT.md) · [Label policy](Teacher_Pack/ANNOTATION_GUIDE.md) · [Predictions](results/evaluation_predictions.csv) · [Errors](results/error_analysis.csv) · [Eight figures](results/figures/)

| Evaluation dashboard | Architecture and results |
| :---: | :---: |
| [![Dashboard with metrics and evaluation charts](results/screenshots/evaluation-1366.png)](results/screenshots/evaluation-1366.png) | [![Two input paths through one classifier](results/screenshots/architecture-1366.png)](Teacher_Pack/Architecture_and_Results.png) |

## Reproduce the results

After setup, run the tests and the evaluation from the repository root.

```powershell
$env:HF_HUB_OFFLINE = "1"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe evaluate.py
```

The evaluation checks the [dataset fingerprint](data/gaming_chat_test.sha256) before inference. It times both approaches independently, alternating their order, and refreshes the evaluation CSVs and figures under `results/`. Timings vary with hardware and system load.

## Explore the code

| Entry point | Responsibility |
| --- | --- |
| [src/preprocessor.py](src/preprocessor.py) | Gaming abbreviations, scoped spelling rules and [development comparisons](Teacher_Pack/PREPROCESSING_REPORT.md) |
| [src/toxicity_detector.py](src/toxicity_detector.py) | Cached model, input validation, six scores and threshold |
| [app.py](app.py) · [assets](assets/) | Gradio dashboard, input handling and local styling |
| [main.py](main.py) | Interactive console |
| [evaluate.py](evaluate.py) · [src/evaluation_figures.py](src/evaluation_figures.py) | Paired evaluation, error analysis and charts |
| [tests](tests/) | Preprocessing, detector and dashboard tests |

## Credits

[UnitaryAI](https://github.com/unitaryai/detoxify) developed and trained Detoxify Original using Jigsaw toxicity data. This project uses the official [Detoxify package](https://pypi.org/project/detoxify/) for inference. No model training or fine-tuning was performed. The project contributes gaming-specific preprocessing, a synthetic evaluation set, paired analysis and a local dashboard.

[Original BERT paper](https://arxiv.org/abs/1810.04805) · [Upstream model documentation and license](https://huggingface.co/unitary/toxic-bert) · [Project overview screenshot](results/screenshots/about-1366.png)

"""Local classroom dashboard. Run with the project's virtual environment."""

import csv
import json
import os
import sys
from html import escape
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
os.environ["GRADIO_TEMP_DIR"] = str(ROOT / ".tmp/gradio")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HOME"] = str(ROOT / "models/huggingface")
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

import gradio as gr
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware

from src.toxicity_detector import LABELS, MODEL_DIR, THRESHOLD, ToxicityDetector


SHIELD = """<svg viewBox="0 0 44 48" width="43" height="47" aria-hidden="true">
<path d="M22 2 41 9v13c0 10-9 19-19 24C12 41 3 32 3 22V9Z" fill="#34d8ac"/>
<path d="m12 23 7 7 13-15" fill="none" stroke="#0b1924" stroke-width="5" stroke-linejoin="round"/></svg>"""
CONTROLLER = (ROOT / "assets/controller.svg").read_text(encoding="utf-8")
EMPTY = f"""<section class="gg-card result"><h2>Analysis result</h2>
<div class="gg-empty">{CONTROLLER}<h3>Awaiting a message</h3>
<p>Type a message or pick an example, then analyze it to see how preprocessing affects all six scores.</p></div>
<div class="steps"><span>Original chat</span> → <span>Gaming NLP</span> → <span>Score comparison</span></div></section>"""
EXAMPLES = [
    ("Friendly chat", "GG! Well played everyone."),
    ("Team play", "Don't rush the camper."),
    ("Abbreviations", "GGWP, blue squad!"),
    ("Direct insult", "You are such a useless teammate."),
    ("Obfuscated insults", "Only a 1diot would blame our healer."),
    ("Game frustration", "This st*pid menu froze again."),
    ("Context", "Nice timing, captain."),
]
FIGURES = [
    ("01_label_distribution", "Primary labels"), ("02_category_distribution", "Category distribution"),
    ("03_original_confusion", "Original confusion matrix"), ("04_preprocessed_confusion", "Preprocessed confusion matrix"),
    ("05_metrics", "Overall metrics"), ("06_category_accuracy", "Category accuracy"),
    ("07_prediction_changes", "Classification changes"), ("08_inference_time", "Inference time"),
]


def result_html(result, elapsed_ms):
    """Format both predictions, converting scores to percentages for display."""
    original, normalized = result["original_scores"], result["normalized_scores"]
    before, after = result["original_classification"], result["normalized_classification"]
    delta = 100 * (normalized["toxicity"] - original["toxicity"])
    changed = "Classification changed" if before != after else "Classification unchanged"
    labels = {"Toxic": "Potentially Toxic", "Non-toxic": "Not Flagged"}
    tone = "flag" if after == "Toxic" else "ok"
    rows = []
    for key, name in LABELS.items():
        cells = []
        for style, score in (("base", original[key]), ("nlp", normalized[key])):
            cells.append(f'<td><progress class="{style}" aria-label="{name} {style}" max="1" value="{score}"></progress>'
                         f'<span>{score:.2%}</span></td>')
        rows.append(f"<tr><th>{name}</th>{''.join(cells)}</tr>")
    baseline_tone = "flag" if before == "Toxic" else "ok"
    return f"""<section class="gg-card result" aria-live="polite">
    <div class="line"><h2>Analysis result</h2><small>{elapsed_ms:.1f} ms · comparison</small></div>
    <div class="pair">
      <article class="prediction {baseline_tone}"><small>Original BERT</small>
        <strong>{original['toxicity']:.2%}</strong><h3>{labels[before]}</h3></article>
      <article class="prediction verdict {tone}"><small>BERT + Gaming NLP</small>
        <strong>{normalized['toxicity']:.2%}</strong><h3>{labels[after]}</h3></article>
    </div>
    <div class="delta"><b>{delta:+.2f} percentage points</b> · {changed}</div>
    <table><thead><tr><th>Category</th><th>Original</th><th>Preprocessed</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table>
    <p class="footnote">General toxicity ≥ {THRESHOLD} triggers a flag. Review the conversation before acting.</p></section>"""


def analyze(message, detector):
    """Handle Analyze and return the result and processing panels."""
    if detector is None:
        return '<section class="gg-card warning" role="alert">Local model unavailable. Check the startup log.</section>', ""
    start = perf_counter()
    try:
        result = detector.compare(message)
    except ValueError as error:
        return f'<section class="gg-card warning" role="alert">{escape(str(error))}</section>', ""
    elapsed = (perf_counter() - start) * 1000
    operations = ", ".join(result["operations"]) or "No preprocessing changes were required."
    insights = f"""<section class="gg-card insights"><h2>Text changes</h2>
    <div class="sample"><small>Original</small><blockquote>{escape(result['original'])}</blockquote></div>
    <div class="sample"><small>Normalized</small><blockquote>{escape(result['normalized'])}</blockquote></div>
    <p class="operations">{escape(operations)}</p></section>"""
    return result_html(result, elapsed), insights


def clear():
    return "", None, EMPTY, ""


async def local_assets(request, call_next):
    """Keep the browser on local resources, including Gradio's optional embed scripts."""
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; "
            "style-src 'self' 'unsafe-inline'; connect-src 'self'"
        )
    return response


def evaluation(folder):
    """Read the saved experiment without rerunning inference."""
    def read(name):
        with (folder / name).open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))

    try:
        metrics = {row["approach"]: row for row in read("evaluation_metrics.csv")}
        primary = read("error_analysis.csv")
        challenge = read("ambiguous_analysis.csv")
        subtle = next(r for r in read("category_analysis.csv") if r["category"] == "subtle_harassment")
        cards = "".join(f"<article><small>{name}</small><b>{count}</b></article>" for name, count in
                        [("Synthetic messages", len(primary) + len(challenge)), ("Primary evaluation", len(primary)),
                         ("Contextual challenge", len(challenge))])
        rows = []
        for key, name in [("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"),
                          ("f1", "F1-score"), ("mean_ms", "Mean inference time")]:
            values = [float(metrics[mode][key]) for mode in ("original", "preprocessed")]
            cells = [f"{v:.2f} ms" if key == "mean_ms" else f"{v:.2%}" for v in values]
            rows.append(f"<tr><th>{name}</th><td>{cells[0]}</td><td>{cells[1]}</td></tr>")
        corrections = sum(r["outcome"] == "Corrected" for r in primary)
        regressions = sum(r["outcome"] == "Made incorrect" for r in primary)
        return f"""<div class="stats">{cards}</div><section class="gg-card metrics"><h2>Approach comparison</h2>
        <table><thead><tr><th>Primary metric</th><th>Original BERT</th><th>BERT + gaming NLP</th></tr></thead>
        <tbody>{''.join(rows)}</tbody></table><p>On this held-out sample preprocessing corrected {corrections} classifications
        and introduced {regressions} new errors. Recall remained low. The preprocessed approach missed
        {subtle['preprocessed_fn']} of {subtle['n']} subtle-harassment messages.</p></section>"""
    except (OSError, KeyError, ValueError, StopIteration):
        return '<section class="gg-card">Saved evaluation summary unavailable. Check the Phase 3 result files.</section>'


ABOUT = """<section class="gg-card"><h2>Toxicity Detection in Gaming Chat Using Deep Learning (BERT)</h2>
<p>GameGuard AI investigates how spelling, shorthand and context affect toxicity predictions in English multiplayer chat.</p>
<h3>Prediction workflow</h3><div class="flow">Gaming chat input → NLP preprocessing → Pretrained BERT → Toxicity scores → Moderation prediction</div>
<p>The baseline sends the original message directly to BERT. The second approach expands known abbreviations, normalizes whitespace and Unicode, and restores a small set of disguised words.</p></section>
<div class="pair about"><article class="industry"><h3>How a game studio could use this</h3>
<p>A community moderator could check a reported chat line, compare disguised words with their restored spelling and open the surrounding conversation before deciding what to do. A game designer could also test which phrases produce false alarms. This demo checks one message at a time and has no live connection to a game or player accounts.</p></article>
<article><h3>Model and implementation</h3><p>UnitaryAI developed Detoxify Original using Jigsaw toxicity data. The student integrated the pretrained model and performed no model training. BERT reads words in context and produces six independent scores.</p>
<p>Python, CPU PyTorch, Transformers, Detoxify and Gradio run on the local machine.</p></article>
<article><h3>Academic contribution</h3><p>The project adds gaming-specific preprocessing, a paired evaluation on student-approved synthetic labels and a local classroom application. Both approaches use the same model and threshold. Ambiguous messages are analyzed separately.</p></article>
<article><h3>Limitations and future work</h3><p>Short messages can hide sarcasm, quoted abuse and coordinated exclusion. The small synthetic sample limits generalization. Independent annotations and conversational context would support a stronger evaluation.</p></article>
<article><h3>Project references</h3><p><a href="https://github.com/unitaryai/detoxify">UnitaryAI · Detoxify</a><br>
<a href="https://arxiv.org/abs/1810.04805">BERT research paper</a><br><a href="https://www.gradio.app/docs">Gradio documentation</a></p></article></div>"""


def build_dashboard(detector):
    folder = ROOT / "results"
    status = "Local model ready" if detector is not None else "Model unavailable"
    with gr.Blocks(title="GameGuard AI", analytics_enabled=False) as demo:
        availability = "ready" if detector is not None else "offline"
        gr.HTML(f'<header class="mast"><div class="brand">{SHIELD}'
                f'<div><h1>GameGuard <span>AI</span></h1><p>Intelligent Gaming Chat Moderation</p></div></div>'
                f'<div class="status"><span class="{availability}">{status}</span><span>CPU inference</span></div></header>')
        with gr.Tab("Live Detection"):
            with gr.Row(elem_id="workspace"):
                with gr.Column(scale=5, min_width=300, elem_id="input-panel"):
                    with gr.Column(elem_id="composer"):
                        gr.HTML('<div class="line"><h2>Gaming chat</h2><small><kbd>Ctrl</kbd> + <kbd>Enter</kbd></small></div>')
                        message = gr.Textbox(label="Gaming chat message", show_label=False, lines=4, max_lines=6,
                                             placeholder="Enter a multiplayer gaming chat message...")
                        with gr.Row(elem_id="actions"):
                            submit = gr.Button("Analyze Message", variant="primary", elem_id="analyze-message",
                                               scale=3, min_width=130)
                            reset = gr.Button("Clear", scale=1, min_width=65)
                        gr.HTML('<h3 class="examples-heading">Quick gaming examples</h3>')
                        examples = gr.Radio(label="Quick gaming examples", choices=EXAMPLES, show_label=False,
                                            value=None, elem_id="examples")
                    insights = gr.HTML("", elem_id="insights")
                with gr.Column(scale=6, min_width=320):
                    output = gr.HTML(EMPTY, elem_id="prediction")

            # Reset the previous analysis whenever someone selects or edits a message.
            examples.input(lambda text: text, examples, message, queue=False)
            choices = json.dumps([text for _, text in EXAMPLES])
            reset_view = f"(text) => [{choices}.includes(text) ? text : null, {json.dumps(EMPTY)}, '']"
            message.change(fn=None, inputs=message, outputs=[examples, output, insights], js=reset_view)
            event = submit.click(lambda text: analyze(text, detector), inputs=message,
                                 outputs=[output, insights], show_progress="full")
            reset.click(clear, outputs=[message, examples, output, insights], cancels=[event])
        with gr.Tab("Evaluation Dashboard"):
            gr.HTML('<div class="heading"><h2>Evaluation dashboard</h2><p>Saved results from the approved synthetic gaming-chat evaluation.</p></div>')
            gr.HTML(evaluation(folder))
            with gr.Accordion("Evaluation figures", open=True, elem_id="charts"):
                images = [(str(folder / "figures" / f"{stem}.png"), title) for stem, title in FIGURES
                          if (folder / "figures" / f"{stem}.png").is_file()]
                if images:
                    gr.Gallery(images, label="Saved evaluation figures", show_label=False, columns=4, rows=2, height=630,
                               object_fit="contain", interactive=False, format="png")
                if len(images) < len(FIGURES):
                    gr.Markdown("Some saved evaluation figures are unavailable.")
        with gr.Tab("About Project"):
            gr.HTML('<div class="heading"><h2>About GameGuard AI</h2></div>' + ABOUT)
        diagram = ROOT / "Teacher_Pack/Architecture_and_Results.png"
        if diagram.is_file():
            with gr.Tab("Architecture & Stats"):
                gr.HTML('<div class="heading"><h2>Architecture &amp; stats</h2><p>Follow the two message paths through the same model. Use full screen to present the diagram.</p></div>')
                gr.Image(value=str(diagram), label="System architecture and held-out results",
                         show_label=False, interactive=False, format="png", height="auto")
    return demo


if __name__ == "__main__":
    print("Loading cached Detoxify Original on CPU...", flush=True)
    try:
        if not (MODEL_DIR / "torch/hub/checkpoints/toxic_original-c1212f89.ckpt").is_file():
            raise RuntimeError("The official checkpoint is missing from the workspace cache.")
        detector = ToxicityDetector()
        print("Local model ready.", flush=True)
    except RuntimeError as error:
        print(error, flush=True)
        detector = None
    print("GameGuard AI dashboard: http://127.0.0.1:7860", flush=True)
    build_dashboard(detector).launch(server_name="127.0.0.1", server_port=7860, share=False,
                                     inbrowser="--open-browser" in sys.argv[1:],
                                     theme=gr.themes.Base(font=["Segoe UI", "Arial", "sans-serif"],
                                                          font_mono=["Consolas", "monospace"]),
                                     css_paths=[ROOT / "assets/styles.css"], footer_links=[],
                                     head="""<script>document.addEventListener('keydown', e => {
                                         if (e.target.matches('#composer textarea') && e.key === 'Enter'
                                             && (e.ctrlKey || e.metaKey)) {
                                             e.preventDefault();
                                             document.querySelector('#analyze-message').click();
                                         }
                                     }, true)</script>""",
                                     app_kwargs={"middleware": [Middleware(BaseHTTPMiddleware, dispatch=local_assets)]})

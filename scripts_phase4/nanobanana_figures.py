#!/usr/bin/env python3
"""
Nano Banana Pro (Gemini image model) versions of Fig 1 and Fig 5 for the MASTER paper only (main.tex).

npj Digital Medicine's 2026 AI risk framework does not clearly cover AI-drawn schematics (older Nature Portfolio wording
banned generative-AI images), so main_npj.tex keeps the vector figures (paper-schematic HTML; matplotlib fig_frontier). The master may use these raster versions;
any journal submission must switch back to the vector files.

Each call sends the current vector figure as a layout/content reference plus a text spec, and writes
outputs/paper_v2/figures/<name>_nb.png. The Fig 5 prompt lists every plotted value; the output must be checked by eye
against those values before use (an image model can draw wrong numbers).

Run:  GEMINI_API_KEY=... python3 scripts_phase4/nanobanana_figures.py fig1|fig5 [--cap 1.5]
Cost: printed from usageMetadata (output image tokens $120/M, input $2/M); stops if the session total would pass --cap.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "outputs" / "paper_v2" / "figures"
MODEL = "gemini-3-pro-image"
LEDGER = ROOT / "outputs" / "paper_v2" / "figures" / "_nanobanana_cost.json"

STYLE = ("Publication figure for a Nature-family medical journal. Flat vector-like illustration on a pure white "
         "background, Arial/Helvetica typography, one blue colour ramp (#0F4D92 dark, #3775BA mid, #E5EEF8 light tint) "
         "with neutral greys, thin 1 px outlines, small rounded corners, simple line icons, orthogonal arrows, generous "
         "but even spacing, no shadows, no gradients, no 3D, no clip-art people, no decorative elements. All text must "
         "be spelled exactly as given and be crisp and legible at 180 mm width.")

SPECS = {
    "fig1": dict(ref="pipeline_architecture.png", out="pipeline_architecture_nb.png", aspect="3:2", prompt=STYLE + """
Redraw the attached pipeline diagram as a polished academic schematic. Keep exactly these components, labels, numbers and
arrows (do not add or remove any component, number or claim):
- Inputs (top): "Patient question" (subtitle "lay language") and "Trial corpus" (subtitle "ClinicalTrials.gov; TREC CT"), both arrow into Retrieval.
- Stage 1 "Retrieve": box "Retrieval" containing "BM25 full-text" -> "Cross-encoder rerank".
- Stage 2 "Select": box "Trial-first single-context selector" (subtitle "five-gate ensemble") with five gate chips:
  "ρ ≥ 1.35", "τ ≥ 0.28", "μ ≥ −4.5", "κ ≤ 2", "generic-flag off"; caption line "all gates pass: accept one dominant trial; otherwise abstain".
  A side arrow labelled "no dominant trial" goes right to a grey box "Abstain" (subtitle "clarification prompt: study title or NCT number").
- Stage 3 "Ground": arrow labelled "accept t*" down to the single dark-blue box "Single-trial evidence E* (selected trial only)".
- Stage 4 "Generate": E* branches to three boxes "Guarded eligibility triage", "Consent-style explanation",
  "Uncertainty-aware teach-back", which all arrow into a wide box "Coordinator-reviewable pre-screening bundle".
- Right side: grey panel "Per-query audit trail" listing "evidence set", "selector decision", "raw and parsed output",
  "judge scores", "JSON record", with a dashed arrow from E*.
- Numbered stage markers 1-4 in small dark-blue circles on the left: "Retrieve", "Select", "Ground", "Generate".
Landscape layout, main flow top-to-bottom on the left two-thirds, abstain and audit on the right third. No title text."""),
    "fig7": dict(ref="deployment_workflow.png", out="deployment_workflow_nb.png", aspect="16:9", prompt=STYLE + """
Redraw the attached swim-lane diagram as a polished academic schematic. Keep exactly these lanes, boxes, labels,
step numbers and arrows (do not add or remove anything):
- Title at top: "Primary deployment: supervised use by clinical-trial coordinators".
- Four horizontal lanes with a left header each: "Patient", "Automated pipeline", "Study coordinator",
  "Audit and governance" (the last lane grey).
- Patient lane: box "Asks a trial question" with step badge 1 (left); box "Reads the reviewed answer" with step badge 4 (right).
- Automated pipeline lane: the only dark-blue box, "Single-trial guarded answer", step badge 2, directly below box 1.
- Study coordinator lane: small box "Enters patient information" (left) with an arrow up into the guarded answer;
  light-blue box "Reviews every Q&A; final eligibility decision" with step badge 3 (right).
- Audit and governance lane: box "Per-query audit JSON" (below the guarded answer) and box
  "Safety monitor → governance review" with small subtitle "leak, parse-failure and over-abstention rates" (right).
- Solid arrows: 1 → 2 (down); 2 → 3 (right then down); 3 → 4 (up). Dashed grey arrows: 2 → "Per-query audit JSON";
  3 → "Safety monitor → governance review".
Keep the lane order and the left-to-right placement of the attached figure."""),
    "fig5": dict(ref="phase5_safety_utility_frontier.png", out="phase5_safety_utility_frontier_nb.png", aspect="16:9",
                 prompt=STYLE + """
Redraw the attached scatter plot as a clean publication chart. It is a DATA figure: every value below must be plotted
exactly; do not invent, move or round any point, tick or label.
Axes: x = "Utility: dual-judge rubric overall mean (1–5 scale)", ticks 2.8, 3.0, 3.2, 3.4, 3.6;
y = "Semantic cross-trial flag rate (%)" with second line "(dual-judge consensus, 95% CI)", ticks 0, 10, 20, 30, 40, 50, 60, 70.
Points (x, y%, vertical 95% CI low–high), red circles for baselines, one blue star for the pipeline:
- "B3 citation-enforced": x 2.88, y 56.8, CI 50.1–63.4 (red circle)
- "B1 multi-trial RAG": x 3.10, y 59.0, CI 52.3–65.5 (red circle)
- "B2 prompt-only guard": x 3.12, y 50.0, CI 43.3–56.7 (red circle)
- "B4 top-1": x 3.59, y 3.1, CI 1.2–6.2 (red circle)
- "V-final": x 3.61, y 1.8, CI 0.9–3.1 (blue star)
Each point has a thin vertical error bar with small caps. Light grey horizontal gridlines only, left and bottom axis
lines only. Inset in the lower middle titled "Single-trial systems (zoom)": x 3.55–3.67, y 0–7, showing only B4 top-1
and V-final with their error bars and labels, connected to a small rectangle around those points on the main axes."""),
}


def call(spec: dict, key: str) -> tuple[bytes, dict]:
    ref = base64.b64encode((FIG / spec["ref"]).read_bytes()).decode()
    body = {"contents": [{"parts": [{"text": spec["prompt"]}, {"inline_data": {"mime_type": "image/png", "data": ref}}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": spec["aspect"], "imageSize": "4K"}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    resp = json.load(urllib.request.urlopen(req, timeout=300))
    img = next(p["inlineData"]["data"] for c in resp["candidates"] for p in c["content"]["parts"] if "inlineData" in p)
    return base64.b64decode(img), resp.get("usageMetadata", {})


def cost(u: dict) -> float:
    out = u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    return round(u.get("promptTokenCount", 0) * 2e-6 + out * 120e-6, 4)


def main() -> int:
    name = sys.argv[1]
    cap = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 1.5
    key = os.environ["GEMINI_API_KEY"]
    spent = json.loads(LEDGER.read_text())["total"] if LEDGER.exists() else 0.0
    if spent + 0.30 > cap:   # ponytail: 4K image ≈ $0.24-0.27; refuse a call that could pass the cap
        print(f"[stop] spent ${spent:.2f}; next call could pass cap ${cap:.2f}")
        return 1
    png, usage = call(SPECS[name], key)
    out = FIG / SPECS[name]["out"]
    out.write_bytes(png)
    c = cost(usage)
    LEDGER.write_text(json.dumps({"total": round(spent + c, 4)}))
    print(f"[wrote] {out.name}  cost ${c:.3f}  session total ${spent + c:.3f}  usage {usage}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

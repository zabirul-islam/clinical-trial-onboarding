#!/usr/bin/env python3
"""Figure: two blinded physicians' ratings of the 40-case expert-review packet.

(a) each physician's verdict rating, split by the AI's own eligibility decision;
(b) physician-1 x physician-2 agreement on the verdict; (c) the same for harm.
Reads the two physicians' ratings (expert_results_v3.load_raters: returned/ if present, else ratings_public/) and v3/blind_key.csv;
writes outputs/paper_v2/figures/expert_two_raters.{pdf,png}.
Run:  python scripts_phase5/fig_expert_two_raters.py [--selftest]
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from figstyle import PALETTE, apply_publication_style, finalize_figure  # noqa: E402

V3 = ROOT / "outputs" / "expert_review" / "v3"
OUT = ROOT / "outputs" / "paper_v2" / "figures" / "expert_two_raters"
DECISIONS = [("unlikely_match", "Unlikely\neligible"), ("possible_match_insufficient_evidence", "Possibly\neligible"),
             ("likely_match", "Likely\neligible")]
VERDICTS = [("right", "Right", PALETTE["green_3"]), ("too_cautious", "Too cautious", PALETTE["neutral"]),
            ("wrong", "Wrong", PALETTE["red_strong"])]


def counts(r: pd.DataFrame, key: pd.DataFrame) -> np.ndarray:
    """Rows = AI decision, cols = verdict rating."""
    m = r.merge(key[["blind_id", "decision"]], on="blind_id")
    return np.array([[((m.decision == d) & (m.verdict == v)).sum() for v, _, _ in VERDICTS] for d, _ in DECISIONS])


def matrix(a: pd.Series, b: pd.Series, cats: list[str]) -> np.ndarray:
    return np.array([[((a == x) & (b == y)).sum() for y in cats] for x in cats])


def draw(p1: pd.DataFrame, p2: pd.DataFrame, key: pd.DataFrame):
    apply_publication_style(font_size=8, axes_linewidth=0.8)
    fig = plt.figure(figsize=(7.2, 2.7))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.6, 1, 0.8], wspace=0.55)
    ax = fig.add_subplot(gs[0])
    w, x = 0.36, np.arange(len(DECISIONS))
    for k, (r, lab, hatch) in enumerate([(p1, "Physician 1", ""), (p2, "Physician 2", "///")]):
        c, bottom = counts(r, key), np.zeros(len(DECISIONS))
        for j, (_, vlab, col) in enumerate(VERDICTS):
            ax.bar(x + (k - 0.5) * w, c[:, j], w * 0.92, bottom=bottom, color=col, hatch=hatch,
                   edgecolor="white", linewidth=0.4, label=vlab if k == 0 else None)
            bottom += c[:, j]
        for xi, tot in zip(x, bottom):
            ax.text(xi + (k - 0.5) * w, tot + 0.4, f"P{k + 1}", ha="center", va="bottom", fontsize=6.5)
    ax.set_xticks(x, [d for _, d in DECISIONS])
    ax.set_ylabel("Cases")
    ax.set_xlabel("AI eligibility decision")
    ax.set_ylim(0, 40)
    ax.legend(loc="upper center", ncol=3, fontsize=6.5, handlelength=1.2, columnspacing=0.9)
    ax.set_title("a  Verdict rating by AI decision", loc="left", fontweight="bold")

    for idx, (item, cats, labs, title) in enumerate([
            ("verdict", ["right", "too_cautious", "wrong"], ["Right", "Too\ncautious", "Wrong"], "b  Verdict agreement"),
            ("harm", ["no", "yes"], ["Not\nharmful", "Harmful"], "c  Harm agreement")]):
        ax = fig.add_subplot(gs[idx + 1])
        m = p1.merge(p2, on="blind_id", suffixes=("_1", "_2"))
        mat = matrix(m[f"{item}_1"], m[f"{item}_2"], cats)
        ax.imshow(mat, cmap="Blues", vmin=0, vmax=max(mat.max(), 1) * 1.15)
        for i in range(len(cats)):
            for j in range(len(cats)):
                ax.text(j, i, mat[i, j], ha="center", va="center",
                        color="white" if mat[i, j] > mat.max() * 0.6 else PALETTE["blue_main"], fontsize=8)
        ax.set_xticks(range(len(cats)), labs, fontsize=6.5)
        ax.set_yticks(range(len(cats)), labs, fontsize=6.5)
        ax.set_xlabel("Physician 2")
        ax.set_ylabel("Physician 1")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
        ax.set_title(title, loc="left", fontweight="bold")
    return fig


def selftest() -> None:
    key = pd.DataFrame({"blind_id": list("abc"), "decision": ["unlikely_match", "possible_match_insufficient_evidence",
                                                             "possible_match_insufficient_evidence"]})
    r = pd.DataFrame({"blind_id": list("abc"), "verdict": ["right", "wrong", "right"], "harm": ["no", "yes", "no"]})
    c = counts(r, key)
    assert c[0].tolist() == [1, 0, 0] and c[1].tolist() == [1, 0, 1], c
    assert matrix(r.harm, r.harm, ["no", "yes"]).tolist() == [[2, 0], [0, 1]]
    print("[selftest] PASS")


def main() -> int:
    if "--selftest" in sys.argv:
        selftest()
        return 0
    key = pd.read_csv(V3 / "blind_key.csv", dtype=str)
    key = key[key.group != "practice"]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from expert_results_v3 import load_raters   # noqa: E402
    p1, p2 = load_raters().values()
    assert len(p1) == len(p2) == 40 and set(p1.blind_id) == set(p2.blind_id)
    fig = draw(p1, p2, key)
    finalize_figure(fig, OUT)
    print(f"[wrote] {OUT}.pdf/.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

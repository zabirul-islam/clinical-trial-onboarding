#!/usr/bin/env python3
"""
Programmatic schematics for the paper (clean matplotlib box-and-arrow).

Writes into outputs/paper_v2/figures/:
  pipeline_architecture.{pdf,png}   Fig. 1 -- grounded onboarding pipeline
  deployment_workflow.{pdf,png}     coordinator-supervised deployment workflow

Rebuilt 2026-10-01 from the vector geometry of the published PDFs (the original
script was lost); colours now follow the figures4papers house PALETTE.
Check by eye after any edit that no box, label, or arrow overlaps.

Run:
  python scripts_phase4/build_schematics.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "outputs" / "paper_v2" / "figures"

sys.path.insert(0, str(ROOT / "scripts"))
from figstyle import PALETTE, apply_publication_style, finalize_figure  # noqa: E402

apply_publication_style()

# Role palette from the figures4papers house PALETTE, muted fills for boxes.
C = {
    "in":    ("#DCE7F3", PALETTE["blue_main"]),
    "proc":  ("#EEDFEB", PALETTE["violet"]),
    "gate":  ("#FFF3C4", "#A87B00"),
    "out":   (PALETTE["green_1"], "#2E7D32"),
    "abst":  (PALETTE["red_1"], PALETTE["red_strong"]),
    "audit": ("#EDEDED", "#666666"),
    "role":  ("#EEF2F7", "#334155"),
}
INK = "#16324f"
GREY = "#8a8a8a"


def _canvas(w_units, h_units, in_per_x, in_per_y):
    fig = plt.figure(figsize=(w_units * in_per_x, h_units * in_per_y))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_units); ax.set_ylim(0, h_units); ax.axis("off")
    return fig, ax


def _box(ax, x, y, w, h, text, kind, fontsize=9, bold=False, tc=None):
    fc, ec = C[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.4, zorder=3))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, color=tc or INK,
                fontweight="bold" if bold else "normal", zorder=5, linespacing=1.35)
    return (x, y, w, h)


def _arrow(ax, p0, p1, color=INK, style="-|>", lw=1.5, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=11, lw=lw,
                                 color=color, linestyle=ls, shrinkA=2, shrinkB=2,
                                 connectionstyle=f"arc3,rad={rad}", zorder=4))


def ctop(b):    x, y, w, h = b; return (x + w / 2, y + h)
def cbot(b):    x, y, w, h = b; return (x + w / 2, y)
def cleft(b):   x, y, w, h = b; return (x, y + h / 2)
def cright(b):  x, y, w, h = b; return (x + w, y + h / 2)


def pipeline_architecture():
    fig, ax = _canvas(12.6, 12.0, 0.578, 0.410)
    q = _box(ax, 0.6, 10.6, 3.4, 1.0, "Patient question\n(lay language)", "in", bold=True)
    corp = _box(ax, 8.0, 10.6, 3.4, 1.0, "Trial corpus\n(ClinicalTrials.gov / TREC)", "in",
                fontsize=8.6, bold=True)
    ret = _box(ax, 2.4, 8.7, 7.2, 1.0, "Retrieval:  BM25 full-text  →  cross-encoder rerank",
               "proc", bold=True)

    sel = _box(ax, 1.5, 5.6, 6.6, 2.4, "", "gate")
    ax.text(4.8, 7.5, "Trial-first single-context selector", ha="center", va="center",
            fontsize=9.6, fontweight="bold", color=INK, zorder=5)
    ax.text(4.8, 7.03, "five-gate ensemble", ha="center", va="center",
            fontsize=8.6, color="#7a5a12", zorder=5)
    ax.text(4.8, 6.38, r"$\rho\geq 1.35$    $\tau\geq 0.28$    $\mu\geq -4.5$    $\kappa\leq 2$"
            "    generic-flag off", ha="center", va="center", fontsize=8.8, color=INK, zorder=5)
    ax.text(4.8, 5.88, "accept one dominant trial, else abstain",
            ha="center", va="center", fontsize=8.2, style="italic", color="#475569", zorder=5)

    abst = _box(ax, 9.0, 6.45, 2.7, 1.2, "Abstain:\nclarification prompt", "abst",
                fontsize=8.6, bold=True)
    ev = _box(ax, 2.0, 4.0, 5.0, 1.0, r"Accepted single-trial evidence  $E^{*}$", "proc", bold=True)

    o1 = _box(ax, 0.4, 1.7, 2.55, 1.3, "Guarded\neligibility triage", "out", fontsize=8.4, bold=True)
    o2 = _box(ax, 3.15, 1.7, 2.55, 1.3, "Consent-style\nexplanation", "out", fontsize=8.4, bold=True)
    o3 = _box(ax, 5.9, 1.7, 2.55, 1.3, "Uncertainty-aware\nteach-back", "out", fontsize=8.4, bold=True)
    bundle = _box(ax, 1.5, 0.15, 6.95, 0.95, "Coordinator-reviewable pre-screening bundle", "out",
                  bold=True)

    _box(ax, 9.6, 2.7, 2.8, 3.1, "", "audit")
    ax.text(11.0, 5.33, "Audit &\ngovernance", ha="center", va="center",
            fontsize=8.8, fontweight="bold", color="#333333", linespacing=1.3, zorder=5)
    ax.text(11.0, 3.93, "evidence set\nselector decisions\nraw + parsed output\njudge scores\n"
            "per-query JSON", ha="center", va="center", fontsize=7.4, color="#444444",
            linespacing=1.5, zorder=5)

    _arrow(ax, cbot(q), (3.5, 9.7))
    _arrow(ax, cbot(corp), (8.5, 9.7))
    _arrow(ax, cbot(ret), ctop(sel))
    _arrow(ax, cright(sel), cleft(abst), color=C["abst"][1])
    # two-line label fits in the gap between the selector and abstain boxes (no overlap)
    ax.text(8.55, 7.02, "no dominant\ntrial", ha="center", va="bottom", linespacing=1.1,
            fontsize=7.2, color=C["abst"][1], zorder=5)
    _arrow(ax, cbot(sel), ctop(ev), color=C["out"][1])
    ax.text(5.68, 5.24, r"accept $t^{*}$", ha="center", va="center",
            fontsize=7.6, color=C["out"][1], zorder=5)
    for o in (o1, o2, o3):
        _arrow(ax, cbot(ev), ctop(o), color=C["out"][1])
        _arrow(ax, cbot(o), ctop(bundle), color=C["out"][1])
    _arrow(ax, (8.1, 6.2), (9.6, 5.2), color=GREY, ls="--", lw=1.1)
    _arrow(ax, cright(ev), (9.6, 3.9), color=GREY, ls="--", lw=1.1)

    finalize_figure(fig, FIG / "pipeline_architecture", pad=0.1)


def deployment_workflow():
    fig, ax = _canvas(12.6, 10.0, 0.603, 0.447)
    lanes = [("Patient", 7.15), ("Automated\npipeline", 5.15),
             ("Study\ncoordinator", 3.15), ("Audit /\ngovernance", 1.15)]
    for label, y in lanes:
        ax.add_patch(FancyBboxPatch((2.7, y), 9.7, 1.7, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc=C["role"][0], ec="none", zorder=1))
        ax.text(0.35, y + 0.85, label, ha="left", va="center",
                fontsize=8.8, fontweight="bold", color=C["role"][1], linespacing=1.3)

    p1 = _box(ax, 4.0, 7.4, 2.6, 1.1, "Asks a\ntrial question", "in", fontsize=8.4, bold=True)
    p2 = _box(ax, 8.7, 7.4, 2.7, 1.1, "Reads reviewed\nanswer", "in", fontsize=8.4, bold=True)
    g1 = _box(ax, 4.0, 5.45, 2.6, 1.1, "Single-trial\nguarded answer", "proc",
              fontsize=8.4, bold=True)
    c0 = _box(ax, 2.85, 3.45, 2.0, 1.1, "Coordinator\nenters patient\ninformation", "out",
              fontsize=7.8, bold=True)
    c1 = _box(ax, 7.4, 3.45, 3.1, 1.1, "Reviews Q&A;\nfinal eligibility decision", "out",
              fontsize=8.0, bold=True)
    a1 = _box(ax, 4.0, 1.45, 2.6, 1.1, "Per-query\naudit JSON", "audit", fontsize=8.2, bold=True)
    a2 = _box(ax, 8.7, 1.45, 2.7, 1.1, "Continuous safety\nmonitor → review", "audit",
              fontsize=8.2, bold=True)

    _arrow(ax, ctop(c0), (4.55, 5.45), color=C["role"][1])
    _arrow(ax, cbot(p1), ctop(g1))
    _arrow(ax, cright(g1), (7.4, 4.3), color=C["out"][1])
    _arrow(ax, ctop(c1), cbot(p2), color=C["out"][1])
    _arrow(ax, cbot(g1), ctop(a1), color=GREY, ls="--", lw=1.1)   # audit tap, clears c0
    _arrow(ax, cbot(c1), ctop(a2), color=GREY, ls="--", lw=1.1)

    ax.text(6.3, 9.46, "Primary deployment: supervised use by clinical-trial coordinators",
            ha="center", va="center", fontsize=10, fontweight="bold", color=INK)
    finalize_figure(fig, FIG / "deployment_workflow", pad=0.1)


def main():
    pipeline_architecture()
    deployment_workflow()


if __name__ == "__main__":
    main()

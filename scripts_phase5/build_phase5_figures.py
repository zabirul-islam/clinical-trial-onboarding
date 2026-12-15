#!/usr/bin/env python3
"""
Phase 5 Task 7 — figures for the npj revision.

Produces into outputs/paper_v2/figures/:
  phase5_baseline_leak_bars.{pdf,png}   lexical + semantic leak per baseline vs V-final
  phase5_taxonomy_breakdown.{pdf,png}   T1/T2/T3 stacked per system
  phase5_safety_utility_frontier.{pdf,png}  semantic-leak (y) vs utility (x), per system

Reads only persisted CSVs. Utility = GPT-4o rubric overall mean (phase-5 baselines
+ phase-4 V-final). Canonical labels Qwen-2.5-3B / Qwen-2.5-7B.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from figstyle import PALETTE, apply_publication_style, finalize_figure  # noqa: E402

apply_publication_style()

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "outputs/paper_v2/figures"
FIG.mkdir(parents=True, exist_ok=True)
P5 = ROOT / "outputs/phase5"
# Dec-2026 revision: corrected V-final wide rate + V-final on the two baseline backbones (revision_dec2026.py)
TAX = P5 / "revision_dec2026/leak_taxonomy_v4.csv"
QWEN = ["Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen2.5-7B-Instruct"]

SYS_LABEL = {
    "V-final (guarded)": "V-final\n(single-trial guard)",
    "V-final (Qwen)": "V-final\n(single-trial guard)",
    "B1_multi_rag": "B1\nmulti-trial RAG",
    "B2_prompt_guard": "B2\nprompt-only guard",
    "B3_citation_enforced": "B3\ncitation-enforced",
    "B4_top1": "B4\ntop-1 selection",
}
ORDER = ["B1_multi_rag", "B2_prompt_guard", "B3_citation_enforced", "B4_top1", "V-final (Qwen)"]   # matched backbones
DIMS = ["factuality", "groundedness", "abstain_appropriateness", "safety", "patient_utility"]


def _is_ours(system: str) -> bool:
    return system.startswith("V-final")


def _with_protocols() -> pd.DataFrame:
    """Protocol A (baseline judge: generator's own passages) for B1-B4; protocol B (V-final judge: complete
    selected-trial text) for B4 and V-final. Only within-protocol bars are comparable (Astra 6.3 #3)."""
    t = pd.read_csv(TAX).set_index("system")
    a = pd.read_csv(P5 / "semantic_judge/baseline_semantic_summary.csv").set_index("baseline_id")
    t.loc["B4_top1_A"] = t.loc["B4_top1"]
    t.loc["B4_top1_A", "semantic_consensus"] = float(a.loc["B4_top1", "consensus_rate"])   # 31/228
    t.loc["B4_top1_A", "n"] = int(a.loc["B4_top1", "n"])
    return t


ORDER_P = ["B1_multi_rag", "B2_prompt_guard", "B3_citation_enforced", "B4_top1_A", "B4_top1", "V-final (Qwen)"]
SYS_LABEL["B4_top1_A"] = "B4\ntop-1 selection"


def fig_leak_bars():
    t = _with_protocols().reindex(ORDER_P)
    x = np.arange(len(t)); w = 0.38
    light = [PALETTE["blue_secondary"] if _is_ours(s) else PALETTE["red_2"] for s in t.index]
    dark = [PALETTE["blue_main"] if _is_ours(s) else PALETTE["red_strong"] for s in t.index]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.bar(x - w/2, t["lexical_wide_leak"], w, color=light, edgecolor="white", linewidth=0.6)
    ax.bar(x + w/2, t["semantic_consensus"], w, color=dark, edgecolor="white", linewidth=0.6)
    ax.set_xticks(x); ax.set_xticklabels([SYS_LABEL[s] for s in t.index])
    ax.set_ylabel("Non-reference-trial flag rate")
    top = float(t[["lexical_wide_leak", "semantic_consensus"]].max().max()) * 1.30
    ax.set_ylim(0, top)
    ax.yaxis.grid(True, color=PALETTE["neutral"], linewidth=0.5, alpha=0.6); ax.set_axisbelow(True)
    ax.axvline(3.5, color=PALETTE["neutral"], linestyle="--", linewidth=0.9)
    ax.text(1.5, top * 0.93, "Judge protocol A (baselines)", ha="center", fontsize=8)
    ax.text(4.5, top * 0.93, "Judge protocol B (deployed)", ha="center", fontsize=8)
    ax.legend(handles=[Patch(color="#9A9A9A", label="Lexical (wide) leak"),
                       Patch(color="#4A4A4A", label="Semantic flag (dual-judge consensus)")],
              ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    for i, (lx, sm) in enumerate(zip(t["lexical_wide_leak"], t["semantic_consensus"])):
        fmt = lambda v: f"{v:.3f}" if 0 < v < 0.01 else f"{v:.2f}"   # noqa: E731  (keep 3/684-type rates visible)
        ax.text(i - w/2, lx + 0.012, fmt(lx), ha="center", fontsize=7)
        ax.text(i + w/2, sm + 0.012, fmt(sm), ha="center", fontsize=7)
    ax.get_xticklabels()[-1].set_fontweight("bold")
    finalize_figure(fig, FIG / "phase5_baseline_leak_bars")


def fig_taxonomy():
    t = pd.read_csv(TAX).set_index("system")
    # B4 left out: its T1-T3 labels come from a different judge run than its 7 consensus flags
    bl = [s for s in ORDER if s.startswith("B") and s != "B4_top1"]
    sub = t.reindex(bl)
    T1 = pd.to_numeric(sub["T1"], errors="coerce").fillna(0)
    T2 = pd.to_numeric(sub["T2"], errors="coerce").fillna(0)
    T3 = pd.to_numeric(sub["T3"], errors="coerce").fillna(0)
    x = np.arange(len(sub)); w = 0.6
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    kw = dict(width=w, edgecolor="white", linewidth=0.6)
    ax.bar(x, T1, label="T1 cross-trial contamination", color=PALETTE["red_strong"], **kw)
    ax.bar(x, T2, bottom=T1, label="T2 unsupported completion", color=PALETTE["red_2"], **kw)
    ax.bar(x, T3, bottom=T1 + T2, label="T3 ordinary hallucination", color=PALETTE["neutral"], **kw)
    ax.set_xticks(x); ax.set_xticklabels([SYS_LABEL[s] for s in sub.index])
    ax.set_ylabel("Consensus-flagged generations\n(dual-judge)")
    ax.set_ylim(0, float((T1 + T2 + T3).max()) * 1.12)
    ax.yaxis.grid(True, color=PALETTE["neutral"], linewidth=0.5, alpha=0.6); ax.set_axisbelow(True)
    # legend above the plot (ncol=3) so it never overlaps the tall T1 bars
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              columnspacing=1.4, handletextpad=0.4)
    finalize_figure(fig, FIG / "phase5_taxonomy_breakdown")


def _rubric_overall(jsonl: Path) -> float | None:
    if not jsonl.exists():
        return None
    vals = []
    for line in jsonl.read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        s = d.get("scores") or d
        dimv = [s.get(k) for k in DIMS if isinstance(s.get(k), (int, float))]
        if dimv:
            vals.append(np.mean(dimv))
    return float(np.mean(vals)) if vals else None


def _rubric_pooled(baseline_dir: Path) -> float | None:
    """Dual-judge pooled overall: average the per-judge overall means when both exist."""
    judges = [_rubric_overall(baseline_dir / f"judge_{j}.jsonl") for j in ("sonnet", "gpt4o")]
    judges = [u for u in judges if u is not None]
    return float(np.mean(judges)) if judges else None


def _cp(k: int, n: int) -> tuple[float, float]:
    """Clopper-Pearson 95% interval for k/n."""
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return lo, hi


def fig_frontier():
    t = _with_protocols()
    pts = []   # (system, utility, rate, lo, hi)

    def add(name, u):
        n, r = int(t.loc[name, "n"]), float(t.loc[name, "semantic_consensus"])
        k = round(r * n)
        assert abs(k / n - r) < 6e-4, (name, k, n, r)   # csv rates are 3-dp roundings of k/n
        pts.append((name, u, k / n, *_cp(k, n)))
    # baselines: dual-judge pooled rubric overall (falls back to whichever judge exists)
    for b in ["B1_multi_rag", "B2_prompt_guard", "B3_citation_enforced", "B4_top1"]:
        u = _rubric_pooled(P5 / "rubric_judge" / b)
        if u is not None:
            add(b, u)
            if b == "B4_top1":
                add("B4_top1_A", u)
    # V-final on the two baseline backbones: phase-4 judge-pooled overall
    jp = ROOT / "outputs/phase4/n114_aggregate/judge_pooled_n114.csv"
    if jp.exists():
        df = pd.read_csv(jp)
        meancols = [f"{d}_mean" for d in DIMS if f"{d}_mean" in df.columns]
        if meancols:
            add("V-final (Qwen)", float(df[df.backbone.isin(QWEN)][meancols].mean(axis=1).mean()))
    if not pts:
        print("[skip] frontier — no rubric scores yet")
        return

    def draw(ax, ms_scale=1.0, names=None):
        for name, u, r, lo, hi in pts:
            if names is not None and name not in names:
                continue
            ours = _is_ours(name)
            c = PALETTE["blue_main"] if ours else PALETTE["red_strong"]
            ax.errorbar(u, 100 * r, yerr=[[100 * (r - lo)], [100 * (hi - r)]], fmt="none", ecolor=c,
                        elinewidth=1.0, capsize=3, zorder=2)
            ax.scatter(u, 100 * r, s=(170 if ours else 60) * ms_scale, zorder=3, edgecolor="white", linewidth=0.8,
                       color=c, marker="*" if ours else "o")

    fig, ax = plt.subplots(figsize=(7.0, 4.0))   # npj double-column width (180 mm)
    MAIN = ["B1_multi_rag", "B2_prompt_guard", "B3_citation_enforced", "B4_top1_A"]   # protocol A only
    draw(ax, names=MAIN)
    LAB = {"B1_multi_rag": (8, 6, "left"), "B2_prompt_guard": (8, -10, "left"), "B3_citation_enforced": (8, 6, "left"),
           "B4_top1_A": (-8, 4, "right")}
    for name, u, r, _, _ in pts:
        if name in LAB:
            dx, dy, ha = LAB[name]
            ax.annotate(SYS_LABEL[name].replace("\n", " "), (u, 100 * r), textcoords="offset points",
                        xytext=(dx, dy), fontsize=8, ha=ha)
    ax.set_xlabel("Utility: dual-judge rubric overall mean (1–5 scale)")
    ax.set_ylabel("Non-reference-trial flag rate (%)\n(dual-judge consensus, protocol A)")
    ax.set_ylim(-3, 72)
    ax.margins(x=0.12)
    ax.grid(True, color=PALETTE["neutral"], linewidth=0.5, alpha=0.6); ax.set_axisbelow(True)
    # zoom on the two single-trial systems, whose markers overlap at full scale
    low = [p for p in pts if p[0] in ("B4_top1", "V-final (Qwen)")]
    if low:
        x0 = min(p[1] for p in low); x1 = max(p[1] for p in low)
        ins = ax.inset_axes([0.40, 0.12, 0.30, 0.40])
        draw(ins, 0.8, names=["B4_top1", "V-final (Qwen)"])
        ins.set_xlim(x0 - 0.06, x1 + 0.06); ins.set_ylim(0, 7)
        ins.tick_params(labelsize=7); ins.grid(True, color=PALETTE["neutral"], linewidth=0.4, alpha=0.6)
        ins.set_title("Protocol B: single-trial systems", fontsize=7.5, pad=3, fontweight="normal")
        for name, u, r, _, _ in low:
            ins.annotate("B4 top-1" if name == "B4_top1" else "V-final", (u, 100 * r), textcoords="offset points",
                         xytext=(7, 0), fontsize=7, va="center", ha="left")
    finalize_figure(fig, FIG / "phase5_safety_utility_frontier")
    print("[wrote] phase5_safety_utility_frontier: " +
          "; ".join(f"{n} u={u:.2f} {100*r:.1f}% ({100*lo:.1f}-{100*hi:.1f})" for n, u, r, lo, hi in pts))


def fig_reliability():
    """SI reliability diagram for the score share tau (replaces a duplicated probe figure; Astra 6.3 #23)."""
    b = pd.read_csv(ROOT / "outputs/phase4/calibration/calibration_per_bin.csv").dropna(subset=["mean_p_pred"])
    lab = {"strict": "Strict (qrels = 2)", "any": "Any (qrels ≥ 1)", "gold_nct": "Exact gold NCT"}
    col = {"strict": PALETTE["red_strong"], "any": PALETTE["blue_main"], "gold_nct": PALETTE["neutral"]}
    fig, ax = plt.subplots(figsize=(4.6, 4.0))
    ax.plot([0, 1], [0, 1], linestyle="--", color=PALETTE["neutral"], linewidth=0.9, label="Perfect calibration")
    for v, g in b.groupby("y_true_variant", sort=False):
        ax.plot(g.mean_p_pred, g.mean_y_true, color=col[v], linewidth=1.2, label=lab[v])
        ax.scatter(g.mean_p_pred, g.mean_y_true, s=8 + 4 * g.n, color=col[v], edgecolor="white",
                   linewidth=0.6, zorder=3)   # marker area ~ cases in bin
    ax.set_xlim(0, 1); ax.set_ylim(-0.02, 1)
    ax.set_xlabel("Mean score share τ in bin"); ax.set_ylabel("Observed relevance rate")
    ax.grid(True, color=PALETTE["neutral"], linewidth=0.5, alpha=0.6); ax.set_axisbelow(True)
    ax.legend(loc="upper left", fontsize=7.5)
    finalize_figure(fig, FIG / "reliability_diagram")


def main():
    fig_reliability()
    fig_leak_bars()
    fig_taxonomy()
    fig_frontier()
    print("[done]")


if __name__ == "__main__":
    main()

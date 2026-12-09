"""
Shared publication style for paper figures (figures4papers house style).

PALETTE / apply_publication_style / finalize_figure follow the figures4papers API
(github.com/ChenLiu-1996/figures4papers, CC BY-NC 4.0). Blues = the evaluated
(deployed) configuration, reds = baselines/contrasts, neutral = background.
Font sizes are set for figures drawn at ~7 in width and placed at 0.8-1.0 linewidth.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PALETTE = {
    "blue_main": "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE", "green_2": "#AADCA9", "green_3": "#8BCF8B",
    "red_1": "#F6CFCB", "red_2": "#E9A6A1", "red_strong": "#B64342",
    "neutral": "#CFCECE", "highlight": "#FFD700",
    "teal": "#42949E", "violet": "#9A4D8E",
}

# Fixed per-backbone colours so every figure agrees.
BACKBONE_COLORS = {
    "Qwen-2.5-3B": PALETTE["blue_main"],
    "Qwen-2.5-7B": PALETTE["blue_secondary"],
    "Llama-3.1-8B": PALETTE["teal"],
    "Llama-8B": PALETTE["teal"],
    "Mistral-7B": PALETTE["violet"],
}


def apply_publication_style(font_size: float = 9, axes_linewidth: float = 1.0) -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],  # npj: Arial/Helvetica in all figures
        "font.size": font_size,
        "axes.labelsize": font_size,
        "axes.titlesize": font_size + 1,
        "axes.titleweight": "bold",
        "legend.fontsize": font_size - 1,
        "xtick.labelsize": font_size - 1,
        "ytick.labelsize": font_size - 1,
        "axes.linewidth": axes_linewidth,
        "xtick.major.width": axes_linewidth,
        "ytick.major.width": axes_linewidth,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "pdf.fonttype": 42,  # embed TrueType: editable text in the PDF
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })


def panel_label(ax, letter: str) -> None:
    """Bold lowercase panel letter (Nature style) at the top-left of an axes."""
    ax.text(-0.12, 1.06, letter, transform=ax.transAxes, fontsize=plt.rcParams["font.size"] + 2,
            fontweight="bold", va="bottom", ha="left")


def finalize_figure(fig, out_stem: Path, formats=("pdf", "png"), dpi: int = 300, pad: float = 0.05):
    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in formats:
        p = out_stem.with_suffix(f".{ext}")
        fig.savefig(p, dpi=dpi, bbox_inches="tight", pad_inches=pad)
        paths.append(p)
    plt.close(fig)
    print("[wrote]", ", ".join(p.name for p in paths))
    return paths

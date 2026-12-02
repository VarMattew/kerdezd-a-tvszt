"""README figures from the stored results (F9). Each figure is written in a light and a dark variant (GitHub picks one
with <picture> + prefers-color-scheme); the background is transparent.

    uv run --with matplotlib python scripts/make_figures.py   # -> docs/figures/*.svg

Data: results/f5_shortlist_test.json (test split, 52 answerable questions), the same numbers as the README tables.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"

# Validated with the dataviz skill's validate_palette.js: slot 1 blue, slot 2 orange (light on white, dark on #0d1117).
THEMES = {
    "light": {"text": "#191919", "muted": "#666666", "grid": "#e6e6e6", "final": "#257de0", "base": "#f47230"},
    "dark": {"text": "#e6edf3", "muted": "#9198a1", "grid": "#30363d", "final": "#338ced", "base": "#e76624"},
}


def runs() -> dict:
    return json.loads((ROOT / "results" / "f5_shortlist_test.json").read_text(encoding="utf-8"))["runs"]


def hbar(ax, y: float, w: float, h: float, color: str, px: float = 4.0) -> None:
    """Horizontal bar with a ~4 px rounded data end and a square baseline end (limits must already be set)."""
    bb = ax.get_window_extent()
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    ux, uy = (x1 - x0) / bb.width, (y1 - y0) / bb.height  # data units per pixel
    r = px * ux
    ax.add_patch(FancyBboxPatch((0, y - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={r}", linewidth=0,
                                facecolor=color, mutation_aspect=uy / ux))
    ax.add_patch(Rectangle((0, y - h / 2), min(w, r * 2), h, linewidth=0, facecolor=color))


def style(ax, t: dict) -> None:
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors=t["muted"], length=0, labelsize=10)
    ax.xaxis.grid(True, color=t["grid"], linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 1.08)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0", "0.25", "0.50", "0.75", "1.00"])


def fig_steps(mode: str) -> None:
    t, r = THEMES[mode], runs()
    rows = [  # (label, run key, is final)
        ("BM25", "bm25", False),
        ("Dense (bge-m3)", "dense", False),
        ("Hybrid RRF  (baseline)", "hybrid", False),
        ("Hybrid + query rewriting", "hybrid+both", False),
        ("Hybrid + reranker", "hybrid+bge", False),
        ("Hybrid + rewriting + reranker  (final)", "hybrid+both+bge_llmq_rc15", True),
    ]
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    fig.patch.set_alpha(0)
    ax.patch.set_alpha(0)
    style(ax, t)
    n = len(rows)
    ax.set_ylim(-0.6, n - 0.4)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    for i, (label, key, final) in enumerate(rows):
        y = n - 1 - i
        v = r[key]["summary"]["hit@5"]
        hbar(ax, y, v, 0.56, t["final"])
        ax.text(v + 0.012, y, f"{v:.2f}", va="center", ha="left", fontsize=10, color=t["text"],
                fontweight="bold" if final else "normal")
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks(range(n))
    ax.set_yticklabels([x[0] for x in reversed(rows)], color=t["text"], fontsize=10)
    for lbl, (_, _, final) in zip(ax.get_yticklabels(), reversed(rows)):
        lbl.set_fontweight("bold" if final else "normal")
    ax.set_xlabel("hit@5 (a gold paragraph is among the top 5 results)", color=t["muted"], fontsize=9.5)
    fig.suptitle("Retrieval: what each step added", x=0.01, ha="left", fontsize=12.5, color=t["text"], fontweight="bold")
    fig.text(0.01, 0.885, "Test split, 52 answerable questions", ha="left", fontsize=9.5, color=t["muted"])
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(OUT / f"retrieval_steps{'-dark' if mode == 'dark' else ''}.svg", transparent=True)
    plt.close(fig)


def fig_types(mode: str) -> None:
    t, r = THEMES[mode], runs()
    base, final = r["hybrid"]["by_type"], r["hybrid+both+bge_llmq_rc15"]["by_type"]
    types = [("english", "English", 3), ("slang", "Slang", 6), ("fact", "Fact", 15), ("numeric", "Numeric", 13),
             ("curriculum", "Course data", 8), ("multi", "Multi-source", 7)]
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    fig.patch.set_alpha(0)
    ax.patch.set_alpha(0)
    style(ax, t)
    n, h = len(types), 0.3
    ax.set_ylim(-0.7, n - 0.3)
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    for i, (key, label, cnt) in enumerate(types):
        y = n - 1 - i
        for dy, src, color, bold in ((h / 2 + 0.03, base, t["base"], False), (-h / 2 - 0.03, final, t["final"], True)):
            v = src[key]["hit@5"]
            hbar(ax, y + dy, max(v, 0.004), h, color)
            ax.text(v + 0.012, y + dy, f"{v:.2f}", va="center", ha="left", fontsize=9.5, color=t["text"],
                    fontweight="bold" if bold else "normal")
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{lab}  (n={c})" for _, lab, c in reversed(types)], color=t["text"], fontsize=10)
    ax.set_xlabel("hit@5", color=t["muted"], fontsize=9.5)
    fig.suptitle("Where the gain came from: English and slang questions", x=0.01, ha="left", fontsize=12.5,
                 color=t["text"], fontweight="bold")
    fig.text(0.01, 0.905, "Test split by question type; n = answerable questions of that type", ha="left", fontsize=9.5,
             color=t["muted"])
    # legend (two series) in one row under the subtitle
    for x, color, name in ((0.01, t["base"], "Baseline (hybrid RRF)"), (0.30, t["final"], "Final system")):
        fig.patches.append(Rectangle((x, 0.845), 0.016, 0.028, transform=fig.transFigure, facecolor=color, linewidth=0))
        fig.text(x + 0.024, 0.859, name, va="center", fontsize=9.5, color=t["text"])
    fig.tight_layout(rect=(0, 0, 1, 0.84))
    fig.savefig(OUT / f"by_type{'-dark' if mode == 'dark' else ''}.svg", transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "path"})
    OUT.mkdir(parents=True, exist_ok=True)
    for m in THEMES:
        fig_steps(m)
        fig_types(m)
    print("Saved:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))

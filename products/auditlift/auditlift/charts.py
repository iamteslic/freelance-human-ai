"""Chart generation for HTML and PDF reports."""
from __future__ import annotations

import os
from typing import Dict, List, Tuple

_CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache", "mpl")
os.makedirs(_CACHE, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", _CACHE)

import warnings
warnings.filterwarnings("ignore", message="Unable to import Axes3D.*")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Wedge  # noqa: E402

plt.rcParams["font.family"] = ["Lato", "DejaVu Sans"]
plt.rcParams["svg.fonttype"] = "none"


def _score_color(score: float) -> str:
    if score >= 80:
        return "#0FA36B"
    if score >= 65:
        return "#3E8EED"
    if score >= 50:
        return "#E9A23B"
    return "#E5484D"


def gauge(score: float, path: str, brand_color: str = "#1F5EFF",
          size: Tuple[float, float] = (6.4, 3.6), dark: bool = False) -> str:
    fig, ax = plt.subplots(figsize=size, dpi=200)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-0.15, 1.15)
    ax.axis("off")
    color = _score_color(score) if not dark else _score_color_dark(score)
    track = "#E8EDF5" if not dark else "#2A4166"
    ink = "#0B1B33" if not dark else "#FFFFFF"
    muted = "#5A6B85" if not dark else "#C9D7F2"
    ax.add_patch(Wedge((0, 0), 1.0, 0, 180, width=0.22, facecolor=track, edgecolor="none"))
    ax.add_patch(Wedge((0, 0), 1.0, 180 - 180 * score / 100, 180, width=0.22, facecolor=color, edgecolor="none"))
    ax.text(0, 0.30, f"{score:.0f}", ha="center", va="center", fontsize=46, fontweight="bold", color=ink)
    ax.text(0, 0.08, "out of 100", ha="center", va="center", fontsize=11, color=muted)
    ax.text(0, -0.08, _grade(score), ha="center", va="center", fontsize=13, fontweight="bold", color=color)
    fig.tight_layout(pad=0)
    fig.savefig(path, transparent=True, bbox_inches="tight")
    plt.close(fig)
    return path


def _score_color_dark(score: float) -> str:
    if score >= 80:
        return "#3DDC97"
    if score >= 65:
        return "#6FA8FF"
    if score >= 50:
        return "#FFC65C"
    return "#FF6B6B"


def category_bars(categories, path: str, brand_color: str = "#1F5EFF", width: float = 7.2) -> str:
    cats = sorted(categories, key=lambda c: c.score)
    labels = [c.name for c in cats]
    scores = [c.score for c in cats]
    bench = [c.benchmark for c in cats]
    fig, ax = plt.subplots(figsize=(width, 0.62 * len(cats) + 0.6), dpi=200)
    y = range(len(cats))
    ax.barh(list(y), scores, color=[_score_color(s) for s in scores], height=0.55, zorder=3)
    ax.scatter(bench, list(y), marker="|", s=220, color="#0B1B33", linewidths=2.2, zorder=4, label="SMB benchmark")
    for i, s in enumerate(scores):
        ax.text(s + 1.5, i, f"{s:.0f}", va="center", fontsize=9, color="#0B1B33", fontweight="bold")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=9.5, color="#243B53")
    ax.set_xlim(0, 108)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.tick_params(axis="x", labelsize=8, colors="#7A8AA0")
    ax.grid(axis="x", color="#E8EDF5", linewidth=0.8, zorder=0)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#DDE3EC")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight")
    plt.close(fig)
    return path


def priority_matrix(checks, path: str, width: float = 6.0) -> str:
    items = [c for c in checks if c.status in ("fail", "warn")][:24]
    fig, ax = plt.subplots(figsize=(width, width * 0.72), dpi=200)
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(0.5, 5.5)
    ax.axvspan(0.5, 2.5, ymin=0.5, ymax=0.5, color="#F4F7FB")
    for c in items:
        color = _score_color(30 if c.status == "fail" else 65)
        ax.scatter(c.effort, c.impact, s=90 if c.status == "fail" else 55, color=color, alpha=0.85,
                   edgecolor="white", linewidth=1, zorder=3)
    ax.axvline(2.5, color="#DDE3EC", linewidth=1)
    ax.axhline(3.0, color="#DDE3EC", linewidth=1)
    ax.text(1.0, 5.25, "DO FIRST", fontsize=9, fontweight="bold", color="#0B1B33", alpha=0.65)
    ax.text(3.9, 5.25, "PLAN", fontsize=9, fontweight="bold", color="#0B1B33", alpha=0.65)
    ax.text(1.0, 0.75, "QUICK TASKS", fontsize=9, fontweight="bold", color="#0B1B33", alpha=0.65)
    ax.text(3.9, 0.75, "LATER", fontsize=9, fontweight="bold", color="#0B1B33", alpha=0.65)
    ax.set_xlabel("Effort →", fontsize=9, color="#5A6B85")
    ax.set_ylabel("Impact →", fontsize=9, color="#5A6B85")
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.tick_params(labelsize=8, colors="#7A8AA0")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#DDE3EC")
    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight")
    plt.close(fig)
    return path


def history_line(points: List[Tuple[str, float]], path: str, width: float = 7.0) -> str:
    fig, ax = plt.subplots(figsize=(width, 2.6), dpi=200)
    labels = [p[0] for p in points]
    vals = [p[1] for p in points]
    ax.plot(labels, vals, color="#1F5EFF", linewidth=2.5, marker="o", markersize=6)
    for x, y in zip(labels, vals):
        ax.annotate(f"{y:.0f}", (x, y), textcoords="offset points", xytext=(0, 9), ha="center",
                    fontsize=8, color="#0B1B33")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color="#E8EDF5")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight")
    plt.close(fig)
    return path


def _grade(score: float) -> str:
    if score >= 90:
        return "EXCELLENT"
    if score >= 80:
        return "GOOD"
    if score >= 70:
        return "FAIR"
    if score >= 60:
        return "WEAK"
    if score >= 45:
        return "POOR"
    return "CRITICAL"

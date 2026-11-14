#!/usr/bin/env python3
"""Render manuscript figures from copied, saved summaries; run no experiments.

Usage: python3 paper-ICBDAIA/scripts/make_figures.py
Input provenance and checksums are recorded in figure-data/PROVENANCE.json.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PAPER = Path(__file__).resolve().parents[1]
DATA = PAPER / "figure-data"
OUT = PAPER / "figures"
BLUE, ORANGE, GRAY, PURPLE = "#0072B2", "#D55E00", "#60656B", "#A95AA2"
WIDTH = 122 / 25.4


def rows(name):
    with (DATA / name).open(newline="") as stream:
        data = list(csv.DictReader(stream))
    for row in data:
        for key, value in row.items():
            try:
                row[key] = float(value)
            except (ValueError, TypeError):
                pass
    return data


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
        "axes.labelsize": 10, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "legend.fontsize": 9, "axes.spines.top": False,
        "axes.spines.right": False, "axes.axisbelow": True,
        "grid.color": "#DCE1E5", "grid.linewidth": .5,
        "pdf.fonttype": 42, "svg.fonttype": "none", "lines.linewidth": 1.5})


def setup(height, panels=1):
    fig, axs = plt.subplots(panels, 1, figsize=(WIDTH, height), squeeze=False)
    axes = list(axs[:, 0])
    fig.subplots_adjust(left=.19, right=.975, bottom=.19 if panels == 1 else .15,
                        top=.94, hspace=.35)
    for ax in axes:
        ax.grid(axis="y")
    return fig, axes


def band(ax, x, data, color, label=None, ls="-", lo="ci_low", hi="ci_high", mean="mean", marker="o"):
    y = np.array([r[mean] for r in data])
    ax.fill_between(x, [r[lo] for r in data], [r[hi] for r in data],
                    color=color, alpha=.16, linewidth=0)
    ax.plot(x, y, color=color, label=label, linestyle=ls, marker=marker,
            markersize=3.5, markeredgewidth=.5)


def letter(ax, value):
    ax.text(-.22, 1.02, value, transform=ax.transAxes, fontsize=10,
            fontweight="bold", va="bottom")


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / (name + ".pdf"), metadata={"Title": name,
                "Creator": "Saved-data manuscript figure adaptation"})
    fig.savefig(OUT / (name + ".svg"))
    fig.savefig(OUT / (name + ".png"), dpi=300)
    fig.savefig(OUT / (name + "-print-preview.png"), dpi=100)
    plt.close(fig)


def duration():
    data = rows("duration_loss.csv")
    summary = rows("duration_summary.csv")
    fig, (ax, bx) = setup(3.1, 2)
    x = [r["ratio"] for r in data]
    band(ax, x, data, BLUE, lo="simultaneous_low", hi="simultaneous_high")
    ax.axhline(0, color=GRAY, linewidth=.8)
    ax.set_ylabel("Search − greedy\nloss")
    ax.set_yticks([0, .4, .8])
    ax.text(.98, .95, "Above zero: search worse", transform=ax.transAxes,
            fontsize=9, ha="right", va="top")
    for policy, color, ls in [("search", BLUE, "-"), ("greedy", ORANGE, "--")]:
        values = sorted([r for r in summary if r["policy"] == policy and
                         r["metric"] == "deadline_misses"], key=lambda r: r["ratio"])
        band(bx, [r["ratio"] for r in values], values, color, policy.capitalize(), ls)
    bx.set_ylabel("Late reviews\nper queue")
    bx.set_xlabel("Estimated duration / actual duration")
    bx.set_yticks([0, .5, 1])
    bx.legend(frameon=False, loc="upper right", handlelength=1.8)
    for axis, label in [(ax, "A"), (bx, "B")]:
        letter(axis, label)
        axis.axvline(.75, color=PURPLE, linestyle=":", linewidth=1)
        axis.axvline(1, color=GRAY, linestyle=":", linewidth=1)
        axis.set_xlim(.48, 1.27)
        axis.set_xticks([.5, .75, 1, 1.25])
    ax.tick_params(labelbottom=False)
    save(fig, "duration")


def timing_quality():
    data = sorted([r for r in rows("joint_summary.csv") if r["policy"] ==
                   "marginal_admission" and r["metric"] == "gain"], key=lambda r: r["theta"])
    fig, (ax,) = setup(2.35)
    fig.subplots_adjust(top=.93, bottom=.23)
    x = [r["theta"] for r in data]
    band(ax, x, data, BLUE, "Simulated gain")
    ax.plot(x, [r["analytic"] for r in data], color="black", linestyle=":",
            linewidth=1.2, label="Joint expectation")
    ax.axhline(.05, color=ORANGE, linestyle="--", linewidth=1.2,
               label="Independence product")
    ax.axhline(0, color=GRAY, linewidth=.8)
    ax.set(xlabel="Timing–quality dependence, θ", ylabel="Timely gain per proposal",
           xlim=(-1.06, 1.06), ylim=(-.13, .285), xticks=[-1, -.5, 0, .5, 1])
    ax.legend(frameon=False, loc="upper left", handlelength=1.8, labelspacing=.3)
    save(fig, "timing-quality")


def planning():
    latency = rows("planning_latency.csv")
    effects = rows("planning_effect.csv")
    fig, (ax, bx) = setup(3.45, 2)
    fig.subplots_adjust(hspace=.41, bottom=.14, top=.955)
    for policy, color, label in [("greedy", ORANGE, "Greedy"), ("exact", BLUE, "Bounded search")]:
        data = sorted([r for r in latency if r["planner"] == policy], key=lambda r: r["n"])
        x = [r["n"] for r in data]
        y = np.array([r["median_seconds"] * 1000 for r in data])
        ax.fill_between(x, y, [r["p95_seconds"] * 1000 for r in data],
                        color=color, alpha=.16, linewidth=0)
        ax.plot(x, y, "o-", markersize=3.5, color=color, label=label)
    ax.set(xscale="log", yscale="log", ylabel="Planning time\n(ms)", ylim=(.02, 260))
    ax.set_xticks([4, 8, 12, 24, 48, 96]); ax.set_xticklabels([4, 8, 12, 24, 48, 96])
    ax.set_xticks([], minor=True)
    ax.axhline(150, color=GRAY, linestyle=":", linewidth=.8)
    ax.text(.98, .95, "150 ms cap", transform=ax.transAxes, ha="right", va="top", fontsize=9)
    ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(.85, .85),
              handlelength=1.8, labelspacing=.3)
    for value, color, label, ls in [(0, GRAY, "No delay", "--"),
                                   (.01, ORANGE, "0.01 s/tick", "-"),
                                   (1, BLUE, "1 s/tick", "-")]:
        data = sorted([r for r in effects if r["seconds_per_tick"] == value], key=lambda r: r["n"])
        band(bx, [r["n"] for r in data], data, color, label, ls, mean="difference")
    bx.axhline(0, color=GRAY, linewidth=.8)
    bx.set(xlabel="Requests in the queue", ylabel="Expected loss\nsearch − greedy",
           xticks=[4, 6, 8, 10, 12], yticks=[0, 5, 10], ylim=(-3, 14))
    bx.legend(frameon=False, loc="upper left", handlelength=1.8, labelspacing=.3)
    letter(ax, "A"); letter(bx, "B")
    save(fig, "planning-delay")


def congestion():
    data = rows("congestion_effect.csv")
    main = [r for r in data if r["source"] == "main_confirmation"]
    control = [r for r in data if r["source"] == "independent_abundance_control"][0]
    fig, (ax,) = setup(1.95)
    fig.subplots_adjust(bottom=.26)
    band(ax, [r["slack"] for r in main], main, BLUE)
    ax.plot(24, control["mean"], "D", color=PURPLE, markersize=5,
            label="Abundance control")
    ax.axhline(0, color=GRAY, linewidth=.8)
    ax.set(xscale="log", xlim=(.65, 29), ylim=(-.9, .18),
           xlabel="Deadline multiplier", ylabel="Search − greedy loss")
    ax.set_xticks([.75, 1.5, 3, 6, 18, 24]); ax.set_xticklabels([.75, 1.5, 3, 6, 18, 24])
    ax.set_xticks([], minor=True)
    ax.legend(frameon=False, loc="lower left", handlelength=1.4)
    save(fig, "congestion")


if __name__ == "__main__":
    style()
    duration()
    timing_quality()
    planning()
    congestion()

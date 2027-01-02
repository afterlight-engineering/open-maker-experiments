"""Draw charts/03-repeatability-drift.png from results/repeatability.csv.

Left: volume coefficient of variation (sample stdev / mean) across the 3 runs.
Right: bounding-box drift relative to part size: for each axis, (max - min) / mean
across the 3 runs, and the largest axis is reported.

Drift is relative because ctb-00520638 gives its sizes in bare "units": Claude 3D Builds
read 1 unit as 1 inch (a ~28 mm part) and Open Maker as 100 mm (a ~111 mm part), so
drift in mm compares parts about 4x apart in size.

Run from the repository root:
    uv run --no-project --with matplotlib python 01-claude-3d-builds-vs-open-maker/scripts/make_repeatability_chart.py
"""
import csv
import statistics as st
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parents[1] / "results"
TASKS = [("t2c-L1_26", "Simple text"), ("cgb-101", "2D drawing"), ("ctb-00520638", "Complex text")]
TOOLS = [("claude-3d-builds", "Claude 3D Builds (3/3)", "#d97757"), ("open-maker-local", "Open Maker (3/3)", "#2563eb")]
AXES = ("bbox_x_mm", "bbox_y_mm", "bbox_z_mm")

rows = list(csv.DictReader(open(HERE / "repeatability.csv")))


def runs(task, tool):
    r = [x for x in rows if x["task_id"] == task and x["tool"] == tool]
    assert len(r) == 3, (task, tool, len(r))
    return r


def volume_cv(r):
    v = [float(x["volume_mm3"]) for x in r]
    return st.stdev(v) / st.mean(v) * 100


def relative_drift(r):
    out = []
    for k in AXES:
        a = [float(x[k]) for x in r]
        out.append((max(a) - min(a)) / st.mean(a) * 100)
    return max(out)


fig, (left, right) = plt.subplots(1, 2, figsize=(16, 6.6))
fig.suptitle("Experiment 01: Repeatability / Determinism Sub-Test (3 Tasks × 3 Fresh 1-Shot Runs)", fontsize=15, fontweight="bold")
x = range(len(TASKS))
width = 0.36
for ax, metric, title, ylabel, top in (
    (left, volume_cv, "Volume Variation Across 3 Runs", "Volume CV (%) — Lower Better", 14),
    (right, relative_drift, "Max BBox Drift, Relative to Part Size", "Max axis drift / mean axis size (%) — Lower Better", 20),
):
    for i, (tool, label, colour) in enumerate(TOOLS):
        vals = [metric(runs(t, tool)) for t, _ in TASKS]
        pos = [p + (i - 0.5) * width for p in x]
        ax.bar(pos, vals, width, label=label, color=colour)
        for p, v in zip(pos, vals):
            ax.text(p, v + top * 0.015, f"{v:.2f}%", ha="center", va="bottom", fontsize=11, fontweight="bold", color=colour)
    ax.set_title(title, fontsize=15, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_xticks(list(x), [f"{t}\n({d})" for t, d in TASKS], fontsize=12)
    ax.set_ylim(0, top)
    ax.grid(True, alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=11, loc="upper left")

right.text(1, 14.5, 'Prompt gives bare "units":\nClaude built ~28 mm (1 unit = 1 in)\nOpen Maker built ~111 mm (1 unit = 100 mm)',
           ha="center", va="top", fontsize=9.5, color="#444",
           bbox=dict(boxstyle="round,pad=0.4", fc="#f6f6f6", ec="#ccc"))
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(HERE / "charts" / "03-repeatability-drift.png", dpi=100)
for t, _ in TASKS:
    print(t, *(f"{tool}: cv={volume_cv(runs(t, tool)):.2f}% rel_drift={relative_drift(runs(t, tool)):.2f}%" for tool, _, _ in TOOLS))

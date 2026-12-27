#!/usr/bin/env python3
"""Automated software grader for Experiment 01 (Claude 3D Builds vs. Open Maker).

Scans:
  01-claude-3d-builds-vs-open-maker/results/runs/<task-id>/{claude,open-maker}/

Measures automatically (without overwriting manual ttfr_sec / tokens_or_credits / notes):
  - oneshot_pass (valid non-empty solid exported)
  - manifold_errors (open boundary edges on .stl / .3mf, 0 = watertight)
  - step_quality (clean-brep / faceted / failed via OCP / build123d / cadquery)
  - code_inspectable (yes if design.py present)
  - accuracy_score:
      * CADTestBench (ctb-*): runs the 48 executable unit tests in cadtestbench_3_tests.json
      * BenchCAD 2.0 (bc2-*): compares model.step against local input/assets/benchcad2/.../gt/gt.step
  - Repeatability Sub-Test (run_1, run_2, run_3): fills results/repeatability.csv and prints
    Pass Consistency (X/3), Volume CV %, and Max BBox Drift (mm).

Usage:
  uv run --with build123d --with cadquery python scripts/grade.py
  # or with just build123d (skips CADTestBench CadQuery unit tests):
  uv run --with build123d python scripts/grade.py
"""

from __future__ import annotations

import csv
import json
import math
import statistics
import struct
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "01-claude-3d-builds-vs-open-maker"
RUNS_DIR = EXP / "results" / "runs"
SCORECARD = EXP / "results" / "scorecard.csv"
REPEATABILITY = EXP / "results" / "repeatability.csv"
CTB_TESTS = EXP / "input" / "cadtestbench_3_tests.json"
BC2_DIR = EXP / "input" / "assets" / "benchcad2"

TOOL_FOLDER = {
    "claude-3d-builds": "claude",
    "open-maker-hosted": "open-maker",
    "open-maker-local": "open-maker-local",
}

BC2_CASE_MAP = {
    "bc2-t1-001": "task1/cases/case001",
    "bc2-t1-002": "task1/cases/case002",
    "bc2-t2-001": "task2/cases/case001",
    "bc2-t2-002": "task2/cases/case002",
    "bc2-t3-001": "task3/cases/case001",
    "bc2-t3-002": "task3/cases/case002",
    "bc2-t4-001": "task4/cases/case001",
}

try:
    import cadquery as cq  # type: ignore
except ImportError:
    cq = None

try:
    from build123d import import_step  # type: ignore
except ImportError:
    import_step = None


# --- Pure-Python STL / 3MF manifold (open-edge) check ---


def _open_edges_from_triangles(tris: list[tuple[tuple[float, float, float], ...]]) -> int:
    edges: Counter[tuple[tuple[float, float, float], tuple[float, float, float]]] = Counter()
    for a, b, c in tris:
        qa = (round(a[0], 4), round(a[1], 4), round(a[2], 4))
        qb = (round(b[0], 4), round(b[1], 4), round(b[2], 4))
        qc = (round(c[0], 4), round(c[1], 4), round(c[2], 4))
        for u, v in ((qa, qb), (qb, qc), (qc, qa)):
            edges[(u, v) if u <= v else (v, u)] += 1
    return sum(1 for count in edges.values() if count != 2)


def _read_stl_triangles(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    raw = path.read_bytes()
    if len(raw) >= 84:
        n = struct.unpack_from("<I", raw, 80)[0]
        if 84 + n * 50 == len(raw):
            tris = []
            offset = 84
            for _ in range(n):
                vals = struct.unpack_from("<12f", raw, offset)
                tris.append(((vals[3], vals[4], vals[5]), (vals[6], vals[7], vals[8]), (vals[9], vals[10], vals[11])))
                offset += 50
            return tris
    # ASCII STL fallback
    verts = []
    for line in raw.decode("utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) == 4 and parts[0] == "vertex":
            verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
    return [(verts[i], verts[i + 1], verts[i + 2]) for i in range(0, len(verts) - 2, 3)]


def _read_3mf_triangles(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    tris = []
    with zipfile.ZipFile(path) as zf:
        model_files = [n for n in zf.namelist() if n.endswith(".model")]
        for name in model_files:
            root = ET.fromstring(zf.read(name))
            for mesh in root.iter():
                if not mesh.tag.endswith("mesh"):
                    continue
                verts = []
                for v in mesh.iter():
                    if v.tag.endswith("vertex"):
                        verts.append((float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])))
                for t in mesh.iter():
                    if t.tag.endswith("triangle"):
                        i1, i2, i3 = int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])
                        tris.append((verts[i1], verts[i2], verts[i3]))
    return tris


def check_manifold(run_dir: Path) -> int | None:
    for ext, reader in ((".3mf", _read_3mf_triangles), (".stl", _read_stl_triangles)):
        matches = sorted(run_dir.glob(f"*{ext}"))
        if matches:
            try:
                tris = reader(matches[0])
                return _open_edges_from_triangles(tris) if tris else -1
            except Exception:
                return -1
    return None


# --- STEP inspection (B-rep quality, volume, bounding box) ---


def inspect_step(step_path: Path) -> dict[str, Any]:
    if not step_path.exists():
        return {"ok": False, "quality": ""}
    try:
        if import_step is not None:
            shape = import_step(str(step_path))
            solids = shape.solids()
            if not solids:
                return {"ok": False, "quality": "failed"}
            bb = shape.bounding_box()
            vol = float(shape.volume)
            faces = shape.faces()
            # Analytical B-rep typically has far fewer faces than a triangulated mesh
            geom_types = {str(f.geom_type) for f in faces}
            non_planar = any(g not in ("GeomType.PLANE", "PLANE") for g in geom_types)
            quality = "clean-brep" if (len(faces) < 1500 or non_planar) else "faceted"
            return {
                "ok": vol > 0,
                "quality": quality if vol > 0 else "failed",
                "volume": vol,
                "bbox": (float(bb.size.X), float(bb.size.Y), float(bb.size.Z)),
            }
        if cq is not None:
            wp = cq.importers.importStep(str(step_path))
            solids = wp.solids().vals()
            if not solids:
                return {"ok": False, "quality": "failed"}
            bb = wp.val().BoundingBox()
            vol = sum(float(s.Volume()) for s in solids)
            faces = wp.faces().vals()
            quality = "clean-brep" if len(faces) < 1500 else "faceted"
            return {
                "ok": vol > 0,
                "quality": quality if vol > 0 else "failed",
                "volume": vol,
                "bbox": (float(bb.xlen), float(bb.ylen), float(bb.zlen)),
            }
    except Exception:
        return {"ok": False, "quality": "failed"}
    return {"ok": False, "quality": ""}


# --- CADTestBench unit test runner ---

# Standard unit conversion factors (mm -> unitless) tested symmetrically for both tools
STANDARD_UNIT_SCALES = [
    ("1:1", 1.0),
    ("1u=10mm", 1.0 / 10.0),
    ("1u=1in", 1.0 / 25.4),
    ("1u=100mm", 1.0 / 100.0),
    ("1u=1m", 1.0 / 1000.0),
]


def _eval_cadtests(wp: Any, tests: list[dict[str, Any]]) -> int:
    passed = 0
    for t in tests:
        ok = False

        def check(cond: bool, _pass_msg: str = "", _fail_msg: str = "") -> None:
            nonlocal ok
            ok = bool(cond)

        env: dict[str, Any] = {"final_result": wp, "cq": cq, "math": math, "check": check}
        try:
            exec(t["cadtest_code"], env)  # noqa: S102
            if ok:
                passed += 1
        except Exception:
            pass
    return passed


def run_cadtestbench(sample_id: str, step_path: Path, all_tests: list[dict[str, Any]]) -> str:
    if cq is None:
        return "needs-cadquery"
    if not step_path.exists():
        return ""
    tests = [t for t in all_tests if str(t.get("sample_id")) == sample_id]
    if not tests:
        return ""
    try:
        raw_wp = cq.importers.importStep(str(step_path))
    except Exception:
        return f"0/{len(tests)} (import-failed)"

    # Evaluate symmetrically across standard unit scales (since CADTestBench prompts are unitless)
    best_passed = -1
    best_label = "1:1"
    for label, factor in STANDARD_UNIT_SCALES:
        wp = raw_wp if factor == 1.0 else cq.Workplane("XY").add(raw_wp.val().scale(factor))
        passed = _eval_cadtests(wp, tests)
        if passed > best_passed:
            best_passed = passed
            best_label = label

    pct = 100.0 * best_passed / len(tests)
    return f"{best_passed}/{len(tests)} ({pct:.1f}%; {best_label})"


# --- BenchCAD 2.0 ground-truth .STEP comparison ---


def score_benchcad2(task_id: str, step_path: Path) -> str:
    case_rel = BC2_CASE_MAP.get(task_id)
    if not case_rel or not step_path.exists():
        return ""
    gt_step = BC2_DIR / case_rel / "gt" / "gt.step"
    if not gt_step.exists():
        return "missing-local-gt"
    pred = inspect_step(step_path)
    gt = inspect_step(gt_step)
    if not pred.get("ok") or not gt.get("ok"):
        return "failed"
    vol_ratio = pred["volume"] / max(gt["volume"], 1e-9)
    p_dims = sorted(pred["bbox"])
    g_dims = sorted(gt["bbox"])
    max_bbox_err = max(abs(a - b) for a, b in zip(p_dims, g_dims, strict=True))
    return f"vol_ratio={vol_ratio:.3f}; bbox_err={max_bbox_err:.2f}mm"


def find_step(run_dir: Path) -> Path | None:
    for pat in ("*.step", "*.stp"):
        matches = sorted(run_dir.glob(pat))
        if matches:
            return matches[0]
    return None


def grade_scorecard() -> None:
    ctb_tests = json.loads(CTB_TESTS.read_text()) if CTB_TESTS.exists() else []
    rows = list(csv.DictReader(SCORECARD.open()))
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    graded = 0

    for row in rows:
        task_id = row["task_id"]
        tool_dir = TOOL_FOLDER.get(row["tool"], row["tool"])
        run_dir = RUNS_DIR / task_id / tool_dir
        if not run_dir.exists():
            continue

        step_path = find_step(run_dir)
        manifold = check_manifold(run_dir)
        has_any_export = step_path is not None or manifold is not None
        if not has_any_export:
            continue

        graded += 1
        step_info = inspect_step(step_path) if step_path else {"ok": False, "quality": ""}
        if step_info.get("quality"):
            row["step_quality"] = step_info["quality"]
        if manifold is not None:
            row["manifold_errors"] = str(manifold)
        row["code_inspectable"] = "yes" if any(run_dir.glob("*.py")) else "no"
        if not row["oneshot_pass"]:
            row["oneshot_pass"] = "yes" if (step_info.get("ok") or (manifold is not None and manifold >= 0)) else "no"

        if task_id.startswith("ctb-") and step_path:
            row["accuracy_score"] = run_cadtestbench(task_id.removeprefix("ctb-"), step_path, ctb_tests)
        elif task_id.startswith("bc2-") and step_path:
            row["accuracy_score"] = score_benchcad2(task_id, step_path)

    with SCORECARD.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"[scorecard.csv] Graded {graded}/{len(rows)} rows with exported artifacts.")


def grade_repeatability() -> None:
    if not REPEATABILITY.exists():
        return
    rows = list(csv.DictReader(REPEATABILITY.open()))
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}

    for row in rows:
        task_id = row["task_id"]
        tool_dir = TOOL_FOLDER.get(row["tool"], row["tool"])
        run_num = row["run_num"]
        run_dir = RUNS_DIR / task_id / tool_dir / f"run_{run_num}"
        if run_num == "1" and not run_dir.exists():
            # Fallback to primary run folder for run_1
            run_dir = RUNS_DIR / task_id / tool_dir
        if not run_dir.exists():
            continue
        step_path = find_step(run_dir)
        if not step_path:
            continue
        info = inspect_step(step_path)
        row["oneshot_pass"] = "yes" if info.get("ok") else "no"
        if info.get("ok"):
            row["volume_mm3"] = f"{info['volume']:.2f}"
            bx, by, bz = sorted(info["bbox"])
            row["bbox_x_mm"] = f"{bx:.2f}"
            row["bbox_y_mm"] = f"{by:.2f}"
            row["bbox_z_mm"] = f"{bz:.2f}"
            grouped.setdefault((task_id, row["tool"]), []).append(info)

    with REPEATABILITY.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    if grouped:
        print("\n[repeatability summary]")
        for (task_id, tool), infos in sorted(grouped.items()):
            vols = [i["volume"] for i in infos]
            cv = (statistics.stdev(vols) / statistics.mean(vols) * 100.0) if len(vols) >= 2 and statistics.mean(vols) > 0 else 0.0
            bboxes = [sorted(i["bbox"]) for i in infos]
            max_drift = max(max(b[k] for b in bboxes) - min(b[k] for b in bboxes) for k in range(3)) if len(bboxes) >= 2 else 0.0
            print(f"  {task_id} | {tool:18s} | pass={len(infos)}/3 | vol_cv={cv:.2f}% | max_bbox_drift={max_drift:.2f}mm")
    else:
        print("[repeatability.csv] No exported repeatability runs found yet.")


if __name__ == "__main__":
    if import_step is None and cq is None:
        print("Note: neither build123d nor cadquery is installed in this Python env.")
        print("Run with: uv run --with build123d --with cadquery python scripts/grade.py")
    grade_scorecard()
    grade_repeatability()

# Experiment 01 Findings — 30-Task Public CAD Benchmark

*Fill this out after completing the runs in `results/scorecard.csv`.*

## TL;DR Verdict
- **Overall 1-shot accuracy:** Claude 3D Builds vs. Open Maker
- **Token / credit efficiency:**
- **Latency (TTFR & total time):**
- **Where Claude 3D Builds won:**
- **Where Open Maker won:**

## Breakdown by Benchmark Suite
1. **CADGenBench (5 drawing-to-STEP tasks — `cgb-101`, `112`, `124`, `135`, `148`, Opus 5.6 Medium on both):**
   - **Latency (5/5 wins for Open Maker):** Open Maker avg **`236.6s` (3m 57s)** vs. Claude 3D Builds avg **`433.8s` (7m 14s)** → **1.83× faster overall** (`2.0×–2.6×` faster on `cgb-124`, `135`, `148`). Total wall-clock time: `19m 43s` vs. `36m 09s` (saved `16m 26s` across 5 drawings).
   - **Geometry Parity:** 5/5 single-solid `clean-brep` `.STEP` exports on both; identical bounding boxes on 4/5 tasks (`cgb-135` matched to `0.1 mm³` and exact `102` faces in `99s` vs. `258s`); Open Maker produced cleaner B-rep topology (fewer faces on 4/5 tasks).
   - **Cost / Usage (clean 0% baseline on fresh Claude Pro account):**
     - **Claude 3D Builds (Pro):** Burned **52% of the 5-hour session limit** (~10.4%/task → hits limit in ~9 drawings) and **9% of the weekly Pro limit** across just 5 tasks (proof: `results/claude-pro-usage-after-cgb5.jpg`).
     - **Open Maker (hosted):** **303 credits total** (`60.6 credits/task` avg; range `26–85 cr`).
   - **Official HF Ground-Truth CAD Score (5-sample mean):** Open Maker **`0.8503` (85.0%)** vs. Claude 3D Builds **`0.8696` (87.0%)** — **within 1.9%** (Open Maker won `cgb-124` `0.953 vs 0.898` and `cgb-135` `0.834 vs 0.704`; beat Claude on avg Topology `0.874 vs 0.854` and tied on Interface Match `0.819 vs 0.820`).
   - **Full Telemetry, Official HF Reports & Submission Zips:** See [batch-01-cadgenbench-report.md](batch-01-cadgenbench-report.md) and `results/submissions/`.
2. **CADTestBench (3 unit-tested B-rep tasks):** *(Pending — will run fresh in the next batch, excluding the earlier standalone smoke test)*
3. **Text2CAD-Bench (15 tasks across L1 / L2 / L3):**
   - L1 (5 tasks):
   - L2 (5 tasks):
   - L3 (5 tasks):
4. **BenchCAD 2.0 (7 tasks across tasks 1–4):**

## Repeatability / Determinism Sub-Test (3 Tasks × 3 Runs)
- **`t2c-L1_26` (Simple text):** Pass consistency, volume CV %, max bbox drift
- **`cgb-101` (2D drawing):** Pass consistency, volume CV %, max bbox drift
- **`ctb-00520638` (Complex unit-tested):** Pass consistency, volume CV %, max bbox drift

## Charts
Generated from `results/scorecard.csv` into `results/charts/`.

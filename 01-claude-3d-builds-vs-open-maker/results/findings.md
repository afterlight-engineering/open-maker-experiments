# Experiment 01 Findings — 30-Task Public CAD Benchmark

**Head-to-head pure 1-shot software benchmark** comparing **Claude 3D Builds** vs. **Open Maker**, both running **`Claude Opus 5.6 (Medium)`** across all **30 standardized tasks** (`CADGenBench`, `CADTestBench`, `Text2CAD-Bench`, `BenchCAD 2.0`) plus the **9-run Repeatability Sub-Test** (`36` runs per tool, `72` total runs).

### Test Environment & Run Configuration
- **Open Maker:** Run locally on macOS against the `main` branch (`v0.2.0`, commit `820d374`) on **December 27, 2026**, using a direct Claude API key (`claude-opus-5-6`, medium thinking).
- **Claude 3D Builds:** Run on `claude.ai` (`claude-opus-5.6-medium`, `$20/mo` Pro plan) on **December 26–28, 2026** (Account 1 for Batches 1–5; switched to Account 2 after hitting the 5-hour Pro rate limit).
- **Raw data:** [scorecard.csv](scorecard.csv) · [repeatability.csv](repeatability.csv) · [open-maker-local-main-telemetry.csv](open-maker-local-main-telemetry.csv)

---

## TL;DR Verdict

- **Overall 1-Shot Pass & B-rep Integrity:** **Tie — `30/30` (`100%`) `clean-brep` on both tools.** Open Maker exposes inspectable `build123d` Python code on `30/30` runs (`code_inspectable = yes`); Claude 3D Builds is a black box (`0/30`).
- **Overall 1-Shot Accuracy:** **Dead heat — each tool wins different suites by 1–2%.**
  - **Open Maker wins `CADGenBench`** (official HF ground-truth `cad_score`: **`0.883`** vs. **`0.870`**, `+1.3%`).
  - **Claude 3D Builds edges `CADTestBench`** by 1 unit test (**`45/48` = `93.8%`** vs. **`44/48` = `91.7%`**).
  - **Claude 3D Builds edges dimensioned `BenchCAD 2.0`** (**`0.00 mm`** bbox error & `1.000–1.001` vol ratio on `4/4` tasks vs. Open Maker's `0.00–1.70 mm` & `0.998–1.021`).
- **Latency (TTFR):** **Open Maker wins `30/30` tasks — `3.31×` faster overall** (`91.8s` avg vs. `303.5s` avg; `45.9 min` vs. `151.8 min` cumulative generation time). On simple-to-medium text CAD (`Text2CAD` L1–L2), Open Maker is **`7.6×` to `16.9×` faster**.
- **Cost & Throughput:**
  - **Open Maker (exact API token billing; `1 Open Maker credit = $0.01`):** **`3,995,196` tokens = `$12.49`** (`1,249 credits`, **`$0.42/task`** avg) for all 30 main tasks (`$13.41` / `1,341 credits` for all 36 runs), executed **non-stop in `~66 min`** with zero rate limits.
  - **Claude 3D Builds (`$20/mo` Pro plan):** True token/dollar cost **cannot be estimated accurately** (Anthropic hides raw token counts and subsidizes Pro). What we *did* measure is quota exhaustion: just 21 tasks burned **`152%` of a 5-hour Pro window (`25%` weekly)** on Account 1 and hit the hard 100% rate limit, forcing a switch to a second `$20/mo` Pro account to finish the remaining 9 main + 6 repeatability runs.

### Where Open Maker Won
1. **Speed (`30/30` tasks):** `3.31×` faster overall, up to `16.9×` faster on `Text2CAD` L1 (`6.8s` vs. `115.0s`).
2. **Official HF `CADGenBench` accuracy:** `0.883` vs. `0.870` mean `cad_score` (won `cgb-101` `0.975 vs. 0.890` and `cgb-124` `0.959 vs. 0.898`).
3. **Uninterrupted throughput & transparent billing:** Ran all 36 tasks back-to-back in ~66 min for `$13.41` exact API cost with zero upload caps (handled `bc2-t2-001`'s 23 input files natively), zero rate limits, and 100% inspectable parametric `build123d` code.
4. **Watertight STL exports on text tasks:** `0` open edges across all `15/15` `Text2CAD-Bench` tasks (Claude had `46` open edges on `t2c-L2_5` and a hung render-check subagent on `t2c-L2_45`).

### Where Claude 3D Builds Won
1. **Dimensioned `BenchCAD 2.0` precision:** Perfect `0.00 mm` bounding-box error and `1.000–1.001` volume ratio across all 4 dimensioned drawing & multi-STEP assembly tasks (`bc2-t1-001/002`, `bc2-t2-001/002`).
2. **`CADTestBench` unit tests:** `45/48` (`93.8%`) vs. `44/48` (`91.7%`), beating Open Maker on `ctb-00009529` (`13/15` vs. `11/15`).

> **Correction (2027-01-01):** An earlier version listed lower bounding-box drift on `ctb-00520638` (`2.01 mm` vs. `7.91 mm`) as a Claude win. That compared millimetres across parts built at different scales: the prompt gives bare "units", and Claude built a ~28 mm part (1 unit = 1 in) while Open Maker built a ~111 mm part (1 unit = 100 mm). Relative to part size, max drift was `15.00%` (Claude) vs. `12.37%` (Open Maker). Because the two tools built the part at different scales, this is not scored as a win for either. See the repeatability table below.

---

## Breakdown by Benchmark Suite

| Suite | Tasks | Open Maker Accuracy | Claude 3D Builds Accuracy | OM Avg TTFR | Claude Avg TTFR | OM Speedup |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: |
| **CADGenBench** (HF GT) | 5 | **`0.883`** mean `cad_score` | `0.870` mean `cad_score` | `188.4s` | `433.8s` | **`2.30×`** |
| **CADTestBench** (48 tests) | 3 | `44/48` (`91.7%`) | **`45/48` (`93.8%`)** | `22.7s` | `171.3s` | **`7.56×`** |
| **Text2CAD-Bench L1** | 5 | `5/5` `clean-brep` (exact vols) | `5/5` `clean-brep` (exact vols) | `6.8s` | `115.0s` | **`16.91×`** |
| **Text2CAD-Bench L2** | 5 | `5/5` `clean-brep`, `0` STL errs | `5/5` `clean-brep`, 1 STL w/ 46 errs | `27.8s` | `211.6s` | **`7.61×`** |
| **Text2CAD-Bench L3** | 5 | `5/5` `clean-brep`, `0` STL errs | `5/5` `clean-brep`, `0` STL errs* | `50.0s` | `159.4s` | **`3.19×`** |
| **BenchCAD 2.0 (T1–T2 dim.)** | 4 | `vol 0.998–1.021`, `err 0–1.70mm` | **`vol 1.000–1.001`, `err 0.00mm`** | `209.5s` | `417.8s` | **`1.99×`** |
| **BenchCAD 2.0 (T3–T4 unscaled)** | 3 | `3/3` `clean-brep`, `0` STL errs | `3/3` `clean-brep`, 1 STL w/ 78 errs | `160.7s` | `773.7s` | **`4.81×`** |
| **Overall (30 Main Tasks)** | **30** | **`30/30` `clean-brep`** | **`30/30` `clean-brep`** | **`91.8s`** | **`303.5s`** | **`3.31×`** |

*\*`t2c-L3_24` exported STEP only on Claude 3D Builds.*

### Suite Notes
1. **`CADGenBench` (5 drawings):** Open Maker (`main@820d374`) beat Claude on official HF ground-truth `cad_score` (`0.883` vs. `0.870`), winning `cgb-101` (`0.975 vs. 0.890`) and `cgb-124` (`0.959 vs. 0.898`) while running `2.30×` faster (`188.4s` vs. `433.8s`).
2. **`CADTestBench` (3 unit-tested B-rep tasks):** Both passed `18/18` (`100%`) on `ctb-00037135`. Open Maker scored `15/15` (`100%`) on `ctb-00520638` vs. Claude's `14/15`, while Claude scored `13/15` on `ctb-00009529` vs. Open Maker's `11/15`. Open Maker was `7.56×` faster (`22.7s` vs. `171.3s`).
3. **`Text2CAD-Bench` (15 tasks across L1 / L2 / L3):** Both achieved `15/15` `clean-brep`. All 5 L1 parts matched exact analytical volumes to `0.00 mm³` on both tools, with Open Maker averaging `6.8s` vs. Claude's `115.0s` (`16.9×` faster). On L2, Claude's `t2c-L2_5` STL had `46` open boundary edges and `t2c-L2_45`'s internal render-check subagent hung past `505s` (after v2 rendered at `~240s`).
4. **`BenchCAD 2.0` (7 tasks across T1–T4):** On the 4 dimensioned tasks (`t1-001/002` drawings, `t2-001/002` multi-STEP assemblies), Claude hit `0.00 mm` bounding-box error on all 4 — including the 26-instance / 21-part pneumatic slide roller assembly (`bc2-t2-001`, though Claude.ai's 20-attachment UI cap forced zipping `step_files/`). On the 3 unscaled 4-view tasks (`t3-001/002`, `t4-001`), both tools produced valid geometry at arbitrary scales, with Open Maker running `4.81×` faster (`160.7s` vs. `773.7s`).

---

## Token & Cost Analysis

### Open Maker — Exact Measured Token & Credit Cost
All 36 Open Maker runs logged exact Anthropic API token counts in [open-maker-local-main-telemetry.csv](open-maker-local-main-telemetry.csv). Priced at Anthropic's **Claude Opus 5.6 API rates** (`$4.00/MTok` input, `$5.00/MTok` 5-min cache write, `$0.20/MTok` cache read, `$20.00/MTok` output), with **`1 Open Maker credit = $0.01`**:

| Suite / Batch | Tasks | Cache Write Tok | Cache Read Tok | Output Tok | Total Tokens | API Cost (`$`) | Credit Equiv. (`1 cr = $0.01`) | Avg Cost / Task |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CADGenBench** | 5 | `253,035` | `1,163,358` | `143,535` | `1,560,012` | **`$4.37`** | `437 cr` | `$0.87` |
| **CADTestBench** | 3 | `45,905` | `75,828` | `8,442` | `130,199` | **`$0.41`** | `41 cr` | `$0.14` |
| **Text2CAD L1** | 5 | `72,558` | `157,647` | `6,881` | `237,132` | **`$0.53`** | `53 cr` | `$0.11` |
| **Text2CAD L2** | 5 | `81,694` | `164,322` | `16,996` | `263,056` | **`$0.78`** | `78 cr` | `$0.16` |
| **Text2CAD L3** | 5 | `93,110` | `215,060` | `27,946` | `336,162` | **`$1.07`** | `107 cr` | `$0.21` |
| **BenchCAD 2.0** | 7 | `385,608` | `922,257` | `160,680` | `1,468,635` | **`$5.33`** | `533 cr` | `$0.76` |
| **Total (30 Main)** | **30** | **`931,910`** | **`2,698,472`** | **`364,480`** | **`3,995,196`** | **`$12.49`** | **`1,249 cr`** | **`$0.42`** |
| **Repeatability** | 6 | `45,030` | `280,981` | `31,964` | `358,028` | **`$0.92`** | `92 cr` | `$0.15` |
| **Grand Total** | **36** | **`976,940`** | **`2,979,453`** | **`396,444`** | **`4,353,224`** | **`$13.41`** | **`1,341 cr`** | **`$0.37`** |

- **Where Open Maker's tokens go:** `67.5%` of main-suite tokens (`2.70M`) are prompt-cache reads costing just `$0.54` total; output tokens (`364K` = `$7.29`) and cache writes (`932K` = `$4.66`) represent `95.7%` of total spend.
- **Text vs. drawing split:** All 18 text-only tasks (`CADTestBench` + `Text2CAD` L1–L3) cost only **`$2.79` total (`$0.155/task`)**. The 12 drawing/assembly tasks (`CADGenBench` + `BenchCAD 2.0`) accounted for **`77.7%` of total spend (`$9.70`)**.

### Claude 3D Builds — Observed Quota Burn & Why True Cost Cannot Be Estimated Accurately
We logged exact batch-level usage `%` from `claude.ai/settings/usage` across every batch:
- **Account 1 (`$20/mo` Pro, normal `1×` quota — 21 tasks):**
  - Batch 1 (`CADGenBench`, 5 tasks): **`52%`** of 5-hr window / **`9%`** weekly
  - Batch 2 (`CADTestBench`, 3 tasks): **`+20%`** 5-hr (`0%→20%`) / **`+3%`** weekly (`9%→12%`)
  - Batch 3 (`Text2CAD` L1, 5 tasks): **`+25%`** 5-hr (`20%→45%`) / **`+4%`** weekly (`12%→16%`)
  - Batch 4 (`Text2CAD` L2, 5 tasks): **`+34%`** 5-hr (`45%→79%`) / **`+6%`** weekly (`16%→22%`)
  - Batch 5 (`Text2CAD` L3, 3/5 tasks): **`+21%`** 5-hr (`79%→100%`, hit 5-hr cap) / **`+3%`** weekly (`22%→25%`)
  - **Account 1 subtotal (21 tasks):** **`152%` of 5-hour quota** (`25%` weekly) — hit the hard rate-limit wall mid-L3.
- **Account 2 (`$20/mo` Pro, temporary Holiday `2×` promo active — 9 main + 6 repeatability):**
  - Batch 6 (`Text2CAD` L3 remaining 2 + `BenchCAD` T1 `001/002`): **`+21%`** 5-hr (`1%→22%`) / **`+4%`** weekly (`3%→7%`)
  - Batch 7a (`BenchCAD` `t3-001/002`, `t4-001`, `t2-002`): **`+4%`** weekly (`7%→11%`; 5-hr window reset overnight before check)
  - Batch 7b (`BenchCAD` `t2-001`): **`+4%`** 5-hr (`0%→4%`) / **`+1%`** weekly (`11%→12%`)
  - Batch 8 (Repeatability, 6 runs): **`+19%`** 5-hr (`4%→23%`) / **`+3%`** weekly (`12%→15%`)

**Why Claude 3D Builds' dollar/token cost cannot be directly compared to Open Maker's `$12.49`:**
1. **No token visibility:** Claude.ai does not report input, cached, or output tokens. Given that Claude 3D Builds runs `3.3×` longer on the same Opus 5.6 model and spawns internal render-check/safety subagents, its true underlying API-equivalent token burn is likely **higher** than Open Maker's — not lower.
2. **Subscription amortization is misleading:** Multiplying weekly `%` by `$20/mo ÷ 4.33` only measures a heavily subsidized consumer subscription slice under the unrealistic assumption of 100% weekly saturation. In practice, finishing 30 tasks in a single day hit the 5-hour wall and required **two `$20/mo` Pro accounts (`$40` in subscriptions)** or ~12+ hours of waiting.
3. **Opaque Holiday `2×` promo:** Account 2 had Anthropic's temporary Holiday `2×` usage promotion active, and Anthropic does not publish whether that multiplier scales 5-hour and weekly 3D Builds quotas identically.

---

## Repeatability / Determinism Sub-Test (3 Tasks × 3 Fresh 1-Shot Runs)

| Task | Modality | Open Maker (`3/3` Pass) | Claude 3D Builds (`3/3` Pass) | Winner |
| :--- | :--- | :--- | :--- | :---: |
| **`t2c-L1_26`** | Simple text | `vol_cv = 0.00%`, `drift = 0.00 mm` | `vol_cv = 0.00%`, `drift = 0.00 mm` | **Tie** (deterministic) |
| **`cgb-101`** | 2D engineering drawing | `vol_cv = 0.00%`, `drift = 0.00 mm` | `vol_cv = 0.03%`, `drift = 0.00 mm` | **Tie** (`< 0.05%` CV) |
| **`ctb-00520638`** | Complex/ambiguous text | `vol_cv = 8.60%`, `drift = 7.91 mm` (`12.37%` of part size; ~111 mm part) | `vol_cv = 11.31%`, `drift = 2.01 mm` (`15.00%` of part size; ~28 mm part) | **Not comparable** (different unit scales; both drifted) |

---

## Charts

![Latency by Suite](charts/01-latency-by-suite.png)

![Accuracy Head-to-Head](charts/02-accuracy-head-to-head.png)

![Repeatability Drift](charts/03-repeatability-drift.png)

The drift panel is relative to part size: for each axis, `(max − min) / mean` across the 3 runs, largest axis shown. Regenerate with `scripts/make_repeatability_chart.py`.

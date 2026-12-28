# Experiment 01: Claude 3D Builds vs. Open Maker (Pure Software Benchmark)

## 1. Objective
Run a fair, reproducible, **software-only** head-to-head benchmark between **Claude 3D Builds** (Anthropic) and **Open Maker** (`https://open-maker.app/`) across **30 standardized tasks** from 4 public CAD benchmarks (`CADGenBench`, `CADTestBench`, `Text2CAD-Bench`, and `BenchCAD 2.0`).

This experiment measures **pure 1-shot software performance only** (no physical 3D printing, no manual follow-up turns):
- **1-shot accuracy** (prompt/drawing constraints satisfied on shot #1, plus automated B-rep/STEP scoring where available)
- **1-shot token / credit efficiency** (tokens, credits, or plan usage burned on prompt #1)
- **1-shot latency** (time to first rendered 3D model)
- **Repeatability / determinism** (geometric drift & pass consistency across 3 fresh runs of the same prompt)
- **Geometry & CAD export integrity** (watertightness, `.STEP` B-rep quality, code inspectability)

*Deferred KPIs (out of scope for Experiment 01):* Multi-turn follow-up recovery, conversational edit token burn, and resize-iteration latency are deferred to a future benchmark so 1-shot token and accuracy comparisons stay 100% free of human-coaching bias.

Full benchmark provenance, licenses, and exact selection rationale are documented in [input/sources.md](input/sources.md).

---

## 2. Assumptions & Ground Rules
- **Same verbatim prompts:** Copy-paste directly from [input/prompts.md](input/prompts.md) into both tools.
- **Fresh session per test:** Start a brand-new chat/project for every test case so prior context never leaks.
- **Strictly 1-shot (zero follow-ups):** Send the verbatim prompt once, wait for the rendered 3D model (or error), and score it as-is. Do not steer or retry.
- **No manual CAD repairs:** Inspect exported `.step` / `.3mf` / `.stl` files exactly as produced.
- **Honest scoring:** Document where Claude 3D Builds wins alongside where Open Maker wins.
- **BenchCAD 2.0 compliance:** Never commit BenchCAD 2.0 input drawings/cases into git (`input/assets/benchcad2/` is gitignored); commit only scores/results.

---

## 3. Environment & Version Pinning

| Field | Claude 3D Builds | Open Maker |
| :--- | :--- | :--- |
| **Date Run** | `2026-12-26` to `2026-12-28` | `2026-12-27` (`2026-12-28` UTC) |
| **App / Plan** | Claude Pro (`$20/mo`, web; 2 accounts due to 5-hr limit) | Open Maker local `v0.2.0` (`main@820d374`, macOS, direct Claude API key) |
| **Model & Thinking** | `claude-opus-5.6-medium` | `claude-opus-5-6` (`medium`) |
| **CAD / Mesh Inspector** | `scripts/grade.py` (`build123d` + `cadquery`) + HF `CADGenBench` grader | Same |

---

## 4. Benchmark Suite (30 Tasks Total)
See [input/sources.md](input/sources.md) for why each subset was chosen and [input/prompts.md](input/prompts.md) for every copy-paste prompt.

| Suite | Count | Task IDs | What It Stresses |
| :--- | :---: | :--- | :--- |
| **CADGenBench** | 5 | `cgb-101`, `cgb-112`, `cgb-124`, `cgb-135`, `cgb-148` | 2D engineering drawing (`input.png`) → exact 3D `.STEP` (scorable with HF `cadgenbench` grader) |
| **CADTestBench** | 3 | `ctb-00520638`, `ctb-00009529`, `ctb-00037135` | Multi-feature detailed prompts with executable Python B-rep unit tests (`CADTests`) |
| **Text2CAD-Bench** | 15 | `t2c-L1_*` (5), `t2c-L2_*` (5), `t2c-L3_*` (5) | Complexity scaling across L1 → L2 → L3: 1-shot accuracy, token burn, and latency degradation |
| **BenchCAD 2.0** | 7 | `bc2-t1-001/002`, `bc2-t2-001/002`, `bc2-t3-001/002`, `bc2-t4-001` | Uncontaminated multi-task engineering drawing-to-CAD (downloaded locally per BenchCAD terms) |

---

## 5. Software KPIs & Scoring Rubric (1-Shot Only)
Log every run into [results/scorecard.csv](results/scorecard.csv):

1. **1-Shot Pass / Accuracy (`oneshot_pass`, `accuracy_score`):** Did shot #1 produce a valid solid matching the prompt/drawing? Record automated score (`CADGenBench` / `CADTestBench`) or constraint check ratio where applicable.
2. **1-Shot Latency (`ttfr_sec`):** Wall-clock seconds from sending prompt #1 to first rendered 3D model.
3. **1-Shot Token / Credit Burn (`tokens_or_credits`):** Tokens, credits, or plan-usage % burned on prompt #1.
4. **Software Geometry & Export Checks:**
   - `manifold_errors`: Open-edge / non-manifold count (`0` = clean).
   - `step_quality`: Open `.step` in FreeCAD/Fusion (`clean-brep` / `partial` / `faceted` / `failed`).
   - `code_inspectable`: `yes` / `no`.

*(Deferred: `followup_turns`, `total_time_sec`, and `edit_cost` are intentionally excluded from Experiment 01.)*

### Repeatability / Determinism Sub-Test (3 Tasks × 3 Fresh Runs)
To measure whether the same prompt yields the same geometry without 3x-ing the full 30-task suite, run **3 fresh 1-shot sessions** (`run_1`, `run_2`, `run_3`) on both tools for 3 representative tasks spanning all difficulty/modality types:
- **Simple text:** `t2c-L1_26` (Text2CAD-Bench L1)
- **2D engineering drawing:** `cgb-101` (CADGenBench)
- **Complex unit-tested text:** `ctb-00520638` (CADTestBench)

Log each run's exported solid measurements into [results/repeatability.csv](results/repeatability.csv) and compute:
- **Pass consistency (`X / 3`):** How many of the 3 fresh runs succeed with a valid solid.
- **Volume variance (`volume_cv_pct`):** Coefficient of variation (`std / mean × 100%`) across the 3 exported solids (`< 2%` = repeatable, `> 15%` = inconsistent).
- **Max bounding-box drift (`bbox_max_diff_mm`):** Largest `(X, Y, Z)` dimension spread across the 3 runs.
- **Structural match (`3/3 same` / `2/3 same` / `all different`):** Whether the runs converge on the same topology/design.

---

## 6. Recording & Artifact Checklist
- Record each tool **full-screen separately** at `1080p 60fps` into `media/` (gitignored).
- Save raw exports into `results/runs/<task-id>/{claude,open-maker}/` (`model.step`, `model.3mf`, Open Maker `design.py`, `screenshot.png`). *(Do not commit BenchCAD 2.0 ground-truth files or input drawings.)*
- Summarize results and generate charts (`results/charts/`) from `results/scorecard.csv`, then write the final verdict in [results/findings.md](results/findings.md).

### Automated Grading
Once exports are placed in `results/runs/<task-id>/{claude,open-maker}/`, run:
```sh
uv run --with build123d --with cadquery python scripts/grade.py
```
This automatically grades `oneshot_pass`, `manifold_errors`, `step_quality`, `code_inspectable`, all 48 `CADTestBench` unit tests, local `BenchCAD 2.0` ground-truth `.STEP` comparisons, and the `repeatability.csv` geometric drift metrics without overwriting your manually logged `ttfr_sec` or `tokens_or_credits`.

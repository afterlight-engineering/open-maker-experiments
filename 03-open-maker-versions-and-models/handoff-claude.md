# Agent-Executable Runbook: Experiment 03 — Claude Family (`G1`, `G2`, `G3`)

> **For the human:** Hand this file to your AI coding agent (Claude Code, Codex, Cursor, Antigravity, etc.) with:
> `Read 03-open-maker-versions-and-models/handoff-claude.md and execute it step by step.`

---

## 0. Hard Rules & Stop Conditions (Agent MUST Obey)

1. **Zero manual coaching on Track A:** Send each Track A prompt **exactly once** (verbatim from [input/prompts.md](input/prompts.md)) on a **fresh design** (`design` omitted). Do **not** retry, send follow-ups, or edit `design.py` if a draw fails or produces bad geometry — log the failure honestly.
2. **Never repair exported files:** Save `model.step`, `model.3mf`, and `design.py` verbatim as returned by Open Maker.
3. **Never touch the user's personal Open Maker data:** Always start Open Maker with isolated `--designs` and `--settings` directories under `/tmp/om-exp03/<platform_group>/`.
4. **Verify kernel version before every platform group:** `G1` must run `build123d==0.11.1`; `G2` and `G3` **must** run `build123d==0.15.0`. If the version check fails after `uv sync`, **STOP** and report it.
5. **Never improvise a git merge resolution on `G3`:** If merging PR `#114` onto `G2` (`main + PR #121`) produces merge conflicts, **STOP** and report the conflicting files to the user so both testers stay on the exact same commit SHA.
6. **Never commit secrets, raw `.step`/`.3mf` exports, or BenchCAD 2.0 assets.**

---

## 1. Pre-Flight Gate (Ask User Before Burning API Credits)

Run these checks first and **pause for user confirmation** if anything is missing:

```sh
# 1. Check required tools & Anthropic API key
command -v git uv python3
test -n "$ANTHROPIC_API_KEY" && echo "ANTHROPIC_API_KEY=SET" || echo "ANTHROPIC_API_KEY=MISSING"

# 2. Check Track A assets
ls 01-claude-3d-builds-vs-open-maker/input/assets/cadgenbench/101/input.png \
   01-claude-3d-builds-vs-open-maker/input/assets/cadgenbench/124/input.png

# 3. Check gated BenchCAD 2.0 assets (not in git)
ls 01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/task1/cases/case001/input \
   01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/task2/cases/case001/input \
   01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/task2/cases/case002/input
```

**Before starting any paid API runs, confirm with the user:**
- `ANTHROPIC_API_KEY` is present and funded (60 Track A runs across `claude-opus-5-6` + `claude-sonnet-5-6` + base designs for Track B will cost roughly **$15–$25** in Anthropic API spend).
- If `benchcad2/` is missing, ask the user whether they want to download `task1/cases/case001`, `task2/cases/case001`, and `task2/cases/case002` from `https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public` now, or proceed with the **7 non-BenchCAD tasks** first (`cgb-101`, `cgb-124`, `ctb-00520638`, `ctb-00009529`, `t2c-L1_26`, `t2c-L2_45`, `t2c-L3_24`).
- Ask for their GitHub handle for the `contributor` column in the CSVs.

---

## 2. Execution Matrix

| Platform Group | Open Maker Branch | Expected `build123d` | Models (`thinking=medium`) | Track A (1-Shot) | Track B (Verified Edits) |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **`G1-v0.3.0`** | `main` | `0.11.1` | `claude-opus-5-6`, `claude-sonnet-5-6` | 10 × 2 = 20 runs | 5 tasks (1×) |
| **`G2-pr121`** | `main` + PR `#121` | `0.15.0` | `claude-opus-5-6`, `claude-sonnet-5-6` | 10 × 2 = 20 runs | 5 tasks (1×) |
| **`G3-pr121-pr114`** | `main` + PR `#121` + PR `#114` | `0.15.0` | `claude-opus-5-6`, `claude-sonnet-5-6` | 10 × 2 = 20 runs | 5 tasks (1×) |

*(Note: `G0` (`v0.2.0`) is already logged for `claude-opus-5-6` in Experiment 01.)*

---

## 3. Preparing Each Open Maker Build

Clone `open-maker` alongside this repo (e.g., `../open-maker`):

```sh
git clone https://github.com/afterlight-engineering/open-maker.git ../open-maker
```

For each platform group, switch branch, run `uv sync`, verify `build123d.__version__`, and record `OM_COMMIT=$(git rev-parse --short HEAD)`:

### `G1-v0.3.0`
```sh
cd ../open-maker
git fetch origin
git checkout main && git pull origin main
uv sync
uv run python -c "import build123d; assert build123d.__version__ == '0.11.1', build123d.__version__; print('OK:', build123d.__version__)"
git rev-parse --short HEAD
```

### `G2-pr121` (`main` + PR `#121`)
```sh
cd ../open-maker
git fetch origin pull/121/head:pr-121
git checkout -B bench-g2-pr121 main
git merge --no-edit pr-121
uv sync
uv run python -c "import build123d; assert build123d.__version__ == '0.15.0', build123d.__version__; print('OK:', build123d.__version__)"
git rev-parse --short HEAD
```

### `G3-pr121-pr114` (`main` + PR `#121` + PR `#114`)
```sh
cd ../open-maker
git fetch origin pull/114/head:pr-114
git checkout -B bench-g3-pr121-pr114 bench-g2-pr121
git merge --no-edit pr-114
# STOP IMMEDIATELY if git merge reports conflicts! Report conflicting files to user.
uv sync
uv run python -c "import build123d; assert build123d.__version__ == '0.15.0', build123d.__version__; print('OK:', build123d.__version__)"
git rev-parse --short HEAD
```

---

## 4. Driving Open Maker Headlessly via Local HTTP API

Write a small temporary runner script in `/tmp/run_exp03.py` (do not commit it to the repo) that boots Open Maker headlessly per platform group and drives its local HTTP API directly:

### A. Launch Open Maker Headlessly
```sh
# Start with isolated designs + settings and stdin-secret auth:
# Pass a 32-char random secret on stdin line 1 (keep stdin open while running),
# and send header `X-Afterlight-App: <secret>` on every HTTP request.
uv run open-maker \
  --no-browser \
  --port 0 \
  --designs "/tmp/om-exp03/${PLATFORM_GROUP}/designs" \
  --settings "/tmp/om-exp03/${PLATFORM_GROUP}/settings" \
  --ready-json \
  --stop-with-parent
```
Read stdout line 1 JSON → `{"ready": true, "url": "http://127.0.0.1:<PORT>/...", "version": "...", "api": ...}`. Extract the base URL `http://127.0.0.1:<PORT>`.

*(Alternative auth without `--stop-with-parent`: `GET` the printed `url` once with a cookie jar to obtain the session cookie, then reuse that cookie jar on all `/api/*` calls.)*

### B. Select Provider, Model, and Thinking Level
Before each model sweep (`claude-opus-5-6`, then `claude-sonnet-5-6`), configure Open Maker to use the direct Anthropic API key (`ANTHROPIC_API_KEY` is picked up automatically by `open_maker/ai/api_key.py`, or set via `/api/ai`):
- Inspect `POST /api/ai/look` (`{}`) and `open_maker/ai/__init__.py` (`change()`) in the checked-out branch to confirm exact keys for `POST /api/ai` (provider `api-key`, model `claude-opus-5-6` or `claude-sonnet-5-6`, thinking `medium`).
- Verify the active model in the returned `{"data": {"ais": ...}}` response before running any tasks.

### C. Execute Each Track A Task (Strictly 1-Shot)
For each of the 10 tasks in [input/prompts.md](input/prompts.md):
1. **Upload assets (if any):** For every input file (`input.png`, or all files inside `benchcad2/.../input/`), send:
   - `POST /api/files`
   - Headers: `Content-Type: application/octet-stream`, `X-File-Name: <basename>`, `Content-Length: <bytes>`
   - Body: raw file bytes
   - Collect the returned uploaded file IDs from `response["data"]`.
2. **Send verbatim 1-shot prompt:**
   - `POST /api/say`
   - Headers: `Content-Type: application/json`
   - Body: `{"message": "<exact verbatim prompt>", "files": [<uploaded_file_ids>]}` *(omit `"design"` so Open Maker creates a fresh design)*.
3. **Consume SSE stream (`text/event-stream`):**
   - Start timer `t0` right before `POST /api/say`.
   - Record `ttfr_sec` when the **first** rendered version/mesh event arrives.
   - Record `total_sec` when the SSE stream closes.
   - Track `design_id`, latest saved `version`, `versions_saved`, `failed_drawings`, `api_steps`, and exact token usage (`tokens_input`, `tokens_cache_write`, `tokens_cache_read`, `tokens_output`, `tokens_total`) from the SSE events / design log files inside `/tmp/om-exp03/${PLATFORM_GROUP}/designs/`.
4. **Export raw artifacts:**
   Create `03-open-maker-versions-and-models/results/runs/<platform_group>/<model>-medium/<task_id>/` and download:
   - `GET /api/designs/<design_id>/<version>.step` → `model.step`
   - `GET /api/designs/<design_id>/<version>.3mf` → `model.3mf` (fallback `.stl` if `.3mf` unavailable)
   - `GET /api/designs/<design_id>/<version>.py` → `design.py`
5. **Log row immediately** (crash-safe append) to:
   - [results/scorecard.csv](results/scorecard.csv)
   - `03-open-maker-versions-and-models/results/telemetry-claude.csv` (using the exact same columns as [open-maker-local-main-telemetry.csv](../01-claude-3d-builds-vs-open-maker/results/open-maker-local-main-telemetry.csv) plus `platform_group`).

### D. Execute Track B (5 Verified-Edit Tasks on `G1`, `G2`, `G3`)
1. Generate the two base designs (`ve-01` enclosure, `ve-02` plate) **once** using `claude-opus-5-6` on `G1`, and copy those exact saved base designs into `G1`, `G2`, and `G3` so every platform group starts from identical geometry.
2. For each of `ve-01` through `ve-04`, send the exact follow-up edit prompt from [input/prompts.md](input/prompts.md) via `POST /api/say` with `"design": "<design_id>"`.
   - For `ve-03` on `G2`/`G3`, apply the size lock on PCB standoff spacing before sending `"Shrink the enclosure width to 36 mm."` (check `open_maker/server.py` on `G2` for the exact lock endpoint/format).
3. For `ve-05` on `G3`, call `POST /api/verified-review` with `{"design": "<design_id>", "version": <ver>}` and verify that the JSON response accurately reports parent/saved revision, protected dimensions, measured spans, and print-estimate status.
4. Measure exported `.step` bounding boxes / dimensions programmatically with `build123d` (no manual guessing) and append rows to [results/verified-edits.csv](results/verified-edits.csv).

---

## 5. Local Geometry Grading & Handback

After all runs finish:
1. Run a local `build123d` check over every exported `model.step` / `model.3mf` in `03-open-maker-versions-and-models/results/runs/` to populate `manifold_errors`, `step_quality` (`clean-brep` / `partial` / `faceted` / `failed`), and `code_inspectable` (`yes` / `no`) in [results/scorecard.csv](results/scorecard.csv).
2. Verify `git status` shows **no** `.step`, `.3mf`, `benchcad2/`, or API keys staged.
3. Commit `results/scorecard.csv`, `results/verified-edits.csv`, and `results/telemetry-claude.csv` on a new branch `add-exp03-claude-results` and open a PR titled:
   `Add Claude Opus 5.6 & Sonnet 5.6 results for Experiment 03 (G1/G2/G3)`
4. Zip `03-open-maker-versions-and-models/results/runs/` to `/tmp/exp03-claude-runs.zip` and notify the user to share that zip with Ritvik for HF `CADGenBench`, `CADTestBench` unit tests, and `BenchCAD 2.0` ground-truth grading.

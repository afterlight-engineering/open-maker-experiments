# Agent-Executable Runbook: Experiment 03 — Claude Family (`G1`, `G2`, `G3`)

> **For the human:** Hand this file to your AI coding agent (Claude Code, Codex, Cursor, Antigravity, etc.) with:
> `Read 03-open-maker-versions-and-models/handoff-claude.md and execute it step by step.`

---

## 0. Hard Rules & Stop Conditions (Agent MUST Obey)

1. **Zero manual coaching on Track A:** Send each Track A prompt **exactly once** (verbatim from [input/prompts.md](input/prompts.md)) on a **fresh design** (`design` omitted). Do **not** retry, send follow-ups, or edit `design.py` if a draw fails or produces bad geometry — log the failure honestly.
2. **Never repair exported files:** Save `model.step`, `model.3mf`, and `design.py` verbatim as returned by Open Maker.
3. **Never touch the user's personal Open Maker data:** Always start Open Maker with isolated `--designs` and `--settings` directories under `/tmp/om-exp03/<platform_group>/`.
4. **Build only the pinned commits below.** Never merge PRs yourself and never resolve a merge conflict. If a pinned branch can't be fetched, or `HEAD` doesn't match its SHA, **STOP** and report it.
5. **Verify the kernel version before every platform group:** `G1` must run `build123d==0.11.1`; `G2` and `G3` **must** run `build123d==0.15.0`. If the check fails after `uv sync`, **STOP** and report it.
6. **Never commit secrets, raw `.step`/`.3mf` exports, token logs, or BenchCAD 2.0 assets.**

### Pinned builds

| Platform Group | Branch on `afterlight-engineering/open-maker` | Commit | Expected `build123d` |
| :--- | :--- | :--- | :---: |
| `G1-v0.3.0` | [`main`](https://github.com/afterlight-engineering/open-maker/tree/e05ffdb) | `e05ffdb` | `0.11.1` |
| `G2-pr121` | [`bench/exp03-g2`](https://github.com/afterlight-engineering/open-maker/tree/bench/exp03-g2) | `e7f115a` | `0.15.0` |
| `G3-pr121-pr114` | [`bench/exp03-g3`](https://github.com/afterlight-engineering/open-maker/tree/bench/exp03-g3) | `67be8a3` | `0.15.0` |

While a commit reads **pending**, skip that group: run the others, and say in your handback which group was left out.

`G2` and `G3` merge PRs that conflict with `main`. Those conflicts were resolved once, on these branches (see [objective.md](objective.md#2-platform-version-groups-control--treatment-matrix)), so that every tester runs the exact same code.

### Fixed for every tester
Everything below is the same for Faisal, Ritvik and anyone else. Don't change any of it; if one can't be kept, **STOP** and say which.

| What | Fixed to |
| :--- | :--- |
| Open Maker code | the commits in *Pinned builds*; `uv sync` installs exactly `uv.lock`, including `build123d` and the `anthropic` SDK |
| Python | `3.14`, from the repo's `.python-version` |
| Models | `claude-opus-5-6` and `claude-sonnet-5-6`, exactly these IDs, never an alias |
| Thinking | `medium` |
| Provider | Open Maker's `api-key` AI with the tester's own `ANTHROPIC_API_KEY`; no Claude Code, no hosted credits |
| Web look-up | **off** on every group: `POST /api/ai/looks-up` `{"on": false}` before the first task. `G0` had no web look-up, and a search makes runs differ |
| Settings and designs | new, empty folders under `/tmp/om-exp03/<platform_group>/`; no plugins installed, nothing changed on the page |
| Prompts and files | byte-for-byte from [input/prompts.md](input/prompts.md) and the listed assets |
| `G3` switch | `G3` always starts with `OPEN_MAKER_VERIFIED_EDITS=1` (see 4.B); `G1` and `G2` never do |
| Order | groups `G1` → `G2` → `G3`; in each, Opus then Sonnet; tasks in the order of [input/prompts.md](input/prompts.md); one task at a time |
| Attempts | one per task. A run that ends in an error is logged as it is, never run again |
| Track B base designs | the saved designs in [input/track-b-bases/](input/track-b-bases/), never made again (see 4.E) |
| Grading | sections 4–5 of this file; `accuracy_score` is filled in by Ritvik alone, from the zips |

What can't be the same is written down instead: put the machine in `notes` of the first row of each group (e.g. `MacBook Pro M3 Pro 36 GB, macOS 26.2`), since it changes `ttfr_sec`.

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
- `ANTHROPIC_API_KEY` is present and funded (40 Track A runs across `claude-opus-5-6` + `claude-sonnet-5-6` on `G1`/`G2`, plus 15 Track B edits on `G1`/`G2`/`G3`, will cost roughly **$15–$25** in Anthropic API spend; Exp 01 averaged `$0.42` per Opus task).
- If `benchcad2/` is missing, ask the user whether they want to download `task1/cases/case001`, `task2/cases/case001`, and `task2/cases/case002` from `https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public` now, or proceed with the **7 non-BenchCAD tasks** first (`cgb-101`, `cgb-124`, `ctb-00520638`, `ctb-00009529`, `t2c-L1_26`, `t2c-L2_45`, `t2c-L3_24`).
- Ask for their GitHub handle for the `contributor` column in the CSVs.

---

## 2. Execution Matrix

| Platform Group | Models (`thinking=medium`) | Track A (1-Shot) | Track B (Verified Edits) |
| :--- | :--- | :---: | :---: |
| **`G1-v0.3.0`** | `claude-opus-5-6`, `claude-sonnet-5-6` | 10 × 2 = 20 runs | 5 tasks, `claude-opus-5-6` only |
| **`G2-pr121`** | `claude-opus-5-6`, `claude-sonnet-5-6` | 10 × 2 = 20 runs | 5 tasks, `claude-opus-5-6` only |
| **`G3-pr121-pr114`** | *(planner only — zero LLM calls)* | **Skipped** *(PR `#114` only runs on edits)* | 5 tasks (`/verify` planner) |

*(Note: `G0` (`v0.2.0+4`, `820d374`) is already logged for `claude-opus-5-6` in Experiment 01.)*

Run the groups in order `G1` → `G2` → `G3`: Track B needs the base designs made on `G1`.

---

## 3. Preparing Each Open Maker Build

Clone `open-maker` alongside this repo (e.g., `../open-maker`), then for each platform group check out its pinned commit, run `uv sync`, and verify the kernel. `<BRANCH>`, `<SHA>` and `<VERSION>` come from the [Pinned builds](#pinned-builds) table:

```sh
git clone https://github.com/afterlight-engineering/open-maker.git ../open-maker   # once
cd ../open-maker
git fetch origin <BRANCH>
git checkout --detach <SHA>
test "$(git rev-parse --short HEAD)" = "<SHA>" || echo "STOP: wrong commit"
uv sync
uv run python -c "import importlib.metadata; v = importlib.metadata.version('build123d'); assert v == '<VERSION>', v; print('OK:', v)"
```

Use `<SHA>` as `om_commit` in every CSV row for that group.

---

## 4. Driving Open Maker Headlessly via Local HTTP API

Write a small temporary runner script in `/tmp/run_exp03.py` (do not commit it to the repo) that boots Open Maker headlessly per platform group and drives its local HTTP API directly.

### A. Start the Token Meter
Open Maker does not report token usage, so it is measured on the way to Anthropic. Start [scripts/token_meter.py](scripts/token_meter.py) once and leave it running for the whole experiment:

```sh
mkdir -p /tmp/om-exp03
python3 03-open-maker-versions-and-models/scripts/token_meter.py 8790 /tmp/om-exp03/tokens.jsonl &
```

It writes one JSON line per Anthropic call: `at` (Unix time), `model`, `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`. A task's tokens are the sum over the lines whose `at` lies between sending `/api/say` and the end of its stream. Run tasks one at a time so those windows never overlap.

### B. Launch Open Maker Headlessly
```sh
# Start with isolated designs + settings and stdin-secret auth:
# Pass a 32-char random secret on stdin line 1 (keep stdin open while running),
# and send header `X-Afterlight-App: <secret>` on every HTTP request.
# On G3 only, put OPEN_MAKER_VERIFIED_EDITS=1 in front as well: without it PR #114's verified edits
# and /api/verified-review are switched off, and G3 behaves like G2.
ANTHROPIC_BASE_URL=http://127.0.0.1:8790 uv run open-maker \
  --no-browser \
  --port 0 \
  --designs "/tmp/om-exp03/${PLATFORM_GROUP}/designs" \
  --settings "/tmp/om-exp03/${PLATFORM_GROUP}/settings" \
  --ready-json \
  --stop-with-parent
```
Read stdout line 1 JSON → `{"ready": true, "url": "http://127.0.0.1:<PORT>/...", "version": "...", "api": ...}`. Extract the base URL `http://127.0.0.1:<PORT>`. Before the first task, check that `/tmp/om-exp03/tokens.jsonl` grows when Open Maker answers; if it doesn't, **STOP**: the tokens would go unmeasured.

### C. Select Provider, Model, and Thinking Level
Before each model sweep (`claude-opus-5-6`, then `claude-sonnet-5-6`), send:

```http
POST /api/ai
{"id": "api-key", "model": "claude-opus-5-6", "thinking": "medium"}
```

`ANTHROPIC_API_KEY` is read from the environment; don't send `api_key`. Switch web look-up off with `POST /api/ai/looks-up` `{"on": false}` and check that it answers `{"on": false}`. Then call `POST /api/ai/look` with `{}` and check that the `api-key` entry is chosen, with that model and thinking level, before running any tasks.

### D. Execute Each Track A Task (Strictly 1-Shot — `G1` & `G2` Only)
For each of the 10 tasks in [input/prompts.md](input/prompts.md):
1. **Upload assets (if any):**
   - For tasks with `<= 10` files (`cgb-101`, `cgb-124`, `bc2-t1-001`), send each file via `POST /api/files` (`Content-Type: application/octet-stream`, `X-File-Name: <basename>`, `Content-Length: <bytes>`) and collect `response["data"]["file"]["id"]`.
   - **Important for `bc2-t2-001` (23 files) and `bc2-t2-002` (12 files):** Open Maker enforces `MAX_FILES = 10` per message (`HTTP 422` if you upload >10 files individually). Attach the task's `input/` directory as a **single folder** via `POST /api/files/folder` `{}` (headlessly, wrap Open Maker's launch to override `open_maker.folder_for_ai.choose` to return that directory `Path`, then pass the returned single `file.id` in `files`).
2. **Send verbatim 1-shot prompt:**
   - `POST /api/say`
   - Headers: `Content-Type: application/json`
   - Body: `{"message": "<exact verbatim prompt>", "files": [<uploaded_file_ids>]}` *(omit `"design"` so Open Maker creates a fresh design)*.
3. **Consume the SSE stream (`text/event-stream`).** Each event is `event: <kind>` plus one `data:` JSON line.
   - Start timer `t0` right before `POST /api/say`.
   - `ttfr_sec`: time to the **first `version` event** (a drawn and saved version). None at all → `oneshot_pass=no`, `ttfr_sec` empty.
   - `total_sec`: time to the `over` event (its `seconds` is Open Maker's own count; log yours).
   - `design_id`: `data.design.id` of the `begun` event. Latest version: the `number` of the last `version` event. `versions_saved`: count of `version` events. `failed_drawings`: count of `line` events whose `status` is `failed`. A `trouble` event means the whole message failed: put its `message` in `notes`. Keep every event's kind and data in `results/runs/<platform_group>/<model>-medium/<task_id>/events.jsonl` for later questions.
   - Tokens: sum `/tmp/om-exp03/tokens.jsonl` over the task's window (see 4.A). `tokens_input`, `tokens_cache_write`, `tokens_cache_read`, `tokens_output` are the four sums; `tokens_total` is all four together; `api_steps` is the number of lines.
4. **Export raw artifacts:**
   Create `03-open-maker-versions-and-models/results/runs/<platform_group>/<model>-medium/<task_id>/` and download:
   - `GET /api/designs/<design_id>/<version>.step` → `model.step`
   - `GET /api/designs/<design_id>/<version>.3mf` → `model.3mf` (fallback `.stl` if `.3mf` unavailable)
   - `GET /api/designs/<design_id>/<version>.py` → `design.py`
5. **Log the row immediately** (crash-safe append) to [results/scorecard.csv](results/scorecard.csv) and to `03-open-maker-versions-and-models/results/telemetry-claude.csv`. The telemetry file has the exact columns of [open-maker-local-main-telemetry.csv](../01-claude-3d-builds-vs-open-maker/results/open-maker-local-main-telemetry.csv) plus `platform_group` at the end, with `tool=open-maker-local`, `agent=anthropic-api-key`, `thinking=medium`, `messages_sent=1`.

#### What goes into `scorecard.csv`

| Column | Value |
| :--- | :--- |
| `run_date` | `YYYY-MM-DD` |
| `contributor` | the GitHub handle from the pre-flight |
| `platform_group` | `G1-v0.3.0`, `G2-pr121` or `G3-pr121-pr114` |
| `om_commit` | the pinned SHA |
| `model_family` | `claude` |
| `provider_path` | `api-key` |
| `suite` / `tier` | as in Exp 01: `cadgenbench`/`drawing`, `cadtestbench`/`detailed`, `text2cad-bench`/`L1`·`L2`·`L3`, `benchcad-2.0`/`task1`·`task2` |
| `task_id` | e.g. `cgb-101` |
| `model` | `claude-opus-5-6-medium` or `claude-sonnet-5-6-medium` |
| `oneshot_pass` | from section 5: `yes` if a version was saved and its `model.step` reads back as a solid with volume, else `no` |
| `accuracy_score` | **leave empty**: Ritvik grades it from the zip (section 5) |
| `ttfr_sec` | seconds to the first `version` event, one decimal |
| `tokens_or_credits` | `<tokens_input + tokens_cache_write + tokens_output> tokens + <tokens_cache_read> cached`, as in Exp 01 |
| `manifold_errors`, `step_quality`, `code_inspectable` | from section 5 |
| `notes` | `<w>x<l>x<h>mm; <versions_saved> version(s); <total_sec>s total; <failed_drawings> failed draw(s)`, plus anything unusual |

Example (shape only, not real numbers):
```csv
2027-01-04,faisal-handle,G1-v0.3.0,e05ffdb,claude,api-key,cadgenbench,drawing,cgb-101,claude-opus-5-6-medium,yes,,58.3,81200 tokens + 390100 cached,0,clean-brep,yes,200x148x45mm; 4 version(s); 270.2s total; 3 failed draw(s)
```

### E. Execute Track B (5 Verified-Edit Tasks on `G1`, `G2`, `G3`, `claude-opus-5-6` only)
1. **Base designs come from this repo.** [input/track-b-bases/](input/track-b-bases/) holds the two saved design folders, `ve-01/<design_id>/` and `ve-02/<design_id>/`, made once on `G1` with `claude-opus-5-6` from the base design prompts. Every tester uses these, so every edit starts from the same geometry. If the folder isn't there yet, skip Track B and say so in your handback.
2. **Give every group the base designs:** while that group's Open Maker is **not** running, copy both `<design_id>/` folders into `/tmp/om-exp03/<platform_group>/designs/`. After starting it, `GET /api/designs/<design_id>` must list the same versions. If it doesn't, **STOP** and report it.
3. **One copy per task:** each edit starts from an untouched base. Before `ve-01`, `ve-02`, `ve-03` and `ve-04`, make a copy with `POST /api/designs/duplicate` `{"design": "<base design_id>"}` and edit the copy (`ve-01` and `ve-03` copy the `ve-01` base; `ve-02` and `ve-04` copy the `ve-02` base).
4. **Send the edit prompt** via `POST /api/say` with `{"message": "<exact verbatim edit prompt>", "design": "<copy's id>"}`. One message, no follow-ups.
   - **On `G3`**, send it through PR #114's verified path instead: `{"message": "/verify <exact verbatim edit prompt>", "design": "<copy's id>", "shown": <shown version>, "verifiedEdit": true}`. This path reads the prompt with a fixed English grammar, never asks a model, and saves only if its measurements pass. So on `G3`, Track B measures the planner and not Claude: `tokens` are `0`, and `notes` starts with `verified path`. If it answers with a question (`questions` event) or refuses, that is the result: log `edit_passed=no` and its words in `notes`, and don't answer.
5. **`ve-03` lock:**
   - On `G2` and `G3`, before the edit, lock every size of the shown version that sets the standoff spacing. The sizes are the keys of `sizes` in `GET /api/designs/<id>/<shown version>`; their names differ per design, so pick the ones whose values are `40` and `70`. Lock each one with `POST /api/size-lock` `{"design": "<id>", "number": <shown version>, "name": "<size name>", "locked": true}`. If no size has those values, log the row with `invalid_edit_rejected=n/a` and say so in `notes`.
   - On `G1` there is no lock: send the edit without one, as the control, and log what happened.
6. **`ve-05`:** take the design that `ve-01` produced on the same group.
   - On every group, export its `model.step` and check it as in section 5.
   - On `G3` only, call `POST /api/verified-review` with `{"design": "<design_id>", "version": <ver>}`. Then compare what it reports (parent and saved revision, protected dimensions, measured spans, print estimate) with your own measurements of that `model.step`. On `G1` and `G2` set `review_report_accurate=n/a`.
7. **Measure every result programmatically** with `build123d` from the exported `.step` (bounding box, hole positions and diameters, wall margins). No guessing from pictures. Save exports to `results/runs/<platform_group>/track-b/<task_id>/`.
8. **Append one row per task and group** to [results/verified-edits.csv](results/verified-edits.csv):

| Column | Value |
| :--- | :--- |
| `base_model` | `claude-opus-5-6-medium` (it made the base and sent the edit) |
| `edit_passed` | `yes`/`no` against the task's pass criteria in [input/prompts.md](input/prompts.md) |
| `protected_dims_preserved` | `yes`/`no` for the dimensions the task says must stay, `n/a` for `ve-05` |
| `invalid_edit_rejected` | `ve-03` only: `yes` if the edit was refused and the last valid version kept; `n/a` for the others |
| `review_report_accurate` | `ve-05` on `G3` only, `yes`/`no`; otherwise `n/a` |
| `ttfr_sec` | seconds to the first `version` event, empty if none |
| `notes` | the measured values, e.g. `width 72.0; mounts 40.0x70.0; port 12.0x6.0; gap 0.30` |

The other columns are as in `scorecard.csv`.

---

## 5. Local Geometry Grading & Handback

After all runs finish:
1. Grade every run in `03-open-maker-versions-and-models/results/runs/` with the same checks as Exp 01. Reuse `check_manifold` and `inspect_step` from [`scripts/grade.py`](../scripts/grade.py) (import them in your temporary runner; don't change `grade.py`, it only walks Exp 01's folders):
   - `manifold_errors`: `check_manifold(run_dir)`, the open edges of the exported mesh.
   - `step_quality`: `inspect_step(model.step)["quality"]`: `clean-brep`, `faceted` or `failed`.
   - `oneshot_pass`: `yes` if `inspect_step(...)["ok"]`, else `no`.
   - `code_inspectable`: `yes` if `design.py` was exported, else `no`.
2. Verify `git status` shows **no** `.step`, `.3mf`, `tokens.jsonl`, `benchcad2/`, or API keys staged.
3. Commit `results/scorecard.csv`, `results/verified-edits.csv`, and `results/telemetry-claude.csv` on a new branch `add-exp03-claude-results` and open a PR titled:
   `Add Claude Opus 5.6 & Sonnet 5.6 results for Experiment 03 (G1/G2/G3)`
4. Zip `03-open-maker-versions-and-models/results/runs/` and `/tmp/om-exp03/tokens.jsonl` to `/tmp/exp03-claude-runs.zip` and tell the user to share that zip with Ritvik for HF `CADGenBench`, `CADTestBench` unit tests, and `BenchCAD 2.0` ground-truth grading.

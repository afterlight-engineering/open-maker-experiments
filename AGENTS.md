# AGENTS.md — Running Open Maker Experiments

If a user pointed you to this repository to run or reproduce an experiment, follow these steps in order.

## 1. Pick the Experiment
- Check `README.md` for the experiment folder (for example, `01-claude-3d-builds-vs-open-maker/`).
- Read that folder's `objective.md` for the rules, assumptions, and scoring rubric.
- Read `input/sources.md` (benchmark provenance & license rules, including BenchCAD 2.0's non-redistribution requirement) and `input/prompts.md` for the exact verbatim prompts. Check `input/assets/` for shared drawings/images.

## 2. Rules You Must Follow
- **Use the exact verbatim prompts** from `input/prompts.md`. Do not rewrite or embellish them.
- **Start a fresh session/design** for every test case so earlier context never leaks across tests.
- **Strictly 1-shot (zero follow-ups):** Send the verbatim prompt once and score the resulting model as-is. Multi-turn follow-up KPIs are deferred.
- **Do not manually repair exported meshes or STEP files** before running slicer/CAD checks.
- **Record exact environment details** (date, tool/app version, model name, thinking level, OS) in your run notes and `results/scorecard.csv`.

## 3. Running Open Maker via MCP / Local CLI
If you are testing Open Maker locally:
1. Make sure Open Maker is installed (`npx open-maker`) and connected (`~/.open-maker/open-maker connect <your-agent> --yes`).
2. For each task in `input/prompts.md`:
   - Start a new design and run the verbatim prompt (attaching the corresponding drawing from `input/assets/` for drawing-to-CAD tasks).
   - Note wall-clock time to first render (`ttfr_sec`), tokens/credits burned (`tokens_or_credits`), and whether Open Maker's built-in `check` passed.
   - Export `.3mf` (or `.stl`), `.step`, and save the generated `build123d` Python script into:
     `results/runs/<task-id>/<tool-or-model-name>/`

## 4. Logging Results
Append your rows to `results/scorecard.csv` without deleting existing rows. Use these columns:
- `run_date` (`YYYY-MM-DD`)
- `contributor` (GitHub handle)
- `suite` (`cadgenbench`, `cadtestbench`, `text2cad-bench`, `benchcad-2.0`)
- `tier` (`drawing`, `detailed`, `L1`, `L2`, `L3`, `task1`, `task2`, `task3`, `task4`)
- `task_id` (matching `input/prompts.md`, e.g., `cgb-101`, `ctb-00520638`, `t2c-L3_24`, `bc2-t1-001`)
- `tool` (e.g., `claude-3d-builds`, `open-maker-hosted`, `open-maker-local`)
- `model` (e.g., `claude-opus-5.6`, `codex`, `cursor`)
- `oneshot_pass` (`yes` / `no`)
- `accuracy_score` (automated grader score or constraint pass ratio)
- `ttfr_sec` (seconds to first rendered 3D model)
- `tokens_or_credits` (tokens, credits, or plan % burned on shot #1)
- `manifold_errors` (integer from mesh/slicer check, `0` = clean)
- `step_quality` (`clean-brep` / `partial` / `faceted` / `failed`)
- `code_inspectable` (`yes` / `no`)
- `notes` (short plain-English observation)

For the **Repeatability Sub-Test** (`t2c-L1_26`, `cgb-101`, `ctb-00520638` × 3 fresh 1-shot runs each), log per-run `volume_mm3`, bounding-box `(x, y, z)` in mm, `oneshot_pass`, and `structural_group` into `results/repeatability.csv`.

## 5. Contributing Your Run Back (PR)
- Never commit raw screen recordings (`.mov`, `.mp4` — `media/` is gitignored).
- Small screenshots, `.step`, `.3mf`, generated `.py` scripts, and updated `scorecard.csv` are welcome.
- Open a PR titled `Add <tool>/<model> results for <experiment-id>` and mention any failures honestly—failures are just as valuable as passes.

# Open Maker Experiments

Open-source, reproducible benchmarks comparing [Open Maker](https://open-maker.app/) ([`afterlight-engineering/open-maker`](https://github.com/afterlight-engineering/open-maker)) against Claude 3D Builds, other AI-to-CAD tools, different LLMs, and real-world 3D printing.

Every experiment includes exact verbatim prompts from public third-party CAD benchmarks, machine-readable scorecards (`scorecard.csv`), raw `.STEP` exports, automated grading scripts (`scripts/grade.py`), and honest verdicts.

## Latest Results (Experiment 01: Full 30-Task Software Benchmark + Repeatability)

Pure 1-shot head-to-head across **30 standardized tasks** (`CADGenBench`, `CADTestBench`, `Text2CAD-Bench`, `BenchCAD 2.0`) + **3×3 Repeatability Sub-Test**, both running **`Claude Opus 5.6 (Medium)`** (Open Maker run locally on `main@820d374` with a direct Claude API key on Dec 27, 2026):

- **1-Shot Pass & B-rep Integrity:** **`30/30` (`100%`) `clean-brep`** on both tools (Open Maker `30/30` inspectable `build123d` Python code vs. Claude `0/30`).
- **Accuracy (dead heat):**
  - `CADGenBench` (5 drawings, official HF ground-truth `cad_score`): **Open Maker `0.883`** vs. **Claude 3D Builds `0.870`** (`+1.3%`)
  - `CADTestBench` (48 B-rep unit tests): **Claude `45/48` (`93.8%`)** vs. **Open Maker `44/48` (`91.7%`)**
  - `BenchCAD 2.0` (4 dimensioned drawings/assemblies): **Claude `0.00 mm` bbox err (`1.000–1.001` vol)** vs. **Open Maker `0.00–1.70 mm` (`0.998–1.021` vol)**
- **Speed (`30/30` wins for Open Maker):** **`91.8s` avg TTFR** vs. **`303.5s` avg** (**`3.31×` faster overall**; `7.6×–16.9×` faster on `Text2CAD` L1–L2).
- **Cost & Throughput:** Open Maker burned **`4.00M` tokens = `$12.49`** (`1,249` credits at `1 cr = $0.01`, `$0.42/task`) non-stop in `~60 min` with zero rate limits; Claude 3D Builds hit the 5-hour Pro rate limit after 21 tasks (`152%` 5-hr / `25%` weekly on Account 1) and required a second Pro account to finish.

Full tables, token breakdown, and charts: **[findings.md](01-claude-3d-builds-vs-open-maker/results/findings.md)**

## Run It Yourself (With Your AI Agent)

Paste this into Claude Code, Codex, Cursor, or OpenCode:

```text
Read AGENTS.md in this repo and run Experiment 01 with my setup
```

See [AGENTS.md](AGENTS.md) for the full agent & contributor instructions.

## Experiments

| # | Experiment | Objective & Inputs | Results & Scorecard | Status |
| :--- | :--- | :--- | :--- | :--- |
| `01` | **Claude 3D Builds vs. Open Maker (Pure Software)** | [objective.md](01-claude-3d-builds-vs-open-maker/objective.md) · [sources.md](01-claude-3d-builds-vs-open-maker/input/sources.md) · [prompts.md](01-claude-3d-builds-vs-open-maker/input/prompts.md) | [findings.md](01-claude-3d-builds-vs-open-maker/results/findings.md) · [scorecard.csv](01-claude-3d-builds-vs-open-maker/results/scorecard.csv) | Complete (`30/30` + repeatability) |
| `02` | **Physical Manufacturing Benchmark (3D Printing)** | [objective.md](02-physical-manufacturing-benchmark/objective.md) | [scorecard.csv](02-physical-manufacturing-benchmark/results/scorecard.csv) | Ready |
| `03` | **Open Maker Versions × LLM Families** | [objective.md](03-open-maker-versions-and-models/objective.md) · [prompts.md](03-open-maker-versions-and-models/input/prompts.md) · [handoff-claude.md](03-open-maker-versions-and-models/handoff-claude.md) | [scorecard.csv](03-open-maker-versions-and-models/results/scorecard.csv) · [verified-edits.csv](03-open-maker-versions-and-models/results/verified-edits.csv) | Ready |

## Adding a New Experiment
Copy `_template/` to `03-<short-name>/`, fill in `objective.md` and `input/prompts.md`, and keep raw screen recordings in `media/` (gitignored).

## License
Benchmark harness, scripts, reports, and documentation are licensed under the [MIT License](LICENSE). Third-party benchmark inputs retain their original licenses and terms (see [input/sources.md](01-claude-3d-builds-vs-open-maker/input/sources.md); gated BenchCAD 2.0 files are never redistributed in this repository).

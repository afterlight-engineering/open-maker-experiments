# Open Maker Experiments

Open-source, reproducible benchmarks comparing [Open Maker](https://open-maker.app/) ([`afterlight-engineering/open-maker`](https://github.com/afterlight-engineering/open-maker)) against Claude 3D Builds, other AI-to-CAD tools, different LLMs, and real-world 3D printing.

Every experiment includes exact verbatim prompts from public third-party CAD benchmarks, machine-readable scorecards (`scorecard.csv`), raw `.STEP` exports, automated grading scripts (`scripts/grade.py`), and honest verdicts.

## Latest Results (Batch 1: 5 `CADGenBench` Engineering Drawings)

Scored independently against Hugging Face's private ground-truth `.STEP` files on [`HuggingAI4Engineering/CADGenBench`](https://huggingface.co/spaces/HuggingAI4Engineering/CADGenBench) (both running `Claude Opus 5.6 Medium`, pure 1-shot):

- **Ground-truth accuracy (`cad_score`):** Open Maker **`0.850`** vs. Claude 3D Builds **`0.870`** *(within `1.9%`; Open Maker won `124` and `135`, beat Claude on Topology `0.874` vs `0.854`, and tied on Interface Match `0.819` vs `0.820`)*
- **Speed (5/5 wins for Open Maker):** **`236.6s`** avg vs. **`433.8s`** avg (**1.83× faster**)
- **Cost:** Open Maker **`303 credits`** hosted (`60.6 cr/task` avg) vs. Claude Pro **`52%` of a 5-hour session** (`9%` of weekly limit) across 5 drawings

Full telemetry, B-rep checks, and official HF HTML/JSON reports: **[batch-01-cadgenbench-report.md](01-claude-3d-builds-vs-open-maker/results/batch-01-cadgenbench-report.md)**

## Run It Yourself (With Your AI Agent)

Paste this into Claude Code, Codex, Cursor, or OpenCode:

```text
Read AGENTS.md in this repo and run Experiment 01 with my setup
```

See [AGENTS.md](AGENTS.md) for the full agent & contributor instructions.

## Experiments

| # | Experiment | Objective & Inputs | Results & Scorecard | Status |
| :--- | :--- | :--- | :--- | :--- |
| `01` | **Claude 3D Builds vs. Open Maker (Pure Software)** | [objective.md](01-claude-3d-builds-vs-open-maker/objective.md) · [sources.md](01-claude-3d-builds-vs-open-maker/input/sources.md) · [prompts.md](01-claude-3d-builds-vs-open-maker/input/prompts.md) | [batch-01-cadgenbench-report.md](01-claude-3d-builds-vs-open-maker/results/batch-01-cadgenbench-report.md) · [scorecard.csv](01-claude-3d-builds-vs-open-maker/results/scorecard.csv) | In Progress (`5/30` scored) |
| `02` | **Physical Manufacturing Benchmark (3D Printing)** | [objective.md](02-physical-manufacturing-benchmark/objective.md) | [scorecard.csv](02-physical-manufacturing-benchmark/results/scorecard.csv) | Ready |

## Adding a New Experiment
Copy `_template/` to `03-<short-name>/`, fill in `objective.md` and `input/prompts.md`, and keep raw screen recordings in `media/` (gitignored).

## License
Benchmark harness, scripts, reports, and documentation are licensed under the [MIT License](LICENSE). Third-party benchmark inputs retain their original licenses and terms (see [input/sources.md](01-claude-3d-builds-vs-open-maker/input/sources.md); gated BenchCAD 2.0 files are never redistributed in this repository).

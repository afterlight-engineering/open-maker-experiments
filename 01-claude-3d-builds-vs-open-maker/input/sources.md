# Benchmark Sources & Selection Rationale — Experiment 01

Experiment 01 evaluates **Claude 3D Builds** vs. **Open Maker** across **30 standardized public tasks** drawn from 4 open CAD benchmarks on Hugging Face / GitHub. Using third-party benchmarks removes prompt cherry-picking and lets anyone independently verify or extend the scores.

---

## Summary Table

| Source Benchmark | Repo / Dataset | License / Terms | Tasks Selected | Modality |
| :--- | :--- | :--- | :---: | :--- |
| **CADGenBench** | [`HuggingAI4Engineering/cadgenbench-data`](https://huggingface.co/datasets/HuggingAI4Engineering/cadgenbench-data) · [`huggingface/cadgenbench`](https://github.com/huggingface/cadgenbench) | Open (ungated) | **5** | 2D engineering drawing (`input.png`) → 3D `.STEP` |
| **CADTestBench** | [`dimitrismallis/CADTestBench`](https://huggingface.co/datasets/dimitrismallis/CADTestBench) | MIT | **3** | Detailed text → 3D B-rep (with executable Python `CADTests`) |
| **Text2CAD-Bench** | [`AICAD/Text2CAD-Bench`](https://huggingface.co/datasets/AICAD/Text2CAD-Bench) | Open (ungated) | **15** | Text → parametric CAD across L1 / L2 / L3 (5 each) |
| **BenchCAD 2.0 Public** | [`BenchCAD/benchcad-2.0-public`](https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public) | Click-through eval terms *(no redistribution)* | **7** | Uncontaminated drawing-to-CAD (parts & assemblies across tasks 1–4) |
| **Total** | | | **30** | |

---

## 1. CADGenBench (5 Tasks)
- **Selected IDs:** `101`, `112`, `124`, `135`, `148`
- **Local files:** `input/assets/cadgenbench/{101,112,124,135,148}/{input.png,description.yaml}`
- **Why these 5:**
  - `cadgenbench-data` splits into two groups: `101–149` (Drawing-to-CAD generation from `input.png`) and `201–250` (editing an existing `input.step`). Because Open Maker does not yet support importing/editing existing `.STEP` files, we selected exclusively from the `101–149` generation set so both tools are tested fairly on supported capabilities.
  - IDs `101`, `112`, `124`, `135`, and `148` are evenly spaced across the 49 generation fixtures and span a range of drawing visual density (`491 KB` to `1.18 MB` PNGs).
  - **Bonus:** `.STEP` outputs from both tools can be scored directly with Hugging Face's official `cadgenbench` B-rep evaluator (shape, interface, and topology match).

---

## 2. CADTestBench (3 Tasks)
- **Selected IDs (from `samples/detailed`):** `00520638`, `00009529`, `00037135`
- **Local file:** `input/cadtestbench_3.json`
- **Why these 3:**
  - Many early entries in `CADTestBench` are single primitives (e.g., one cylinder or one box) that don't expose token, latency, or 1-shot accuracy differences between frontier models.
  - We scanned the first 80 rows of the `detailed` partition and picked the **3 longest, richest multi-feature prompts** (`803–1,131` characters: a multi-feature complex base part, an abstract multi-operation solid, and an `h`-profile bench).
  - **Fairness normalization:** Original `CADTestBench` prompts begin with `"Write Python code using CADQuery to create..."`. In `input/prompts.md`, we strip the library-specific prefix to `"Create..."` so neither Claude 3D Builds nor Open Maker (which uses `build123d`) is unfairly biased toward CadQuery syntax. The untouched original prompts are preserved in `input/cadtestbench_3.json`.

---

## 3. Text2CAD-Bench (15 Tasks)
- **Selected IDs (from `release.csv`):**
  - **L1 (5 tasks):** `L1_26`, `L1_27`, `L1_43`, `L1_19`, `L1_52`
  - **L2 (5 tasks):** `L2_5`, `L2_32`, `L2_45`, `L2_37`, `L2_35`
  - **L3 (5 tasks):** `L3_9`, `L3_15`, `L3_2`, `L3_1`, `L3_24`
- **Local file:** `input/text2cad_bench_15.json`
- **Why this split (`5 L1 / 5 L2 / 5 L3`):**
  - The public `AICAD/Text2CAD-Bench` `release.csv` contains **151 tasks across 3 levels** (`L1`: 60, `L2`: 61, `L3`: 30; L4 is not in the public CSV).
  - Clean 5-per-level symmetry gives balanced coverage across complexity tiers while leaving room in the 30-task budget for 7 uncontaminated BenchCAD 2.0 cases.
  - Within each level, prompts were sampled at evenly spaced length quantiles (`427` to `1,904` characters) without cherry-picking.
  - **Which prompt column to use:** Use `geo_prompt_en` (natural geometric description, matching real end-user behavior). `pro_prompt_en` (step-by-step CAD sequence) is kept in `text2cad_bench_15.json` for optional follow-up testing.

---

## 4. BenchCAD 2.0 Public (7 Tasks)
- **Selected Case IDs:** `task1/cases/case001`, `task1/cases/case002`, `task2/cases/case001`, `task2/cases/case002`, `task3/cases/case001`, `task3/cases/case002`, `task4/cases/case001`
- **Local folder (gitignored):** `input/assets/benchcad2/`
- **Why these 7 & compliance note:**
  - `BenchCAD/benchcad-2.0-public` is newer, canary-protected, and gated against training contamination—making it the least biased signal against frontier models. Weighting 7 cases across `task1`–`task4` tests diverse drawing-to-CAD and assembly workflows.
  - **Important license rule:** BenchCAD 2.0's click-through evaluation terms explicitly prohibit re-uploading or mirroring its cases/drawings in public repositories (publishing aggregate scores and results is explicitly allowed). Therefore, `input/assets/benchcad2/` is **gitignored**.
  - **How any tester downloads them locally (takes ~30 seconds):**
    1. Visit https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public and accept the two evaluation checkboxes (instant access, no manual review).
    2. Download the 7 listed cases (`task1/cases/case001–002`, `task2/cases/case001–002`, `task3/cases/case001–002`, `task4/cases/case001`) into `01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/`.

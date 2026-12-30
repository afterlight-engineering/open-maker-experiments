# Experiment 03: Open Maker Platform Versions × LLM Family Benchmark

## 1. Objective
Measure how **Open Maker platform upgrades** (kernel, parametric core, and verified local edits) and **underlying LLM families** (Claude, GPT, and Azure-hosted open-weight models) impact:
- **Track A — 1-Shot CAD Generation:** 1-shot pass rate, geometric accuracy (`CADGenBench`, `CADTestBench`, `BenchCAD 2.0`), B-rep / STEP integrity, latency (`ttfr_sec`), and exact token/dollar cost.
- **Track B — Verified Local Edits & Parametric Locks:** Constraint-preserving edits on saved designs (protected-dimension preservation, invalid-edit rejection, and post-edit B-rep integrity), specifically exercising **PR #121** (`feature/parametric-core`) and **PR #114** (`verified-local-edits`).

---

## 2. Platform Version Groups (Control & Treatment Matrix)

| Group ID | Build Name | Repo Ref / Stack | What It Tests | Status in Exp 03 |
| :--- | :--- | :--- | :--- | :--- |
| **`G0`** | **Baseline (`v0.2.0+4`)** | `main@820d374` (4 commits after the `v0.2.0` tag) | Historical Exp 01 baseline (`claude-opus-5-6` 30/30 already logged in `01-claude-3d-builds-vs-open-maker/results/scorecard.csv`). | Reference baseline |
| **`G1`** | **Current Main (`v0.3.0`)** | `main` (`e05ffdb`) | Latest `main`: web size lookup (`#46`), universal size slider (`#56`), local Orca/Bambu slicing (`#109`/`#110`), AR view (`#33`), hosted sign-in (`#116`). | **Active (Track A + B)** |
| **`G2`** | **Parametric Core (`+PR #121`)** | `bench/exp03-g2` = `main` + PR `#121` (`feature/parametric-core`) | Upgrades CAD kernel to **`build123d 0.15.0` + `nanocct 8.0.2.2`**, lifts 12-part named-assembly cap, adds linked parameter relationships & size locks, NIST STEP integrity checks, and `docs/component-recipes.md`. | **Active (Track A + B)** |
| **`G3`** | **Full Stack (`+PR #121 + PR #114`)** | `bench/exp03-g3` = `bench/exp03-g2` + PR `#114` (`verified-local-edits`) | Full parametric core (`#121`) + deterministic local verified-edit planner, geometry verification, and read-only Design Intelligence (`#114`). #114 is switched on with `OPEN_MAKER_VERIFIED_EDITS=1`; its edits are sent as `/verify <prompt>` and use no model, so Track B on `G3` measures the planner, not the LLM. | **Active (Track A + B)** |

### Building `G2` and `G3` (Ritvik, once, before anyone runs them)
PR `#121` doesn't merge cleanly onto `main@e05ffdb` (conflicts in `open_maker/server.py`, `open_maker/page/index.html`, the built `Scene-*.js` files and `CHANGELOG.md`), and PR `#114` conflicts with PR `#121` in about ten files (`designs.py`, `engine/*`, `box/run_design.py`, …). So nobody merges them on their own machine. The conflicts are resolved once, on two branches of `afterlight-engineering/open-maker`:
- [`bench/exp03-g2`](https://github.com/afterlight-engineering/open-maker/tree/bench/exp03-g2) (`e7f115a`): `main@e05ffdb` + PR `#121` (`f636037`). Its merge commit says how each conflict was resolved; the page was rebuilt from the merged `web/`.
- [`bench/exp03-g3`](https://github.com/afterlight-engineering/open-maker/tree/bench/exp03-g3) (`67be8a3`): `bench/exp03-g2` + PR `#114`, rebased by its author (#114 carried its own earlier copy of #121's core, so merging it whole gave 133 conflicts). It includes three small Windows fixes on top; all of Open Maker's CI passes on it.

Their commits are in the *Pinned builds* table of [handoff-claude.md](handoff-claude.md#pinned-builds), and every tester and model runs exactly those commits. Everything else that has to be the same for every tester is in its [*Fixed for every tester*](handoff-claude.md#fixed-for-every-tester) table.

### Track B base designs (Ritvik, once)
On `G1` with `claude-opus-5-6`, send the `ve-01` and `ve-02` base design prompts, each as a fresh design, then commit each design's folder, unchanged and under its own name, as `input/track-b-bases/ve-01/<design_id>/` and `input/track-b-bases/ve-02/<design_id>/`. Every tester edits copies of these, never new ones.

---

## 3. Model Matrix & Ownership Breakdown

| Model Family | Model ID | Thinking / Effort | Provider Path in Open Maker | Platform Groups | Vision? | Owner |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **Claude** | `claude-opus-5-6` | `medium` | Built-in `api-key` (Anthropic SDK) | `G0` (done), **`G1`, `G2`, `G3`** | Yes | Faisal (see [handoff-claude.md](handoff-claude.md)) |
| **Claude** | `claude-sonnet-5-6` | `medium` | Built-in `api-key` (Anthropic SDK) | **`G1`, `G2`, `G3`** | Yes | Faisal (see [handoff-claude.md](handoff-claude.md)) |
| **GPT** | `gpt-5.4` *(or latest flagship GPT)* | `medium` | `codex` CLI / `opencode` (Azure AI Foundry API key) | `G1`, `G2`, `G3` | Yes | Ritvik |
| **GPT** | `gpt-5-mini` *(or `o4-mini`)* | `medium` | `codex` CLI / `opencode` (Azure AI Foundry API key) | `G1`, `G2` | Yes | Ritvik |
| **Open-Weight (Azure)** | `DeepSeek-V4` *(or `DeepSeek-R1` / `V3.2`)* | default | `opencode` (Azure AI Foundry Serverless) | `G1`, `G2` | Check region* | Ritvik |
| **Open-Weight (Azure)** | `Qwen3.8` / `Qwen-VL` *(latest multimodal)* | default | `opencode` (Azure AI Foundry Serverless) | `G1`, `G2` | Yes | Ritvik |
| **Open-Weight (Azure)** | `Kimi-K2` / `Kimi-K3-Pro` | default | `opencode` (Azure AI Foundry Serverless) | `G1`, `G2` | Check region* | Ritvik |
| **Open-Weight (Azure)** | `GLM-5.3` *(or `Llama-4-Maverick`)* | default | `opencode` (Azure AI Foundry Serverless) | `G1`, `G2` | Check region* | Ritvik |

*\*Note on Open Maker provider plumbing (`open_maker/ai/api_key.py` & `known.py`): Open Maker's built-in `api-key` mode only speaks the Anthropic SDK. Both GPT and open-weight models run via your single **Azure AI Foundry** key through Open Maker's native `codex` (Azure OpenAI provider) or `opencode` ACP bridges. Any text-only open-weight model should run text suites (`CADTestBench` + `Text2CAD-Bench`) and be marked `vision=no` in `notes`.*

---

## 4. Benchmark Tasks

All prompts and asset paths live in [input/prompts.md](input/prompts.md). Track A reuses the exact verbatim prompts and shared assets from Experiment 01 (`../01-claude-3d-builds-vs-open-maker/input/`) so scores are directly comparable to `G0` (`v0.2.0`) and Claude 3D Builds.

### Track A — 1-Shot Core Slice (10 Tasks per Platform × Model)
| Suite | Count | Task IDs | What It Stresses |
| :--- | :---: | :--- | :--- |
| **CADGenBench** | 2 | `cgb-101`, `cgb-124` | 2D engineering drawing → exact 3D `.STEP` (HF `cad_score`) |
| **CADTestBench** | 2 | `ctb-00520638`, `ctb-00009529` | Multi-feature detailed text prompts with executable Python B-rep unit tests (`30` tests total) |
| **Text2CAD-Bench** | 3 | `t2c-L1_26`, `t2c-L2_45`, `t2c-L3_24` | Complexity scaling across L1 (simple), L2 (sinusoidal bellows), L3 (helical pulley + twisted spokes) |
| **BenchCAD 2.0** | 3 | `bc2-t1-001`, `bc2-t2-001`, `bc2-t2-002` | Dimensioned drawings + multi-STEP assemblies (`bc2-t2-001` has 21 parts / 26 instances — directly stresses PR #121's >12-part assembly upgrade) |

### Track B — Verified Local Edits & Parametric Locks (5 Tasks on `G1`, `G2`, `G3`)
Tests post-creation editing on saved parametric designs:
- `ve-01`: Enclosure width resize with protected mount spacing & lid gap
- `ve-02`: Plate hole edge-margin preservation (`>= 2 mm` as plate narrows)
- `ve-03`: Locked dimension rejection (attempting to violate a locked size must fail safely and preserve last valid geometry)
- `ve-04`: Unit conversion & relative edit (inches / mixed fractions / percentage change)
- `ve-05`: Read-only Design Review & STEP readback integrity after verified save

---

## 5. Ground Rules & KPIs
- **Exact verbatim prompts** from [input/prompts.md](input/prompts.md). Do not embellish or coach.
- **Fresh design per task** so prior context never leaks.
- **Track A is strictly 1-shot (zero follow-ups).** Score the first rendered solid as-is.
- **No manual CAD repairs** before grading.
- **BenchCAD 2.0 compliance:** Never commit BenchCAD 2.0 input files (`input/assets/benchcad2/` is gitignored).
- **Logging:**
  - Track A rows → [results/scorecard.csv](results/scorecard.csv)
  - Track B rows → [results/verified-edits.csv](results/verified-edits.csv)
  - Local raw exports (gitignored) → `results/runs/<platform_group>/<model>/<task_id>/` (`model.step`, `model.3mf`, `design.py`, `events.jsonl`).
- **Tokens:** Open Maker doesn't report them. Claude runs measure them with [scripts/token_meter.py](scripts/token_meter.py), which sits between Open Maker and the Anthropic API (`ANTHROPIC_BASE_URL`). GPT and open-weight runs need their provider's per-request usage instead.

# Experiment 03: Open Maker Platform Versions × LLM Family Benchmark

## 1. What We're Testing (2 Hypotheses)
This experiment tests two clear hypotheses in plain terms:

- **Hypothesis 1 (Platform Upgrades):** Upgrading Open Maker's CAD engine and parametric core (**PR `#121`**, `build123d 0.15.0`, named assemblies >12 parts, size locks) improves 1-shot CAD accuracy and export reliability over `v0.3.0`, and adding deterministic verified local edits (**PR `#114`**) makes post-creation resizing dramatically safer than raw LLM chat edits.
- **Hypothesis 2 (Model Families):** Across **Claude** (`Opus 5.6`, `Sonnet 5.6`), **OpenAI GPT** (`GPT-6.3 Astra`, `GPT-6.2 Sol`), and **Open-Weight** (`Kimi K3.1 Pro`, `DeepSeek V4 Pro`), frontier open-weight models can close the gap with — or beat — proprietary flagships on real 3D CAD accuracy, speed, or cost-per-clean-B-rep.

### How We Test It (2 Tracks)
- **Track A — Build from Scratch in 1 Shot (10 tasks on `G1` & `G2`):** Give Open Maker 10 real CAD problems from 4 public benchmarks (2 mechanical drawings, 2 unit-tested text specs, 3 easy-to-hard geometry prompts, and 3 dimensioned drawings/multi-part assemblies). Send each prompt **once** with zero follow-ups or manual fixes, then score geometric accuracy against public ground truth, latency (`ttfr_sec`), B-rep integrity, and exact token cost.
- **Track B — Edit a Saved Design Without Breaking It (5 tasks on `G1`, `G2`, & `G3`):** Start from 2 saved parametric parts (an electronics enclosure and a mounting plate) and run constraint-preserving follow-up edits (e.g., *"widen the enclosure to 72 mm without moving the screw mounts, port, or lid gap"* and *"try to shrink past a locked dimension — it must refuse safely"*). Because PR `#114` only activates on edits to saved designs, **`G3` is tested on Track B only** (running Track A on `G3` would duplicate `G2`).

---

## 2. Platform Version Groups (Control & Treatment Matrix)

| Group ID | Build Name | Repo Ref / Stack | What It Tests | Scope in Exp 03 |
| :--- | :--- | :--- | :--- | :--- |
| **`G0`** | **Baseline (`v0.2.0+4`)** | `main@820d374` (4 commits after the `v0.2.0` tag) | Historical Exp 01 baseline (`claude-opus-5-6` 30/30 already logged in `01-claude-3d-builds-vs-open-maker/results/scorecard.csv`). | Reference baseline |
| **`G1`** | **Current Main (`v0.3.0`)** | `main` (`e05ffdb`) | Today's Open Maker (`build123d 0.11.1`): web size lookup (`#46`, switched off here), universal size slider (`#56`), local Orca/Bambu slicing (`#109`/`#110`), AR view (`#33`). | **Track A + Track B** |
| **`G2`** | **Parametric Core (`+PR #121`)** | `bench/exp03-g2` = `main` + PR `#121` (`feature/parametric-core`) | Upgrades CAD kernel to **`build123d 0.15.0` + `nanocct 8.0.2.2`**, lifts 12-part named-assembly cap, adds linked parameter relationships & size locks, NIST STEP integrity checks, and `docs/component-recipes.md`. | **Track A + Track B** |
| **`G3`** | **Full Stack (`+PR #121 + PR #114`)** | `bench/exp03-g3` = `bench/exp03-g2` + PR `#114` (`verified-local-edits`) | Full parametric core (`#121`) + deterministic local verified-edit planner, geometry verification, and read-only Design Intelligence (`#114`). Switched on with `OPEN_MAKER_VERIFIED_EDITS=1`; edits use `/verify <prompt>` with zero LLM calls, so Track B on `G3` measures the planner itself. | **Track B only** |

### Building `G2` and `G3` (Ritvik, once, before anyone runs them)
PR `#121` doesn't merge cleanly onto `main@e05ffdb` (conflicts in `open_maker/server.py`, `open_maker/page/index.html`, the built `Scene-*.js` files and `CHANGELOG.md`), and PR `#114` conflicts with PR `#121` in about ten files (`designs.py`, `engine/*`, `box/run_design.py`, …). So nobody merges them on their own machine. The conflicts are resolved once, on two branches of `afterlight-engineering/open-maker`:
- [`bench/exp03-g2`](https://github.com/afterlight-engineering/open-maker/tree/bench/exp03-g2) (`e7f115a`): `main@e05ffdb` + PR `#121` (`f636037`). Its merge commit says how each conflict was resolved; the page was rebuilt from the merged `web/`.
- [`bench/exp03-g3`](https://github.com/afterlight-engineering/open-maker/tree/bench/exp03-g3) (`67be8a3`): `bench/exp03-g2` + PR `#114`, rebased by its author (#114 carried its own earlier copy of #121's core, so merging it whole gave 133 conflicts). It includes three small Windows fixes on top; all of Open Maker's CI passes on it.

Their commits are in the *Pinned builds* table of [handoff-claude.md](handoff-claude.md#pinned-builds), and every tester and model runs exactly those commits. Everything else that has to be the same for every tester is in its [*Fixed for every tester*](handoff-claude.md#fixed-for-every-tester) table.

### Track B base designs (committed, zero LLM bias)
`ve-01` (`track-b-base-enclosure-a1150f`, `60×90×30 mm`) and `ve-02` (`track-b-base-mounting-plate-b1892d`, `80×40×5 mm`) are hand-authored, deterministic `build123d` fixtures saved natively through `G1@e05ffdb` and committed under `input/track-b-bases/ve-01/` and `input/track-b-bases/ve-02/`. Every tester and model edits copies of these exact bases, eliminating author-model bias.

---

## 3. Model Matrix & Ownership Breakdown

| Model Family | Model ID | Thinking / Effort | Provider Path in Open Maker | Platform Groups | Vision? | Owner |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **Claude** | `claude-opus-5-6` | `medium` | Built-in `api-key` (Anthropic SDK) | Track A: `G0` (done), **`G1`, `G2`** · Track B: **`G1`, `G2`, `G3`** | Yes | Faisal (see [handoff-claude.md](handoff-claude.md)) |
| **Claude** | `claude-sonnet-5-6` | `medium` | Built-in `api-key` (Anthropic SDK) | Track A: **`G1`, `G2`** | Yes | Faisal (see [handoff-claude.md](handoff-claude.md)) |
| **GPT (Azure)** | `gpt-6.3-astra` (`2026-12-11`) | `medium` | `opencode` (Azure AI Foundry API key) | Track A: **`G1`, `G2`** · Track B: **`G1`, `G2`** | Yes | Ritvik |
| **GPT (Azure)** | `gpt-6.2-sol` (`2026-11-17`) | `medium` | `opencode` (Azure AI Foundry API key) | Track A: **`G1`, `G2`** | Yes | Ritvik |
| **Open-Weight (Azure)** | `Kimi-K3.1-Pro` (`2026-11-04`) | default | `opencode` (Azure AI Foundry Serverless) | Track A: **`G1`, `G2`** | Yes | Ritvik |
| **Open-Weight (Azure)** | `qwen4-max` (`FW-Qwen4-Max`) | default | `opencode` (Azure AI Foundry Serverless) | Track A: **`G1`, `G2`** | Yes | Ritvik |
| **Open-Weight (Azure)** | `DeepSeek-V4-Pro` (`2026-04-23`) | default | `opencode` (Azure AI Foundry Serverless) | Track A (5 text tasks): **`G1`, `G2`** | No (text-only)* | Ritvik |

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

---

## 6. Screening Scope & Planned Next Steps
Experiment 03 intentionally uses a **10-task stratified screening slice** (Track A) plus **5 verified-edit tasks** (Track B) so 6 models across multiple Open Maker builds can be evaluated reproducibly at reasonable API cost and wall-clock time. Planned follow-on expansions build directly on these results:

1. **Full 30-task confirmation on finalists:** Promote the top-performing models from this screening sweep to the full 30-task Experiment 01 suite for higher statistical power on close accuracy margins.
2. **Repeatability & `pass@3` reliability:** Add a 3× fresh-run sub-test on representative anchor tasks (`pass@1` alongside `pass@3` and geometric drift) for top candidates, matching Experiment 01's Repeatability Sub-Test.
3. **Everyday maker & mechanism prompts:** Expand beyond mechanical-engineering benchmarks to cover underspecified consumer maker prompts (enclosures, mounts, organizers) and clearance-sensitive mechanisms (print-in-place hinges, threads, snap-fits).
4. **End-to-end printability & slicing:** Pair B-rep/STEP software checks with Open Maker's overhang/print-readiness diagnostics and physical 3D-printing verification in Experiment 02.

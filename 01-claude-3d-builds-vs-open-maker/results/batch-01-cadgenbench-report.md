# Batch 1 Detailed Report: `CADGenBench` (5 Engineering Drawings)

**Date Run:** 2026-12-26 (UTC `23:24:44Z` – `00:10:49Z`)  
**Dataset:** [`HuggingAI4Engineering/cadgenbench-data`](https://huggingface.co/datasets/HuggingAI4Engineering/cadgenbench-data) — 5 drawing-to-CAD generation fixtures (`101`, `112`, `124`, `135`, `148`)  
**Protocol:** Pure 1-shot, fresh session per task, exact verbatim prompt (`"Reproduce the geometry as accurately as possible from the drawing."`) + `input.png`, zero human follow-ups or manual CAD repairs.  
**Note on Baseline:** Standalone smoke test (`ctb-00520638`) is excluded from this batch. Claude 3D Builds ran on a fresh **Claude Pro** account starting at **0%** session and weekly usage (`Current session: 52 min of 5 hr`, resetting at `10:20 PM CT`, started `~5:20 PM CT` right before `cgb-101` at `5:24 PM CT`).

---

## 1. Environment & Pinned Versions

| Field | Open Maker | Claude 3D Builds |
| :--- | :--- | :--- |
| **App / Plan** | `https://open-maker.app/build` (hosted web app, Beta) | `https://claude.ai/new` (**Claude Pro** plan) |
| **Model & Thinking** | `Claude Opus 5.6` · `Thinking, medium` | `Opus 5.6 Medium` · `Auto` |
| **Export Format** | Server-side OpenCASCADE 7.9 STEP AP214 | Client-side WASM STEP blob export |
| **B-Rep Inspector** | `cadquery==2.8.0` / `cadquery-ocp==7.9.3.1.1` (`BRepCheck_Analyzer`) | Same |

---

## 2. Executive Summary (Batch 1 Headlines)

| Aggregate Metric | **Open Maker** | **Claude 3D Builds** | Delta / Winner |
| :--- | :---: | :---: | :--- |
| **1-Shot Valid B-Rep Rate** | **5 / 5 (100%)** | **5 / 5 (100%)** | Tie (all 10 pass `BRepCheck_Analyzer.IsValid()`) |
| **Total Wall-Clock Time (5 tasks)** | **1,183s (`19m 43s`)** | **2,169s (`36m 09s`)** | **Open Maker saved `16m 26s`** |
| **Average Latency (`ttfr_sec`)** | **236.6s (`3m 57s`)** | **433.8s (`7m 14s`)** | **Open Maker 1.83× faster (won 5/5)** |
| **Median Latency (`ttfr_sec`)** | **243s** | **364s** | **Open Maker 1.50× faster** |
| **Fastest / Slowest Task** | `99s` (`cgb-135`) / `305s` (`cgb-124`) | `258s` (`cgb-135`) / `662s` (`cgb-124`) | Open Maker `2.01×–2.61×` faster on the 3 slowest/fastest tasks |
| **Total Cost / Usage Burned** | **303 credits** (`60.6 cr/task` avg; range `26–85 cr`) | **52% of 5-hr Claude Pro session** (~10.4%/task) + **9% of weekly Pro limit** | Claude Pro hits 5-hr wall at ~9 drawings; Open Maker credit-to-USD/token ratio TBD from hosted backend |
| **Avg B-Rep Face Count** | **188.2 faces** | **241.6 faces** | Open Maker produced simpler B-rep topology on 4/5 tasks (`-22.1%` fewer faces) |
| **Ground-Truth CAD Score (5-sample mean)** | **0.8503 (`85.0%`)** | **0.8696 (`87.0%`)** | **Virtual parity (`-1.9%` gap); Open Maker won 2/5 (`124`, `135`), Claude won 3/5 (`101`, `112`, `148`)** |

---

## 3. Timing & Cost Telemetry (Exact UTC Timestamps)

| Task | Tool | Start (UTC) | Finish (UTC) | `ttfr_sec` | Speedup | Internal Ver | Cost / Usage | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`cgb-101`** | Open Maker | `23:24:44Z` | `23:28:47Z` | **243s** | **1.17×** | v2* | `59 credits` | Auto-fixed hidden void under pad; hit single-message turn limit right after saving v2 |
| **`cgb-101`** | Claude 3D | `~23:24:45Z` | `~23:29:30Z` | `285s` | — | v1 | *(included in 52%)* | Artifact: *Gearbox cover* (`gearbox-cover.step`) |
| **`cgb-112`** | Open Maker | `23:31:09Z` | `23:35:07Z` | **238s** | **1.53×** | v2 | `61 credits` | *Tapered H-frame link with spigot* |
| **`cgb-112`** | Claude 3D | `~23:31:10Z` | `23:37:14Z` | `364s` | — | v3 | *(included in 52%)* | Artifact: *Link bracket from drawing* (`link-bracket.step`) |
| **`cgb-124`** | Open Maker | `23:39:28Z` | `23:44:33Z` | **305s** | **2.17×** | v2 | `85 credits` | *Mecado lightweight lever arm* |
| **`cgb-124`** | Claude 3D | `~23:39:29Z` | `23:50:31Z` | `662s` | — | v2 | *(included in 52%)* | Artifact: *Pocketed link arm* (`pocketed-link-arm.step`) |
| **`cgb-135`** | Open Maker | `23:52:26Z` | `23:54:05Z` | **99s** | **2.61×** | v1 | `26 credits` | *Channel frame with slotted ears* |
| **`cgb-135`** | Claude 3D | `~23:52:27Z` | `23:56:45Z` | `258s` | — | v1 | *(included in 52%)* | Artifact rendered at `220s`, response finished `258s` (`slotted-channel-frame-bracket.step`) |
| **`cgb-148`** | Open Maker | `23:59:50Z` | `00:04:48Z` | **298s** | **2.01×** | v1 | `72 credits` | *Ribbed gearbox housing with flange* |
| **`cgb-148`** | Claude 3D | `~23:59:51Z` | `00:09:51Z` | `600s` | — | v3 | *(included in 52%)* | Artifact: *Ribbed housing* (`ribbed-housing.step`) |

**Usage Proof:** [`results/claude-pro-usage-after-cgb5.jpg`](claude-pro-usage-after-cgb5.jpg) — captures Claude Pro at **52%** of the 5-hour session limit and **9%** of the weekly limit immediately after `cgb-148`.

---

## 4. Full B-Rep Geometry & Topology Telemetry (All 10 `.STEP` Files)

Measured automatically via `cadquery==2.8.0` / `OCP` (`BRepCheck_Analyzer`) directly on the raw exported `.STEP` files:

| Task | Tool | STEP Size | `BRepCheck` Valid | Solids / Shells | Faces | Edges | Vertices | Sorted BBox (mm) | Surface Area (mm²) | Volume (mm³) | Vol Δ vs Pair |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| **`cgb-101`** | Open Maker | `846.3 KB` | `True` | `1 / 1` | `140` | `317` | `190` | `45.000 × 148.000 × 200.000` | `92,741.89` | `332,024.43` | `0.05%` |
| **`cgb-101`** | Claude 3D | `292.5 KB` | `True` | `1 / 1` | `148` | `375` | `240` | `45.000 × 148.000 × 200.000` | `92,661.66` | `332,191.79` | |
| **`cgb-112`** | Open Maker | `1,370.3 KB` | `True` | `1 / 1` | `227` | `563` | `342` | `10.000 × 38.263 × 56.064` | `4,936.56` | `6,121.63` | `1.26%` |
| **`cgb-112`** | Claude 3D | `825.3 KB` | `True` | `1 / 1` | `302` | `733` | `437` | `10.000 × 39.498 × 55.000` | `4,897.18` | `6,045.38` | |
| **`cgb-124`** | Open Maker | `790.9 KB` | `True` | `1 / 1` | `160` | `405` | `248` | `40.000 × 74.400 × 198.800` | `41,706.76` | `148,175.72` | `0.75%` |
| **`cgb-124`** | Claude 3D | `831.9 KB` | `True` | `1 / 1` | `293` | `691` | `403` | `40.000 × 74.400 × 198.800` | `41,334.74` | `149,296.08` | |
| **`cgb-135`** | Open Maker | `412.5 KB` | `True` | `1 / 1` | `102` | `248` | `148` | `40.000 × 114.000 × 254.000` | `33,567.22` | `30,421.56` | **`0.0001%`** |
| **`cgb-135`** | Claude 3D | `123.4 KB` | `True` | `1 / 1` | `102` | `248` | `148` | `40.000 × 114.000 × 254.000` | `33,567.22` | `30,421.53` | |
| **`cgb-148`** | Open Maker | `2,631.7 KB` | `True` | `1 / 1` | `312` | `895` | `594` | `100.000 × 202.200 × 218.000` | `243,795.25` | `991,184.55` | `3.07%` |
| **`cgb-148`** | Claude 3D | `984.8 KB` | `True` | `1 / 1` | `363` | `926` | `575` | `100.000 × 202.200 × 218.000` | `241,487.59` | `1,022,594.55` | |

### Key Geometric Observations
- **Exact convergence on `cgb-135`:** Both tools generated literally identical topology (`102` faces, `248` edges, `148` vertices), identical surface area (`33,567.22 mm²`), and volume matching to `0.03 mm³` (`0.0001%`) — yet Open Maker finished in **`99s`** (`26 credits`) vs. Claude 3D Builds in **`258s`** (`2.61×` slower).
- **Identical outer envelopes on 4/5 fixtures:** `cgb-101`, `cgb-124`, `cgb-135`, and `cgb-148` matched to `0.000 mm` on all 3 sorted bounding-box axes. Only `cgb-112` showed a slight bounding-box difference (`38.26 × 56.06 mm` vs. `39.50 × 55.00 mm`, likely fillet/taper angle interpretation — official HF Space scoring will settle ground truth).
- **Cleaner B-rep topology in Open Maker:** Open Maker emitted fewer faces and edges on 4/5 fixtures (e.g., `160` vs. `293` faces on `cgb-124`; `227` vs. `302` faces on `cgb-112`), though Open Maker's STEP AP214 files are slightly larger in bytes (OpenCASCADE AP214 verbose entities vs. Claude's WASM serializer).

---

## 5. Official Hugging Face Ground-Truth Scores (`CADGenBench` Space)

Both submissions were evaluated server-side against Hugging Face's private `cadgenbench-data-gt` ground truth. Official downloadable JSON & HTML reports are saved in `results/submissions/`:
- [`afterlight-engineering_open-maker-hosted-claude-opus-5-6-medium_20261227-002744.html`](submissions/afterlight-engineering_open-maker-hosted-claude-opus-5-6-medium_20261227-002744.html) (`.json`)
- [`afterlight-engineering_claude-3d-builds-opus-5-6-medium-5-sampl_20261227-003212.html`](submissions/afterlight-engineering_claude-3d-builds-opus-5-6-medium-5-sampl_20261227-003212.html) (`.json`)

| Sample | Tool | Status | **CAD Score** | Shape Sim | Vol IoU | Surface F1 | Interface | Topology | Alignment RMSE (mm) | Winner |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`101`** | Open Maker | `valid` | `0.7690` | `0.8092` | `0.8305` | `0.7879` | `0.6132` | `1.0000` | `1.8969` | Claude (`+0.1211`) *(OM hit turn cap at v2)* |
| **`101`** | Claude 3D | `valid` | **`0.8901`** | `0.9523` | `0.9202` | `0.9843` | `0.7729` | `1.0000` | `1.7242` | |
| **`112`** | Open Maker | `valid` | `0.9596` | `0.9517` | `0.9732` | `0.9301` | `0.9474` | `1.0000` | `0.4009` | Claude (`+0.0217`, virtual tie) |
| **`112`** | Claude 3D | `valid` | **`0.9813`** | `0.9913` | `0.9835` | `0.9991` | `0.9620` | `1.0000` | `0.3954` | |
| **`124`** | Open Maker | `valid` | **`0.9533`** | `0.9142` | `0.9755` | `0.8530` | `0.9691` | `1.0000` | `1.1782` | **Open Maker (`+0.0549`; perfect `1.0` topo)** |
| **`124`** | Claude 3D | `valid` | `0.8984` | `0.9600` | `0.9512` | `0.9688` | `0.9389` | `0.6944` | `1.1769` | |
| **`135`** | Open Maker | `valid` | **`0.8337`** | `0.8288` | `0.7051` | `0.9525` | `0.7555` | `1.0000` | `1.0845` | **Open Maker (`+0.1295` & `2.61×` faster)** |
| **`135`** | Claude 3D | `valid` | `0.7042` | `0.7707` | `0.6088` | `0.9326` | `0.4897` | `1.0000` | `1.1251` | |
| **`148`** | Open Maker | `valid` | `0.7360` | `0.8465` | `0.9076` | `0.7854` | `0.8077` | `0.3718` | `2.8386` | Claude (`+0.1379`; Claude iterated to v3 vs OM v1) |
| **`148`** | Claude 3D | `valid` | **`0.8739`** | `0.9600` | `0.9819` | `0.9381` | `0.9378` | `0.5739` | `2.6734` | |
| **Mean (5)** | **Open Maker** | **5/5** | **`0.8503`** | **`0.8701`** | **`0.8784`** | **`0.8618`** | **`0.8186`** | **`0.8744`** | **`1.4798`** | **97.8% of Claude's accuracy at 1.83× speed** |
| **Mean (5)** | **Claude 3D** | **5/5** | **`0.8696`** | **`0.9268`** | **`0.8891`** | **`0.9646`** | **`0.8203`** | **`0.8537`** | **`1.4190`** | |

### Actionable Engineering Root-Cause Analysis (Traced to `open-maker` `edc19ec`)
- **Open Maker beat Claude on Topology (`0.874` vs `0.854`) and tied on Interface Match (`0.819` vs `0.820`)** — on `cgb-124`, Open Maker matched exact GT Betti numbers `(1, 5, 0)` vs. Claude's `(1, 4, 0)` (`0.694`).
- **Why Open Maker was 1.83× faster—and why it trailed by `0.019` overall (`0.850` vs `0.870`):**
  1. **System prompt pushes early stopping (`open_maker/ai/instructions.md` L8–11):** Explicitly instructs *"After `draw`, use `look` once... One or two are usually enough... When the check finds something, mend it once and stop there."* Tuned for fast consumer 3D printing, with no blueprint-specific accuracy loop. On `cgb-148`, Open Maker stopped at **v1** once printability `check` passed (`298s`, Betti `(1, 40, 0)` vs GT `(1, 24, 0)`), while Claude kept iterating to **v3** (`600s`, Betti `(1, 32, 0)`).
  2. **Hard turn/step caps (`open_maker/turn.py` `MAX_DRAWINGS=6`, `MAX_FAILURES=3`; `open_maker/ai/api_key.py` `MAX_STEPS=24`):** Hosted `open-maker.app` appears to enforce a tighter single-message turn cap—cutting `cgb-101` off right after v2 (`243s`, `0.769` vs Claude `0.890`) while still fixing issues.
  3. **Fixed 4-side `_look` contact sheet (`open_maker/turn.py` L356–361):** `_look` takes no parameters and only renders 4 exterior sides—no orthographic Front/Top/Right mode and no cross-section view to visually diff internal cavities/ribs against 2D engineering blueprints.
- **Recommended Product Fixes (High ROI):**
  1. Add a conditional prompt rule when `turn.along` has a reference image/PDF: verify orthographic views, hole counts, and labeled dimensions against `look` (up to 3–4 versions), rather than stopping as soon as printability `check` passes.
  2. Add optional `orthographic` / `section` view modes to `_look` so the model can visually diff directly against technical blueprints.
  3. Align hosted `open-maker.app` per-message step limits with local `MAX_STEPS = 24` so complex blueprints aren't truncated mid-fix (as seen on `cgb-101`).
  4. Distinguish *printability pass* (`check`) from *drawing-spec fidelity* in `instructions.md`.

### Public HF Space Report Links
- **Open Maker:** https://huggingai4engineering-cadgenbench.hf.space/reports/afterlight-engineering_open-maker-hosted-claude-opus-5-6-medium_20261227-002744.html
- **Claude 3D Builds:** https://huggingai4engineering-cadgenbench.hf.space/reports/afterlight-engineering_claude-3d-builds-opus-5-6-medium-5-sampl_20261227-003212.html

---

## 6. Artifacts & Submission Packages

### Saved Run Artifacts
Each task folder under `results/runs/<task-id>/{open-maker,claude}/` contains `model.step` and `screenshot.png`:
- `results/runs/cgb-101/{open-maker,claude}/`
- `results/runs/cgb-112/{open-maker,claude}/`
- `results/runs/cgb-124/{open-maker,claude}/`
- `results/runs/cgb-135/{open-maker,claude}/`
- `results/runs/cgb-148/{open-maker,claude}/`

### Ready-to-Upload Hugging Face `CADGenBench` Zips
Packaged in `results/submissions/` matching the exact [`HuggingAI4Engineering/CADGenBench`](https://huggingface.co/spaces/HuggingAI4Engineering/CADGenBench) contract (`meta.json` + `<sample_id>/output.step`):
1. **`results/submissions/open-maker-opus56-cgb5.zip`**
2. **`results/submissions/claude-3d-builds-opus56-cgb5.zip`**

**To get official ground-truth CAD Scores (`0.000–1.000`):**
1. Go to https://huggingface.co/spaces/HuggingAI4Engineering/CADGenBench → **Submit** tab → log in with Hugging Face.
2. Upload each zip and download the per-submission HTML/JSON report.
3. Log each sample's official `cad_score` back into `results/scorecard.csv` (`accuracy_score` column).

---

## 7. Caveats & Open Questions to Resolve Later
1. **Credit-to-token / USD mapping:** `afterlight-engineering/open-maker` does not contain credit billing logic; confirm the exact `1 credit = $X` or raw Anthropic API token counts from the `open-maker.app` backend logs to express `303 credits` in raw tokens/dollars.
2. **Same-meter token test (recommended follow-up):** Running these same 5 fixtures via local `npx open-maker` + Claude Code on a fresh Claude Pro session will yield an exact `% of 5-hr Pro session` vs. `52%` comparison on Anthropic's own billing meter.

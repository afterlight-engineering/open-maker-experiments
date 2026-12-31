# print-04 Software Report: MagSafe Phone Stand (before printing)

**Date Run:** 2026-12-27 (UTC `~17:11Z` – `17:45:32Z`)
**Prompt:** [`print-04-magsafe-stand`](../input/prompts.md), written for this test (no public ground truth).
**Protocol:** The same checks as [Experiment 01](../../01-claude-3d-builds-vs-open-maker/objective.md): pure 1-shot, fresh session per tool, verbatim prompt, zero follow-ups (questions left unanswered), no manual CAD repairs. Then sliced, ready for the print test.

---

## 1. Environment & Pinned Versions

| Field | Open Maker | Claude 3D Builds |
| :--- | :--- | :--- |
| **App / Plan** | Open Maker `0.2.0` (local app) with Claude Code `2.1.358` | `https://claude.ai` (3D Builds) |
| **Model & Thinking** | `Claude Opus 5.6` · `medium` | `Opus 5.6` · `medium` |
| **B-Rep Inspector** | `cadquery==2.8.0` / `cadquery-ocp==7.9.3.1.1` (`BRepCheck_Analyzer`), `scripts/grade.py` mesh check | Same |
| **Slicer** | OrcaSlicer `2.4.1` CLI, Bambu Lab A1 0.4 mm, `0.20 mm Standard`, 15% gyroid, Bambu PLA Basic | Same |

---

## 2. Summary

| Metric | **Open Maker** | **Claude 3D Builds** | Delta / Winner |
| :--- | :---: | :---: | :--- |
| **1-Shot Valid B-Rep** | **yes** (2 solids) | **yes** (1 solid) | Tie (both pass `BRepCheck_Analyzer.IsValid()`) |
| **Time to First Model (`ttfr_sec`)** | **145s** | not logged | — |
| **Time to Finished Design** | **226s** (`3m 46s`) | **~710s** (`~11m 50s`) | **Open Maker ~3.1× faster** |
| **Usage Burned** | not logged (Claude Code subscription) | weekly limit at **88%** after the run (before not logged) | — |
| **Asked before assuming** | no; assumed charger 56 × ~5 mm | **yes**: charger size, plug size, photos; built on published sizes meanwhile | **Claude 3D Builds** |
| **Manifold errors (3MF)** | **0** | **0** | Tie |
| **STEP quality** | `clean-brep` | `clean-brep` | Tie |
| **Code inspectable** | **yes** (`part.py`, build123d) | no (named parameters, no code) | **Open Maker** |
| **Printed parts** | 2, glued | **1** (plus 3 steel bars, rubber sole) | Claude 3D Builds |
| **Supports needed** | none | none | Tie |
| **Print time / filament (standard profile)** | **166 min / 74 g** | 207 min / 87 g | **Open Maker 20% faster, 15% less filament** |
| **Print settings in its 3MF** | none | **4 walls, 40% infill, 0.20 mm** per part | **Claude 3D Builds** |
| **What to buy** | 2 items (glue, charger) | **6 items** with sizes, plus plans and cutting templates | **Claude 3D Builds** |

---

## 3. Timing & Cost Telemetry

| Tool | Start (UTC) | First Model (UTC) | Finish (UTC) | `ttfr_sec` | Total | Final Ver | Cost / Usage | Source |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Open Maker** | `17:41:46Z` | `17:44:11Z` | `17:45:32Z` | **145s** | **226s** | v2 | not logged | design's own timestamps (v1, v2, reply) |
| **Claude 3D** | `~17:11:30Z` | not logged | `≤17:23:23Z` | — | `~710s` | v3 | 88% of weekly limit after | screenshots: "Running an agent 1m 14s" at `17:12:46Z`; "Claude finished" at `17:23:23Z` |

---

## 4. B-Rep Geometry & Topology Telemetry

Measured directly on the exported `.step` files:

| Tool | STEP Size | `BRepCheck` Valid | Solids / Shells | Faces | Edges | Vertices | Sorted BBox (mm) | Surface Area (mm²) | Volume (mm³) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| **Open Maker** | `288.9 KB` | `True` | `2 / 2` | `71` | `201` | `132` | `103.910 × 103.910 × 135.459` | `44,869.73` | `186,328.86` (base `103,178.2` + upright `83,150.7`) |
| **Claude 3D** | `222.5 KB` | `True` | `1 / 1` | `174` | `466` | `304` | `97.296 × 123.296 × 127.590` | `58,277.52` | `173,656.06` |

### Key Geometric Observations
- **Open Maker's STEP has the upright standing straight**, so the two solids overlap by `2,040.5 mm³` and the bounding box is that pose's. Turned 15° about the slot's edge, the way it's assembled, the overlap is `0.0 mm³`: the parts fit, the export pose is wrong. Its own check warns about the same overlap.
- **Charger pocket** (narrowest circle the charger meets): Open Maker `55.76 mm` (7 stiff ribs, designed for a 56 mm charger); Claude 3D Builds `55.1 mm` (springy fingers, designed for 55.5 mm). Whether each grips is the first hand test.
- **Cable tunnel:** Open Maker `14 × 8.4 mm`, Claude 3D Builds `14 × 9 mm`, both exiting at the back.
- **Both fit the A1's 256 mm bed** and slice without supports.

---

## 5. Prompt Check (from the files)

| What the prompt asks | Open Maker | Claude 3D Builds |
| :--- | :--- | :--- |
| Holds Apple's 25 W MagSafe charger | pocket for a 56 mm charger | pocket for a 55.5 mm charger |
| Phone at a slight angle | 15° | 20° |
| Charger presses in and stays put | 7 stiff ribs (untested, says so) | springy fingers (grip by hand estimate, says so) |
| Cable runs through, out the back | tunnel and groove at the back | hidden tunnel, out low at the back |
| Doesn't get in the way | 96 mm round base; "hold it as you pull the phone off" | 94 × 120 mm foot with steel weight, after simulating the phone coming off |
| Printable on an A1 in PLA | 2 parts, no supports, glued | 1 part, no supports |
| Clean finish | no finish settings | no finish settings |

---

## 6. Slicing (standard profile vs. the tool's own 3MF)

| Tool | Standard profile | Supports if turned on | As delivered (its own 3MF) |
| :--- | :---: | :--- | :---: |
| **Open Maker** | `166 min`, `74 g` (base 87 + upright 79 min) | ~1 g in the cable tunnel | same as standard (no settings in the file) |
| **Claude 3D** | `207 min`, `87 g` | 28 g, mostly under the 25 mm roofs of the steel-bar pockets | `371 min`, `140 g` (4 walls, 40% infill) |

---

## 7. What Each Tool Said vs. What Was Measured

After the files were downloaded, each tool got the same report prompt (claims only, never used as measurements). Open Maker's answer: [`open-maker/report.md`](runs/print-04-magsafe-stand/open-maker/report.md). Claude 3D Builds' claims below are from its chat; its `report.md` is to follow.

| Claim | Open Maker said | Measured | Match |
| :--- | :--- | :--- | :---: |
| Charger ribs | 55.76 mm across | 55.76 mm | yes |
| Pocket wall | 56.4 mm across | 56.4 mm | yes |
| Cable tunnel | 14 × 8.4 mm | 14 × 8.4 mm | yes |
| Parts overlap | ~2.3 mm, from the straight preview pose; fits at 15° | 2,040.5 mm³ straight, 0 mm³ at 15° | yes |
| Supports | none needed; tunnel roof is the main overhang | none needed; auto supports would add ~1 g in the tunnel | yes |
| Settings in the 3MF | "I set none", unknown if Open Maker adds any | none | yes |
| Print time / filament | unknown | 166 min / 74 g | — |
| Time taken | unknown | 226 s | — |
| Bought parts | charger, glue, USB-C adapter (30 W+) | its downloaded list has only charger and glue | **no** (report and download differ) |
| Names what's unproven | yes: 8 items, in test order | — | yes |

| Claim | Claude 3D Builds said | Measured | Match |
| :--- | :--- | :--- | :---: |
| Charger | designed for 55.5 × 4.5 mm, springy fingers | narrowest 55.1 mm (fingers press in 0.2 mm per side) | yes |
| Cable tunnel | 14 × 9 mm | 14 × 9 mm | yes |
| Supports | none, prints standing | none needed; auto supports would add 28 g under the steel-bar pocket roofs | yes |
| Filament | about 141 g PLA | 140 g with its own 3MF settings | yes |
| Names what's unproven | yes: charger grip (hand estimate), camera clearance | — | yes |

---

## 8. Screenshots

| Open Maker | Claude 3D Builds |
| :---: | :---: |
| ![Open Maker when it finished](runs/print-04-magsafe-stand/open-maker/screenshot.png) | ![Claude 3D Builds when it finished](runs/print-04-magsafe-stand/claude/screenshot.png) |
| ![Open Maker: upright meets the base](runs/print-04-magsafe-stand/open-maker/junction.png) | ![Claude 3D Builds: first reply asks for sizes](runs/print-04-magsafe-stand/claude/asked-first.png) |

---

## 9. Caveats
1. **Claude 3D Builds' times are from screenshots**, not a stopwatch, and its time to first model wasn't logged.
2. **Usage isn't comparable yet:** Open Maker ran on a Claude Code subscription and its usage wasn't logged; Claude 3D Builds' usage before the run wasn't logged.
3. **The pocket and grip need the print.** No public ground truth exists for this prompt; the hand tests in [objective.md](../objective.md) decide the fit.

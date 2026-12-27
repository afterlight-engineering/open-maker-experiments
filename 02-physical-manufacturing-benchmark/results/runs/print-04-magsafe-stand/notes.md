# print-04-magsafe-stand: run notes

The Experiment 01-style software report is in [print-04-software-report.md](../../print-04-software-report.md).

Both run on 2026-12-27 from the prompt in [input/prompts.md](../../../input/prompts.md), once each, in a fresh session, no follow-ups, no repairs. Not printed yet: everything below is from the files.

## Environment

| | Claude 3D Builds | Open Maker |
| :--- | :--- | :--- |
| Version | claude.ai, 27 Dec 2026 | app 0.2.0, Claude Code 2.1.358 |
| Model & thinking | Claude Opus 5.6, medium | Claude Opus 5.6, medium |
| OS | macOS | macOS |
| Questions asked | before building: asked for the charger's diameter and thickness, the plug size and photos; built on published sizes meanwhile, asked again at the end (not answered, by the 1-shot rule) | none; assumed the charger is 56 × about 5 mm and said to measure it before printing |
| Time to finished design | about 12 min (from screenshots) | about 4–5 min (first model at 3 min) |

## From the files

Slicer: OrcaSlicer 2.4.1 CLI, Bambu Lab A1 0.4 mm, 0.20 mm Standard with 15% gyroid, Bambu PLA Basic. Pocket widths measured on the STEP files with build123d.

| | Claude 3D Builds | Open Maker |
| :--- | :--- | :--- |
| Printed parts | 1 (plus 3 steel bars and a rubber sole to buy and cut) | 2, glued |
| Charger size it assumed | 55.5 × 4.5 mm | 56 × about 5 mm |
| Narrowest width the charger meets | 55.1 mm (springy fingers) | 55.76 mm (7 stiff ribs) |
| Cable tunnel | 14 × 9 mm | 14 × 8.4 mm |
| Lean | 20° | 15° |
| Supports | none needed; auto supports would add 28 g, mostly under the 25 mm roofs of the steel-bar pockets | none needed; auto supports would add about 1 g in the cable tunnel |
| Standard profile | 207 min, 87 g | 166 min, 74 g |
| Settings in its 3MF | 4 walls, 40% infill per part → 371 min, 140 g | none |
| Assembly in the STEP | one piece | upright exported straight, overlapping the base by 2,040 mm³; leaned 15° as assembled it fits with no overlap |

## What each says to buy

| Claude 3D Builds | Open Maker |
| :--- | :--- |
| Apple MagSafe Charger 25 W | Apple MagSafe charger 25 W, "about 56 mm across" |
| 3 mild steel flat bars, 25 × 10 mm, cut to 95 mm (about 187 g each), with where to get them cut in India | 1 tube of super glue |
| Self-adhesive rubber sheet, 2 mm, at least 90 × 116 mm | |
| USB-C power adapter, 30 W or more | |
| About 141 g of PLA | |

Claude 3D Builds also gave plans and cutting templates as PDFs, and a STEP per part with notes on measuring the charger first.

## Runner's feedback (their own words, not measured)

**Claude 3D Builds**
- Very thorough. The way it checks everything, the information it gives, the ease of use.
- Every design element is thought out well. Even for something it's making for the first time, it feels like a template.
- What to buy, the steps and the plans are all there.
- Overall, very impressed.

**Open Maker**
- Very fast, which is a good thing.
- The difference is quite staggering. Overall a strange design.
- The assembly doesn't look correct: it pushes the upright in straight and then expects it to bend. Changing the lean makes the upright and base overlap at the joint, and changing the base diameter glitches.
- Two parts instead of one, put together with super glue: not a good way to assemble it.
- It doesn't show the USB-C cable, or how the cable and the charger get installed.
- What to buy is only super glue and the charger.
- The round hole behind the charger, to push it out, is a good addition.
- The charger diameter is a slider. Not sure if that's good or not.
- The 3MF has no print settings ([open-maker#25](https://github.com/afterlight-engineering/open-maker/pull/25) adds them).

## Files
- `claude/`: `model.step`, `claude.3mf`, `screenshot.png` (the app when it finished), `render.png` (its own image), `asked-first.png` (its first reply, asking for sizes)
- `open-maker/`: `model.step`, `openmaker.3mf`, `part.py` (the build123d script), `screenshot.png` (the app when it finished), `junction.png` (where the upright meets the base), `report.md` (its answer to the report prompt, after the run)

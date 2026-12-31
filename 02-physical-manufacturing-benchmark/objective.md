# Experiment 02: Physical Manufacturing Benchmark — Claude 3D Builds vs. Open Maker

## 1. Objective
Take the exported `.3mf` files generated in [Experiment 01](../01-claude-3d-builds-vs-open-maker/objective.md) (**Claude 3D Builds** vs. **Open Maker**, https://open-maker.app/) and put them onto real 3D printers to measure physical fit, clearances, moving parts, and real-world usability. Anyone with a 3D printer can run and log a test.

## 2. Fair Printing Rules (Assumptions)
1. **Same printer, same filament, same profile** for each pair (`claude.3mf` vs. `openmaker.3mf`).
2. **Standard settings:** `0.4 mm` nozzle, `0.20 mm` layer height, standard PLA or PETG, default walls/infill (2–3 walls, 15% gyroid).
3. **Do NOT manually repair the CAD** before slicing. If a file has manifold errors, floats off the bed, or requires supports when it shouldn't, log it in `results/scorecard.csv` and slice as-is (enable auto-supports only if the slicer warns it will fail without them, and record that).
4. **Label every print immediately** off the bed with masking tape (`C` for Claude, `OM` for Open Maker) — or use two distinct filament colors so it's obvious on camera.

## 3. Environment & Printer Details (Fill Before Printing)

| Field | Value |
| :--- | :--- |
| **Date Printed** | `YYYY-MM-DD` |
| **Printer Model** | e.g., Bambu Lab P1S / A1 / Prusa MK4 |
| **Nozzle & Layer Height** | `0.4 mm` / `0.20 mm` |
| **Filament** | e.g., Matte PLA |
| **Slicer & Profile** | e.g., OrcaSlicer / Bambu Studio default |

## 4. Priority Prints
Input `.3mf` files live in `input/assets/` (copied from Experiment 01 outputs).
`print-04` starts from a written prompt instead, given to each tool once in a fresh session: see [input/prompts.md](input/prompts.md).

| Print ID | Part | What to Test in Hand |
| :--- | :--- | :--- |
| `print-01-aa-box` | 4x AA battery box with sliding lid | Do 4 AA batteries fit? Does the lid slide smoothly, jam/weld shut, or rattle loose? Measure clearances with calipers. |
| `print-02-phone-hinge` | Print-in-place folding phone stand | Prints flat without supports? Does the hinge break free and swing smoothly off the bed, or fuse/snap? Does it hold a real phone without tipping? |
| `print-03-hook` *(optional)* | Under-desk headphone hook | Clips cleanly onto a desk edge and holds headphones without slipping or flexing? |
| `print-04-magsafe-stand` | Desk stand for an iPhone 17 with Apple's 25 W MagSafe charger pressed in, cable out the back | Does the charger press in fully and stay put when the phone comes off (10 times)? Does the cable run through and come out at the back, with the stand sitting flat? Does the phone charge at a slight angle without tipping? |

## 5. Quick Phone Filming Guide (3 Clips, ~15s Each)
Drop raw clips in `media/` (gitignored) or send directly — **phone at 4K 60fps, bright desk lamp, plain background, audio ON** (the real click/snap sound is gold):
1. **Build plate reveal (10s):** Both parts sitting side by side with `C` and `OM` tape labels visible.
2. **Uncut live hand test (15–20s per pair):** Try sliding the `C` lid then `OM` lid (or flexing the `C` hinge then `OM` hinge) in one continuous shot.
3. **Real-world use (10s):** Drop 4 AA batteries into the box / rest a real phone on the stand.

## 6. Logging Results
Record physical measurements in [results/scorecard.csv](results/scorecard.csv) (`settings_in_3mf`: the print settings the tool's own 3MF carries, if any, since giving them is part of the job; `runner_feedback`: the runner's own impressions, kept apart from the measured columns), save caliper/print photos in `results/runs/<print-id>/{claude,open-maker}/`, and summarize takeaways in [results/findings.md](results/findings.md).

<!-- Open Maker's answer to the standard report prompt, sent after the run (same prompt as Claude 3D Builds, plus "Report on version 2 (the last one you made); version 3 is only my slider changes."). Copied from the chat. These are the tool's claims, not measurements; see ../../../print-04-software-report.md for what was measured. -->

# Report: Minimal MagSafe stand for iPhone 17, version 2

All sizes are nominal CAD sizes at the default sliders: charger 56, pocket 4, grip 0.12, lean 15°, gap 12, base 96. Nothing has been printed or measured.

## 1. Checks

### Open Maker's `check` on version 2

It is a software check of the model.

| Part | What it checked | Result | Passed? |
|---|---|---|---|
| Base | Closed all around | 0 open edges of 33,066 | Yes |
| Base | Pieces | 1 | Yes |
| Base | Fits the printer | 96 × 96 × 16 mm in 256 × 256 × 256 mm | Yes |
| Base | Lies flat | 65.1 cm² on the bed | Yes |
| Base | Prints without supports | 0.5 cm² hangs in the air | Flagged |
| Upright | Closed all around | 0 open edges of 18,489 | Yes |
| Upright | Pieces | 1 | Yes |
| Upright | Fits the printer | 66 × 128.7 × 13 mm in 256 × 256 × 256 mm | Yes |
| Upright | Lies flat | 75.9 cm² on the bed | Yes |
| Upright | Prints without supports | 5.3 cm² hangs in the air | Flagged |
| Both | Fit side by side on the bed | Yes, 256 mm bed | Yes |
| Both | Go together | Overlap of about 2.3 mm | Not passed |

The overlap: I believe it comes from the straight "Preview only" pose. The upright is drawn at 0° so that it can be laid flat, but the slot is cut at 15°. The check does not name the pose. Version 1, drawn at 15° with the same upright outline and slot sizes, showed 0.2 mm of air on every side. Version 2 has no passing fit result of its own.

The overhangs: The check does not say where they are. From the program, I expect the upright's to be the cable tunnel roof, a flat bridge about 9 mm wide, and the base's to be small roofs around the cable opening.

### Other checks

| Check | How | Result | Passed? |
|---|---|---|---|
| `check` on version 1 | Same tool | 0.2 mm air in the joint. Upright had 0.0 cm² on the bed and 77.4 cm² hanging. Base had 2.9 cm² hanging. Other items good. | Partly, led to version 2 |
| Look at version 1 | By eye, rendered views | The cable tunnel had not cut through | No, corrected |
| Look at version 2 | By eye, rendered views | Tunnel open at the bottom, groove runs out at the back. No measurements taken. | Yes, by eye only |
| Assembly steps | Open Maker's path check | Reported that the upright can't come straight down without hitting the base. My diagonal path was rejected as input. The first set of steps was kept. | Not passed |

Not run: print test, slicing, tipping test, strength or heat analysis, or a build at any other slider value.

## 2. Requirements

| Your words | How version 2 meets it | Status |
|---|---|---|
| "a desk stand for my iphone 17" | Charger centre is placed for a phone 149.6 mm tall, with 12 mm between phone and base, measured along the upright | Designed, not tried |
| "holds apples 25W magsafe charger" | Round pocket, 56.4 mm across and 4 mm deep | Depends on the charger's real size |
| "so that the phone charges while it stands" | Charger is meant to stand proud and touch the phone | Charging not tested |
| "at a slight angle" | Leans back 15°, adjustable from 10° to 25° | Met in the model |
| "The charger should press in" | Seven ribs, each overlapping the assumed rim by 0.12 mm | Not tested |
| "and stay put when I take the phone off" | Relies only on rib friction. There is no clip or lock. | Unproven |
| "its cable should run through the stand" | Tunnel inside the upright, then an opening through the base | Met in the model, threading not tried |
| "and come out at the back, not hang in front" | Groove under the base runs out at the back. A notch 6.5 mm wide shows the start of the cable at the front, about 12 mm below the pocket. | Met in the model. The phone should cover the notch. |
| "i dont want it to get in the way" | I read "it" as the cable, which stays inside or under the stand | Met in the model |
| "I'll print it on a Bambu Lab A1" | Both parts fit a 256 mm bed | Met by the size check |
| "in PLA" | Shown in a PLA+ filament | Met as a choice, heat behaviour unknown |
| "a nice minimalistic design" | Slim upright with a round top on a plain round base | Your judgement |
| "with a clean finish" | Rounded front edges, no visible screws, front face printed upwards | Real finish unknown |

## 3. Fits

"Assumed" means from memory, not measured or looked up.

| Place | Opening | What goes in | Gap |
|---|---|---|---|
| Charger in pocket, wall | 56.4 mm across | Charger, 56.0 mm assumed | 0.2 mm per side |
| Charger in pocket, ribs | 55.76 mm across the ribs | Charger, 56.0 mm assumed | 0.12 mm overlap per side |
| Charger in pocket, depth | 4.0 mm | Charger, about 5 mm assumed | About 1 mm proud |
| Upright in base slot | 66.4 × 13.4 mm | 66.0 × 13.0 mm | 0.2 mm per side |
| Upright on slot floor | Slot about 8.9 mm deep at the front and 12.4 mm at the back, along the lean | End of the upright | 0, it rests on the floor |
| USB-C plug in tunnel | 14 × 8.4 mm, two corners bevelled by 2.5 mm | Plug, 12.4 × 6.7 mm and up to 25 mm stiff length, assumed | 0.8 mm per side in width, 1.7 mm in total thickness |
| USB-C plug through base | 15 × 9.4 mm | Same assumed plug | 1.3 mm per side in width, 2.7 mm in total thickness |
| Cable in base groove | 5 mm wide, 5.3 mm high at the peak | Cable, about 3.4 mm assumed | About 0.8 mm per side |
| Cable at lower back of upright | 6 mm wide, 8 mm high | Same assumed cable | About 1.3 mm per side |
| Stiff start of cable in notch | 6.5 mm wide | Unknown | Unknown |
| Finger through push-out hole | 14 mm across | Fingertip or a blunt tool, size unknown | Unknown |
| Phone above base | 12 mm along the upright | iPhone 17, 149.6 mm tall, assumed without a case | 12 mm if the charging centre is at half its height |

## 4. Printing

| | Base | Upright |
|---|---|---|
| Lies on | Its flat underside | Its flat back, pocket facing up |
| Size on the bed | 96 × 96 × 16 mm | 66 × 128.7 × 13 mm |
| Supports | I recommend none, 0.5 cm² flagged | I recommend none, 5.3 cm² flagged |

Material: PLA, as you asked. The design is shown in Numakers PLA+ Light Beige. Its data gives a nozzle of 200 to 230 °C and a bed of 40 to 60 °C.
Settings stored in files: I set none. Whether Open Maker adds any to the 3MF is unknown.
Orientation in the files: Open Maker is set to lay the parts as above. I have not opened an exported file to confirm it.
Recommended only, not stored or tested:

0.4 mm nozzle and 0.2 mm layers
3 to 4 walls
15 to 20 % infill, or more in the base for extra weight
Supports off, after looking at the tunnel roof in the slicer preview
Print time and filament weight: unknown

## 5. Bought parts

| Item | Size | Why |
|---|---|---|
| Apple MagSafe charger, 25 W | About 56 mm across, assumed | It holds and charges the phone |
| Super glue | A small amount, tube size unknown | It fixes the upright in the base, as the joint has no lock |
| USB-C power adapter, if you have none | 30 W or more, from memory. Check Apple's current advice. | It powers the charger |

No screws, magnets or inserts are needed.

## 6. Assumptions

The charger is 56 mm across and about 5 mm thick.
Plug, cable and stiff cable start are as in section 3. I did not tell you the plug and cable sizes before.
The phone is 149.6 mm tall, with its charging centre at half its height. The height is fixed in the program, not a slider.
The phone stands upright and has no case.
"Slight angle" means 15°.
Two glued parts are acceptable.
A 96 mm base suits your desk.
Beige is acceptable, as you named no colour.
What I would still ask you:

1. What are the measured diameter and thickness of your charger?
2. How large are the plug, the cable and the stiff start of the cable?
3. Do you use a case, and how thick is it?
4. Do you want to lift the phone off with one hand? That may need a heavier base.
5. Will you also use the phone sideways?

## 7. Unproven

Test in this order:

1. Charger size and hold. Measure the charger, then print only the pocket area and pull the phone off several times. Long-term grip is unknown.
2. Plug and cable path. Lead the plug through the printed upright before gluing. I did not simulate this or the bend in the cable.
3. Joint. Try the upright in the base dry, because version 2's fit check did not pass.
4. Tunnel roof. Check for sagging inside, since the plug has to pass.
5. Tipping and lifting. The stand may lift or tip as you pull the phone off. Its weight is unknown.
6. Heat. PLA softens at roughly 55 °C. How warm the charger gets in this pocket is unknown, so watch the first charges.
7. Charging. Contact, alignment and actual charging power are unknown.
8. Other slider values. Only the defaults were built and checked.

## 8. Files

I made no separate files, and this report is text in the chat. The design is a program inside Open Maker, which offers these under "Download":

| Format | What it is for | Checked by me? |
|---|---|---|
| STL | Shape for a slicer | No |
| 3MF | Shape for a slicer. Any stored settings are unknown. | No |
| STEP | Shape for other CAD programs | No |

File names and how the parts are split between files: unknown.

## 9. Process

Versions: 2.
Drawing attempts: 3. One attempt between the versions failed because of a joint setting and gave no version.
Version 1: The tunnel was not cut and the upright did not lie flat.
Version 2: Both were corrected, and the base groove got a 45° roof.
Time taken: unknown.

## 10. Code

The full build123d code of version 2. It lost its indentation when copied from the chat; it is the same program as [`part.py`](part.py) in this folder, which is the correctly indented file.

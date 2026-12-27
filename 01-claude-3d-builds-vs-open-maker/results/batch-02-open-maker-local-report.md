# Batch 2: 18 text tasks on Open Maker 0.2.0, run locally

Run on 27 December 2026 by @JeevanV24. **This is Open Maker only.** Claude 3D Builds hasn't been run on these tasks, except `ctb-00520638`, so nothing here says which tool is better.

## In short

| | |
| --- | --- |
| Tasks | 18: 3 from CADTestBench, 15 from Text2CAD-Bench |
| Gave a valid model | **17 of 18**. `t2c-L3_24` failed |
| CADTestBench unit tests | **43 of 48** passed (14/15, 11/15, 18/18) |
| Time to the first model | 29.6 s on average, 18.5 s median, 6.6 to 121.5 s (the 17 that worked) |
| Time until it finished | 43.4 s on average (the same 17) |
| Tokens for all 18 | 1,021,879: 817,196 read from the cache, 130,125 new input, 74,558 output |
| Repeats | 3 tasks, 3 runs each, all 9 valid |

## What is checked, and what isn't

| Suite | Checked by | Official score? |
| --- | --- | --- |
| CADTestBench (3) | The benchmark's own 48 unit tests, through `scripts/grade.py` | No, run locally |
| Text2CAD-Bench (15) | Valid solid, open edges, and the sizes below, which we measured | No. Its reference models aren't public |
| `cgb-101` × 3 | Valid solid and repeatability only | No, **not uploaded** to the CADGenBench Space |

## How it was run

- Open Maker 0.2.0 from its release tag, in a separate copy with no plugins. Windows 11, Ryzen 7 6800H, 16 GB.
- Claude Code 2.1.355, Claude Opus 5.6, thinking at medium (Open Maker's default).
- The prompts are the ones in `input/prompts.md`, compared character by character after they were filled in.
- A new, empty design for each run, one message, nothing said after it, no repairs. One run at a time.
- **16 earlier runs were thrown away.** The runner had reopened the last design, so tasks followed each other in one chat. They were all run again from an empty design, and only those are here.

## Every run

`ttfr` is the time from sending to the first model on screen, checked four times a second. `total` is the time until the agent finished. **Batch 1 logged the time until the tool finished as `ttfr_sec`, so compare it with `total` here.**

| Task | ttfr (s) | total (s) | versions saved | drawings that failed | new input tokens | cached input tokens | output tokens | CADTestBench |
| :-- | --: | --: | --: | --: | --: | --: | --: | :-- |
| `cgb-101` | 97 | 109.9 | 1 | 1 | 16,068 | 75,067 | 10,008 | - |
| `cgb-101` run 2 | 77.7 | 91.5 | 1 | 0 | 14,338 | 50,332 | 8,365 | - |
| `cgb-101` run 3 | 67.1 | 81.2 | 1 | 0 | 13,074 | 49,065 | 7,140 | - |
| `ctb-00520638` | 37.1 | 50.3 | 1 | 0 | 6,639 | 38,946 | 4,602 | 14/15 (93.3%; 1u=100mm) |
| `ctb-00520638` run 2 | 64.4 | 76.1 | 1 | 0 | 9,301 | 41,589 | 7,022 | - |
| `ctb-00520638` run 3 | 55.6 | 66.2 | 1 | 0 | 8,509 | 40,868 | 6,105 | - |
| `ctb-00009529` | 15.6 | 24 | 1 | 0 | 4,224 | 36,528 | 1,907 | 11/15 (73.3%; 1:1) |
| `ctb-00037135` | 24.7 | 44.3 | 2 | 0 | 7,776 | 53,680 | 3,889 | 18/18 (100.0%; 1u=1m) |
| `t2c-L1_26` | 14.2 | 35.9 | 2 | 0 | 16,608 | 53,841 | 1,951 | - |
| `t2c-L1_26` run 2 | 12.1 | 23.6 | 1 | 0 | 3,333 | 35,508 | 1,301 | - |
| `t2c-L1_26` run 3 | 13.3 | 25.1 | 1 | 0 | 3,481 | 35,656 | 1,417 | - |
| `t2c-L1_27` | 10.5 | 19.3 | 1 | 0 | 3,431 | 35,618 | 1,275 | - |
| `t2c-L1_43` | 9.2 | 17.9 | 1 | 0 | 3,307 | 35,528 | 1,054 | - |
| `t2c-L1_19` | 8.4 | 17.5 | 1 | 0 | 3,310 | 35,593 | 973 | - |
| `t2c-L1_52` | 6.6 | 16.1 | 1 | 0 | 3,215 | 35,577 | 809 | - |
| `t2c-L2_5` | 51.2 | 64.9 | 1 | 0 | 7,803 | 39,995 | 5,542 | - |
| `t2c-L2_32` | 15.6 | 24.3 | 1 | 0 | 4,126 | 36,392 | 1,841 | - |
| `t2c-L2_45` | 121.5 | 137.6 | 1 | 2 | 12,882 | 76,737 | 8,483 | - |
| `t2c-L2_37` | 18.5 | 30.4 | 1 | 0 | 4,332 | 36,542 | 2,000 | - |
| `t2c-L2_35` | 12.7 | 33.2 | 1 | 0 | 3,807 | 36,092 | 1,505 | - |
| `t2c-L3_9` | 37.8 | 55.8 | 1 | 0 | 5,850 | 38,037 | 3,537 | - |
| `t2c-L3_15` | 52.6 | 66.3 | 1 | 1 | 7,130 | 54,462 | 4,650 | - |
| `t2c-L3_2` | 30.8 | 50 | 1 | 0 | 5,250 | 37,668 | 3,336 | - |
| `t2c-L3_1` | 36.1 | 50.2 | 1 | 0 | 5,957 | 38,373 | 3,796 | - |
| `t2c-L3_24` | none | 286.2 | 0 | 4 | 24,478 | 97,587 | 23,408 | - |

The same numbers are in `open-maker-local-0.2.0-telemetry.csv`. Each run's folder has its log and answer in `run.json`, with the STEP, the 3MF, the program and a screenshot.

## What went wrong

- **`t2c-L3_24`, pulley with twisted spokes: no model.** Four drawings failed in 286 s. Three weren't a closed solid, one needed more than 2 GB of memory. The agent suspected the twisted spokes with their 4 mm fillets, but didn't confirm it.
- **`ctb-00009529`, 11/15.** It put the two squares beside the rectangle, and the tests expect them on top. That costs two tests. The other two are about scale: the prompt has no unit, Open Maker took 1 unit = 80 mm, and the grader tries only five scales (1, 10, 25.4, 100 and 1000 mm). At 1:80 it passes 13/15. The scorecard keeps the 11/15 that the grader gives.
- **`ctb-00520638`, 14/15.** Length to depth is 1.33, and the test wants 1.5 or more. Claude 3D Builds misses the same test with 1.23.
- **`t2c-L2_32` and `t2c-L2_35`** have small bevelled edges that the prompts don't ask for.
- `t2c-L2_45` needed three drawings, and `t2c-L3_15` two, before the first one worked.

## Sizes against the prompt

| Task | Volume, mm³ | Expected | Size, mm |
| :-- | --: | --: | :-- |
| `t2c-L1_26` | 95,425.9 | 95,425.9 | 60 × 60 × 45 |
| `t2c-L1_27` | 32,000.0 | 32,000 or 28,000, the prompt allows both | 100 × 20 × 40 |
| `t2c-L1_43` | 90,000.0 | 90,000 | 100 × 50 × 30 |
| `t2c-L1_19` | 62,831.9 | 62,831.9, two bodies | 80 × 80 × 20 |
| `t2c-L1_52` | 27,694.8 | 27,694.8 | 120 × 50 × 6 |
| `t2c-L2_37` | 63,067.0 | 63,067 | 100 × 100 × 100 |
| `t2c-L2_35` | 180,396.3 | 180,624, without the bevels | 60 × 60 × 60 |
| `t2c-L2_32` | 45,872.5 | 1,147.9 per mm of height, got 1,146.8 with the bevel | 40 × 37.3 × 40 |

The other six that worked (`L2_5`, `L2_45`, `L3_1`, `L3_2`, `L3_9`, `L3_15`) were only looked at and measured on the outside.

## The same prompt three times

| Task | Valid | Volume differs by (CV) | Largest size difference |
| :-- | :-: | --: | --: |
| `t2c-L1_26` | 3/3 | 0.00% | 0.00 mm |
| `cgb-101` | 3/3 | 0.00% | 0.00 mm |
| `ctb-00520638` | 3/3 | 17.29% | 27.78 mm |

## Changes outside the results

- `scripts/grade.py`: `open-maker-local` now has a folder of its own. Before, it shared one with `open-maker-hosted`, so the two would have been mixed.
- Running the grader also filled in the two empty `ctb-00520638` rows of the first smoke test (Claude 3D Builds 14/15, Open Maker hosted 15/15), from the files that were already here.

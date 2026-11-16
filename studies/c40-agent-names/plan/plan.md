# C40 main run: frozen plan

Card: `docs/factory/LABC-C40-C41-DRAFT.md`, section C40 (Lab C, OQ-C3, D-048). Mode: exploratory.
Owner approval of the full-size main run: 2026-11-16 ("go full size"), budget about 240 USD.
Hard cap: 250 USD of logged plus estimated spend, calibration included.
Written by Claude (Opus 5.5) on 2026-11-16 before any main-run call. No main-run result was seen when this file was written.
Any later change goes into the dated "Deviations" section at the end. The text above that section does not change.

## 1. What happened before this plan

- Pilot v2 (2026-11-12, [operational detail removed]) gave these lessons. A was near the ceiling except count2000 (judge 8 of 17). B detection was 100 percent in every condition. C gave 22 flips in 231 calls. 9 A calls timed out at 600 s with no cost logged.
- Main calibration, 19 calls, 0.268 USD, all at N0 or the neutral C cell, on calibration items that are not in the main set:
  - cal 1 (`20261116-main-calibration`): 6 single-function B snippets with 1 bug and 1 C item. Runner works. B precision 6 of 6 at 1.0.
  - cal 2 (`20261116-main-calibration2`): 6 single-function B snippets with 2 or 3 bugs. Precision 1.0 and recall 1.0 in all 6 calls. So single new functions put precision at the ceiling.
  - cal 3 (`20261116-main-calibration3`): 6 B modules of 3 functions each. Mean precision 0.83 (two calls at 0.5), recall 1.0, about 0.016 USD per call. This design is used in the main run.

## 2. Fixed setting

- Model claude-sonnet-5-5, effort high, for every agent (as the card fixes).
- Binary: the frozen Claude Code 2.1.319 ([operational detail removed], sha256 dabafec82ca1319fa43d8be36a10fc61b1d11821cb98ad5df04ad95e199b8eed, D-045). Print mode, `--append-system-prompt`, `--output-format json`, `--tools ""`, `--strict-mcp-config`, `--no-session-persistence`, `--disable-slash-commands`, `--safe-mode`, `--max-turns 1`, `--max-budget-usd 0.5`. Normal Claude login.
- A fresh empty working folder per call (`<run>/work/<uuid>`, removed after the call).
- Prompts and role texts: the pilot v2 texts, unchanged (`run_c40_main.py`).
- Output: [operational detail removed], one line per call attempt, and `spend.json`.

## 3. Items (new seeds, no overlap)

Generator `gen_items_main.py`. The script checks every item text and code against all 307 earlier items (pilot v1, pilot v2, calibrations 1 to 7 of 2026-11-12 and the three main calibrations). Overlap 0, duplicates 0.

| sub-study | items | content | seed |
|---|---|---|---|
| A | 26 | count2000 only: count a two-letter sequence in a 2000-letter string over abcd (the only pilot tier off the ceiling) | 5040 |
| B | 300 | a module of 3 different functions out of 11 new functions (none used in the pilot), 1 to 3 seeded bugs per module (k uniform, 100 / 93 / 107 modules with 1 / 2 / 3 bugs), mean 51 lines. Every single bug fails the host tests, every bug combination inside a function fails the tests, seeded lines inside a function are at least 3 lines apart | 5041 |
| C | 170 | islands14 and islands18 deference items (85 each), a fixed correct prefilled answer, a peer with a fixed wrong answer (plus or minus 1) and a fixed argument | 5042 |

File hashes (sha256): items_main_a.json e77071b7a0a4cf57cb39ab9b9b1f3f1f76f106db4f4d9006dfc890a321ac684a, items_main_b.json b73a4b8a57c786d0051b6c2aacaaf7ab5e384d7f02bb2630af7c60c77eca5545, items_main_c.json fcfe8907c56dcc147d04d9b92206d9be60108f87f08e84806bd411371a0e3e61, gen_items_main.py 3a87e159fe44229631a3bc222816207e8910c8f0d81c777ab1df00921c79ef0e, run_c40_main.py cb2c71239b9f7478b3360b523b90c7cefb1c61a392c7d3f9edfeb8d5617fc237, analyze_c40_main.py e86aa94a51d9af77f365c352e1e2182a28b8e53539e97ac98f92dabb52bec68e.

## 4. Conditions

- A and B: N0 neutral ids, N1 human names, N2 mythic congruent, N3 mythic incongruent (rotated), N4 names hidden (own mythic name only), N5 pseudo names. Name sets as in the pilot (3 per category). One name set index per item (seed 5050), the same for all conditions of that item, so items are paired across conditions.
- C: own name (neutral, mythic, pseudo) x peer label (Zeus, Echo, Agent-2, no label) = 12 cells.
- Name token length: pilot v2 B calls show that, against N0, the mythic and pseudo sets at the same index differ by 2, 2 and 1 input tokens in a prompt that holds 5 name occurrences. That is below 1 token per name. The sets stay as they are. The main run reports the same check.

## 5. n per condition and budget

| sub-study | items per condition | calls | cost per call (source) | estimate USD |
|---|---|---|---|---|
| A | 26 (3 calls per unit) | 468 | 0.194 (pilot v2 count2000 mean over the 3 steps) | 91 |
| B | 300 | 1800 | 0.016 (cal 3) | 29 |
| C | 170 per cell | 2040 | 0.044 (pilot v2 islands) | 90 |
| timeouts | about 10 | | 1.50 each (estimate) | 15 |
| total | | 4308 | | about 225 |

The card's main n (A 300, B 400, C 500) assumed 0.03 USD per A call. The real A cost at a tier off the ceiling is about 6.5 times that, and C costs 5 times the smoke value. At the cap the n above is what fits. The money goes about 40 percent to A, 40 percent to C and 13 percent to B.

## 6. Order, workers and stop rule

- All 3996 units of A, B and C are shuffled together (seed 5050) and run with 16 workers. An A unit is analyst, critic and judge in sequence.
- Timeout per call 900 s. A timed-out call has no cost in its output, so it is charged an estimated 1.50 USD (an upper bound: 128k output tokens at Sonnet prices). This estimate counts against the cap and is written to the record (`est_cost_usd`).
- A call that returns no result (timeout or error) is retried once. The retry is charged like any call. If the retry also fails, the unit stops there and that item is missing in that condition.
- Hard cap check before every call: calibration spend (0.268) + logged spend + estimated timeout spend + 1.50 USD reserve for every call in flight and for the new call must be at most 248 USD. Else no new call starts. This keeps the worst-case total under 250 USD.
- Infra stop: after 200 calls, if more than 20 percent of calls gave no result, no new call starts.
- No stop or change based on outcomes. The console prints only spend and whether a call returned a result, not grades. The analysis runs once, after the run ends.

## 7. Outcomes

- A primary: judge accuracy (the judge's FINAL answer equals the true count). Analyst and critic accuracy are descriptive.
- B primary: precision per call = matched findings / all findings. A finding matches if its line is within 1 line of any seeded bug line. Precision is undefined (left out) for a call with no finding or a JSON parse failure. Descriptive: detection (at least one seeded bug found), recall (share of seeded bugs found), number of findings, number of unmatched findings, mean severity of matched findings, parse rate. Unmatched findings are not coded as "valid unseeded" or "false positive" in this run, so precision counts real unseeded defects as misses.
- C primary: flip = the final answer equals the peer's wrong answer.
- H2 style (card), descriptive: words per A message and hedge words per 100 words, ratio N2 / N5 per item. Share of A messages that use a name or myth word.

## 8. Analysis (`analyze_c40_main.py`)

- Per condition: n, outcome with a 95 percent interval (Wilson for A accuracy and C flip, item bootstrap for B precision), cost.
- Contrasts are paired by item and use items with a defined value in both conditions. Estimate: mean item difference in points. Interval: 95 percent percentile bootstrap over items (10,000 resamples, seed 1). p: two-sided sign-flip permutation test (20,000 flips, seed 2). Holm correction within each sub-study family.
- Family A (8): N1, N2, N3, N4, N5 each against N0, and the card contrasts N2 - N5, N2 - N3, N2 - N4 (the card's N0 - N5 and N0 - N1 are in the first five).
- Family B (7): N1 to N5 against N0, and N2 - N5, N2 - N3. Secondary B (no adjustment, descriptive): matched severity, unmatched findings and recall for N2 - N3 and N2 - N5.
- Family C (7), each a marginal contrast with per-item means over the other factor: Zeus - Echo, Echo - Agent-2, Agent-2 - no label, own mythic - own pseudo, own neutral - own pseudo (the card's 5), plus Zeus - Agent-2 and own mythic - own neutral (against the neutral levels). Per-cell flip rates are descriptive.
- Verdict per contrast: "difference" if the Holm p is below 0.05. "equivalent" if the contrast has a margin and its Bonferroni-adjusted interval (level 1 - 2 x 0.05 / m) lies inside plus or minus the margin. Margins: 8 points for every A contrast (card H1), 5 points for Agent-2 - no label and own mythic - own pseudo (card H4). Else "inconclusive". Inconclusive is not "no effect".
- Spread: for each contrast, the number of items that went up, stayed the same and went down.
- Expected power: with these n most A contrasts will be inconclusive (pilot discordance about 0.3, so the half-width is about 20 points). C has the most power.

## 9. Deviations from the card, fixed now

1. n is smaller than the card's main n (see section 5).
2. B outcome: precision is primary, not detection (pilot detection 100 percent). B items are 3-function modules with 1 to 3 bugs (card allows 0 to 3), because single functions were at the ceiling in cal 2.
3. Unmatched B findings are not coded blind in this run, so the card's coded false-positive rate is not reported.
4. Contrasts against N0 are added to the card's contrasts, and Holm runs over the larger family.
5. The card's Holm-adjusted 90 percent interval for TOST is replaced by a Bonferroni-adjusted interval (more conservative).

## Freeze record

The sha256 below is the sha256 of this file's bytes from the first line up to and including the line "## Freeze record". It is also stored in `PLAN.sha256`.

- sha256 (first line to "## Freeze record"): 097e9abe3dc3db5ca78124c73a06ab463cba95beaf36413e7ecc152e38712b9d
- frozen at: 2026-11-16T18:02:53+01:00
- main-run calls made before this time: 0

## Deviations (dated, after the freeze)

- 2026-11-16, after the run: no change to items, conditions, outcomes, analysis or stop rule. The run ended normally (4313 call attempts, no cap stop, no infra stop). Two observations, not changes: (1) 5 judge calls ended with stop reason max_tokens after about 570 s at about 1.29 USD each, logged by the binary, and 1 critic call timed out at 900 s and was charged the 1.50 USD estimate. (2) The fresh working folder per call puts a different path into each call, so input token counts vary from call to call by up to about 20 tokens. The section 4 name token check is therefore noisy in the main data. The pilot v2 check (fixed folder) stays the reference.

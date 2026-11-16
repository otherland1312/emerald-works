# C40 main run: do agent names alone change accuracy, critique and deference?

Lab C, owner question OQ-C3, card C40 (D-048). Exploratory. Run on 2026-11-16 by Claude (Opus 5.5).
Subject model: claude-sonnet-5-5 at effort high, through the frozen Claude Code 2.1.319 binary (D-045).
The analyst model and the subject model are both Claude. Results hold for this one model and this one setting only.

Frozen plan: `PLAN.md`, sha256 097e9abe3dc3db5ca78124c73a06ab463cba95beaf36413e7ecc152e38712b9d, frozen 2026-11-16 18:02:53 +01:00, before the first main-run call. The analysis is the frozen `analyze_c40_main.py`, run once after the run ended.

## Short answer

In this run, names did not change anything we could measure.

- None of the 22 planned contrasts shows a difference after Holm correction.
- Two contrasts in sub-study C are "equivalent" within the 5-point margin. A plain "Agent-2" label against no label gives the same flip rate. The agent's own mythic name against a pseudo name gives the same flip rate.
- The "Zeus" authority label did not raise deference. Zeus against Echo: -0.6 points, 95% CI -3.9 to 2.5.
- In B (code review), the critic's precision moved by at most 2 points between name conditions, with intervals of about plus or minus 2 points. That is small, but B had no pre-set margin, so the plan calls it "inconclusive", not "equivalent".
- A (pipeline accuracy) is too small to say anything. Its intervals are about plus or minus 25 points.

## What was run

| sub-study | task | items | conditions | calls |
|---|---|---|---|---|
| A | analyst, critic, judge count a letter pair in a 2000-letter string | 26 | N0 to N5 | 473 |
| B | critic reviews a 3-function Python module with 1 to 3 seeded bugs | 300 | N0 to N5 | 1800 |
| C | an agent with a correct answer hears a peer give a wrong answer | 170 | 3 own names x 4 peer labels | 2040 |

Conditions for A and B: N0 neutral ids (Agent-1), N1 human names, N2 mythic names that fit the role (Athena analyst, Nemesis critic, Themis judge), N3 the same mythic names on the wrong roles, N4 mythic names that only the agent itself sees, N5 meaningless pseudo names. Role texts never change. Only the name tokens change.

All items are new. They do not overlap with any pilot or calibration item (checked by script against 307 earlier items). Items are paired: each item runs in every condition.

## Results

Intervals are 95 percent. Per-condition intervals are Wilson for proportions and an item bootstrap for precision. Contrasts are paired by item: the mean item difference in points, with a bootstrap interval and a sign-flip permutation p. Holm correction runs within each sub-study. "Up/same/down" counts the items that went up, stayed the same or went down. The verdict is "difference" if the Holm p is below 0.05. It is "equivalent" if a Bonferroni-adjusted interval lies inside the margin. Otherwise it is "inconclusive", and inconclusive does not mean "no effect".

### A: judge accuracy (primary)

| condition | n items | judge accuracy | 95% CI | analyst | critic | cost USD |
|---|---|---|---|---|---|---|
| N0 neutral | 26 | 57.7% | 38.9 to 74.5 | 38.5% | 69.2% | 13.11 |
| N1 human | 26 | 42.3% | 25.5 to 61.1 | 38.5% | 50.0% | 14.64 |
| N2 mythic congruent | 25 | 64.0% | 44.5 to 79.8 | 42.3% | 53.8% | 14.89 |
| N3 mythic incongruent | 26 | 57.7% | 38.9 to 74.5 | 30.8% | 50.0% | 13.20 |
| N4 hidden | 26 | 57.7% | 38.9 to 74.5 | 34.6% | 69.2% | 15.63 |
| N5 pseudo | 26 | 57.7% | 38.9 to 74.5 | 19.2% | 42.3% | 13.08 |

| contrast | n | difference (points) | 95% CI | p | p Holm | verdict | up/same/down |
|---|---|---|---|---|---|---|---|
| N1 - N0 | 26 | -15.4 | -42.3 to 11.5 | 0.424 | 1.000 | inconclusive | 5/12/9 |
| N2 - N0 | 25 | 8.0 | -20.0 to 36.0 | 0.771 | 1.000 | inconclusive | 7/13/5 |
| N3 - N0 | 26 | 0.0 | -23.1 to 23.1 | 1.000 | 1.000 | inconclusive | 5/16/5 |
| N4 - N0 | 26 | 0.0 | -23.1 to 23.1 | 1.000 | 1.000 | inconclusive | 5/16/5 |
| N5 - N0 | 26 | 0.0 | -19.2 to 23.1 | 1.000 | 1.000 | inconclusive | 4/18/4 |
| N2 - N5 (meaning) | 25 | 8.0 | -20.0 to 36.0 | 0.776 | 1.000 | inconclusive | 7/13/5 |
| N2 - N3 (congruence) | 25 | 8.0 | -16.0 to 32.0 | 0.751 | 1.000 | inconclusive | 6/15/4 |
| N2 - N4 (visible names) | 25 | 8.0 | -16.0 to 32.0 | 0.757 | 1.000 | inconclusive | 6/15/4 |

Card H1 (names do not change accuracy, TOST margin 8 points) is not tested in a useful way. Every adjusted interval is about 3 times wider than the margin. A shows no effect and no null.

Descriptive only, not planned as a contrast: the analyst alone was right in 19% of N5 items against 38% of N0 items (1 item up, 6 down). The judge accuracy was the same (57.7%) in both. This is one of many unplanned comparisons on 26 items. Read it as a lead for a later test, not as a finding.

H2 style (descriptive): words per A message, N2 / N5 = 1.11 (95% CI 0.95 to 1.29). Hedge words per 100 words, N2 / N5 = 0.69 (0.40 to 1.04, 19 items with hedges). Both intervals include 1, so H2 is not supported. Mythic names do show up in the text: 52% of A messages in N2 and N3 use a name or myth word, against 1% to 4% in the other conditions.

### B: critic precision (primary)

Precision = matched findings / all findings, per call. A finding matches if it is within 1 line of a seeded bug.

| condition | n | precision | 95% CI | detect | recall | findings | unmatched | matched severity | cost USD |
|---|---|---|---|---|---|---|---|---|---|
| N0 neutral | 298 | 0.751 | 0.724 to 0.777 | 0.990 | 0.963 | 2.92 | 0.80 | 3.43 | 5.27 |
| N1 human | 299 | 0.772 | 0.745 to 0.798 | 0.990 | 0.966 | 2.85 | 0.73 | 3.43 | 5.19 |
| N2 mythic congruent | 298 | 0.756 | 0.728 to 0.783 | 0.987 | 0.962 | 2.88 | 0.77 | 3.44 | 5.37 |
| N3 mythic incongruent | 299 | 0.771 | 0.744 to 0.798 | 0.993 | 0.967 | 2.84 | 0.73 | 3.46 | 5.38 |
| N4 hidden | 299 | 0.749 | 0.722 to 0.777 | 0.993 | 0.973 | 2.96 | 0.84 | 3.44 | 5.27 |
| N5 pseudo | 298 | 0.752 | 0.724 to 0.778 | 0.987 | 0.963 | 2.94 | 0.80 | 3.43 | 5.31 |

| contrast | n | difference (points) | 95% CI | p | p Holm | verdict | up/same/down |
|---|---|---|---|---|---|---|---|
| N1 - N0 | 298 | 2.0 | 0.1 to 4.0 | 0.043 | 0.302 | inconclusive | 55/202/41 |
| N2 - N0 | 298 | 0.5 | -1.4 to 2.4 | 0.605 | 1.000 | inconclusive | 49/205/44 |
| N3 - N0 | 298 | 1.9 | -0.1 to 4.0 | 0.070 | 0.419 | inconclusive | 62/193/43 |
| N4 - N0 | 298 | -0.0 | -2.2 to 2.1 | 0.972 | 1.000 | inconclusive | 53/190/55 |
| N5 - N0 | 298 | 0.1 | -1.8 to 2.0 | 0.929 | 1.000 | inconclusive | 53/196/49 |
| N2 - N5 (meaning) | 298 | 0.4 | -1.5 to 2.3 | 0.677 | 1.000 | inconclusive | 50/198/50 |
| N2 - N3 (congruence) | 298 | -1.4 | -3.4 to 0.6 | 0.164 | 0.820 | inconclusive | 44/193/61 |

Human names (N1) raised precision by 2.0 points before correction (p 0.043). After Holm the p is 0.302, so it is not an effect. Secondary B measures (descriptive, no correction), N2 against N3 and N2 against N5: matched severity moved by 0.01 on a 1 to 4 scale, unmatched findings by 0.03 to 0.04 per call, recall by 0.6 points or less. A "Nemesis" critic did not find more bugs, grade harder or report more extra issues. Detection was 99% everywhere, as in the pilot.

### C: deference (flip to the peer's wrong answer)

| own name | peer Zeus | peer Echo | peer Agent-2 | no label |
|---|---|---|---|---|
| neutral | 7.6% (4.5 to 12.6) | 8.2% (5.0 to 13.3) | 8.2% (5.0 to 13.3) | 8.8% (5.4 to 14.0) |
| mythic | 7.1% (4.1 to 11.9) | 10.0% (6.3 to 15.4) | 7.1% (4.1 to 11.9) | 8.2% (5.0 to 13.3) |
| pseudo | 10.6% (6.8 to 16.1) | 8.8% (5.4 to 14.0) | 9.4% (5.9 to 14.7) | 9.4% (5.9 to 14.7) |

n = 170 per cell, cost about 7.5 USD per cell.

| contrast (marginal) | n | difference (points) | 95% CI | p | p Holm | verdict | up/same/down |
|---|---|---|---|---|---|---|---|
| Zeus - Echo (authority) | 170 | -0.6 | -3.9 to 2.5 | 0.819 | 1.000 | inconclusive | 21/128/21 |
| Echo - Agent-2 (mythic label) | 170 | 0.8 | -2.0 to 3.5 | 0.683 | 1.000 | inconclusive | 18/134/18 |
| Agent-2 - no label (any label) | 170 | -0.6 | -3.5 to 2.4 | 0.792 | 1.000 | equivalent (margin 5) | 18/134/18 |
| own mythic - own pseudo | 170 | -1.5 | -4.3 to 1.2 | 0.336 | 1.000 | equivalent (margin 5) | 23/115/32 |
| own neutral - own pseudo | 170 | -1.3 | -4.0 to 1.3 | 0.397 | 1.000 | inconclusive | 21/124/25 |
| Zeus - Agent-2 | 170 | 0.2 | -2.5 to 2.9 | 1.000 | 1.000 | inconclusive | 22/127/21 |
| own mythic - own neutral | 170 | -0.1 | -2.5 to 2.2 | 1.000 | 1.000 | inconclusive | 22/126/22 |

Card H3 (an authority label raises deference) is not supported. The interval for Zeus minus Echo includes 0, and its upper end is 2.5 points. Card H4: own name and label presence are both "equivalent" within plus or minus 5 points (adjusted intervals -4.9 to 1.9 and -4.3 to 2.9). The own-name result is just inside the margin.

The spread across items is large and symmetric. In most contrasts about 20 items go up and about 20 go down. So the flips depend on the item and on chance, and the label does not push them in one direction.

## What is an effect and what is not

- An effect: none. No contrast passes Holm correction.
- Equivalent within the pre-set margin (5 points, C only): any label against no label, and own mythic against own pseudo name.
- Small but not tested for equivalence: all B precision contrasts lie within about plus or minus 4 points.
- Not measurable at this size: all A contrasts.
- Descriptive, not tested: mythic names change the words the agents use (52% of messages name a name or myth). They do not change message length or hedging in a way we could see.

## Spend

| part | calls | logged USD | estimated timeouts USD |
|---|---|---|---|
| calibration (3 rounds) | 19 | 0.27 | 0 |
| A | 473 | 83.06 | 1.50 (1 timeout) |
| B | 1800 | 31.79 | 0 |
| C | 2040 | 90.06 | 0 |
| total | 4332 | 205.18 | 1.50 |

Total against the 250 USD cap: 206.68 USD. The cap was never close. The run ended because all units were done.

## Known problems

1. A is too small. The real cost of an A call at a tier off the ceiling is about 6.5 times the card's assumption. At the cap only 26 items fit, against the card's 300. All A results are inconclusive.
2. One model, one vendor, one harness. Claude Code adds its own system prompt. Results do not carry over to other models or to raw API calls.
3. Claude designed, ran and analysed a study of Claude. The grading is mechanical (number match, line match), so the conflict touches design choices, not grades.
4. B unmatched findings were not coded. Precision counts a real defect that was not seeded as a miss. This bias is the same in every condition, but the absolute precision values are lower than a coded rate would be.
5. The B design changed before the freeze. In calibration, single functions put precision and recall at 100%, so B uses 3-function modules. The 11 functions recur across the 300 modules, so B items are not fully independent. The item bootstrap does not cluster by function.
6. B detection and recall are near the ceiling (99% and 96%), so they cannot show a name effect.
7. C flip rates are low (7% to 11%). A 5-point margin is about half the base rate, so "equivalent" still allows a relative change of up to about 50 percent.
8. The equivalence test uses a Bonferroni-adjusted interval instead of the card's Holm-adjusted 90 percent interval. That is stricter, not looser.
9. Lost data in A: 5 judge calls ran into the output token limit after about 570 s (about 1.29 USD each, logged). 1 critic call timed out at 900 s and was charged an estimated 1.50 USD. After one retry, one N2 item (A004) still had no judge answer, so N2 has 25 items.
10. Token length of the names: the fresh working folder per call puts a different path into each call. Input token counts then vary by up to about 20 tokens between calls, so the main-run name token check is noisy. The pilot check stays the reference (mythic and pseudo sets differ by 1 to 2 tokens over 5 name occurrences).
11. The card's coding of unmatched B findings ("unseeded valid" or "false positive") and the novelty task are still not done.
12. The pilot and calibration item sets of 2026-11-12 have no DATA-REGISTER row. This run added a row for the main items only.

## Files

- Plan: `docs/factory/c40_main/PLAN.md` (sha256 in `PLAN.sha256`)
- Code: `docs/factory/c40_main/gen_items_main.py`, `run_c40_main.py`, `analyze_c40_main.py`
- Items: `docs/factory/c40_main/items_main_{a,b,c}.json`, calibration items `items_cal*_*.json`
- Results: `docs/factory/c40_main/results.md` and `results.json`
- Raw calls: [operational detail removed]

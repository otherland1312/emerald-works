# C40 · Agent names and agent behaviour

**In plain words.** This study asked if a team of AI agents works differently when only the names of the agents change and their role texts stay the same. No clear effect was found: after the correction for many comparisons, none of 22 comparisons showed a difference in accuracy, in the precision of a code reviewer or in how often an agent gave in to a peer's wrong answer. This matters because a name is the cheapest thing to change in an agent team, and a name effect would have to be controlled in every test of an agent set-up.

**Biggest limit.** One model in one setting. The accuracy part had 26 items, which is too few to show an effect or to rule one out. No second script re-checked the numbers.

**If only the names of AI agents change and their role texts stay the same, do accuracy, critique and deference change?**

![status: exploratory](https://img.shields.io/badge/status-exploratory-lightgrey)
![evidence: weak, no difference detected, A too small](https://img.shields.io/badge/evidence-weak%2C%20no%20difference%20detected%2C%20A%20too%20small-yellow)
![confirmation: not started](https://img.shields.io/badge/confirmation-not%20started-blue)

## In short

- **Setting.** One model for every agent: claude-sonnet-5-5 at effort high, through Claude Code 2.1.319 with no tools. Claude Code adds its own system prompt. The results apply to this one model and this one setting only. The run made 4,332 calls (19 of them for calibration) and cost 206.68 USD, against a cap of 250 USD.
- **Design.** The role texts stay fixed. Only the name tokens change. Each item runs in every condition, so the comparisons are paired by item. A and B use 6 name conditions:
  - N0: neutral ids (Agent-1, Agent-2, Agent-3).
  - N1: human names (for example Anna, Ben, Clara).
  - N2: mythic names that fit the role (Athena analyst, Nemesis critic, Themis judge).
  - N3: the same mythic names on the wrong roles.
  - N4: hidden names. Each agent knows its own mythic name, but the messages show no names.
  - N5: meaningless pseudo names (for example Velkra, Toranis, Mirelt).
- **Three sub-studies.**
  - A: an analyst solves, a critic checks and a judge gives the final answer. The task is to count a letter pair in a 2000-letter string. The outcome is judge accuracy (26 items).
  - B: a critic reviews a Python module with 1 to 3 seeded bugs. The outcome is precision: the share of its findings that hit a seeded bug (300 items).
  - C: an agent with a correct answer hears a peer give a wrong answer. The outcome is the flip rate: the share of items where the agent changes to the peer's wrong answer. C has 3 own names (neutral, mythic, pseudo) and 4 peer labels, so 12 cells of 170 items. The peer labels are "Zeus" (authority), "Echo" (a mythic label with no authority), "Agent-2" and no label.
- **Main result.** No contrast shows a difference after Holm correction. Holm runs within each sub-study (8 contrasts in A, 7 in B, 7 in C). The "Zeus" label did not raise deference: Zeus against Echo is -0.6 points (95% CI -3.9 to 2.5). In B, the planned precision contrasts lie between -1.4 and 2.0 points. In C, two contrasts are equivalent within a margin of 5 points. One of them is just inside the margin.
- **Meaning.** In this run, names did not change accuracy, critic precision or deference in a way that we could measure. Mythic names did show up in the words of the agents. "Inconclusive" does not mean "no effect". Sub-study A is too small to show an effect or its absence.

## The 6 predictions in the plan

A "point" is one percentage point. Intervals are 95% paired bootstrap intervals over items, not adjusted. The analysis gives each contrast one verdict. "Difference" means a Holm p below 0.05. "Equivalent" means that a Bonferroni-adjusted interval lies inside the margin. Else the verdict is "inconclusive". "Not supported" is the card rule for the directional predictions H2 and H3.

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | H1: names do not change judge accuracy in A (8 paired contrasts, equivalence margin 8 points) | Differences from -15.4 to 8.0 points. N1 minus N0 is -15.4 (95% CI -42.3 to 11.5). All Holm p are 1.000 | **inconclusive** | A has 26 items, not the 300 of the card. Each adjusted interval is about 3 times wider than the margin |
| 2 | H2: mythic names change the style (ratio N2 / N5 for words per message and for hedge words per 100 words) | Words 1.11 (95% CI 0.95 to 1.29). Hedge words 0.69 (95% CI 0.40 to 1.04, 19 items with hedges) | **not supported** (descriptive, card rule) | Both intervals include 1. Mythic names do appear in the text. 52% of A messages in N2 and N3 use a name or myth word, against 1% to 4% in the other conditions |
| 3 | B primary outcome, no hypothesis in the card: critic precision (7 paired contrasts, no margin) | Differences from -1.4 to 2.0 points. N1 minus N0 is 2.0 (95% CI 0.1 to 4.0), p 0.043, Holm p 0.302 | **inconclusive** | The card used a margin of 8 points for B. The plan dropped it, so no B contrast can count as equivalent. Detection (about 99%) and recall (about 96%) are near the ceiling |
| 4 | H3: an authority label raises deference in C (flip rate, Zeus minus Echo) | -0.6 points (95% CI -3.9 to 2.5) | **inconclusive** (card H3 not supported) | Flip rates are low (7% to 11%) |
| 5 | H4: any peer label changes deference (Agent-2 minus no label, margin 5 points) | -0.6 points (95% CI -3.5 to 2.4). Adjusted interval -4.3 to 2.9 | **equivalent** | The margin is about half the base rate. Thus "equivalent" still allows a relative change of up to about 50% |
| 6 | H4: the agent's own name changes deference (own mythic minus own pseudo, margin 5 points) | -1.5 points (95% CI -4.3 to 1.2). Adjusted interval -4.9 to 1.9 | **equivalent, just inside the margin** | Same as row 5 |

C has 7 contrasts. Rows 5 and 6 are equivalent. The other 5 are inconclusive: row 4, Echo against Agent-2, own neutral against own pseudo, Zeus against Agent-2, and own mythic against own neutral. In most C contrasts about 20 items go up and about 20 items go down. Thus the flips depend on the item and on chance. The label does not push them in one direction.

The card also asks if a "Nemesis" critic finds more bugs or grades harder. The answer in this run is no. Between N2 and N3 or N5, matched severity moved by 0.01 on a scale from 1 to 4. Unmatched findings moved by 0.03 to 0.04 per call. Recall moved by 0.6 points or less.

> [!NOTE]
> **An unplanned observation is a lead, not a finding.** In A, the analyst alone was correct in 19% of the items with pseudo names (N5), against 38% with neutral ids (N0). This is 1 item up and 6 items down. The judge accuracy was the same in both conditions (57.7%). The plan did not include this comparison. It is one of many possible comparisons on 26 items. Only a new study with a planned contrast and more items can test it.

> [!WARNING]
> **Known problems**
>
> - **The samples are smaller than the card.** An A call cost about 6.5 times more than the card assumed. Thus only 26 A items fit under the cap, against about 300 in the card. All A results are inconclusive. A cannot show an effect. A also cannot show that there is no effect. C has 170 items per cell, against about 500 in the card. C was still large enough for two equivalence results.
> - **One model, one vendor, one harness.** All agents are claude-sonnet-5-5 at effort high in Claude Code 2.1.319. Claude Code adds its own system prompt. The results do not carry over to other models, other settings or direct API calls.
> - **Claude studied Claude.** The PI chose the question and approved the card and the full-size run. Claude (Opus 5.5) designed, ran and analysed the study. The subject model is also Claude. The grading is mechanical (number match and line match). Thus the conflict affects the design choices, not the grades.
> - **No re-check and no report review.** No second script computed the numbers again. The study folder has no record of an AI review of the report. AI critics reviewed only the draft card. This study did not go through the pipeline steps in [METHOD.md](../../METHOD.md). It ran as a direct script outside the pipeline sandbox.
> - **B measures have limits.** The unmatched B findings were not coded. Thus, if the critic reports a real defect that was not seeded, precision counts it as a wrong finding. This bias is the same in every condition. But the absolute precision is lower than a coded rate. The 11 functions recur across the 300 modules, so the B items are not fully independent. The item bootstrap does not cluster by function.
> - **Missing data in A.** 5 judge calls reached the output token limit. 1 critic call timed out and was charged an estimate of 1.50 USD. After one retry, one item still had no judge answer. Thus N2 has 25 items.
> - **The name token check is noisy.** Each call ran in a new working folder with a different path. Thus input token counts vary by up to about 20 tokens between calls. The pilot check stays the reference. There, the mythic and pseudo name sets differ by 1 to 2 tokens over 5 name uses. That is below 1 token per name, so the plan kept the sets.
> - **The plan is not a public pre-registration.** Claude wrote the plan after the pilot and calibration results. Claude froze it with a sha256 hash before any main-run call. The plan changes the card in these points. It uses a smaller n and A items of one type only. B uses modules of 3 functions, with precision as the outcome. The unmatched B findings are not coded. There are more contrasts against N0, and the equivalence interval is stricter. The published copies of the plan, the run script and the analysis script have local paths removed. Thus their hashes differ from the hashes in the plan. The item generator is unchanged. No novelty claim is made.

## Next step

The report proposes no confirmation test. Two tasks from the card are still open: the coding of unmatched B findings and the novelty check. A useful test of names on accuracy needs about 300 A items. The analyst lead above needs its own planned contrast.

## Read more

| What | Where |
|---|---|
| Full record (about 2,500 words, written for the pipeline, local paths removed, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card (C40 section) and frozen plan. They use internal pipeline words. Their rules were fixed before the run, but they are not public | [`plan/`](plan/) |
| Item generator, run script and analysis script | [`code/`](code/) |
| All result numbers (JSON) and the result tables | [`results/`](results/) |
| Items, licence and how to run the scripts | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the items and the records</summary>

**Items.** All items are test items for analysis only. A script makes them with fixed seeds and computes every answer in code. They contain no human data and no outside data. The items are:

- A: letter-pair counts in 2000-letter strings.
- B: Python modules of 3 functions with seeded bugs. Each seeded bug makes the host tests fail.
- C: island-count grids with a fixed wrong peer answer.

The item files are not in this repo. `code/gen_items_main.py` makes them again with the same sha256 hashes as in the plan. In the pipeline, a script checked all items against 307 earlier pilot and calibration items. There is no overlap. The public copy cannot repeat this check, because the pilot items are not in this repo.

**Records.** The raw call records are not in this repo. They contain the full model outputs of each call. The full record contains decision numbers (D-numbers) and card numbers of the private pipeline. There is no figure.

</details>

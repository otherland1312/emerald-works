# C39 · Agent message counts of three vendors

**In plain words.** The study card asked if AI agents from different vendors need different numbers of steps, tokens and money on the same benchmark problems. That question could not be answered, because the analysis could read only the message records. On the narrower question of message counts, claude-sonnet-4 and o3 wrote about the same number of messages (within a factor of 1.5, averaged over two prompt variants). The cost question matters for the choice of a model for agent work, and it is still open: a message count is not effort, tokens or cost.

**Biggest limit.** 24 problems with one run per vendor and prompt variant. All problems were used, so nothing is left to confirm the result on.

**On the same benchmark problems, do AI agents from different vendors write different numbers of messages?**

![status: exploratory](https://img.shields.io/badge/status-exploratory-lightgrey)
![evidence: weak, 24 problems, no holdout](https://img.shields.io/badge/evidence-weak%2C%2024%20problems%2C%20no%20holdout-orange)
![confirmation: needs new data](https://img.shields.io/badge/confirmation-needs%20new%20data-blue)

## In short

- **Changed question.** The study card asked about steps, tokens and cost per problem. Only the message records were available to the analysis. Thus this page answers a narrower question: how many messages each agent wrote.
- **Data.** AutumnBench Experiments, a public deposit of AI agent runs on puzzle-like problems. It has 24 problems: 3 challenge types in 8 environments. The types are change detection (CD), masked-frame prediction (MFP) and planning. Each vendor has one model: claude-sonnet-4 (Anthropic), gemini-2.5-pro (Google) and o3 (OpenAI). A cell is one vendor, prompt variant and problem. Each cell has one run. Two prompt variants were analysed. Both allow only one action per step.
- **Measure.** The number of assistant messages per run. For each pair of vendors and each problem, the study takes the log of the ratio of the two counts. It averages over the two prompt variants and then over the 8 environments. A log ratio of 0 means equal counts. For "claude-sonnet-4 over o3", a negative value means that claude-sonnet-4 wrote fewer messages.
- **Main result.** claude-sonnet-4 and o3 wrote about the same number of messages. The log ratio is -0.09 (90% CI -0.29 to 0.11). This interval lies inside the planned bound of a factor of 1.5. This holds for the average over the two prompt variants, which are not shown to agree. Per variant the result is inconclusive.
- **Gemini and the prompt variants.** For the pairs with gemini-2.5-pro, the two prompt variants do not agree. This probably reflects one shift in the Gemini counts between the variants. The cause is unknown. A cut-off Gemini run is one untested possibility.
- **Meaning.** The message count is not effort, tokens or cost. claude-sonnet-4 wrote much more visible text than o3, counted in characters (log ratio 1.91). The hidden reasoning of o3 is not in the records. Under a one-action-per-step rule, message counts may simply follow the number of game actions.

## The 4 predictions in the plan

All intervals are on the log ratio of message counts. The bound is plus or minus the natural log of 1.5. "Adjusted" means Benjamini-Hochberg within its family of tests.

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | claude-sonnet-4 and o3 differ in message count (two-sided). Falsified if the 90% interval lies inside the bound | -0.09 (95% CI -0.34 to 0.16, adjusted p 0.96). 90% CI -0.29 to 0.11, inside the bound | **falsified: equal within a factor of 1.5 (average of both variants)** | Per variant the result is inconclusive. Keeping the 2 empty runs in the data, as zero messages, moves the value to -0.01 |
| 2 | The weakest vendor on a type writes more messages there than the strongest | Not tested | **not tested** | It needs the score data, which were not available to the analysis |
| 3 | The log ratio of each pair is the same under both prompt variants (inside the bound) | claude-sonnet-4 and o3: 90% CI of the difference -0.49 to 0.31. claude-sonnet-4 and gemini-2.5-pro: difference 0.55 (90% CI 0.24 to 0.86). gemini-2.5-pro and o3: -0.66 (90% CI -0.96 to -0.36) | **inconclusive for claude-sonnet-4 and o3. Not the same for the pairs with Gemini, size unresolved** | The Gemini intervals exclude 0, but each crosses the bound. The two Gemini differences are linked by construction. They show one shift in the Gemini counts, not two findings |
| 4 | Server actions per assistant message are the same for claude-sonnet-4 and o3 | Not tested | **not tested** | The server logs were not available to the analysis |

Two results by challenge type pass the correction, but neither is clearly beyond run-to-run noise:

- **MFP, claude-sonnet-4 and o3.** -0.11 (95% CI -0.31 to -0.03, adjusted p 0.035). The value lies inside the run-to-run noise band of 0.17. That band carries a tag. An earlier re-check matched it. The last re-check could not compute it, because no prompt file was available.
- **CD, claude-sonnet-4 and gemini-2.5-pro.** 0.36 (95% CI 0.14 to 0.58, adjusted p 0.035). The value lies outside the noise band, but the lower end of the interval lies inside it. This result averages the two variants, which do not agree for this pair.

The difference between types is not significant for either pair. Thus neither result is read as an effect of the type.

> [!WARNING]
> **Known problems**
>
> - **Most of the card question is open.** Token use, cost, scores and the server logs were not read. "Not tested" does not mean that the deposit has no token data. The pipeline gave the analysis only the message records.
> - **Very small data.** There are 24 problems, 8 environments and 1 run per cell. All 24 problems were used. There is no holdout, so every result is in-sample. A confirmation needs new data. The bound of a factor of 1.5 is wide.
> - **Two empty runs.** One Gemini run and one o3 run are empty. The Gemini cell was flagged as cut off before the analysis. This could not be checked without the server logs.
> - **The run-to-run noise is estimated indirectly.** The deposit has no repeated runs. The plan treats the two variants of the MFP problems as repeats, because the deposit records the same prompt file hash for both. No prompt file was available to check this.
> - **The re-check did not pass overall.** A second script computed the numbers again from the plan. Every number of the main result matches. 19 of 229 key numbers differ, among them the noise band. The causes are files that were not available and rules that the plan left open. The re-check is a code check, not a replication. Both scripts follow the same plan and the same random seed.
> - **Claude studied Claude.** The analysing model is Claude. An Anthropic model is one of the three vendors in the data. All three vendors are reported, and no vendor is ranked. The measure is a mechanical count, but the conflict can still affect the design and the reading of the results.
> - **Memorisation.** The risk is low for message counts. No score was read.
> - **The plan is not a public pre-registration.** One rule for a secondary test came after the re-check. No claim rests on that test. No novelty claim is made.

## Next step

The report proposes no confirmation on this deposit, because no part of it is unused. Each main result needs a new deposit with the same vendors and prompts, at least 8 environments and 24 problems. Repeated runs per cell would give a direct estimate of the run-to-run noise. The question about effort, tokens and cost waits for the Lab C experiment pack.

## Read more

| What | Where |
|---|---|
| Full record (written for the pipeline, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script, re-check script and plot helper | [`code/`](code/) |
| All result numbers, null-model results, setup tables and 1 figure | [`results/`](results/) |
| Interpretation and convergence | [`audit/claims/`](audit/claims/) |
| Data source and licence | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the data and the figure</summary>

**Data.** Anonymous, AutumnBench Experiments, Zenodo 2025, [doi 10.5281/zenodo.17728515](https://doi.org/10.5281/zenodo.17728515), CC BY 4.0. The Zenodo record lists the creator as "Anonymous". The analysis used version 3 and only the message records. This repo does not include the data.

**Figure.** `results/figures/h1_dp_ao_hist.png` is a histogram of the per-problem log ratio of message counts, claude-sonnet-4 over o3. The axis label says "step ratio". The values are log ratios of message counts. Most problems lie a little below 0. A few problems lie far to the right.

</details>

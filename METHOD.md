# How the pipeline works

The Research Factory is the AI pipeline that makes each study. A study goes through eight steps.

| Step | What happens |
|---|---|
| 1. Question | A study card gives the question, the data and what counts as an answer. |
| 2. Data | The pipeline fetches the dataset from its public deposit and records its licence. It splits the player ids once, at random, into an exploration part and a sealed confirmation part. |
| 3. Plan | The analysis plan sets the predictions, tests and decision rules before the main analysis. AI critics review it. |
| 4. Analysis | The analysis script runs in a sandbox with no network. It uses the exploration part only. |
| 5. Re-check | A second AI writes a separate script from the plan. The pipeline compares the key numbers of both scripts. |
| 6. Interpretation | AI roles write and review the claims in several rounds. Each claim must point to registered numbers. |
| 7. Report | A writer turns the claims into a report. A final AI review can send the study back to analysis. |
| 8. Confirmation | The pipeline tests the main predictions once, with fixed rules, on the sealed part. |

> [!NOTE]
> C39 used all 24 problems of its deposit, so it has no confirmation part.

> [!NOTE]
> C40 is a controlled experiment with live model calls, not a study of a data deposit. It ran as a direct script outside the pipeline sandbox. It had no data split, no re-check script and no interpretation rounds. Its SUMMARY lists these limits.

> [!NOTE]
> **Split (step 2).** All plays of one id stay on one side. One person with two ids can be on both sides.
>
> **Plan changes (step 3).** The report lists each later change to the plan as a deviation. In B20, some rules were set later, while results were visible.
>
> **Re-check (step 5).** The report labels each number that does not match, wherever it cites it. The re-check is a code check, not an independent replication. Open choices can become aligned between the two scripts during review.
>
> **Late numbers (step 7).** Numbers added after the final review have a label that says so.

## Reviews

An AI critic reviews most steps. The access step and the writing step have no reviewer. The final report gets two AI reviews. One reviewer knows the project rules. The other reviewer reads the work fresh. An adjudicator then compares both reviews.

> [!WARNING]
> These are AI reviews, not peer review. AI reviewers can be too positive.

## Decisions by the PI

The pipeline stops and asks the PI at each real choice. Examples are a licence question, a budget, or whether to continue after repeated failed reviews. The full report logs each decision.

## The re-checks study by study

A re-check passes only if it computes every key number. No re-check passed in full.

| Study | What the second script found | Main number |
|---|---|---|
| B22 | 63 of 512 key numbers differ, 2 not computed again | matches |
| B20 | 125 of 139 key numbers match | matches |
| Q04 | 132 of 253 match, 17 differ, 104 not computed again | matches |
| B36 | 125 of 219 match, 94 not computed again, the networks were not trained again | matches |
| C39 | 19 of 229 key numbers differ | matches |
| B33 | not comparable, see below | carries a "differs" tag |
| C40 | no second script | not re-checked |

**The B33 re-check compared different data.** The B33 report counts 220 of 235 key numbers as not confirmed. The first re-check runs left out every play with a rating that is not a whole number, and that is 55% of the plays. The main analysis kept these plays. So the two scripts worked on different data, and a mismatch shows neither that a number is right nor that it is wrong. 90 of the 220 numbers differ, all from these first runs. The other 130 were not computed again. Later runs show no number that differs, but each left more than 100 key numbers not computed. A new re-check on the same plays as the main analysis is planned. Its result is open.

## Limits

- The re-check script comes from the same plan. It can miss the same problems.
- An AI pipeline can write fluent text with weak content. The labels on numbers that are not confirmed and the deviation lists help readers check this.
- Each full report gives the study cost at the end. B20 cost about 155 USD at list prices.

## Glossary

The full reports are pipeline records. They use these terms.

| Term | Meaning |
|---|---|
| Card | The study question and its scope. |
| Lab | A group of studies on one theme. Lab B studies human behaviour (mood and choices). Lab C studies AI agents. |
| Lab head | The AI role that plans a group of studies and asks the PI for decisions. |
| Critic | The AI role that reviews each step. It can ask for a revision (REVISE). |
| Builder | The AI coding sessions that maintain the pipeline code for the PI. The PI reviews and accepts their changes. |
| D-numbers, decision numbers | Entries in the pipeline decision log. |
| Run ids (`r2026...`) | One sandbox run each. They link the record to the pipeline log. |
| Re-derivation | The re-check script of step 5. |
| Tagged number, carried tag | A key number that the re-check did not confirm. It has a label wherever it is cited. |
| Primary and alternative reading | Two readings of an open data rule. The report gives both. |
| Stage names (2-data, 5-analysis, 9-paper-review) | The steps above. |
| Limitations found by the factory | Critic findings from all rounds, also early pilot rounds. Some numbers there come from those rounds and were replaced later. |

## Statistics words in the summaries

The front page leaves these words out. The summaries use them.

| Term | Meaning |
|---|---|
| Gain, nats per rating | How much better one model predicts than another. It is the mean difference in log score per rating. The unit is the nat (natural log). 0 means equal, and higher is better. |
| CI | Confidence interval. A range around a number that shows how uncertain it is. Each summary gives its type (95% or 90%). |
| Contrast | One comparison of two conditions, for example mythic names against neutral ids in C40. |
| Holm correction | A rule that makes each test stricter when a study runs many tests. C40 and Q04 use it. C39 uses the Benjamini-Hochberg rule for the same purpose. |
| Log ratio | The natural log of the ratio of two counts. 0 means equal counts. C39 uses a bound of plus or minus the log of 1.5, which is a factor of 1.5. |
| Equivalent | The whole interval lies inside a margin that the plan fixed. |
| Inconclusive | The data show neither a difference nor equivalence. It does not mean "no effect". |
| Calibration, PIT | A check if the predicted probabilities fit what happened. The PIT (probability integral transform) checks the shape of the predicted distribution. |

# B36 · A learned person latent against the individual model

**In plain words.** The study asked if a small neural network that learns its own summary of each player id predicts the next mood rating better than the hand-built individual model of B22. It does not: this network predicted worse. This matters because a learned model must beat the simple formula before it can replace it, and this one did not.

**Biggest limit.** The network also failed the checks with known answers. It lost to the individual model on ratings that this model itself generated, and it did not find structure that was planted in simulated data. So the result is about this one network, not about learned models in general.

**Does a person summary learned with a JEPA objective predict the next mood rating better than the individual model of B22?**

![status: exploratory](https://img.shields.io/badge/status-exploratory-lightgrey)
![evidence: weak for most claims, moderate for 2](https://img.shields.io/badge/evidence-weak%20for%20most%20claims%2C%20moderate%20for%202-orange)
![confirmation: not started](https://img.shields.io/badge/confirmation-not%20started-blue)

> [!NOTE]
> **B36 uses the same deposit, the same split rule and the same number of test ids as [B22](../b22-new-id-mood-prediction/SUMMARY.md).** It rebuilds the B22 models H and P with the exact B22 method. H then gives the same gain over P as in B22 (0.618 nats per rating). This is a check of the set-up, not a confirmation of B22. Read B22 first.

## In short

- **Data.** Players of the Great Brain Experiment app played a short gambling game on their phones. Each play has 30 choice trials and 12 happiness ratings on a scale from 0 to 100. B36 uses the first play of each id, from the exploration part only. A fixed hash split the ids into training ids and test ids. The main gains are on 10,159 test ids.
- **Models.** **H** is the individual model of B22. **P** is its population model. **J** is a small neural network. It learns a summary of each id (a latent of size 8) with a JEPA objective. It predicts its own later summary, not the ratings. A separate readout (the probe), trained on the frozen summary, then turns it into a rating prediction. **C** is the same network, trained directly on the ratings. **F** is H plus a rule for ratings at the scale ends and ratings left at the slider start. The **gain** is the mean difference in log score per rating, in nats. Higher is better.
- **Main result.** J predicts the next rating worse than H. The gain of J over H is -0.36 nats per rating (95% CI -0.37 to -0.35). The plan predicted that J beats H. C does better than J but still worse than H.
- **The network also failed the checks with known answers.** On ratings that H itself generated, J lost to H by 0.32 nats per rating (not re-checked). J and C did not find structure that was planted in simulated data, at either planted level. Thus the result is about this network, trained with numpy on CPU with a latent of size 8. It does not show that learned person summaries are worse in general.
- **Meaning.** This network, built and trained this way, did not beat the formula. The rule for the scale ends and the slider start helps H clearly (0.36 nats per rating). The study cannot separate mood from slider habits.

## The 9 predictions in the plan

All intervals are 95% bootstrap intervals over ids. The equivalence bound of the plan is plus or minus 0.02 nats per rating. All main contrasts use 10,159 test ids.

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | J beats P (mean gain of J over P above 0) | 0.26 (95% CI 0.25 to 0.27) | **met** | This is less than half of the gain of H over P (0.618). The individual information can be slider habits, not mood |
| 2 | J beats H (mean gain of J over H above 0). This is the primary number | -0.36 (95% CI -0.37 to -0.35). The upper end is below 0, so the plan's test rejects "J beats H" | **failed** | J also lost to H on ratings that H generated (-0.32, not re-checked). Thus the result is about this network only. The PI prior expected -0.05 to 0.03 |
| 3 | J beats C (mean gain of J over C above 0) | -0.21 (95% CI -0.22 to -0.20) | **failed** | With the spread between training seeds, the interval is -0.27 to -0.15 (not re-checked). The size depends on the seed |
| 4 | C beats H (mean gain of C over H above 0) | -0.148 (95% CI -0.155 to -0.142) | **failed** | C found no planted structure at either level. Thus this does not show that a learned model cannot beat the formula |
| 5 | JF beats F. JF is J with the same end and slider-start rule as F | -0.22 (95% CI -0.22 to -0.21) | **failed** | The plan forbids a reading about slider habits here, because JF found no planted structure at the smaller level |
| 6 | The advantage of J over H grows with ratings seen (mean per-id slope above 0) | -0.011 per rating seen (95% CI -0.013 to -0.0089) | **failed** | The slope mixes changes in J with the sharpening of H |
| 7 | J beats an untrained network R (mean gain of J over R above 0) | 0.27 (95% CI 0.26 to 0.28) | **met** | The individual information can be slider habits, not mood |
| 8 | J is calibrated: 50% coverage within 0.48 to 0.52, 90% coverage within 0.88 to 0.92, PIT maximum deviation at most 0.01 | 50% coverage 0.65 (95% CI 0.64 to 0.65). 90% coverage 0.924 (95% CI 0.921 to 0.927). PIT maximum deviation at least 0.043 | **not met: J over-covers** | The check uses a mix of 5 training seeds. This mix is wider than each seed. Coverage per seed was not computed. H is not shown calibrated either |
| 9 | CF beats F. CF is C with the same end and slider-start rule as F | -0.100 (95% CI -0.104 to -0.095) | **failed** | The plan forbids a reading about slider habits here, because CF found no planted structure at the smaller level |

All claims are exploratory. The pipeline rates two claims as moderate: the gain of F over H and the calibration result for J. It rates all other claims as weak. The PIT (probability integral transform) checks if the predicted distribution has the right shape.

More results from the report:

- **The rule for scale ends and slider start.** F beats H by 0.36 nats per rating (95% CI 0.35 to 0.37). Of all test ratings, 0.069 are at a scale end and 0.22 are left at the slider start.
- **Before any rating.** J is already 0.12 nats per rating behind P before it sees a rating. This points to a fault in the readout or the fit, but does not show it.
- **Where J loses.** On ratings at the scale ends, J loses 0.74 nats. On the other ratings it loses 0.29. In the early app designs J loses 0.47, in the later designs 0.30. Design is tied to the slider-start rule, cohort and devices. Thus this is a description, not a cause.
- **Spread over ids.** The median gain of J over H per id is -0.24. The 10th percentile is -0.91 and the 90th percentile is 0.09. 0.20 of the ids have a positive gain. With 11 ratings per id, most of this spread can be noise.
- **Seed mix scored as one prediction.** When the 5 seeds are scored as one mixed prediction, J over H is -0.33. This number has no interval.

> [!WARNING]
> **Known problems**
>
> - **The note at the top of the full report is out of date.** The pipeline wrote it automatically. It says that 102 of 219 key numbers are not confirmed, with 1 that differs and 101 that were not computed again. The latest re-check record (3285) computed 125 of 219 key numbers again, and all of them match. It did not compute the other 94. The one "differs" tag is on the size of the leakage refit subset. It is an old tag from an earlier re-check with a loader fault, not a real mismatch. The Method section of the full report explains this. An editor's note in the full report says the same. A re-check counts as passed only if it computes all key numbers, so the pipeline still counts this re-check as not passed.
> - **The re-check is a code check, not a replication.** The second script read the saved per-rating scores of the analysis run. It used the same bootstrap seed. It checks the arithmetic, not the network fit. It did not train the networks again. Thus the simulation checks, the seed intervals, the leakage refit and the frozen-summary check were not re-checked.
> - **The networks failed both simulation checks.** J lost to H on ratings that H generated (-0.32). J and C found no planted structure at either level, and JF and CF none at the smaller level. The planted effects were also smaller than planned (0.014 and 0.025 against 0.02 and 0.04 nats). Every loss of a learned model in this study is about this network, this budget and this latent size.
> - **The intervals leave out the seed spread.** The spread of J over H between the 5 training seeds (SD 0.050) is larger than the equivalence bound. With this spread, the interval is -0.40 to -0.31. This interval is not in the plan and was not re-checked. It still lies below 0.
> - **The calibration result is for the seed mix.** The log score of J is a mean over seeds, but the calibration uses the mix of the 5 seeds. A mix is wider than each seed when the seeds disagree. This can cause part of the over-coverage. The 50% coverage of H (0.523) is also just outside its band, and the PIT upper bound of H is 0.013.
> - **An open fork in the analysis.** In an earlier analysis round, a stop rule of the plan fired. The records do not say which rule, or if a test score of a learned model was seen before the stop. After this, one round read the B22 plan, code and report, so that P and H match B22 exactly.
> - **Mood or slider habit.** The comparisons cannot separate mood from how an id uses the slider (scale ends, slider start, spread).
> - **Possible overlap of people.** The same person can have more than one id. On 4,403 test ids whose profile does not occur among the training ids, J over H is -0.37. The difference to all test ids is 0.0082 (95% CI -0.0026 to 0.019). The upper end is just under the bound, so this check is borderline. It scored the models again but did not train them again.
> - **Fits and process.** The fits of H and P stopped at the iteration cap of the B22 run, close to but not at the optimum. The AI paper review gave 12 REVISE verdicts, and the study went back for one analysis round. 6 earlier verdicts came from a pipeline bug. Some network details and simulation seeds were set by the analysis script, before the data was seen. The plans are not public pre-registrations. No novelty claim is made. The method follows published JEPA, BYOL and VICReg work.

## Next step

The confirmation part of the data stays locked. The pipeline has not used it. The report proposes 4 confirmation tests. Three use the locked part: J against H with the seed spread in the interval, J against C, and calibration with coverage per seed. One test of the gain of F over H needs a different open dataset with a rating slider. A test of J against H on the locked part can only speak about this network. A test of learned against hand-built person summaries in general needs a new network that passes both simulation checks, with a new plan that the PI approves.

## Read more

| What | Where |
|---|---|
| Full record (written for the pipeline, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script, re-check script and plot helper | [`code/`](code/) |
| All result numbers and 1 figure | [`results/`](results/) |
| Interpretation rounds and convergence | [`audit/claims/`](audit/claims/) |
| Data source and licence | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the data and the figure</summary>

**Data.** Rutledge et al., Great Brain Experiment risky decision and happiness task, Zenodo record 4421847, CC0 1.0. It is the same deposit as Dryad doi 10.5061/dryad.prr4xgxkk. B20, B22 and B33 used the same deposit and only its exploration part. This repo does not include the data.

**Model.** The happiness model follows Rutledge, Skandali, Dayan and Dolan (2014), A computational and neural model of momentary subjective well-being, PNAS 111(33), 12252-12257.

**Figure.** The figure in `results/figures/` shows one value per test id (10,159 ids). No figure shows the data of a single id.

| Figure | What it shows |
|---|---|
| `hist_gain_JH.png` | Histogram of the mean gain of J over H per id, over 1 to 11 ratings seen. Most ids lose. The distribution has a long left tail. 0.20 of the ids gain. |

</details>

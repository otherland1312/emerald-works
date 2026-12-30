# B33 · Mood prediction for a new device

**In plain words.** The study asked how much a model that learns from the earlier mood ratings of a new device gains over one model for all devices, and if its predictions are calibrated. The individual model predicts better, on 14,171 test devices, but a model that learns only the usual level and the spread of each device's ratings already gets 0.84 of that gain. This matters because level and spread can be a slider habit, so the study does not show that the model learns how mood reacts to wins and losses.

**Biggest limit.** The re-check compared different data. The report counts 220 of 235 key numbers as not confirmed, but this count says little. The first re-check runs left out every play with a rating that is not a whole number, and that is 55% of the plays. The main analysis kept these plays. So a mismatch shows neither that a number is right nor that it is wrong. A new re-check on the same plays as the main analysis is planned. Its result is open.

**For a new device, how much does an individual happiness model gain over a population model in predicting the next mood rating, and are its predictions calibrated?**

![status: exploratory](https://img.shields.io/badge/status-exploratory-lightgrey)
![evidence: weak, most numbers not confirmed by the re-check](https://img.shields.io/badge/evidence-weak%2C%20most%20numbers%20not%20confirmed%20by%20the%20re--check-orange)
![confirmation: not started](https://img.shields.io/badge/confirmation-not%20started-blue)

> [!NOTE]
> **B33 uses the same deposit and a similar question as [B22](../b22-new-id-mood-prediction/SUMMARY.md).** It is not an independent check of B22. Both studies use the exploration part of the same data and the same pipeline. B33 adds tail and PIT-bin bounds for calibration, a split by rating format, a check for the slider start, a model that ignores the game (climatology) and a check that gives each device the ratings of another device. Several main numbers are close to B22, for example the pooled gain and the rise from 0.44 to 0.74. This is expected from the shared data. It is not a confirmation. B33 has a weaker re-check than B22. Read B22 first.

## In short

- **Data.** Players of the Great Brain Experiment app played a short gambling game on their phones. Each play has 12 happiness ratings on a slider from 0 to 100. The page calls each id a device. The deposit does not say if an id is a device or an account. B33 uses the first play of each device that is in the deposit. A fixed hash split the devices into training devices and test devices. All gains are on 14,171 test devices.
- **Models.** The **population model P** uses no ratings from the current play. The **individual model H** updates on the ratings that the device gave earlier in the same play. The **gain** is the mean difference in log score per rating, in nats. Higher is better. **Model I** makes only the rating level and the spread of each device individual. **k** is the number of ratings seen so far in the play.
- **Main result.** H beats P. The widened 95% interval of the pooled gain is 0.62 to 0.64 nats per rating. The gain grows from 0.44 after 1 rating to 0.74 after 11 ratings. Model I already gets 0.84 of the gain of H, summed over 1 to 11 ratings seen.
- **The size depends on choices.** The main result uses a normal likelihood, cut off at the scale ends. Under a logit-normal likelihood the gain is 0.91. The slider can give ratings with decimals. Plays with only whole-number ratings gain 0.87, other plays 0.43. P is a weak baseline: climatology, the plain distribution of ratings in the training devices, beats P by 0.064. B33 did not test a stronger population model, for example a rule that expects the last rating again.
- **Meaning.** An individual model predicts the next slider position of a new device better. Most of this is the level and spread of each device's ratings. This can be a slider habit or a stable mood level. The study does not show that the model learns how mood reacts to wins and losses. The calibration checks are inconclusive.

## The predictions in the plan

The widened interval also counts the extra spread from refitting the population model. It never gets narrower than the plain bootstrap interval. All intervals are 95%. The calibration bounds are in the study card ([`plan/card.md`](plan/card.md)). In percentage points they are: 90% coverage within 2.5, 50% coverage within 5, each tail within 1.5, each of 10 PIT bins within 2.

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | H beats P, pooled over 1 to 11 ratings seen. The plan counts this as falsified only if the upper bound of the widened interval is at or below 0 | 0.62 to 0.64 nats per rating. Both bounds are above 0. Bootstrap p 0.0005, the smallest value the bootstrap can give | **met** | The plan's test is weak: it fails only if the whole interval is at or below 0. The pooled gain carries a "differs" tag, although the latest comparison matched it. No re-check record in the report covers the interval bounds |
| 2 | The gain grows with ratings seen, also with the target fixed at the last rating | Slope 0.026 per rating (0.024 to 0.028). Fixed target 0.049 (0.047 to 0.051). P stays flat | **met** | The fixed-target slope mixes the number of ratings with how recent the last rating is |
| 3 | Before any rating (k = 0), the plug-in model N scores worse than P and fails calibration. N is an individual fit that ignores the spread between devices | -1.85 nats per rating against P (-1.92 to -1.77). 90% coverage 0.55, 50% coverage 0.18, U-shaped PIT | **met** | This was expected for a model that is too narrow |
| 4 | H beats N when 1 to 5 ratings are seen | Positive, interval above 0 | **direction only** | The gain is too large per rating. It probably comes from a floor on the probabilities. Thus the report does not cite the value |
| 5 | H and P are calibrated within the bounds at every k | Neither passes at every k. H passes at 1 value of k, fails at 1 and is inconclusive at the others | **failed, approximation-sensitive** | Many ratings sit where the slider handle starts (0.23 and 0.21 of the ratings in design versions 1 to 2 and 3 to 5) or at the scale ends (0.076). A normal model cannot fit these point masses. Thus the reading is inconclusive |
| 6 | H beats the model with an individual level and time trend (I+T) | Positive, interval above 0 | **positive, value not cited** | The pipeline made no claim for this result, so the report gives no value. I+T gets 0.88 of the summed gain |
| 7 | An individual weight on random gamble outcomes adds gain | Positive, interval above 0 | **positive, value not cited** | Same as row 6. No re-check implemented the I-type models |

All claims are exploratory and weak. The PIT (probability integral transform) checks if the predicted distribution has the right shape.

More results from the report:

- **Design versions.** The gain is 0.74 in design versions 1 and 2 and 0.57 in versions 3 to 5. Within each rating format a smaller gap stays. The versions differ in trial design, calendar time and app population. Thus this is a description, not a cause.
- **Slider start.** The plan expected the gain to shrink without devices that often leave the slider where it starts. The opposite happened: the gain grew, to 0.99 in the older versions and 0.78 in the later ones. This check removed about half of each group. Thus it also selects on engagement.
- **Spread over devices.** 0.86 of the devices gain. The median gain per device is 0.46 nats. The 10th percentile is -0.063 and the 90th percentile is 1.56.
- **Leakage check.** When each device gets the ratings of another device, the score falls to -1.13 against P (-1.17 to -1.10). There is no sign of gross leakage.
- **Robustness.** The gain stays similar with first plays only (0.63), with a slider-start term (0.64) and with a refit on the later versions only (0.56).

> [!WARNING]
> **Known problems**
>
> - **The re-check confirms few numbers.** A second script computed the numbers again from the plan. The first re-check runs read the plan literally and kept only plays with whole-number ratings. That is less than half of the devices. The main analysis kept the other plays under a rule in the plan. Thus a "differs" tag often compares two different samples. It neither supports nor contradicts a value. The note at the top of the report counts 220 of 235 key numbers as not confirmed: 90 differ and 130 were not computed again. The 90 come from the early runs on the other sample. The later runs show no differing numbers, but each leaves more than 100 key numbers not computed. Most of these need the refit runs. Some numbers that matched later still carry a "differs" tag. The re-check is a code check, not a replication. Both scripts follow the same plan and use the same random draws.
> - **The primary number carries a tag.** The pooled gain carries a "differs" tag from the early re-check runs. The latest comparison matched it, but the PI kept the tag. No claim cites it. The main claim rests on the upper bound of the widened interval. No re-check record in the report covers that bound. An earlier match is reported, but it cannot be checked.
> - **The widened interval rests on one number.** The widening uses a width ratio of 0.96, which no re-check computed. Because it is below 1, the widened interval equals the plain bootstrap interval. The PI's check of this reading is still open.
> - **The ratings were not as planned.** More than half of the plays have ratings that are not whole numbers. The plan expected whole numbers. The PI chose to keep these plays, and the ratings were scored on a continuous scale. The size of the gain depends on this choice and on the likelihood.
> - **Mood or slider habit.** The gain is mostly the level and spread of each device's ratings. A slider habit gives the same gain as a stable mood level. The report proposes a test that shuffles the ratings within a play. It has not run.
> - **Possible overlap of people.** B22 found that many of its test ids share a coarse profile with a training id. B33 did not check this.
> - **Post hoc numbers.** The split by rating format and a PIT summary without slider-start ratings came after a critic asked for them. They are not in the plan and were not re-checked.
> - **What a device is.** For some devices the first play in the deposit is not their first play ever.
> - **Rules set while results were visible.** The rule for the rating format and the choice to keep non-integer plays came after the data were seen, but before any model fit. The plans are not public pre-registrations. No novelty claim is made.

## Next step

The confirmation part of the data stays locked. The pipeline has not used it. The report proposes 4 confirmation tests on that part. The first one shuffles the ratings within each play. If the gain stays, it comes from level and spread, not from the order of events. The other tests check the growth with ratings seen, the design-version gap within each format, and calibration with point masses at the slider start and at the scale ends. Each test needs a fixed plan that the PI approves.

## Read more

| What | Where |
|---|---|
| Full record (written for the pipeline, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script, re-check script and plot helper | [`code/`](code/) |
| All result numbers, calibration verdicts, width ratios and 4 figures | [`results/`](results/) |
| Interpretation rounds and convergence | [`audit/claims/`](audit/claims/) |
| Data source and licence | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the data and the figures</summary>

**Data.** Rutledge et al., Great Brain Experiment risky decision and happiness task, Zenodo record 4421847, CC0 1.0. It is the same deposit as Dryad doi 10.5061/dryad.prr4xgxkk. B20 and B22 used the same deposit and only its exploration part. This repo does not include the data.

**Model.** The happiness model follows Rutledge, Skandali, Dayan and Dolan (2014), A computational and neural model of momentary subjective well-being, PNAS 111(33), 12252-12257.

**Figures.** All figures in `results/figures/` show counts over the test devices (14,171 devices). No figure shows the data of a single device.

| Figure | What it shows |
|---|---|
| `f6_device_gain_hist.png` | Histogram of the mean gain of H over P per device, over 1 to 11 ratings seen. Most devices gain. The distribution has a long right tail, and some devices have a negative gain. |
| `f4_pit_h_k1.png` | PIT of H after 1 rating. The bins fall off towards 1. A calibrated model gives flat bins. |
| `f4_pit_p_k0.png` | PIT of P before any rating. |
| `f4_pit_n3_k0.png` | PIT of the plug-in model N before any rating. It has a U shape, as expected for a model that is too narrow. |

</details>

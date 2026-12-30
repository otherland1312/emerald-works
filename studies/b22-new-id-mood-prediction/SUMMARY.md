# B22 · Mood prediction for a new id

**In plain words.** A phone game asked its players 12 times per play how happy they were. The study asked if a model that learns from the earlier ratings of a new player id predicts the next rating better than one model for all ids. It does, on 10,159 test ids, and it also beats the rule that the next rating equals the last one. This is a measure of how much a few ratings from one id are worth for prediction.

**Biggest limit.** The gain can come from how an id uses the slider, not from mood. Up to 0.57 of the test ids share a coarse profile with a training id, so the same person can be in both parts.

**For a new id in the phone game, how much do individual happiness models gain over population models in predicting the next mood rating?**

![status: exploratory](https://img.shields.io/badge/status-exploratory-lightgrey)
![evidence: moderate for 6 of 8 rows, weak for dynamics and calibration](https://img.shields.io/badge/evidence-moderate%20for%206%20of%208%20rows%2C%20weak%20for%20dynamics%20and%20calibration-yellow)
![confirmation: not started](https://img.shields.io/badge/confirmation-not%20started-blue)

## In short

- **Data.** Players of the Great Brain Experiment app played a short gambling game on their phones. Each play has 30 choice trials and 12 happiness ratings on a scale from 0 to 100. B22 uses one play per id, from the exploration part only. A fixed hash split the ids into training ids and test ids. All gains are on 10,159 test ids.
- **Models.** The **population model P** uses no ratings from the current play. The **individual model H** updates on the ratings that the id gave earlier in the same play. The **gain** is the mean difference in log score per rating. The unit is nats (natural log). Higher is better.
- **Main result.** H beats P by 0.62 nats per rating (95% CI 0.60 to 0.63). H also beats a shared rule that expects the last rating again, by 0.41 (95% CI 0.39 to 0.42). An individual intercept alone beats that rule by only 0.06. A population model that uses recent ratings was not tested. P uses no ratings of the current play, so it is a weak baseline. The gain over the last-rating rule is the stronger test.
- **More ratings, more gain.** The gain over P grows from 0.44 after 1 rating to 0.74 after 11 ratings. Most of this rise comes from H. P changes only a little with position in the play.
- **Groups.** The gain is 0.74 on the early app designs and 0.55 on the later designs. Design is tied to period and cohort. Thus this is a description, not a cause.
- **Meaning.** An individual model predicts the next rating of a new id better. It can learn a habit of slider use or short-term carry-over between ratings. It does not show that it learns a mood state.

## The 8 predictions in the plan

H_wg is H with the individual outcome weights and forgetting held at the prior. A simultaneous band is a 95% band that covers all steps from 1 to 11 ratings seen. The bound for the null predictions is plus or minus 0.02 nats.

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | H beats P (mean gain over 1 to 11 ratings seen, above 0) | 0.62 (95% CI 0.60 to 0.63). The simultaneous band stays above 0 at every step (lowest 0.41) | **met** | At least 1 id in 10 predicts worse under H (10th percentile -0.05). The size depends on the likelihood |
| 2 | The gain over P rises with ratings seen (mean per-id slope above 0) | Slope 0.027 (95% CI 0.025 to 0.030). Slope of P -0.00124 | **met** | The report adds a rule: the slope of P must stay below one tenth of the gain slope. The plan text does not contain this rule. Its interval part passes narrowly, on numbers that were not re-checked. It cannot detect a curve in P or position effects on H |
| 3 | Updating an individual intercept helps (update gain above 0) | 0.31 (95% CI 0.29 to 0.32) | **met** | An individual baseline and a habit of slider use give the same result |
| 4 | Updating an individual noise level helps on top (gain above 0) | 0.082 (95% CI 0.078 to 0.086) | **met** | Same as row 3 |
| 5 | Dynamics: individual outcome weights and forgetting add nothing (H over H_wg inside the bound at every step) | 0.089 (95% CI 0.085 to 0.093) | **inconclusive** | The contrast stays positive when the ratings are shuffled within each id (0.063). A "needs dynamics" verdict also needs the real minus shuffled contrast above 0.02. Its band lower bound is -0.001 |
| 6 | Drift: an individual drift slope adds nothing (inside the bound) | 0.090 (95% CI 0.087 to 0.093) | **failed: the drift slope helps** | A simulation with carry-over between ratings and no drift gives the same verdict. Its carry-over is stronger than in the real data (0.288 against 0.1319). So the gain can come from drift, carry-over or slider habits |
| 7 | H is calibrated (90% and 50% coverage inside their bounds, PIT upper bound at most 0.01) | Coverage 0.89 and 0.52, both inside. PIT upper bound 0.0123 | **not met** | H puts too little mass on the scale ends (0.028 against 0.069 observed). The middle is too wide, so errors can cancel in the coverage |
| 8 | A hierarchical prior beats a wide independent prior over 1 to 3 ratings seen | 0.18 (95% CI 0.17 to 0.19) | **met, against a wide prior only** | At matched prior width the gain is about 0.006, with no CI. At ten times the width it is 0.74 |

All claims are exploratory. The pipeline rates the claims for rows 1 to 4, 6 and 8 as moderate and the others as weak. The PIT (probability integral transform) checks if the predicted distribution has the right shape.

> [!WARNING]
> **Known problems**
>
> - **The re-check is a code check, not a replication.** A second script computed the numbers again from the same plan. It uses the same bootstrap seed. The scripts aligned some choices over several rounds. Of 512 key numbers, 63 differ and 2 were not computed again. The primary gain and every number under a moderate claim match. Named causes include age bands mapped from codes without a source. The shift in the H_wg contrast most likely comes from the EM iteration cap. This was not tested. The full report labels each mismatch.
> - **The primary number changed during the analysis.** In an earlier round, the analysis script gave 0.6228 and the re-check gave 0.6180. The two scripts used different first-play rules and EM caps. The critic and the lab head then set a per-id first-play rule from the plan text. This moved the primary to 0.6180. Now the re-check matches. The value 0.6228 is the gain on the inclusive set. A primary number with a mismatch tag can support no claim. The final primary has no tag.
> - **The EM fits did not converge.** The plan set a cap of 500 iterations. After the first fit stopped at that cap, the lab head raised it to 5,000. This was a process decision, not a decision based on a result. None of the 6 fits converged at either cap. Numbers that come from the fitted mixture weights depend on the cap. At the plan cap, the dynamics contrast is 0.089, close to the main value.
> - **A mixture number was not finite.** On the full data, the mixture's mutual information (pi_gs_mi) was infinite at first. Very small weights underflowed under the raised cap. A fix round computed the number in log space. It is now 1.03, against 0.59 in the re-check and at the plan cap. The cap and an older floor on the log weights are both possible causes. No claim rests on it.
> - **One run stopped on the time budget.** An earlier version of the script stopped before any fit on real data. Its time projection counted the real data at the full synthetic size. Thus every compute level was over the time cap. The fix scales the projection with the real number of ids. It uses only run time, not results. The final run used the unscaled compute level of the plan. This level was not re-checked.
> - **Sent back from the AI paper review.** The AI paper review asked for changes 6 times. The PI then sent the study back for one analysis round. The key numbers of the plan had to stay the same. Examples of new numbers are the per-step gains over the last-rating rule and the duplicate share. They are not in the plan and were not re-checked. The report labels each one.
> - **The same person can be in both parts.** Up to 0.57 of the test ids share a coarse profile with a training id (5,756 of 10,159). This is an upper bound on leakage, not an estimate. No check without these ids was run. The design suggests that the effect is small, but this was not tested.
> - **Open data questions.** Some field definitions were not checked against the deposit documents. These are the first-play label, the play and day counters, the slider start and the rating before trial 1. The PI waived this check. The primary set excludes 2,783 of 28,386 ids (9.8%) without a labelled first play. With these ids, the gain is 0.62 (not re-checked). Age is a code with no known map to years. What an id is (person, install or device) is not documented.
> - **The size is not model-free.** Under a logit-normal likelihood, the gain over P is 1.02 instead of 0.62. The study cannot rank the two likelihoods.
> - **Memorisation risk is medium.** The AI agents know the published findings on this deposit. Thus the dynamics and drift steps could come from memory. This risk is lowest for the gain curve of new ids.
> - **Rules and numbers set while results were visible.** The per-id first-play rule, the raised EM cap, the time projection fix and the one-tenth rule came after results were visible. Several descriptive numbers came after the results. More came after the paper review. The plans are not public pre-registrations. No novelty claim is made.

## Next step

The confirmation part of the data stays locked. The pipeline has not used it. The report proposes 3 main confirmation tests. They test the gain over P, the gain over the last-rating rule and the rise with ratings seen. Each test needs a fixed plan that the PI approves. A check that removes test ids with a matching training profile must come before them. For drift, the report proposes a new study across plays of the same id. Carry-over within one play cannot explain a gain on a later play. A stable slider habit can still explain it.

## Read more

| What | Where |
|---|---|
| Full record (about 19,000 words, written for the pipeline, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script and re-check script | [`code/`](code/) |
| All 1,058 result numbers and 2 figures | [`results/`](results/) |
| Interpretation rounds and convergence | [`audit/claims/`](audit/claims/) |
| Data source and licence | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the data and the figures</summary>

**Data.** Rutledge et al., Great Brain Experiment risky decision and happiness task, Zenodo record 4421847, version 4, CC0 1.0. It is the same deposit as Dryad doi 10.5061/dryad.prr4xgxkk. B20 used the same deposit and the same exploration and confirmation split. This repo does not include the data.

**Model.** The happiness model follows Rutledge, Skandali, Dayan and Dolan (2014), A computational and neural model of momentary subjective well-being, PNAS 111(33), 12252-12257.

**Figures.** Both figures in `results/figures/` show one value per test id (10,159 ids). No figure shows an id.

| Figure | What it shows |
|---|---|
| `b22_perid_gain_H_over_P.png` | Histogram of the mean gain of H over P per id, over 1 to 11 ratings seen. Most ids gain. The distribution has a long right tail, and some ids have a negative gain. |
| `b22_perid_gain_H_over_Hwg.png` | Histogram of the mean gain of H over H_wg per id. This is the dynamics contrast of row 5. The values cluster near 0, with a longer tail to the right. |

</details>

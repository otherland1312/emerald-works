# B33: For a new device, how large is the gain of an individual happiness model over the population model at predicting the next mood rating, as a function of ratings seen, and does calibration hold?

Id: B33 (stable id). Revision: 3 (run r20261114092740-b03daf). Lineage: B22, B27, B33 (cards/LINEAGE.md is not in this worktree).
Mode: exploratory. Tier: 1. Held-out log predictive density, interval coverage, tail rates and randomised PIT per k are mechanical, and calibration is now judged against pre-set equivalence bounds (see "Calibration bounds"), so no judgement call remains.
Status: approved project, in revision after critic REVISE 1 at stage 0. Synthetic-only until the stage 2 README check and the stage 5 linkage check pass. No data downloaded. Changes are listed at the end.

## Question
The person core must output a new state as well as a choice distribution. Within a device's first completed play, after k observed happiness ratings (k = 0 to 11), report:
- the gain in log predictive density for the next rating of an individual model over the population prior predictive, as a curve over k;
- coverage of 50% and 90% predictive intervals per k, and the lower and upper tail rates separately;
- randomised PIT histograms per k;
- whether calibration holds per k and per model, by the bounds below.

Unit and target population (critic minor, unit):
- A "device" (the deposit's "participant") stands in for a person. Shared devices, or one person on several devices, break this. The README says "participants" and does not say whether a participant is a device or an account [unverified]. Results are about devices, read as a proxy for people.
- The target population is completed first plays. The deposit only holds completed plays: "Data are only available for completed plays." [V, notes/verify/b33-gbe-gates.md row 6]. Incomplete plays cannot be counted, so the stage 5 count the critic suggested is not possible and is dropped. Plays were also only recorded with an internet connection, and data of participants who asked for deletion are excluded [S, fetch summary in the same note, finding 5]. The results do not generalise to people who quit mid-play.

The k = 0 point:
- **H minus P at k = 0 is 0 by construction**: with no ratings seen, the hierarchical posterior predictive H equals the prior predictive P. This point only anchors the curve and is labelled so.
- **N minus P at k = 0 is a real result.** N at k = 0 is a MAP plug-in at the population mean: it predicts with the observation noise only and ignores the between-device spread that P integrates over. So N is under-dispersed at k = 0 and N minus P is expected to be negative. It is reported with its interval. N is included in the k = 0 coverage, tail and PIT checks and judged against the same calibration bounds as every other model and k (expected: fails the bounds, with under-coverage and a U-shaped PIT).

There is no "crossover k" headline. A hierarchical posterior with a good population prior should beat the prior predictive in expectation from k = 1.

## Models compared
- P: population prior predictive.
- H: hierarchical posterior predictive, prior fitted on training devices and frozen.
- N: non-hierarchical individual fit, MAP plug-in with independent normal priors centred on the population mean, prior SD frozen at 3 times the between-device SD from training devices. Sensitivity: 1 and 10 times. An N vs P crossover is reported, as secondary, for each strength; a crossover at only one strength is labelled as set by the regulariser. The k = 0 value of N minus P does not depend on the prior SD (the MAP equals the prior mean there).
- **I (stage 3 decomposition, critic minor, interpretation)**: a hierarchical model in which only the intercept and the noise SD are individual; the outcome and RPE weights, the decay and the time term stay fixed at population values. Fitted and scored exactly like H. Per k, report (I minus P) / (H minus P), the share of the individual gain that stable response style (scale anchoring and scale width) captures, with a device-cluster bootstrap interval. Reading rule: if the share's interval lies above 0.8 at most k, the individual gain is labelled "mostly response style", and the result does not support a claim about person-specific mood updating. If it lies below 0.5, the update parameters carry a real part of the gain. Between these, report as mixed. The thresholds are set here, before data.
All models use B31's feedback-only model with a within-play time term. Per the earlier scout notes' paraphrase of Jangraw et al. 2023, a linear time term improved held-out fit [S, paraphrase; the scout note is not in this worktree, could not re-check].

## Likelihood
- Rating scale: range and resolution still unknown. The README gives only the question "How happy are you right now?" and no scale; Rutledge 2016 gives no scale either [V for the absence in those two texts, notes/verify/b33-gbe-gates.md row 12]. Zech 2023's GBE-derived app had a line with endpoints "very happy" and "very unhappy" [S, from earlier notes not in this worktree], but that is a different app.
- Stage 5 check (carried condition, before the censoring bounds are fixed): read the rating range and resolution from the field tables (README_Rutledge_GBE_risk_data.pdf inside the zip). Continuous slider: censoring at the slider ends. Discrete: interval-censored normal per rating bin. B31 uses the same rule.
- Primary likelihood for all models: normal, censored at both scale ends.
- Sensitivity: beta likelihood on ratings squeezed away from the ends (Smithson and Verkuilen transform).
- PIT: randomised between the predictive CDF just below and at the observed value, so point masses at the scale ends do not distort it. Coverage and tail rates come from the same predictive distribution. All are reported for P, H, N and I at every k, including k = 0.
- Intervals on per-k gain, coverage, tail rates and PIT bins: device-cluster bootstrap over held-out devices, as in B32, including the B32 width-ratio standard and refit-width check (400 replicates with the lower-bound rule, population prior refitted) (carried stage 3 condition).

## Calibration bounds (critic major)
Why bounds: with tens of thousands of held-out devices, bootstrap intervals will be narrow, so "no miscalibration" would fail on any tiny departure. Calibration "holds" here means the departure is small enough for the person core's use, shown by an equivalence test.

What the person core needs, and the bounds that follow. The predicted mood state has two downstream uses: (a) it is passed as a distribution into the mood-to-choice link, where the spread matters as much as the centre; (b) the core flags a rating as surprising when it falls outside the 90% interval, which is used to decide when to update the state more strongly. For (b), a false-flag rate off by more than a quarter of its nominal value (10% becoming more than 12.5% or less than 7.5%) would make the flag's meaning drift across people, which the core cannot tolerate if flags are compared between people. For (a), the central half of the distribution should hold 50% of ratings to within a tenth of its value, so that the spread passed to the choice link is not off by a visible factor. Each tail of the 90% interval is held to the same relative tolerance as the whole (5% plus or minus 1.25 points, rounded to 1.5 points so the per-tail check is not stricter than the two-sided one). These numbers come from the use, not from any data; no GBE values have been seen.

Bounds, applied per model and per k:
1. 90% interval coverage: the 95% device-cluster bootstrap CI of (coverage minus 0.90) lies inside plus or minus 2.5 percentage points.
2. 50% interval coverage: the CI of (coverage minus 0.50) lies inside plus or minus 5 points.
3. Tails, to catch errors in opposite directions (critic: a shifted predictive can hit nominal central coverage while one tail is too heavy and the other too light): the CI of the lower exceedance rate (below the 5% quantile) minus 0.05, and of the upper exceedance rate (above the 95% quantile) minus 0.05, each lie inside plus or minus 1.5 points. The same is done for the 25% and 75% quantiles with plus or minus 3 points. All four tail checks must pass; a central-coverage pass with a tail failure counts as a failure and is labelled "biased" (not "under/over-dispersed").
4. PIT uniformity: randomised PIT in 10 equal bins. For every bin, the CI of (bin share minus 0.10) lies inside plus or minus 2 points, that is, binned PIT density between 0.8 and 1.2. This catches shape errors (U or hump) that the two intervals can miss.

Verdict per model and k, mechanical:
- "holds": all four checks have their CI inside the bound;
- "fails": at least one check has its whole CI outside the bound;
- "inconclusive": otherwise (expected to be rare at this N, reported as is).
A model "holds over k = 1 to 11" only if it holds at every k (intersection-union rule, so no multiplicity correction is needed; this is conservative). P and N are also judged at k = 0. The expected N failure at k = 0 is judged against the same bounds, with the size of the miss reported.
The bounds are fixed in this card. Changing them needs a lab head decision recorded before any held-out values are looked at.

## Prior results
- Scheibehenne & Pachur 2015: "the hierarchical approach did not outperform the independent approach" on posterior predictive accuracy for risky choice [quote from earlier notes not in this worktree; could not re-check here, unverified]. B33 checks whether this holds for mood at small k.
- Busk et al. 2020 (JMIR mHealth): hierarchical Bayesian forecasting of daily mood beat pooled and per-person models for existing users [S, earlier novelty log, not in this worktree].
- Tinnitus EMA, Frontiers in Neuroscience 2022 (doi:10.3389/fnins.2022.836834): global model chosen early and for users with few data, user-specific predictors later [S, earlier novelty log, not in this worktree]. Closest to the B33 curve, but daily EMA, not task ratings with known outcomes; no PIT or coverage found [S].

## Linkage dependency and stop rule (critic minor, first-play fallback)
Cold start needs each device's first play and held-out devices.
- The README links plays to a participant and counts days from the first play: "Days are counted from the day that the task was first played." [V, notes/verify/b33-gbe-gates.md row 7]. Rutledge 2016: "We analyzed the first play from each participant" [V, same note row 9]. So first-play identification is supported by the README.
- The field name of the participant key, and whether it is device-level, sit in the PDF field tables inside the zip, not yet read [unverified, row 8]. Bedder 2023's "first completed play" wording could not be confirmed [unverified, row 10] and is no longer relied on.
- Stage 5 gate: confirm a participant key (or first-play flag) in the field tables. **If neither exists, the project stops at stage 5 and returns to the lab head.** It is not run as an "upper bound" and not relabelled without a lab head decision. A relabelled question would be a new card.

## Personal data (critic minor, updated)
Owner decision D-079 gives the reading: the CC0 GBE deposit is treated as anonymised open data; a research download is allowed once the README confirms no direct identifiers; no re-identification and no linking to other data. D-134 confirms research_only is false. The README calls participants "anonymous" and says "Dates are not included to protect participant identity", and names no device ID, user ID, name or email [V, notes/verify/b33-gbe-gates.md row 11]. Stage 2 records that the README condition is met. Quasi-identifiers remain (download month, play-day offsets, time of day in GMT) [V for their listing in the same note, finding 6], so the no-linking rule applies, and these fields are used only as covariates or filters, never joined with outside data.

## Study 1
B33 predicts mood from outcomes, not choice from mood, so it does not duplicate Study 1. The owner soft gate (Study 1 prereg v5 check) stays open and with the owner.

## Source
Charter: "situation plus state gives a distribution over options plus a new state", and "individual-level versus population-level prediction". Scout gap 4. Critics 9df458, 93320d, 879d1c and REVISE 1 at this stage (r20261114092420-7f1b56). Lab head r20261114092521-ad4cce. Verify r20261114092537-c0cb85.

## Charter fit
Tests individual-level versus population-level prediction of the state on new people (devices as proxy), with calibrated predictive distributions judged against stated bounds. The I model tests whether the state-update link, not just response style, earns its place.

## Novelty
Partly novel. Gap: no study found that reports, for task-based happiness ratings with known outcomes, the gain of an individual over a population model as a curve over ratings seen for new people, with interval coverage, PIT and a hierarchical vs independent comparison. EMA work shows the general pattern (global early, personal later) for daily self-reports [S]. This is a could-not-find result, not verified absence. The novelty log it rests on is not in this worktree.

## Data
GBE risky decision and happiness task, Dryad doi:10.5061/dryad.prr4xgxkk, mirrored on Zenodo (doi:10.5281/zenodo.4421847, same title and files). Licence CC0 1.0 on both [V, notes/verify/b33-gbe-gates.md rows 1 and 2]. Commercial use allowed as far as copyright goes. Not NC, not research only (D-134). Personal data: see above (D-079). designVersion 1 to 2 and 3 to 5 use different trial designs [S, same note, finding 7]; stage 3 stratifies by design or restricts to versions 3 to 5, decided before held-out scoring.

## Power
12 ratings per play [V, row 5]. 47,067 participants [V, row 3], so at most 47,067 first plays. Rutledge 2016 analysed 25,189 participants aged 18 to 69 [V, finding 2], so N after age and design filters may be well below 47,067. Even at about 10,000 held-out devices, per-k coverage CIs will be well under the bounds' width (a binomial SE for 90% coverage at n = 10,000 is about 0.3 points, before clustering), so the verdicts should be "holds" or "fails", rarely "inconclusive". The size of the individual gain is unknown.

## Cost
About 220k tokens plus about 7 hours, including a synthetic dry run of P, H, N (three strengths) and I under both likelihoods. The dry run checks that N minus P at k = 0 is negative, that the calibration verdict code returns "holds" for a correct synthetic model and "fails" for a deliberately shifted and an under-dispersed one, and that the I share is near 1 when synthetic devices differ only in intercept and noise.

## Unblocks
Individual prediction for a new person: which estimator to use at small k, how much a plug-in under-states uncertainty at cold start, and a mechanical calibration check with bounds for continuous state outputs. Only if the I model shows the update parameters carry a real part of the gain does this inform how the person core updates mood. Gives B31 its likelihood rule.

## Changes in revision 3 (this run)
- Major (calibration bound): added equivalence bounds for 50% and 90% coverage, per-tail rates (handles opposite-direction errors) and binned PIT, justified by the person core's use; three-way mechanical verdict; intersection-union rule over k; N at k = 0 judged against the same bounds; bounds frozen before data.
- Minor (interpretation): added the intercept-and-noise-only model I as a stage 3 decomposition with a stated reading rule; Unblocks reworded to "individual prediction".
- Minor (unit): device stands in for person; target population is completed first plays; incomplete plays are not in the deposit, so their count is dropped.
- Minor (provenance): sources re-checked against notes/verify/b33-gbe-gates.md; claims resting only on notes absent from this worktree are no longer tagged [V].
- Minor (personal data): replaced "open" with the D-079 reading and the README evidence; stage 2 only records the README condition.
- Minor (first-play fallback): stop rule at stage 5 if no participant key or first-play flag exists.
- Data: Zenodo mirror named; N may be below 47,067 (Rutledge 2016: 25,189); designVersion handling added.
